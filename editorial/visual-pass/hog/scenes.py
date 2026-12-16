import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('hog')
hog = ns['hog']

ramp = np.tile(np.arange(16, dtype=float), (16, 1))
rev_ramp = 20.0 - ramp
h1 = hog(ramp)
h2 = hog(rev_ramp)
win_dim = hog(np.zeros((128, 64))).size

assert h1.size == 36 and win_dim == 3780
assert np.allclose(h1, h2)
block_dim = h1.size
n_bins = 9
bx_cnt, by_cnt = (64 - 16) // 8 + 1, (128 - 16) // 8 + 1
assert bx_cnt * by_cnt * block_dim == win_dim

OUT = R / 'public' / 'anim' / 'hog'
dims = {}


def scene_unsigned_gradients_and_blocks():
    sc = Scene(bi('Folding opposite contrasts into one vector',
                  '无向梯度与重叠块如何保留轮廓'), h=244)

    # Left: two contrast-reversed 16x16 blocks (dark->bright vs bright->dark)
    sc.rect('p-top', 18, 28, 96, 68, fill='#182b49', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('t-top', 66, 48, bi('dark → bright', '左暗右亮'), size=13, color=WHITE, weight=600, o=0)
    sc.arrow('g-top', 42, 72, 90, 72, stroke=BLUE, width=2.2, o=0)

    sc.rect('p-bot', 18, 122, 96, 68, fill='#231b36', stroke=PURPLE, sw=1.5, rx=6, o=0)
    sc.text('t-bot', 66, 142, bi('bright → dark', '左亮右暗'), size=13, color=WHITE, weight=600, o=0)
    sc.arrow('g-bot', 90, 166, 42, 166, stroke=PURPLE, width=2.2, o=0)

    # Converging arrows to unsigned 9-bin block histogram
    sc.arrow('c-top', 118, 62, 144, 98, stroke=GREY, width=1.8, o=0)
    sc.arrow('c-bot', 118, 156, 144, 118, stroke=GREY, width=1.8, o=0)

    # Middle: 2x2 cell block (4 cells x 9 unsigned bins = 36 values)
    sc.rect('blk-box', 148, 48, 112, 120, fill='#151f33', stroke=DIM, sw=1.5, rx=7, o=0)
    sc.text('blk-lbl', 204, 34, bi(f'1 block = {block_dim}', f'单块 = {block_dim} 维'),
            size=13, color=WHITE, weight=700, o=0)
    # 4 nonzero cell bars (each ~0.5 on horizontal ramp)
    for i in range(4):
        bx = 164 + i * 22
        sc.rect(f'bbar-{i}', bx, 96, 14, 56, fill=TEAL, rx=3, o=0)

    # Right: 64x128 detection window with sliding overlapping block
    sc.arrow('c-win', 264, 108, 286, 108, stroke=GREY, width=1.8, o=0)
    sc.rect('win-box', 290, 28, 84, 162, fill='#141d30', stroke=GREY, sw=1.5, rx=6, o=0)
    sc.rect('slide-b', 296, 36, 28, 28, fill='#2b2818', stroke=YELLOW, sw=1.8, rx=3, o=0)
    sc.text('win-lbl', 332, 214, bi(f'{win_dim} features', f'共 {win_dim} 维'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Dark-to-bright vs bright-to-dark have opposite gradient arrows
    sc.change(bi('Reversing contrast flips every gradient arrow by 180 degrees, even though the edge shape is the same.',
                 '明暗对比反转会让所有梯度箭头翻转 180 度，但边缘轮廓的位置并没有变。'), {
        'p-top': {'o': 1}, 't-top': {'o': 1}, 'g-top': {'o': 1, 'stroke': YELLOW},
        'p-bot': {'o': 1}, 't-bot': {'o': 1}, 'g-bot': {'o': 1, 'stroke': YELLOW},
    })

    # Step 2: Modulo 180° folds opposite arrows into the same 9 unsigned bins (2x2 cells = 36 entries)
    s2 = {
        'g-top': {'stroke': BLUE}, 'g-bot': {'stroke': PURPLE},
        'c-top': {'o': 1, 'stroke': YELLOW}, 'c-bot': {'o': 1, 'stroke': YELLOW},
        'blk-box': {'o': 1, 'stroke': YELLOW},
        'blk-lbl': {'o': 1, 'fill': YELLOW},
    }
    for i in range(4):
        s2[f'bbar-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'HOG treats opposite arrows as the same line angle across {n_bins} bins, so 2×2 cells yield the same {block_dim} values.',
                 f'HOG 把相反箭头归入同一直线方向（共 {n_bins} 箱），因此两种对比在 2×2 单元块内得到同样的 {block_dim} 维向量。'), s2)

    # Step 3: Show 64x128 detection window and first overlapping 2x2 block
    s3 = {'c-top': {'stroke': TEAL}, 'c-bot': {'stroke': TEAL},
          'blk-box': {'stroke': TEAL}, 'blk-lbl': {'fill': WHITE},
          'c-win': {'o': 1, 'stroke': YELLOW},
          'win-box': {'o': 1},
          'slide-b': {'o': 1, 'x': 296, 'y': 36, 'stroke': YELLOW}}
    for i in range(4):
        s3[f'bbar-{i}'] = {'fill': TEAL}
    sc.change(bi('To cover a 64×128 window, normalize overlapping 16×16 blocks one local neighbourhood at a time.',
                 '在 64×128 检测窗口上，按局部区域逐个对 16×16 像素块做截顶归一化。'), s3)

    # Step 4: Slide block by half its width (8 pixels -> overlapping stride) across 7x15 grid
    sc.change(bi(f'Each step shifts by half a block, visiting {bx_cnt}×{by_cnt} overlapping positions for {win_dim} features.',
                 f'每次只滑动半个块宽，遍历 {bx_cnt}×{by_cnt} 个重叠位置，共拼成 {win_dim} 维特征。'), {
        'c-win': {'stroke': GREY},
        'slide-b': {'x': 310, 'y': 64, 'stroke': YELLOW},
        'win-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Unsigned angles keep silhouette edges across light-dark flips, while overlapping blocks steady local contrast.',
                 '无向角度在明暗反转时保住边缘朝向，重叠块归一化则稳定各局部区域的对比度。'), {
        'slide-b': {'x': 338, 'y': 148, 'stroke': TEAL, 'fill': '#142c2e'},
        'win-box': {'stroke': TEAL},
        'win-lbl': {'fill': TEAL},
    })

    return sc


dims['unsigned-gradients-and-blocks'] = scene_unsigned_gradients_and_blocks().write(OUT, 'unsigned-gradients-and-blocks')
print(json.dumps(dims))
