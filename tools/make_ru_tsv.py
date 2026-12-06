"""Generate script/translation_ru.xlsx with ALL translatable game text:
  Sheet 1 ('translation'):     all 2425 dialogue/shop/intro/epilogue lines + extra_msgs (X0001..).
  Sheet 2 ('menus_and_names'): items, areas, speaker names, substrings, UI labels.
Preserves any existing 'ru' translations already entered in script/translation_ru.xlsx.
"""
import os, sys, json, csv, pickle
import openpyxl
from openpyxl.styles import Font, PatternFill

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.join(ROOT, 'patch'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

xlsx_path = os.path.join(ROOT, 'script', 'translation_ru.xlsx')

# Preserve existing RU translations if the file already exists
prev_dlg = {}
prev_menus = {}
if os.path.exists(xlsx_path):
    wb_old = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    if 'translation' in wb_old.sheetnames:
        ws_old = wb_old['translation']
        rows = ws_old.iter_rows(values_only=True)
        hdr = [str(c).strip() if c is not None else '' for c in next(rows)]
        if 'id' in hdr and 'ru' in hdr:
            ii, ri = hdr.index('id'), hdr.index('ru')
            for r in rows:
                if r[ii] and r[ri] is not None and str(r[ri]).strip():
                    prev_dlg[str(r[ii]).strip()] = str(r[ri])
    if 'menus_and_names' in wb_old.sheetnames:
        ws_old = wb_old['menus_and_names']
        rows = ws_old.iter_rows(values_only=True)
        hdr = [str(c).strip() if c is not None else '' for c in next(rows)]
        if 'category' in hdr and 'key' in hdr and 'ru' in hdr:
            ci, ki, ri = hdr.index('category'), hdr.index('key'), hdr.index('ru')
            for r in rows:
                if r[ci] and r[ki] and r[ri] is not None and str(r[ri]).strip():
                    prev_menus[(str(r[ci]).strip(), str(r[ki]).strip())] = str(r[ri])
    wb_old.close()

src = json.load(open(os.path.join(ROOT, 'out', 'src.json'), encoding='utf-8'))

en_map = {}
with open(os.path.join(ROOT, 'script', 'popful_mail_translation.tsv'), encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        en_map[r['id']] = r['en_wrapped'] if not r['en'].startswith('§') else r['en'].lstrip('§')

ovr_path = os.path.join(ROOT, 'patch', 'overrides.tsv')
if os.path.exists(ovr_path):
    with open(ovr_path, encoding='utf-8') as f:
        for line in f:
            if line.strip() and not line.startswith('#'):
                k, v = line.rstrip('\n').split('\t', 1)
                en_map[k] = v.lstrip('§')

# Extra messages (X0001..)
extra_rows = []
extra_path = os.path.join(ROOT, 'patch', 'extra_msgs.tsv')
if os.path.exists(extra_path):
    from pmlz import decompress
    _ns = {}
    exec(open(os.path.join(ROOT, 'tools', 'extract.py'), encoding='utf-8').read(), _ns)
    exec(open(os.path.join(ROOT, 'tools', 'tok2.py'), encoding='utf-8').read(), _ns)
    _bsrc = open(os.path.join(ROOT, 'tools', 'build_src.py'), encoding='utf-8').read()
    _render_code = _bsrc.split('rom=open')[0].split("exec(open('tools/tok2.py',encoding='utf-8').read())")[1]
    exec(_render_code, _ns)
    import build as _build
    _rom = open(_build.SRC, 'rb').read()
    _streams = {(s[0], s[1]): s for s in pickle.load(open(os.path.join(ROOT, 'out', 'streams.pkl'), 'rb'))}
    _cache = {}
    for line in open(extra_path, encoding='utf-8'):
        if line.strip() and not line.startswith('#'):
            sk, a_h, b_h, mid, en = line.rstrip('\n').split('\t')
            b_k = tuple(int(x, 16) if i == 0 else int(x) for i, x in enumerate(sk.split('#')))
            if b_k not in _cache:
                _cache[b_k], _ = decompress(_rom, _streams[b_k][2])
            jp = _ns['render_src'](_cache[b_k], int(a_h, 16), int(b_h, 16))
            extra_rows.append((mid, sk, jp, en))

wb = openpyxl.Workbook()
hdr_fill = PatternFill('solid', fgColor='D9E1F2')
hdr_font = Font(bold=True)

# Sheet 1: translation
ws1 = wb.active
ws1.title = 'translation'
ws1.freeze_panes = 'A2'
ws1.append(['id', 'stream', 'jp', 'en', 'ru'])
for cell in ws1[1]:
    cell.fill = hdr_fill
    cell.font = hdr_font

for r in src:
    mid = r['id']
    jp = r['jp'].replace('⏎', r'\n')
    en = en_map.get(mid, '').replace('⏎', r'\n')
    ws1.append([mid, r['sk'], jp, en, prev_dlg.get(mid, '')])

for mid, sk, jp, en in extra_rows:
    ws1.append([mid, sk, jp.replace('⏎', r'\n'), en.replace('⏎', r'\n'), prev_dlg.get(mid, '')])

ws1.column_dimensions['A'].width = 9
ws1.column_dimensions['B'].width = 9
ws1.column_dimensions['C'].width = 50
ws1.column_dimensions['D'].width = 50
ws1.column_dimensions['E'].width = 50

# Sheet 2: menus_and_names
ws2 = wb.create_sheet('menus_and_names')
ws2.freeze_panes = 'A2'
ws2.append(['category', 'key', 'jp_or_orig', 'en', 'ru', 'note'])
for cell in ws2[1]:
    cell.fill = hdr_fill
    cell.font = hdr_font

def add_menu(cat, key, jp_orig, en, note=''):
    ws2.append([cat, str(key), jp_orig, en, prev_menus.get((cat, str(key)), ''), note])

import special as SP
for idx, name in sorted(SP.ITEMS.items()):
    if 37 <= idx <= 46:
        continue
    add_menu('item', idx, '', name, 'Заглавными (8x8), макс. 9-10 символов')

for idx, name in enumerate(SP.AREAS):
    add_menu('area', idx, '', name, 'Название локации (список сохранений)')

for line in open(os.path.join(ROOT, 'patch', 'names.tsv'), encoding='utf-8'):
    if line.strip() and not line.startswith('#'):
        jp, en = line.rstrip('\n').split('\t')
        add_menu('name', jp, jp, en, 'Имя говорящего / метка в диалоге')

for line in open(os.path.join(ROOT, 'patch', 'substrings.tsv'), encoding='utf-8'):
    if line.strip() and not line.startswith('#'):
        sk, a_h, b_h, en = line.rstrip('\n').split('\t')
        if not en.strip() or en.strip() in ('"', '◐◑', '------', '......'):
            continue
        add_menu('substr', f'{sk}:{a_h}', '', en.replace('⏎', r'\n'), 'Общая фраза (переносы \\n)')

add_menu('ui', 'STATUS_MAIL', 'メイル', 'MAIL', 'Имя в статусе (заглавные 8x8, до 5-6 симв.)')
add_menu('ui', 'STATUS_TATTO', 'タット', 'TATTO', 'Имя в статусе (заглавные 8x8, до 5-6 симв.)')
add_menu('ui', 'STATUS_GAW', 'ガウ', 'GAW', 'Имя в статусе (заглавные 8x8, до 5-6 симв.)')
add_menu('ui', 'EQUIP_PROMPT', 'そうびしますか？', 'Equip it?', 'Вопрос после покупки/находки снаряжения')
add_menu('ui', 'MON_CARD', 'モンスターカード', 'MON CARD', 'Заголовок экрана карт (заглавные 8x8, до 10 симв.)')
add_menu('ui', 'DWARF', 'おやじ', 'DWARF', 'Имя гнома в мини-игре (заглавные 8x8, до 5 симв.)')
add_menu('ui', 'KEYS_CONFIRM', 'ケッテイ', 'CONFIRM', 'Экран управления (заглавные 8x8, макс. 11 симв.)')
add_menu('ui', 'KEYS_CANCEL', 'キャンセル', 'CANCEL', 'Экран управления (заглавные 8x8, макс. 11 симв.)')

ws2.column_dimensions['A'].width = 12
ws2.column_dimensions['B'].width = 22
ws2.column_dimensions['C'].width = 28
ws2.column_dimensions['D'].width = 35
ws2.column_dimensions['E'].width = 35
ws2.column_dimensions['F'].width = 45

wb.save(xlsx_path)
print(f'wrote {xlsx_path}: {len(src)} main + {len(extra_rows)} extra, plus menus_and_names')
