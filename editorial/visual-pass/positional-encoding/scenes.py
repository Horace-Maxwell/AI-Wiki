import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('positional-encoding')
sinusoidal = ns['sinusoidal']
attention = ns['attention']
demo_out = ns['demo']()

rng = np.random.default_rng(8)
x = rng.normal(size=(5, 8))
order = [2, 0, 4, 1, 3]
p = sinusoidal(np.arange(5))

y_pos = attention(x + p)
y_perm_pos = attention(x[order] + p)
diffs_by_slot = [float(v) for v in np.max(np.abs(y_perm_pos - y_pos[order]), axis=1)]
gap_pos = float(demo_out['fixed_position_permutation_gap'])
assert abs(max(diffs_by_slot) - gap_pos) < 1e-12

# Destination slot index for each original token k (since slot s receives token order[s])
dest_slot = {tok_idx: slot_idx for slot_idx, tok_idx in enumerate(order)}

OUT = R / 'public' / 'anim' / 'positional-encoding'
dims = {}


def scene_pinned_slot_coordinates():
    sc = Scene(bi('How slot coordinates make order visible',
                  '槽位坐标如何让注意力看见顺序'), h=256)

    xs = [38, 106, 174, 242, 310]
    bw = 52
    cxs = [x0 + bw / 2 for x0 in xs]
    names = ['A', 'B', 'C', 'D', 'E']

    # Row 1: 5 movable token cards
    for k in range(5):
        sc.rect(f'tok{k}', xs[k], 18, bw, 28, fill='#182338', stroke=BLUE, sw=1.5, rx=5, o=0)
        sc.text(f'tl{k}', cxs[k], 37, names[k], size=14, color=WHITE, weight=700, o=0)

    # Row 2: 5 stationary position tags pinned to slots 0..4
    for s in range(5):
        sc.rect(f'pos{s}', xs[s], 54, bw, 24, fill='#221d38', stroke=PURPLE, sw=1.4, rx=4, o=0)
        sc.text(f'pl{s}', cxs[s], 71, f'p_{s}', size=13, color=PURPLE, weight=700, o=0)

    # Row 3: output change per slot after shuffling
    sc.text('chg-hdr', 200, 98,
            bi('output change after shuffle: ≈ 0', '打乱顺序后的输出变化：≈ 0'),
            size=13, color=GREY, weight=700, o=0)

    base_y, max_h = 194, 76

    def H(val):
        return val / gap_pos * max_h

    sc.line('base', 30, base_y, 370, base_y, stroke=GREY, width=1.5, o=0)
    for s in range(5):
        sc.rect(f'cb{s}', cxs[s] - 16, base_y - 2, 32, 2, fill=BLUE, rx=3, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 212, 364, 34, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('bt', 200, 234,
            bi('Pinned slot coordinates make word order visible',
               '固定在槽位上的位置坐标让注意力分清先后顺序'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: 5 tokens A..E in slots 0..4 without position tags
    s1 = {}
    for k in range(5):
        s1[f'tok{k}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'tl{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Start with 5 random token vectors A through E in order, with no position coordinates attached yet.',
                 '先看按顺序排列的 5 个随机词向量 A 到 E，此时还没有附加任何位置坐标。'), s1)

    # Step 2: Shuffle to [C, A, E, B, D] -> outputs move unchanged (change ≈ 0)
    s2 = {'chg-hdr': {'o': 1, 'fill': YELLOW}, 'base': {'o': 1}}
    for k in range(5):
        ds = dest_slot[k]
        s2[f'tok{k}'] = {'x': xs[ds], 'stroke': YELLOW}
        s2[f'tl{k}'] = {'x': cxs[ds], 'fill': WHITE}
    for s in range(5):
        s2[f'cb{s}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Shuffle the tokens into new slots: without position tags, each token carries its exact same output along (change ≈ 0).',
                 '打乱这些词的槽位：没有位置标签时，每个词带着完全相同的输出移动（变化 ≈ 0）。'), s2)

    # Step 3: Reset order and pin fixed sinusoidal tags p0..p4 to the 5 slots
    s3 = {'chg-hdr': {'o': 0}}
    for k in range(5):
        s3[f'tok{k}'] = {'x': xs[k], 'stroke': BLUE}
        s3[f'tl{k}'] = {'x': cxs[k], 'fill': WHITE}
    for s in range(5):
        s3[f'cb{s}'] = {'o': 0}
        s3[f'pos{s}'] = {'o': 1, 'stroke': YELLOW}
        s3[f'pl{s}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Reset the order and pin 5 fixed wave coordinates to the slots—these tags belong to the places, not the words.',
                 '恢复原序，在 5 个槽位底部钉上固定波形坐标——坐标属于位置，不属于词。'), s3)

    # Step 4: Run the exact same shuffle onto pinned p0..p4 -> outputs change up to 1.51
    s4 = {
        'chg-hdr': {
            'o': 1,
            'text': bi(f'output change: up to {gap_pos:.2f}', f'打乱后的输出变化：最大 {gap_pos:.2f}'),
            'fill': YELLOW,
        }
    }
    for s in range(5):
        s4[f'pos{s}'] = {'stroke': PURPLE}
        s4[f'pl{s}'] = {'fill': PURPLE}
        hs = H(diffs_by_slot[s])
        s4[f'cb{s}'] = {'o': 1, 'y': base_y - hs, 'height': hs, 'fill': YELLOW}
    for k in range(5):
        ds = dest_slot[k]
        s4[f'tok{k}'] = {'x': xs[ds], 'stroke': BLUE}
        s4[f'tl{k}'] = {'x': cxs[ds], 'fill': WHITE}
    sc.change(bi(f'Run the exact same shuffle now: each moved token picks up its new slot coordinate, changing outputs by up to {gap_pos:.2f}.',
                 f'再做完全相同的重排：换位的词领到新槽位坐标，注意力输出随之改变，最大差达 {gap_pos:.2f}。'), s4)

    # Step 5: Takeaway
    s5 = {'chg-hdr': {'fill': TEAL}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for s in range(5):
        s5[f'cb{s}'] = {'fill': TEAL}
    sc.change(bi('In this small test, slot coordinates make order visible to attention, though a model must still learn how to use them.',
                 '在这个小例子里，槽位坐标让注意力看见了顺序，但模型仍需通过训练学会如何使用它。'), s5)

    return sc


for name, fn in [('pinned-slot-coordinates', scene_pinned_slot_coordinates)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
