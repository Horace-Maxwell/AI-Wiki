import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ssd')
priors = ns['priors']
plan = ns['plan']
loss_before = round(float(ns['value']), 2)

n_priors = len(priors)
pos_idx = set(plan['positive'].tolist())
neg_idx = set(plan['negative'].tolist())
n_pos = len(pos_idx)
n_neg = len(neg_idx)
n_skip = n_priors - n_pos - n_neg

assert n_priors == 20 and n_pos == 3 and n_neg == 9 and n_skip == 8
assert pos_idx == {0, 2, 3}

OUT = R / 'public' / 'anim' / 'ssd'
dims = {}


def scene_multiscale_priors_and_mining():
    sc = Scene(bi('Multi-scale default boxes and 3:1 mining',
                  '多尺度默认框匹配与 3:1 困难负例挖掘'), h=246)

    # Display all 20 default boxes from the executable run:
    # Left panel: 2x2 fine feature map (4 cells x 4 boxes = 16 priors, indices 0..15)
    # Right panel: 1x1 coarse feature map (1 cell x 4 boxes = 4 priors, indices 16..19)
    sc.text('h-fine', 124, 28, bi('2×2 fine map (16 boxes)', '2×2 细特征图（16 框）'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('h-coarse', 316, 28, bi('1×1 coarse (4)', '1×1 粗图（4 框）'),
            size=13, color=WHITE, weight=700, o=0)

    # 16 fine boxes arranged as 4x4 tiles
    fx0, fy0, ts, gap = 46, 44, 34, 6
    for idx in range(16):
        r, c = divmod(idx, 4)
        sc.rect(f'p-{idx}', fx0 + c * (ts + gap), fy0 + r * (ts + gap), ts, ts,
                fill='#152034', stroke=BLUE, sw=1.3, rx=4, o=0)

    # 4 coarse larger boxes arranged as 2x2 tiles on right
    cx0, cy0, cts, cgap = 266, 62, 46, 8
    for k in range(4):
        idx = 16 + k
        r, c = divmod(k, 2)
        sc.rect(f'p-{idx}', cx0 + c * (cts + cgap), cy0 + r * (cts + cgap), cts, cts,
                fill='#152034', stroke=PURPLE, sw=1.4, rx=5, o=0)

    # Bottom accounting banner
    sc.rect('ban', 16, 204, 368, 32, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('ban-t', 200, 204 + 16 + 5,
            bi(f'total candidates: 16 fine + 4 coarse = {n_priors} default boxes',
               f'多尺度候选合计：16 个细框 + 4 个粗框 = {n_priors} 个默认框'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Attach 4 default box shapes per cell across 2x2 fine and 1x1 coarse maps -> 20 boxes
    s1 = {'h-fine': {'o': 1, 'fill': YELLOW}, 'h-coarse': {'o': 1, 'fill': YELLOW},
          'ban': {'o': 1, 'stroke': YELLOW}, 'ban-t': {'o': 1, 'fill': YELLOW}}
    for i in range(n_priors):
        s1[f'p-{i}'] = {'o': 1}
    sc.change(bi(f'In this small example, 4 default shapes sit at each cell of a fine map and a coarse map: {n_priors} boxes.',
                 f'在这个小例子里，细特征图与粗特征图的每格各摆 4 种默认框，共生成 {n_priors} 个候选框。'), s1)

    # Step 2: 1 target object matches 3 positive default boxes [0, 2, 3]
    s2 = {'h-fine': {'fill': WHITE}, 'h-coarse': {'fill': WHITE},
          'ban-t': {'fill': YELLOW,
                    'text': bi(f'✓ {n_pos} positive default boxes match 1 object',
                               f'✓ 同一目标同时匹配 {n_pos} 个高重叠正默认框')}}
    for i in pos_idx:
        s2[f'p-{i}'] = {'fill': '#2b2818', 'stroke': YELLOW, 'sw': 2.2}
    sc.change(bi(f'One object can train multiple boxes: here {n_pos} overlapping default boxes match as positives.',
                 f'同一个真实目标可同时监督多个框：这里有 {n_pos} 个高重叠默认框匹配为正例。'), s2)

    # Step 3: 3:1 hard-negative mining picks the 9 worst false-alarm background boxes (3 * 3 = 9), skips 8 easy ones!
    s3 = {'ban-t': {'fill': YELLOW,
                    'text': bi(f'3:1 mining keeps {n_neg} hard negatives, skips {n_skip} easy ones',
                               f'3:1 挖掘选出 {n_neg} 个最难背景框，跳过其余 {n_skip} 个简单背景')}}
    for i in pos_idx:
        s3[f'p-{i}'] = {'fill': '#142c2e', 'stroke': TEAL}
    for i in neg_idx:
        s3[f'p-{i}'] = {'fill': '#2b1922', 'stroke': YELLOW, 'sw': 1.9}
    for i in range(n_priors):
        if i not in pos_idx and i not in neg_idx:
            s3[f'p-{i}'] = {'o': 0.25, 'stroke': DIM}
    sc.change(bi(f'Out of 17 background boxes, mining trains only the {n_neg} hardest (3 per positive) and skips {n_skip}.',
                 f'在 17 个背景框里，按正例数的 3 倍只挑最难的 {n_neg} 个负例训练，其余 {n_skip} 个跳过。'), s3)

    # Step 4: Normalize summed loss by N = 3 positive matches (not 12 selected rows!) -> takeaway
    s4 = {'ban': {'stroke': TEAL, 'fill': '#142c2e'},
          'ban-t': {'fill': TEAL,
                    'text': bi(f'✓ {n_pos} positives + {n_neg} hard negatives, divided by N = {n_pos}',
                               f'✓ {n_pos} 正例 + {n_neg} 困难负例，总损失除以正例数 N = {n_pos}')}}
    for i in neg_idx:
        s4[f'p-{i}'] = {'stroke': RED}
    sc.change(bi(f'Divide total loss by the {n_pos} positive matches: multi-scale boxes cover sizes while mining balances classes.',
                 f'总损失除以 {n_pos} 个正匹配框：多尺度默认框兼顾远近大小，困难负例挖掘防止背景淹没训练。'), s4)

    return sc


dims['multiscale-priors-and-mining'] = scene_multiscale_priors_and_mining().write(OUT, 'multiscale-priors-and-mining')
print(json.dumps(dims))
