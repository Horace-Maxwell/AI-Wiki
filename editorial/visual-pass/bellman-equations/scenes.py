import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('bellman-equations')
model = ns['model']
value_iteration = ns['value_iteration']
values = ns['values']

gamma = 0.9
v_g0, _, _ = value_iteration(model, gamma=0)
r_stay_a = model['A']['stay'][0][2]   # 1
r_move = model['A']['move'][0][2]     # 0
r_stay_b = model['B']['stay'][0][2]   # 2

va = values['A']                      # 18.0
vb = values['B']                      # 20.0
q_stay_a = r_stay_a + gamma * va      # 17.2

OUT = R / 'public' / 'anim' / 'bellman-equations'
dims = {}


def scene_immediate_vs_future_value():
    sc = Scene(bi('Why a zero-reward move can still win',
                  '为什么当下得零的一步反而更优'), h=298)

    # Top two-state workshop diagram
    sc.rect('ws-a', 26, 22, 118, 38, fill='#172136', stroke=BLUE, sw=1.6, rx=7, o=0)
    sc.text('ws-a-t', 85, 22 + 19 + 5,
            bi(f'A: stay +{r_stay_a}', f'工坊 A：留 +{r_stay_a}'),
            size=13, color=BLUE, weight=700, o=0)

    sc.arrow('ws-arr', 148, 41, 248, 41, color=TEAL, width=2.3, o=0)
    sc.text('ws-arr-t', 198, 31,
            bi(f'move +{r_move}', f'搬迁 +{r_move}'),
            size=13, color=TEAL, weight=700, o=0)

    sc.rect('ws-b', 254, 22, 120, 38, fill='#172136', stroke=TEAL, sw=1.6, rx=7, o=0)
    sc.text('ws-b-t', 314, 22 + 19 + 5,
            bi(f'B: stay +{r_stay_b}', f'工坊 B：留 +{r_stay_b}'),
            size=13, color=TEAL, weight=700, o=0)

    # Horizontal bar comparison (origin x0=128, scale 9.5 px per unit -> 20 = 190 px -> ends at 318)
    x0 = 128
    u = 9.5
    bh = 24
    y_b, y_stay, y_move = 92, 140, 188

    sc.line('base', x0, 84, x0, 222, color=GREY, width=1.4, o=0)

    # Row labels
    sc.text('lbl-b', x0 - 8, y_b + 12 + 5,
            bi('B total', 'B 总价值'), size=13, color=GREY, weight=700, anchor='end', o=0)
    sc.text('lbl-stay', x0 - 8, y_stay + 12 + 5,
            bi('A: stay 1st', 'A：先留一步'), size=13, color=GREY, weight=700, anchor='end', o=0)
    sc.text('lbl-move', x0 - 8, y_move + 12 + 5,
            bi('A: move now', 'A：立刻搬迁'), size=13, color=GREY, weight=700, anchor='end', o=0)

    # B bar: immediate (2) + discounted future (18) = 20
    sc.rect('bar-b-now', x0, y_b, r_stay_b * u, bh, fill=BLUE, rx=3, o=0)
    sc.rect('bar-b-fut', x0 + r_stay_b * u, y_b, 0.1, bh, fill=TEAL, rx=3, o=0)
    sc.text('val-b', x0 + vb * u + 8, y_b + 12 + 5, f'{vb:.0f}',
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    # A stay-first bar: immediate (1) + discounted future (16.2) = 17.2
    sc.rect('bar-s-now', x0, y_stay, r_stay_a * u, bh, fill=BLUE, rx=3, o=0)
    sc.rect('bar-s-fut', x0 + r_stay_a * u, y_stay, 0.1, bh, fill=RED, rx=3, o=0)
    sc.text('val-s', x0 + r_stay_a * u + 8, y_stay + 12 + 5, f'{r_stay_a:.0f}',
            size=13, color=BLUE, weight=700, anchor='start', o=0)

    # A move-now bar: immediate (0) + discounted future (18) = 18
    sc.rect('bar-m-fut', x0, y_move, 2.0, bh, fill=TEAL, rx=3, o=0)
    sc.text('val-m', x0 + 10, y_move + 12 + 5, f'{r_move:.0f}',
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 244, 372, 36, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bar-txt', 200, 244 + 18 + 5,
            bi('Today + discounted future picks moving to B (18 > 17.2)',
               '当下奖励加折扣未来价值，选出立刻搬去 B（18 > 17.2）'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Two workshops
    sc.change(bi(f'Made-up example: at workshop A, staying pays {r_stay_a}. Moving to B pays {r_move} right now, while staying at B pays {r_stay_b} each step.',
                 f'虚构例子：在工坊 A 留下得 {r_stay_a}；搬去 B 当下得 {r_move}，而在 B 留下每步可得 {r_stay_b}。'), {
        'ws-a': {'o': 1, 'stroke': YELLOW}, 'ws-a-t': {'o': 1, 'fill': YELLOW},
        'ws-arr': {'o': 1, 'stroke': YELLOW}, 'ws-arr-t': {'o': 1, 'fill': YELLOW},
        'ws-b': {'o': 1, 'stroke': YELLOW}, 'ws-b-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Immediate reward only (gamma = 0)
    sc.change(bi(f'Looking only at today\'s reward, staying at A gives {v_g0["A"]:.0f} while moving gives {r_move}, so a short-sighted rule stays.',
                 f'若只看眼前一步奖励，留在 A 得 {v_g0["A"]:.0f}，搬迁得 {r_move}，短视规则会留在 A。'), {
        'ws-a': {'stroke': BLUE}, 'ws-a-t': {'fill': BLUE},
        'ws-arr': {'stroke': TEAL}, 'ws-arr-t': {'fill': TEAL},
        'ws-b': {'stroke': TEAL}, 'ws-b-t': {'fill': TEAL},
        'base': {'o': 1},
        'lbl-stay': {'o': 1}, 'lbl-move': {'o': 1},
        'bar-s-now': {'o': 1, 'fill': YELLOW}, 'val-s': {'o': 1, 'fill': YELLOW},
        'bar-m-fut': {'o': 1, 'fill': YELLOW}, 'val-m': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Workshop B total discounted value = 20
    sc.change(bi(f'With each future step discounted by {gamma}, staying at B builds up to a total value of {vb:.0f}.',
                 f'当未来每步按 {gamma} 折算时，留在工坊 B 的总价值累积到 {vb:.0f}。'), {
        'bar-s-now': {'fill': BLUE}, 'val-s': {'fill': BLUE},
        'bar-m-fut': {'fill': GREY}, 'val-m': {'fill': GREY},
        'lbl-b': {'o': 1},
        'bar-b-now': {'o': 1},
        'bar-b-fut': {'o': 1, 'width': (vb - r_stay_b) * u, 'fill': YELLOW},
        'val-b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Move to B now grows to 0 + 0.9 * 20 = 18
    sc.change(bi(f'Moving to B earns {r_move} today plus {gamma} of B\'s {vb:.0f}, growing the move choice to {va:.0f}.',
                 f'立刻搬去 B 当下得 {r_move}，加上 {gamma} 乘以 B 的 {vb:.0f}，总价值长到 {va:.0f}。'), {
        'bar-b-fut': {'fill': TEAL}, 'val-b': {'fill': TEAL},
        'bar-m-fut': {'width': va * u, 'fill': YELLOW},
        'val-m': {'x': x0 + va * u + 8, 'text': f'✓ {va:.0f}', 'fill': YELLOW},
    })

    # Step 5: Stay one step at A then act optimally -> 1 + 0.9 * 18 = 17.2
    sc.change(bi(f'Staying one step for {r_stay_a} and then acting optimally reaches {q_stay_a:.1f}, still short of {va:.0f}.',
                 f'先留一步拿 {r_stay_a} 再按最优行动可得 {q_stay_a:.1f}，仍低于立刻搬迁的 {va:.0f}。'), {
        'bar-m-fut': {'fill': TEAL}, 'val-m': {'fill': TEAL},
        'bar-s-fut': {'o': 1, 'width': (q_stay_a - r_stay_a) * u, 'fill': YELLOW},
        'val-s': {'x': x0 + q_stay_a * u + 8, 'text': f'{q_stay_a:.1f}', 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi('The Bellman equation adds today\'s reward to discounted future value, showing why an unrewarding move can win.',
                 '贝尔曼方程把当下奖励与折扣后的未来价值相加，说明眼前无收益的一步为何可能最优。'), {
        'bar-s-fut': {'fill': RED}, 'val-s': {'fill': RED},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims['immediate-vs-future-value'] = scene_immediate_vs_future_value().write(OUT, 'immediate-vs-future-value')
print(json.dumps(dims))
