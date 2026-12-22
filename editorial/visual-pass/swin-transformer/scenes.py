import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('swin-transformer')

mask_reg = ns['shifted_mask'](8, 8, 4, 0)
mask_shf = ns['shifted_mask'](8, 8, 4, 2)
total_pairs = int(mask_shf.size)           # 1024
allowed_shf = int(mask_shf.sum())          # 576
blocked_shf = total_pairs - allowed_shf    # 448

OUT = R / 'public' / 'anim' / 'swin-transformer'


def scene_shift_and_mask_boundaries():
    sc = Scene(bi('Moving windows so neighbours can meet',
                  '移动窗口，让邻居能互相看到'), h=304)

    # Left: 8x8 token grid (each cell 18x18 -> 144x144 at x=24..168, y=44..188)
    GX, GY, CS = 24, 44, 18
    sc.text('g-hdr', GX + 72, 18, bi('8×8 patch grid', '8×8 图像块网格'),
            size=13, fill=GREY, weight=700, o=0)

    # Grid background + 4x4 window borders
    sc.rect('grid-bg', GX, GY, 8 * CS, 8 * CS, fill='#172136', stroke=DIM, sw=1.2, rx=3, o=0)
    sc.line('mid-v', GX + 4 * CS, GY, GX + 4 * CS, GY + 8 * CS, stroke=DIM, sw=1.2, o=0)
    sc.line('mid-h', GX, GY + 4 * CS, GX + 8 * CS, GY + 4 * CS, stroke=DIM, sw=1.2, o=0)

    # Highlighted 4x4 active window frame (moves from (0,0)-(3,3) to (2,2)-(5,5)!)
    sc.rect('win-box', GX, GY, 4 * CS, 4 * CS,
            fill=BLUE, fill_opacity=0.18, stroke=BLUE, sw=2.0, rx=3, o=0)

    # Special cells: (0,0), (3,3), (4,4), (7,7)
    def cell_xy(r, c):
        return GX + c * CS, GY + r * CS

    for nm, (r, c), col in [('c00', (0, 0), PURPLE), ('c33', (3, 3), TEAL),
                             ('c44', (4, 4), BLUE), ('c77', (7, 7), RED)]:
        x, y = cell_xy(r, c)
        sc.rect(nm, x + 2, y + 2, CS - 4, CS - 4, fill=col, rx=2, o=0)

    # Small corner/center markers outside grid
    sc.text('t-00', GX + 10, GY - 5, '(0,0)', size=13, fill=PURPLE, anchor='start', o=0)
    sc.text('t-77', GX + 8 * CS, GY + 8 * CS + 16, '(7,7)', size=13, fill=RED, anchor='end', o=0)

    # Right side: Allowed score pairs bar (1024 -> 576) + impulse readouts
    RX, RW = 192, 188
    sc.text('p-hdr', RX, 56, bi('Patch pairs allowed to look', '允许互看的图像块对'),
            size=13, fill=GREY, anchor='start', weight=700, o=0)
    sc.rect('p-tr', RX, 66, RW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('p-bar', RX, 66, RW, 22, fill=BLUE, rx=4, o=0)
    sc.text('p-val', RX + RW / 2, 106, f'{total_pairs} / {total_pairs}',
            size=13, fill=BLUE, weight=700, o=0)

    # Two influence readout cards on right
    sc.rect('inf1-b', RX, 122, RW, 32, fill='#172136', stroke=DIM, sw=1.2, rx=5, o=0)
    sc.text('inf1-t', RX + RW / 2, 143, bi('Lower patch → upper: 0', '下方块 → 上方块：0'),
            size=13, fill=GREY, weight=700, o=0)

    sc.rect('inf2-b', RX, 162, RW, 32, fill='#172136', stroke=DIM, sw=1.2, rx=5, o=0)
    sc.text('inf2-t', RX + RW / 2, 183, bi('Red corner → purple: 0 ✓', '红角 → 紫角：0 ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 244, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 267,
            bi('Shift to connect; mask out false pairs',
               '移位来连接，掩码挡住假邻居'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Regular 4x4 windows -> (3,3) and (4,4) separated (influence = 0)
    sc.change(
        bi("A picture is cut into 8×8 small squares (patches). Each looks only inside its 4×4 window, so two diagonal neighbours miss.",
           "图像切成 8×8 个小方块。每块只看自己所在的 4×4 窗口，斜对着的两个邻居互相看不到。"),
        {
            'g-hdr': {'o': 1}, 'grid-bg': {'o': 1}, 'mid-v': {'o': 1}, 'mid-h': {'o': 1},
            'win-box': {'o': 1, 'stroke': YELLOW},
            'c33': {'o': 1}, 'c44': {'o': 1, 'fill': YELLOW},
            'p-hdr': {'o': 1}, 'p-tr': {'o': 1}, 'p-bar': {'o': 1}, 'p-val': {'o': 1},
            'inf1-b': {'o': 1, 'stroke': YELLOW}, 'inf1-t': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 2: Shift window by (2, 2) -> win-box slides in place to (2,2)-(5,5), connecting (3,3) & (4,4)!
    sc.change(
        bi("Move the window by 2 patches: both neighbours are now inside. In this test, a signal from one reaches the other at strength 1/16.",
           "窗口移动 2 格，两个邻居进了同一窗口：本测试中，一块的信号以 1/16 的强度传到另一块。"),
        {
            'win-box': {'x': GX + 2 * CS, 'y': GY + 2 * CS, 'stroke': YELLOW},
            'c44': {'fill': BLUE},
            'inf1-b': {'stroke': YELLOW},
            'inf1-t': {'text': bi('Lower patch → upper: 1/16', '下方块 → 上方块：1/16'), 'fill': YELLOW},
        },
    )

    # Step 3: Cyclic roll wraps corner (7,7) next to (0,0) -> fake wraparound hazard!
    sc.change(
        bi("The shift is done by wrapping the grid around, so two far corners land in one window, although they are not neighbours.",
           "移位是靠把网格首尾绕接实现的，于是相隔很远的两个角落进了同一窗口，其实并不相邻。"),
        {
            'win-box': {'stroke': TEAL},
            'inf1-b': {'stroke': TEAL}, 'inf1-t': {'fill': TEAL},
            'c00': {'o': 1, 'fill': YELLOW}, 'c77': {'o': 1, 'fill': YELLOW},
            't-00': {'o': 1}, 't-77': {'o': 1},
            'inf2-b': {'o': 1, 'stroke': RED},
            'inf2-t': {'o': 1, 'text': bi('No mask: far corner leaks in', '无掩码：远角信息串进来'), 'fill': YELLOW},
        },
    )

    # Step 4: Apply Swin mask -> allowed pairs bar shrinks from 1024 to 576 (blocks 448!), corner stays 0!
    sc.change(
        bi(f"A mask, a list of forbidden pairs, blocks {blocked_shf} of {total_pairs} pairs. Now the far corner has no effect at all.",
           f"掩码（禁止配对的清单）在 {total_pairs} 对中挡掉 {blocked_shf} 对，远角从此毫无影响。"),
        {
            'c00': {'fill': PURPLE}, 'c77': {'fill': RED},
            'p-bar': {'width': RW * (allowed_shf / total_pairs), 'fill': YELLOW},
            'p-val': {'text': f'{allowed_shf} / {total_pairs}', 'fill': YELLOW},
            'inf2-b': {'stroke': YELLOW},
            'inf2-t': {'text': bi('Red corner → purple: 0 ✓', '红角 → 紫角：0 ✓'), 'fill': YELLOW},
        },
    )

    # Step 5: Takeaway
    sc.change(
        bi("In this grid, moving the windows links close neighbours, and the mask keeps wrapped-around patches apart.",
           "在这张网格里，移动窗口让邻居相通，掩码则把绕接过来的方块隔开。"),
        {
            'p-bar': {'fill': TEAL}, 'p-val': {'fill': TEAL},
            'inf2-b': {'stroke': TEAL}, 'inf2-t': {'fill': TEAL},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'shift-and-mask-boundaries': scene_shift_and_mask_boundaries().write(OUT, 'shift-and-mask-boundaries')}
print(json.dumps(dims))
