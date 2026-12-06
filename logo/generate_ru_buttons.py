"""Generate Russian title buttons:
- СТАРТ / НАЧАТЬ (pink palette) -> logo/title_start.png
- ПРОДОЛЖИТЬ (blue palette)     -> logo/title_continue.png

Run:
    python logo/generate_ru_buttons.py
"""
import os, sys
from PIL import Image
import numpy as np

PAL_START = [
    (0,0,136),(252,166,252),(253,242,254),(250,145,237),(250,99,231),(251,22,161),(247,18,153),
    (207,4,83),(225,3,104),(253,76,202),(251,74,204),(103,1,9),(180,10,100),(150,10,80),(120,10,60),(101,4,134),
]
PAL_CONT = [
    (0,0,136),(160,231,252),(252,254,251),(140,219,249),(125,190,251),(78,136,231),(54,111,215),
    (12,69,169),(11,61,163),(113,177,251),(112,183,250),(3,4,4),(40,90,180),(30,70,150),(20,50,120),(7,11,152),
]

ROW_GRAD_START = [1, 2, 3, 4, 5, 5, 6, 6, 6, 7, 7, 8, 9, 10, 11]
ROW_GRAD_CONT  = [1, 2, 3, 4, 5, 5, 6, 6, 6, 7, 7, 8, 9, 10, 11]

def render_bitmap(text_lines, w, h, x_start, y_start, grad_map, pal):
    canvas_stroke = np.zeros((h, w), bool)
    cy = y_start
    cx = x_start
    for mask_str in text_lines:
        lines = mask_str.strip().splitlines()
        lw = len(lines[0].strip())
        for r, line in enumerate(lines):
            line = line.strip()
            for c, ch in enumerate(line):
                if ch == '#':
                    canvas_stroke[cy + r, cx + c] = True
        cx += lw + 1

    out = np.zeros((h, w), np.uint8)
    for y in range(h):
        for x in range(w):
            if canvas_stroke[y, x]:
                gy = y - y_start
                if 0 <= gy < len(grad_map):
                    out[y, x] = grad_map[gy]
                else:
                    out[y, x] = grad_map[-1]

    for y in range(h):
        for x in range(w):
            if out[y, x] == 0:
                has_adj = False
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < h and 0 <= nx < w and canvas_stroke[ny, nx]:
                            has_adj = True
                            break
                    if has_adj: break
                if has_adj:
                    out[y, x] = 15

    im = Image.fromarray(out, mode='P')
    flat = []
    for r, g, b in pal:
        flat.extend([r, g, b])
    flat.extend([0] * (768 - len(flat)))
    im.putpalette(flat)
    return im

GLYPH_S = """
.#######..
.#########
.#########
####...###
###.......
###.......
###.......
###.......
###.......
###.......
###.......
####...###
.#########
.#########
..######..
"""

GLYPH_T = """
##########.
##########.
##########.
...####....
...####....
...####....
...####....
...####....
...####....
...####....
...####....
...####....
...####....
...####....
...####....
"""

GLYPH_A = """
...####...
...####...
..######..
..######..
..######..
.###..###.
.###..###.
.########.
.########.
####..####
####..####
####..####
####..####
####..####
####..####
"""

GLYPH_R = """
#######...
########..
#########.
####..###.
####..###.
####..###.
#########.
########..
#######...
####......
####......
####......
####......
####......
####......
"""

GLYPH_N = """
####.####
####.####
####.####
####.####
####.####
####.####
#########
#########
#########
####.####
####.####
####.####
####.####
####.####
####.####
"""

GLYPH_CH = """
####.####
####.####
####.####
####.####
####.####
####.####
.########
..#######
...######
.....####
.....####
.....####
.....####
.....####
.....####
"""

GLYPH_P = """
#########
#########
#########
####.####
####.####
####.####
####.####
####.####
####.####
####.####
####.####
####.####
####.####
####.####
####.####
"""

GLYPH_O = """
.#######.
.########
#########
###...###
###...###
###...###
###...###
###...###
###...###
###...###
###...###
###...###
#########
.########
.#######.
"""

GLYPH_D = """
..#####..
..######.
..######.
.###.###.
.###.###.
.###.###.
.###.###.
.###.###.
.###.###.
.###.###.
.###.###.
#########
#########
###...###
###...###
"""

GLYPH_L = """
..#####.
..######
..######
.###.###
.###.###
.###.###
.###.###
.###.###
.###.###
.###.###
.###.###
####.###
####.###
####.###
####.###
"""

GLYPH_ZH = """
###.#.###
###.#.###
.#######.
..#####..
...###...
..#####..
.#######.
.#######.
..#####..
...###...
..#####..
.#######.
.#######.
###.#.###
###.#.###
"""

GLYPH_I = """
###..###
###..###
###..###
###..###
###.####
########
########
########
####.###
###..###
###..###
###..###
###..###
###..###
###..###
"""

GLYPH_SOFT = """
####....
####....
####....
####....
####....
####....
#######.
########
###..###
###..###
###..###
###..###
########
#######.
######..
"""

def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
    os.chdir(root)

    # 1. Вариант СТАРТ
    im_start = render_bitmap([GLYPH_S, GLYPH_T, GLYPH_A, GLYPH_R, GLYPH_T],
                             w=72, h=24, x_start=8, y_start=8,
                             grad_map=ROW_GRAD_START, pal=PAL_START)
    im_start.save('logo/title_start_СТАРТ.png')

    # 2. Вариант НАЧАТЬ
    im_start_nachat = render_bitmap([GLYPH_N, GLYPH_A, GLYPH_CH, GLYPH_A, GLYPH_T, GLYPH_SOFT],
                                    w=72, h=24, x_start=5, y_start=8,
                                    grad_map=ROW_GRAD_START, pal=PAL_START)
    im_start_nachat.save('logo/title_start_НАЧАТЬ.png')

    # По умолчанию кладём вариант НАЧАТЬ в title_start.png
    im_start_nachat.save('logo/title_start.png')
    print('Generated logo/title_start.png (НАЧАТЬ, 72x24)')
    print('Also saved logo/title_start_СТАРТ.png and logo/title_start_НАЧАТЬ.png for choice')

    # 3. ПРОДОЛЖИТЬ
    im_cont = render_bitmap([GLYPH_P, GLYPH_R, GLYPH_O, GLYPH_D, GLYPH_O, GLYPH_L, GLYPH_ZH, GLYPH_I, GLYPH_T, GLYPH_SOFT],
                            w=104, h=24, x_start=3, y_start=8,
                            grad_map=ROW_GRAD_CONT, pal=PAL_CONT)
    im_cont.save('logo/title_continue.png')
    print('Generated logo/title_continue.png (ПРОДОЛЖИТЬ, 104x24)')

if __name__ == '__main__':
    main()
