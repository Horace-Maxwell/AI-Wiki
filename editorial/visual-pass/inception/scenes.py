import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('inception')
init_module = ns['init_module']
forward = ns['forward']
counts = ns['counts']

cin = 8
widths = (2, 3, 4, 2, 3, 2)
mod = init_module(cin, widths)
a = np.random.default_rng(4).normal(size=(9, 9, cin))
out, branches = forward(a, mod)
params, macs = counts(mod, 9, 9)

b_ch = [b.shape[2] for b in branches]
total_ch = out.shape[2]
assert b_ch == [2, 4, 3, 2] and total_ch == 11 and params == 346

direct_5x5 = 8 * 4 * 25
reduced_5x5 = 8 * 2 + 2 * 4 * 25
assert direct_5x5 == 800 and reduced_5x5 == 216

OUT = R / 'public' / 'anim' / 'inception'
dims = {}


def scene_parallel_branches_and_bottleneck():
    sc = Scene(bi('Four parallel branches and 1×1 squeezing',
                  '四路并行尺度与 1×1 降维拼接'), h=246)

    # Left input block: 8 channels
    sc.rect('in-b', 14, 78, 56, 68, fill='#182b49', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('in-t', 42, 78 + 34 + 5, bi(f'{cin} ch', f'{cin} 通道'), size=13, color=BLUE, weight=700, o=0)

    # Four parallel branch rows (y = 22, 70, 118, 166)
    b_rows = [
        ('b1', 22, bi('1×1 → 2ch', '1×1 → 2 通道'), BLUE),
        ('b2', 70, bi('1×1 → 3×3 → 4ch', '1×1→3×3 → 4 通道'), BLUE),
        ('b3', 118, bi('1×1(2) → 5×5 → 3ch', '1×1(2)→5×5 → 3 通道'), PURPLE),
        ('b4', 166, bi('pool → 1×1 → 2ch', '池化→1×1 → 2 通道'), BLUE),
    ]
    for bid, y, lbl, col in b_rows:
        sc.arrow(f'ai-{bid}', 72, 112, 102, y + 17, stroke=GREY, width=1.6, o=0)
        sc.rect(f'box-{bid}', 104, y, 166, 34, fill='#172136', stroke=col, sw=1.5, rx=6, o=0)
        sc.text(f'txt-{bid}', 187, y + 17 + 5, lbl, size=13, color=WHITE, weight=600, o=0)
        sc.arrow(f'ao-{bid}', 272, y + 17, 304, 112, stroke=GREY, width=1.6, o=0)

    # Right concatenated 11-channel stack (4 colored slots proportional to 2, 4, 3, 2)
    slot_h = [24, 48, 36, 24]   # sum = 132
    slot_c = [BLUE, TEAL, PURPLE, BLUE]
    cy = 46
    for i, (sh, col) in enumerate(zip(slot_h, slot_c)):
        sc.rect(f'cat-{i}', 308, cy, 74, sh - 2, fill='#142c2e' if col == TEAL else '#182b49',
                stroke=col, sw=1.5, rx=4, o=0)
        cy += sh
    sc.text('cat-lbl', 345, 34, bi(f'{total_ch} ch total', f'拼接共 {total_ch} 通道'),
            size=13, color=TEAL, weight=700, o=0)

    # Bottom cost note
    sc.rect('note', 18, 208, 364, 30, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('note-t', 200, 208 + 15 + 5,
            bi(f'5×5 cost test: {direct_5x5} direct vs {reduced_5x5} with 1×1 squeeze',
               f'5×5 成本对比：直接算 {direct_5x5} 权重，先 1×1 压到 2 通道仅 {reduced_5x5}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 8-channel input fans out to 4 parallel branches
    s1 = {'in-b': {'o': 1, 'stroke': YELLOW}, 'in-t': {'o': 1, 'fill': YELLOW}}
    for bid, _, _, _ in b_rows:
        s1[f'ai-{bid}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'box-{bid}'] = {'o': 1}
        s1[f'txt-{bid}'] = {'o': 1}
    sc.change(bi(f'An {cin}-channel feature map feeds 4 parallel branches of different window sizes at once.',
                 f'{cin} 通道特征图同时送入 4 条不同窗口尺度的并行分支。'), s1)

    # Step 2: Highlight 1x1 bottleneck reduction before expensive 3x3 and 5x5 filters (800 vs 216 test)
    sc.change(bi(f'Counting weights for a big 5×5 filter: {direct_5x5} directly, but only {reduced_5x5} after first squeezing the channels.',
                 f'数一数大号 5×5 卷积的权重：直接算要 {direct_5x5} 个，先压缩通道只要 {reduced_5x5} 个。'), {
        'in-b': {'stroke': BLUE}, 'in-t': {'fill': BLUE},
        'ai-b1': {'stroke': GREY}, 'ai-b2': {'stroke': GREY},
        'ai-b3': {'stroke': YELLOW}, 'ai-b4': {'stroke': GREY},
        'box-b2': {'stroke': YELLOW}, 'txt-b2': {'fill': YELLOW},
        'box-b3': {'stroke': YELLOW, 'fill': '#2b2818'}, 'txt-b3': {'fill': YELLOW},
        'note': {'o': 1, 'stroke': YELLOW}, 'note-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Concatenate all 4 branch outputs (2 + 4 + 3 + 2 = 11 separate channel slots)
    s3 = {
        'box-b2': {'stroke': BLUE}, 'txt-b2': {'fill': WHITE},
        'box-b3': {'stroke': PURPLE, 'fill': '#172136'}, 'txt-b3': {'fill': WHITE},
        'ai-b3': {'stroke': GREY},
        'note': {'stroke': DIM}, 'note-t': {'fill': GREY},
        'cat-lbl': {'o': 1, 'fill': YELLOW},
    }
    for i, (bid, _, _, _) in enumerate(b_rows):
        s3[f'ao-{bid}'] = {'o': 1, 'stroke': YELLOW}
        s3[f'cat-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'All 4 branches keep the same grid size and stack side by side into {total_ch} separate channels.',
                 f'4 条分支保持相同空间网格尺寸，沿通道并排拼接为 {total_ch} 个独立通道槽位。'), s3)

    # Step 4: Takeaway
    s4 = {
        'cat-lbl': {'fill': TEAL},
        'note': {'stroke': TEAL, 'fill': '#142c2e'},
        'note-t': {'fill': TEAL,
                   'text': bi(f'✓ all 4 scales retained ({params} weights total)',
                              f'✓ 四种尺度并存拼接（本模块共 {params} 个参数）')},
    }
    for i, ((bid, _, _, _), col) in enumerate(zip(b_rows, slot_c)):
        s4[f'ao-{bid}'] = {'stroke': TEAL}
        s4[f'cat-{i}'] = {'stroke': col}
    sc.change(bi('Inception evaluates multiple window sizes together, using narrow 1×1 bottlenecks to stay affordable.',
                 'Inception 同时计算多种感受野并拼接保留，靠足够窄的 1×1 降维控制大卷积核的成本。'), s4)

    return sc


dims['parallel-branches-and-bottleneck'] = scene_parallel_branches_and_bottleneck().write(OUT, 'parallel-branches-and-bottleneck')
print(json.dumps(dims))
