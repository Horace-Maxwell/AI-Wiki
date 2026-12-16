import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ablation-studies')
total_gain = float(ns['total'])
drops = {k: float(v) for k, v in ns['drops'].items()}
adds = {k: float(v) for k, v in ns['adds'].items()}
avg_g = {k: float(v) for k, v in ns['avg'].items()}
ab_syn = float(ns['AB'])

sum_drops = sum(drops.values())
sum_adds = sum(adds.values())
sum_avg = sum(avg_g.values())

assert round(total_gain, 2) == 4.80
assert round(sum_drops, 2) == 5.80 and round(sum_adds, 2) == 3.80 and round(sum_avg, 2) == 4.80

OUT = R / 'public' / 'anim' / 'ablation-studies'
dims = {}


def scene_interactions_and_credit():
    sc = Scene(bi('Why single-part drops need not add up',
                  '为什么单个组件的消融得分加不拢'), h=290)

    bx, bw_max, g_max = 114, 198, 6.2

    def W_g(v):
        return max(1.5, bw_max * (v / g_max))

    x_tot = bx + W_g(total_gain)

    # True total gain vertical line (4.80)
    sc.text('tot-hdr', x_tot, 24,
            bi(f'True total gain: +{total_gain:.2f}', f'真实总提升：+{total_gain:.2f}'),
            size=13, color=WHITE, weight=700, o=0)
    sc.line('tot-ln', x_tot, 32, x_tot, 206, color=GREY, sw=1.6, dash='4 3', o=0)

    # Row 1: Full model - Baseline = 4.80
    sc.text('rl-tot', bx - 10, 62, bi('Full − base', '完整减基线'), size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('b-tot', bx, 46, W_g(total_gain), 22, fill=TEAL, rx=4, o=0)
    sc.text('rv-tot', bx + bw_max + 6, 62, f'+{total_gain:.2f}', size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Stacked rows: Remove-one (5.80), Add-one (3.80), All-orders mean (4.80)
    part_cols = {'A': BLUE, 'B': PURPLE, 'C': TEAL}
    rows_stack = [
        ('loo', bi('Drop 1 each', '每次去掉一项'), drops, sum_drops, 94, RED, f'{sum_drops:.2f} ✗'),
        ('add', bi('Add 1 each', '每次单加一项'), adds, sum_adds, 140, RED, f'{sum_adds:.2f} ✗'),
        ('avg', bi('All-order avg', '全顺序平均'), avg_g, sum_avg, 186, TEAL, f'{sum_avg:.2f} ✓'),
    ]
    for rkey, rlbl, dmap, rsum, ry, scol, stxt in rows_stack:
        sc.text(f'rl-{rkey}', bx - 10, ry + 16, rlbl, size=13, color=WHITE, anchor='end', weight=600, o=0)
        cur_x = bx
        for p in ('A', 'B', 'C'):
            pw = W_g(dmap[p]) - 1.5
            sc.rect(f'seg-{rkey}-{p}', cur_x, ry, pw, 22, fill=part_cols[p], rx=3, o=0)
            cur_x += pw + 2.0
        sc.text(f'rv-{rkey}', bx + bw_max + 6, ry + 16, stxt, size=13, color=scol, anchor='start', weight=700, o=0)

    # Legend for A, B, C at top left
    sc.text('leg-abc', 56, 24, bi('A / B / C', '组件 A/B/C'), size=13, color=BLUE, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 18, 242, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 242 + 17 + 5,
            bi('Parts interact—give every variant equal tuning',
               '组件会相互配合——各变体还须用同等调参与多种子'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Full model beats bare baseline by +4.80
    sc.change(bi(f'In this toy example, adding parts A, B, and C together lifts the score by +{total_gain:.2f} points over the bare baseline.',
                 f'在这个玩具例子里，把组件 A、B、C 全部装上，总分比空白基线实打实提高了 +{total_gain:.2f} 分。'), {
        'tot-hdr': {'o': 1, 'fill': YELLOW},
        'tot-ln': {'o': 1, 'stroke': YELLOW},
        'rl-tot': {'o': 1},
        'b-tot': {'o': 1, 'fill': YELLOW},
        'rv-tot': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Leave-one-out drops overshoot to 5.80 (synergy counted twice)
    sc.change(bi(f'Removing one part at a time drops {drops["A"]:.2f}, {drops["B"]:.2f}, and {drops["C"]:.2f}—summing to {sum_drops:.2f}, counting A+B teamwork twice.',
                 f'从完整模型每次去掉一项，分别跌 {drops["A"]:.2f}、{drops["B"]:.2f}、{drops["C"]:.2f}，加起来达 {sum_drops:.2f}，把协同增益算了两次。'), {
        'tot-hdr': {'fill': WHITE}, 'tot-ln': {'stroke': GREY},
        'b-tot': {'fill': TEAL}, 'rv-tot': {'fill': TEAL},
        'leg-abc': {'o': 1},
        'rl-loo': {'o': 1},
        'seg-loo-A': {'o': 1, 'fill': YELLOW},
        'seg-loo-B': {'o': 1, 'fill': YELLOW},
        'seg-loo-C': {'o': 1, 'fill': YELLOW},
        'rv-loo': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Add-one gains fall short at 3.80 (synergy never turns on)
    sc.change(bi(f'Adding one part alone to the baseline gains {adds["A"]:.2f}, {adds["B"]:.2f}, and {adds["C"]:.2f}—only {sum_adds:.2f}, missing teamwork.',
                 f'在空白基线上每次单加一项，分别涨 {adds["A"]:.2f}、{adds["B"]:.2f}、{adds["C"]:.2f}，合计仅 {sum_adds:.2f}，漏了协同效果。'), {
        'seg-loo-A': {'fill': BLUE}, 'seg-loo-B': {'fill': PURPLE}, 'seg-loo-C': {'fill': TEAL},
        'rv-loo': {'fill': RED},
        'rl-add': {'o': 1},
        'seg-add-A': {'o': 1, 'fill': YELLOW},
        'seg-add-B': {'o': 1, 'fill': YELLOW},
        'seg-add-C': {'o': 1, 'fill': YELLOW},
        'rv-add': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Averaging across all six addition orders sums to 4.80
    sc.change(bi(f'Averaging each part across all six addition orders gives {avg_g["A"]:.2f}, {avg_g["B"]:.2f}, and {avg_g["C"]:.2f}, adding right up to {sum_avg:.2f}.',
                 f'在全部六种添加顺序上取平均，三项各得 {avg_g["A"]:.2f}、{avg_g["B"]:.2f}、{avg_g["C"]:.2f}，恰好合为 {sum_avg:.2f}。'), {
        'seg-add-A': {'fill': BLUE}, 'seg-add-B': {'fill': PURPLE}, 'seg-add-C': {'fill': TEAL},
        'rv-add': {'fill': RED},
        'rl-avg': {'o': 1},
        'seg-avg-A': {'o': 1, 'fill': YELLOW},
        'seg-avg-B': {'o': 1, 'fill': YELLOW},
        'seg-avg-C': {'o': 1, 'fill': YELLOW},
        'rv-avg': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Single-removal drops depend on partner parts; run multiple seeds and give every tested variant the same tuning budget.',
                 '单项消融的结果取决于搭档组件；实验还须跑多个随机种子，并给每个变体同等的调参预算。'), {
        'seg-avg-A': {'fill': BLUE}, 'seg-avg-B': {'fill': PURPLE}, 'seg-avg-C': {'fill': TEAL},
        'rv-avg': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })
    return sc


for name, make_sc in [('interactions-and-credit', scene_interactions_and_credit)]:
    dims[name] = make_sc().write(OUT, name)

print(json.dumps(dims))
