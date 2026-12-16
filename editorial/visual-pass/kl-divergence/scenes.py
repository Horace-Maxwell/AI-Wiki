import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('kl-divergence')
kl_divergence = ns['kl_divergence']
p = ns['p']                                     # [0.75, 0.25]
q = ns['q']                                     # [0.5, 0.5]
forward = ns['forward']                         # 0.130812... nats
reverse = ns['reverse']                         # 0.143841... nats
a, b, c = ns['a'], ns['b'], ns['c']             # [0.1, 0.9], [0.2, 0.8], [0.4, 0.6]

red_term = p[0] * (math.log(p[0]) - math.log(q[0]))     # +0.304099 nats
blue_term = p[1] * (math.log(p[1]) - math.log(q[1]))    # -0.173287 nats
kl_ln2 = kl_divergence([1, 0], [0.5, 0.5])              # 0.693147 nats

d_ab = kl_divergence(a, b)                              # 0.036690 nats
d_bc = kl_divergence(b, c)                              # 0.091516 nats
d_sum = d_ab + d_bc                                     # 0.128206 nats
d_ac = kl_divergence(a, c)                              # 0.226289 nats

OUT = R / 'public' / 'anim' / 'kl-divergence'
dims = {}


def scene_directed_kl_asymmetry():
    sc = Scene(bi('Why KL mismatch depends on direction',
                  '为什么 KL 差异度会随比较方向而变'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=188, h=146,
              xlim=(-0.6, 3.6), ylim=(-0.28, 0.42),
              xticks=[], yticks=[-0.2, 0, 0.2, 0.4],
              xlabel=bi('part or direction', '分项与比较方向'), ylabel=bi('nats', '纳特'), shown=False)

    # Zero baseline
    sc.line('z-line', ax.X(-0.5), ax.Y(0), ax.X(3.5), ax.Y(0), color=GREY, sw=1.1, dash='3 3', o=0)

    bars = [
        (bi('red', '红球项'), red_term, RED, f'+{red_term:.3f}'),
        (bi('blue', '蓝球项'), blue_term, BLUE, f'{blue_term:.3f}'),
        ('p→q', forward, TEAL, f'{forward:.3f}'),
        ('q→p', reverse, PURPLE, f'{reverse:.3f}'),
    ]
    for i, (lbl, val, col, txt) in enumerate(bars):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(-0.28), cx, ax.Y(-0.28) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(-0.28) + 17, lbl, size=13, color=GREY, o=0)
        y0 = ax.Y(0)
        yv = ax.Y(val)
        top = min(y0, yv)
        ht = abs(yv - y0)
        sc.rect(f'b-{i}', cx - 14, top, 28, ht,
                fill=col, fill_opacity=0.68, stroke=col, sw=1.3, rx=2, o=0)
        ly = (yv - 6) if val >= 0 else (yv + 14)
        sc.text(f'bl-{i}', cx, ly, txt, size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 246, 50, 142, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 70, bi('Order matters', '交换顺序结果不同'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 98, f'p → q: {forward:.4f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 317, 124, f'q → p: {reverse:.4f}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 317, 150, '(.5,.5)→(1,0): ∞', size=13, color=RED, weight=700, o=0)
    sc.text('r4', 317, 178, f'(1,0)→(.5,.5): {kl_ln2:.3f}', size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('KL is never negative, and swapping p, q shifts it',
               'KL 散度总是非负的，但对调比较方向会改变结果'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Individual weighted terms (+0.304 on red, -0.173 on blue)
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'z-line': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
               'b-0': {'o': 1, 'stroke': YELLOW}, 'bl-0': {'o': 1, 'fill': YELLOW},
               'b-1': {'o': 1, 'stroke': YELLOW}, 'bl-1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In a made-up 3/4-red, 1/4-blue signal guessed half-and-half, red adds +{red_term:.3f} extra log-loss (nats), while blue is {blue_term:.3f}.',
                 f'在 3/4 红、1/4 蓝却按对半去猜的虚构例子里，红球带来 +{red_term:.3f} 额外对数损失（纳特），蓝球则是 {blue_term:.3f}。'), s1)

    # Step 2: Full expectation D(p||q) = 0.1308 nats >= 0
    sc.change(bi(f'Adding both parts together gives KL divergence p → q = {forward:.4f} nats: one outcome can be negative, yet the full average never is.',
                 f'把两项合起来得正向 KL 散度 p → q = {forward:.4f} 纳特：单项可正可负，但完整加权平均绝不会小于零。'), {
        'b-0': {'stroke': RED}, 'bl-0': {'fill': RED},
        'b-1': {'stroke': BLUE}, 'bl-1': {'fill': BLUE},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Reverse direction D(q||p) = 0.1438 nats != 0.1308 nats
    sc.change(bi(f'Swap the roles of true mix and guess: q → p changes both weights and ratios, rising to {reverse:.4f} instead of {forward:.4f}.',
                 f'把真实分布与预测对调后，权重和比值一起改变，反向 q → p 变成 {reverse:.4f} 而非 {forward:.4f}。'), {
        'b-2': {'stroke': TEAL}, 'bl-2': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'bl-3': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Extreme support asymmetry: +inf vs ln 2
    sc.change(bi(f'Predicting zero chance for a possible outcome gives infinite penalty (∞), whereas flipping the direction gives {kl_ln2:.3f} nats.',
                 f'把可能发生的结果猜成零概率会招致无穷大惩罚（∞），而反过来比较却只有 {kl_ln2:.3f} 纳特。'), {
        'b-3': {'stroke': PURPLE}, 'bl-3': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, KL divergence measures directed extra surprise—swapping target and forecast changes the question.',
                 '在这个小例子里，KL 散度衡量有方向的额外预测损失；对调目标与预测就是在回答不同的问题。'), {
        'r3': {'fill': RED}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_triangle_inequality_failure():
    sc = Scene(bi('Why KL divergence is not a true distance',
                  'KL 散度里两步之和可小于直达'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=188, h=146,
              xlim=(-0.6, 3.6), ylim=(0, 0.28),
              xticks=[], yticks=[0, 0.1, 0.2],
              xlabel=bi('comparison', '比较路径'), ylabel=bi('nats', '纳特'), shown=False)

    items = [
        ('a→b', d_ab, BLUE, f'{d_ab:.4f}'),
        ('b→c', d_bc, TEAL, f'{d_bc:.4f}'),
        (bi('sum', '两步和'), d_sum, PURPLE, f'{d_sum:.4f}'),
        ('a→c', d_ac, RED, f'{d_ac:.4f}'),
    ]
    for i, (lbl, val, col, txt) in enumerate(items):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        sc.rect(f'b-{i}', cx - 14, yv, 28, ax.Y(0) - yv,
                fill=col, fill_opacity=0.68, stroke=col, sw=1.3, rx=2, o=0)
        sc.text(f'bl-{i}', cx, yv - 6, txt, size=13, color=col, weight=700, o=0)

    # Dashed reference line at sum = D(a||b) + D(b||c)
    sc.line('s-ref', ax.X(-0.5), ax.Y(d_sum), ax.X(3.5), ax.Y(d_sum),
            color=PURPLE, sw=1.3, dash='4 3', o=0)

    # Right summary card
    sc.rect('card', 246, 50, 142, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 70, bi('Three coin mixes', '三种正反比例'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 98, f'a = ({a[0]:g}, {a[1]:g})', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 317, 124, f'b = ({b[0]:g}, {b[1]:g})', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 317, 150, f'c = ({c[0]:g}, {c[1]:g})', size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 317, 178, bi('direct > 2-step sum', '直达 > 两步之和'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Direct KL can beat a detour sum: KL is not a distance',
               '直达散度反而大于两段之和：KL 散度不是几何距离'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: First leg D(a||b)
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1}, 'r2': {'o': 1}, 'r3': {'o': 1},
               'b-0': {'o': 1, 'stroke': YELLOW}, 'bl-0': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In a made-up three-mix test, the first step from a = (0.1, 0.9) to b has KL divergence {d_ab:.4f} nats (the unit used here).',
                 f'在这组三分布虚构测试里，从 a = (0.1, 0.9) 到 b 的第一段散度是 {d_ab:.4f} 纳特（所用单位）。'), s1)

    # Step 2: Second leg D(b||c)
    sc.change(bi(f'The second step from b = (0.2, 0.8) to c adds {d_bc:.4f} nats.',
                 f'从 b = (0.2, 0.8) 到 c 的第二段散度为 {d_bc:.4f} 纳特。'), {
        'b-0': {'stroke': BLUE}, 'bl-0': {'fill': BLUE},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'bl-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Two-step sum D(a||b) + D(b||c)
    sc.change(bi(f'Adding those two steps together gives a combined total of {d_sum:.4f} nats (dashed line).',
                 f'把这两段加起来，总和是 {d_sum:.4f} 纳特（紫色虚线高度）。'), {
        'b-1': {'stroke': TEAL}, 'bl-1': {'fill': TEAL},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW},
        's-ref': {'o': 1},
    })

    # Step 4: Direct D(a||c) > sum
    sc.change(bi(f'Yet jumping straight from a to c = (0.4, 0.6) gives {d_ac:.4f} nats, about 1.8 times the two-step sum!',
                 f'然而直接从 a 跨到 c = (0.4, 0.6) 却高达 {d_ac:.4f} 纳特，约为两步之和的 1.8 倍。'), {
        'b-2': {'stroke': PURPLE}, 'bl-2': {'fill': PURPLE},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'bl-3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, going straight costs more than a detour: KL fails the triangle rule, so treat it as mismatch, not distance.',
                 '在这个小例子里，“直达”反而比“绕路之和”更大：KL 不满足三角不等式，不能当成几何距离。'), {
        'b-3': {'stroke': RED}, 'bl-3': {'fill': RED}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('directed-kl-asymmetry', scene_directed_kl_asymmetry),
                 ('triangle-inequality-failure', scene_triangle_inequality_failure)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
