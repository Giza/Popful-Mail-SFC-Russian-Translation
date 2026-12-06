"""Export START (72x24) and CONTINUE (104x24) title buttons from the Japanese ROM
to logo/title_start.png and logo/title_continue.png (indexed 16-color PNGs).

Edit either PNG in any image editor (keep dimensions 72x24 / 104x24; background
is #000088 or transparent), then run `python patch/make.py build/popful_mail_ru.sfc`.
"""
import os, sys
from PIL import Image
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'patch'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import prepare; prepare.main()
import build, special, pmlz

# 16-color palettes (index 0 = background #000088, 1..15 = button colors)
PAL_START = [
    (0, 0, 136),      # 0: transparent / bg
    (252, 166, 252),  # 1
    (253, 242, 254),  # 2: brightest highlight
    (250, 145, 237),  # 3
    (250, 99, 231),   # 4
    (251, 22, 161),   # 5
    (247, 18, 153),   # 6
    (207, 4, 83),     # 7
    (225, 3, 104),    # 8
    (253, 76, 202),   # 9
    (251, 74, 204),   # 10
    (103, 1, 9),      # 11: dark red shadow
    (180, 10, 100),   # 12 (unused)
    (150, 10, 80),    # 13 (unused)
    (120, 10, 60),    # 14 (unused)
    (101, 4, 134),    # 15: dark purple outline
]

PAL_CONTINUE = [
    (0, 0, 136),      # 0: transparent / bg
    (160, 231, 252),  # 1
    (252, 254, 251),  # 2: brightest highlight
    (140, 219, 249),  # 3
    (125, 190, 251),  # 4
    (78, 136, 231),   # 5
    (54, 111, 215),   # 6
    (12, 69, 169),    # 7
    (11, 61, 163),    # 8
    (113, 177, 251),  # 9
    (112, 183, 250),  # 10
    (3, 4, 4),        # 11: dark shadow
    (40, 90, 180),    # 12 (unused)
    (30, 70, 150),    # 13 (unused)
    (20, 50, 120),    # 14 (unused)
    (7, 11, 152),     # 15: dark blue outline
]

def dec4(t):
    g = np.zeros((8, 8), np.uint8)
    for y in range(8):
        p0, p1, p2, p3 = t[2*y], t[2*y+1], t[16+2*y], t[16+2*y+1]
        for x in range(8):
            b = 7 - x
            g[y, x] = ((p0>>b)&1) | (((p1>>b)&1)<<1) | (((p2>>b)&1)<<2) | (((p3>>b)&1)<<3)
    return g

def save_indexed(arr, pal, path):
    im = Image.fromarray(arr, mode='P')
    flat = []
    for r, g, b in pal:
        flat.extend([r, g, b])
    flat.extend([0] * (768 - len(flat)))
    im.putpalette(flat)
    im.save(path)

def main():
    rom = open(build.SRC, 'rb').read()
    mp, _ = pmlz.decompress(rom, special.STREAMS[(0x1B, 8)][2])
    ts, _ = pmlz.decompress(rom, special.STREAMS[(0x1C, 5)][2])

    for name, c0, w_tiles, pal in [
        ('logo/title_start.png', 3, 9, PAL_START),
        ('logo/title_continue.png', 17, 13, PAL_CONTINUE),
    ]:
        arr = np.zeros((24, w_tiles * 8), np.uint8)
        for r in range(3):
            for c in range(w_tiles):
                tid = (mp[2*((20+r)*32 + (c0+c))] | (mp[2*((20+r)*32 + (c0+c))+1]<<8)) & 0xFF
                arr[r*8:(r+1)*8, c*8:(c+1)*8] = dec4(ts[tid*32:(tid+1)*32])
        save_indexed(arr, pal, name)
        print(f'Saved {name} ({w_tiles*8}x24)')

if __name__ == '__main__':
    main()
