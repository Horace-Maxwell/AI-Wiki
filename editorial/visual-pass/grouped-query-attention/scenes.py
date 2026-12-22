import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('grouped-query-attention')
args = ns['example']()
reference = ns['converted'](*args, 4)[0]

stats = {}
for g in (4, 2, 1):
    out, _ = ns['converted'](*args, g)
    stats[g] = (2 * g * 5 * 2, float(np.sqrt(np.mean((out - reference) ** 2))))

c4, e4 = stats[4]
c2, e2 = stats[2]
c1, e1 = stats[1]

OUT = R / 'public' / 'anim' / 'grouped-query-attention'


def scene_merging_kv_groups():
    sc = Scene(bi('Merging KV groups: what shrinks and shifts',
                  '合并 KV 组：什么变小，什么偏了'), h=298)

    # Top row: 4 query heads (always present)
    qx = [56, 152, 248, 344]
    for i, x in enumerate(qx):
        sc.rect(f'q{i}', x - 34, 14, 68, 28, fill='#172136', stroke=BLUE, sw=1.4, rx=6, o=0)
        sc.text(f'qt{i}', x, 33, bi(f'Head {i}', f'头 {i}'), size=13, fill=BLUE, weight=700, o=0)

    # Middle row: 4 private KV boxes, 2 grouped KV boxes, 1 shared KV box (all at y=86..114)
    for i, x in enumerate(qx):
        sc.rect(f'kv4-{i}', x - 34, 86, 68, 28, fill='#172136', stroke=PURPLE, sw=1.4, rx=6, o=0)
        sc.text(f'kv4t-{i}', x, 105, f'KV {i}', size=13, fill=PURPLE, weight=700, o=0)

    gx2 = [104, 296]
    for g, x in enumerate(gx2):
        sc.rect(f'kv2-{g}', x - 64, 86, 128, 28, fill='#172136', stroke=PURPLE, sw=1.4, rx=6, o=0)
        sc.text(f'kv2t-{g}', x, 105, bi(f'Group {g} KV', f'第 {g} 组 KV'), size=13, fill=PURPLE, weight=700, o=0)

    sc.rect('kv1-0', 110, 86, 180, 28, fill='#172136', stroke=PURPLE, sw=1.4, rx=6, o=0)
    sc.text('kv1t-0', 200, 105, bi('1 shared KV', '1 组共享 KV'), size=13, fill=PURPLE, weight=700, o=0)

    # Arrows from query heads down to KV boxes (targets move in place!)
    for i, x in enumerate(qx):
        sc.arrow(f'a{i}', x, 42, x, 84, color=GREY, sw=1.6, o=0)

    # Bottom metrics: KV cache size bar + output difference bar
    BX, BW = 114, 200
    sc.text('c-lbl', 18, 158, bi('KV cache', 'KV 缓存'), size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.rect('c-tr', BX, 142, BW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('c-bar', BX, 142, BW * (c4 / c4), 22, fill=TEAL, rx=4, o=0)
    sc.text('c-val', BX + BW + 10, 158, f'{c4}', size=13, fill=TEAL, anchor='start', weight=700, o=0)

    sc.text('e-lbl', 18, 196, bi('Output shift', '输出偏移'), size=13, fill=RED, anchor='start', weight=700, o=0)
    sc.rect('e-tr', BX, 180, BW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('e-bar', BX, 180, 2, 22, fill=RED, rx=4, o=0)
    sc.text('e-val', BX + BW + 10, 196, f'{e4:.2f}', size=13, fill=RED, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('take-box', 18, 240, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 263,
            bi('Here: fewer KV groups, less cache, more shift',
               '本例中：KV 组越少，缓存越小，偏移越大'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: 4 private KV sets (cache 80, shift 0.00)
    s1 = {
        'c-lbl': {'o': 1}, 'c-tr': {'o': 1}, 'c-bar': {'o': 1, 'fill': YELLOW}, 'c-val': {'o': 1, 'fill': YELLOW},
        'e-lbl': {'o': 1}, 'e-tr': {'o': 1}, 'e-bar': {'o': 1}, 'e-val': {'o': 1},
    }
    for i in range(4):
        s1[f'q{i}'] = {'o': 1}; s1[f'qt{i}'] = {'o': 1}
        s1[f'kv4-{i}'] = {'o': 1, 'stroke': YELLOW}; s1[f'kv4t-{i}'] = {'o': 1, 'fill': YELLOW}
        s1[f'a{i}'] = {'o': 1}
    sc.change(
        bi(f'Made-up random example: 4 heads each store their own keys and values (KV), {c4} numbers. Output shift, the change from here, is 0.',
           f'随机虚构例子：4 个头各存自己的键和值（KV），共 {c4} 个数。“输出偏移”指输出比现在变了多少，此时为 0。'),
        s1,
    )

    # Step 2: Merge into 2 shared KV groups (arrows swing to group centers)
    s2 = {
        'c-bar': {'fill': TEAL}, 'c-val': {'fill': TEAL},
        'kv2-0': {'o': 1, 'stroke': YELLOW}, 'kv2t-0': {'o': 1, 'fill': YELLOW},
        'kv2-1': {'o': 1, 'stroke': YELLOW}, 'kv2t-1': {'o': 1, 'fill': YELLOW},
    }
    for i in range(4):
        s2[f'kv4-{i}'] = {'o': 0}; s2[f'kv4t-{i}'] = {'o': 0}
        s2[f'a{i}'] = {'x2': gx2[i // 2], 'stroke': YELLOW}
    sc.change(
        bi('Average pairs of KV weights into 2 shared groups: the first two heads share one group, the last two share the other.',
           '把相邻两头的 KV 权重取平均并合并为 2 组：前两个头共享一组，后两个头共享另一组。'),
        s2,
    )

    # Step 3: Cache halves to 40, output shift rises to 0.40
    s3 = {
        'kv2-0': {'stroke': PURPLE}, 'kv2t-0': {'fill': PURPLE},
        'kv2-1': {'stroke': PURPLE}, 'kv2t-1': {'fill': PURPLE},
        'c-bar': {'width': BW * (c2 / c4), 'fill': YELLOW},
        'c-val': {'text': f'{c2}', 'fill': YELLOW},
        'e-bar': {'width': BW * (e2 / 0.6), 'fill': YELLOW},
        'e-val': {'text': f'{e2:.2f}', 'fill': YELLOW},
    }
    for i in range(4):
        s3[f'a{i}'] = {'stroke': GREY}
    sc.change(
        bi(f'With 2 groups, KV cache halves from {c4} to {c2} numbers, while the output shifts by {e2:.2f} before any retraining.',
           f'改为 2 组后，KV 缓存从 {c4} 减半到 {c2}，但未继续训练时输出已偏移 {e2:.2f}。'),
        s3,
    )

    # Step 4: Merge all 4 heads into 1 KV group (cache 20, shift 0.51)
    s4 = {
        'kv2-0': {'o': 0}, 'kv2t-0': {'o': 0}, 'kv2-1': {'o': 0}, 'kv2t-1': {'o': 0},
        'kv1-0': {'o': 1, 'stroke': YELLOW}, 'kv1t-0': {'o': 1, 'fill': YELLOW},
        'c-bar': {'width': BW * (c1 / c4), 'fill': YELLOW},
        'c-val': {'text': f'{c1}', 'fill': YELLOW},
        'e-bar': {'width': BW * (e1 / 0.6), 'fill': YELLOW},
        'e-val': {'text': f'{e1:.2f}', 'fill': YELLOW},
    }
    for i in range(4):
        s4[f'a{i}'] = {'x2': 200, 'stroke': YELLOW}
    sc.change(
        bi(f'Merging all 4 heads into 1 KV group cuts cache to {c1} numbers, and output shift rises to {e1:.2f}.',
           f'把全部 4 个头并成 1 组，KV 缓存再降到 {c1}，输出偏移也升到 {e1:.2f}。'),
        s4,
    )

    # Step 5: Takeaway
    s5 = {
        'kv1-0': {'stroke': PURPLE}, 'kv1t-0': {'fill': PURPLE},
        'c-bar': {'fill': TEAL}, 'c-val': {'fill': TEAL},
        'e-bar': {'fill': RED}, 'e-val': {'fill': RED},
        'take-box': {'o': 1}, 'take-txt': {'o': 1},
    }
    for i in range(4):
        s5[f'a{i}'] = {'stroke': GREY}
    sc.change(
        bi(f'In this small run with no retraining, sharing KV cuts cache from {c4} to {c1} but changes outputs by {e1:.2f}.',
           f'在这个未继续训练的小例子里，共享 KV 把缓存从 {c4} 降到 {c1}，输出也偏移了 {e1:.2f}。'),
        s5,
    )

    return sc


dims = {'merging-kv-groups': scene_merging_kv_groups().write(OUT, 'merging-kv-groups')}
print(json.dumps(dims))
