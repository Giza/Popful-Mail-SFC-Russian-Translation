"""Fast text-only rebuild onto an already-built ROM (skips slow graphics/font/credits compression).

Usage:
    python patch/fast_make.py build/popful_mail_ru.sfc [output.sfc]
If output.sfc is omitted, updates the input ROM in place.
"""
import sys, os, subprocess, re
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'patch'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import prepare; prepare.main()
import build, dryrun as R, insert as I, special as SP, mkpatch
from pmlz import decompress

if len(sys.argv) < 2:
    sys.exit('Usage: python patch/fast_make.py <base_built.sfc> [output.sfc]')

base_path = os.path.abspath(sys.argv[1])
out_path = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else base_path
if not os.path.exists(base_path):
    sys.exit(f'Base ROM not found: {base_path}\nRun full build once first: python patch\\make.py {base_path}')

rom = bytearray(open(base_path, 'rb').read())
orig_rom = open(build.SRC, 'rb').read()

# Re-run asar on a temp/out copy only to get exact symbol addresses (takes < 0.2s)
if out_path != base_path:
    open(out_path, 'wb').write(rom)
sym = out_path + '.sym'
r = subprocess.run([build.ASAR, '--symbols=wla', '--symbols-path=' + sym, os.path.join(ROOT, 'patch', 'engine.asm'), out_path],
                   capture_output=True, text=True)
if r.returncode:
    print(r.stdout, r.stderr)
    raise SystemExit('asar failed')

syms = {}
for line in open(sym):
    m = re.match(r'([0-9a-fA-F]{2}):([0-9a-fA-F]{4}) (\S+)', line.strip())
    if m:
        syms[m.group(3)] = (int(m.group(1), 16) << 16) | int(m.group(2), 16)

rom = bytearray(open(out_path, 'rb').read())
SP.SYMS = syms
build.SYMS.update(syms)

# Patch PortNames from menus_and_names
import ru_xlsx as _rx
_menus = _rx.load_menus_ru()
if 'PortNames' in syms:
    pn_addr = syms['PortNames']
    pn_off = build.lorom((pn_addr >> 16) & 0xFF, pn_addr & 0xFFFF)
    for idx, (jp_k, en_def) in enumerate((('メイル', 'Mail'), ('タット', 'Tatto'), ('ガウ', 'Gaw'))):
        nm = _menus.get(('name', jp_k), en_def)[:6]
        b = bytes(build.char_code(c) for c in nm).ljust(6, b'\x00')
        rom[pn_off + idx * 6 : pn_off + (idx + 1) * 6] = b

# Clear text banks ($22-$26) and patch directory ($20:C000-$20:EFFF) + 17#4 stub ($20:F000) + scroll data ($28:D000-$28:FFFF)
rom[build.lorom(0x20, 0xC000):build.lorom(0x20, 0xF000)] = bytes(0x3000)
rom[build.lorom(0x20, 0xF000):build.lorom(0x20, 0xF020)] = bytes(0x20)
rom[build.lorom(0x22, 0x8000):build.lorom(0x27, 0x8000)] = bytes(5 * 0x8000)
rom[build.lorom(0x28, 0xD000):build.lorom(0x29, 0x8000)] = bytes(0x3000)

# Restore original compressed slots for 1A#0, 1F#0, 17#4, 15#7 from orig_rom so pattern matching is idempotent
for key in ((0x1A, 0), (0x1F, 0), (0x17, 4), (0x15, 7)):
    s = SP.STREAMS[key]
    rom[s[2]:s[3]] = orig_rom[s[2]:s[3]]

bank, addr = 0x22, 0x8000
dir_ents = []
lists = bytearray()
report = []

for s, key, o, msgs in R.stream_jobs():
    blk, warn = I.build_text_block(o, key, msgs, R.wrapped, 0)
    if addr + len(blk) > 0x10000:
        bank += 1
        addr = 0x8000
    blk, warn = I.build_text_block(o, key, msgs, R.wrapped, addr)
    if key in build.KEEP_SIZE and len(blk) < build.KEEP_SIZE[key]:
        blk = blk + bytes(build.KEEP_SIZE[key] - len(blk))
    off = build.lorom(bank, addr)
    rom[off:off + len(blk)] = blk
    P = build.ram_patches(o, bank, addr, syms)
    if key == '17#7':
        P += build.scroll_patches(rom, syms, R.wrapped)
    if key == '05#8':
        g, m = syms['GawSplit'], syms['MarilWait']
        P.append((0x102, bytes([0x22, g & 0xFF, (g >> 8) & 0xFF, g >> 16, 0xEA])))
        P.append((0x573, bytes([0x22, m & 0xFF, (m >> 8) & 0xFF, m >> 16, 0xEA])))
        hp = build.lorom(0x20, syms['HookPtr0537'] & 0xFFFF)
        a537 = (bank << 16) | I.LAST_MSGS['M0537']
        rom[hp:hp + 3] = a537.to_bytes(3, 'little')
    dir_ents.append((s[0], s[1], len(lists)))
    for at, b in P:
        lists += (0xC000 + at).to_bytes(2, 'little') + bytes([len(b)]) + b
    lists += b'\xff\xff'
    report.append('%-6s -> $%02X:%04X %5d bytes, %d RAM patches, %d warnings' % (key, bank, addr, len(blk), len(P), len(warn)))
    addr += len(blk)

base = build.PATCH_DIR + 4 * len(dir_ents) + 1
d = bytearray()
for b_, i_, rel in dir_ents:
    d += bytes([b_, i_]) + (base + rel).to_bytes(2, 'little')
d += b'\xff'
blob = d + lists
assert build.PATCH_DIR + len(blob) <= 0xF000, 'patch dir overflow'
o0 = build.lorom(0x20, build.PATCH_DIR)
rom[o0:o0 + len(blob)] = blob

for fn in (SP.do_1A0, SP.do_1F0, SP.do_174):
    bank, addr, line = fn(rom, R, I, bank, addr, R.wrapped)
    report.append(line)

report.append(SP.do_157(rom))
open(out_path, 'wb').write(mkpatch.fix_checksum(bytes(rom)))
for l in report:
    print(l)
print('fast text build complete ->', out_path)
