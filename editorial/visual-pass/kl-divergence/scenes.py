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
kl_inf = kl_divergence([0.5, 0.5], [1, 0])              # inf

d_ab = kl_divergence(a, b)                              # 0.036690 nats
d_bc = kl_divergence(b, c)                              # 0.091516 nats
d_sum = d_ab + d_bc                                     # 0.128206 nats
d_ac = kl_divergence(a, c)                              # 0.226289 nats

OUT = R / 'public' / 'anim' / 'kl-divergence'
dims = {}


def scene_directed_kl_asymmetry():
    sc = Scene(bi('Directed KL divergence & asymmetry (nats)',
                  '有方向 KL 散度与非对称性（纳特）'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=196, h=146,
              xlim=(-0.6, 3.6), ylim=(-0.28, 0.42),
              xticks=[], yticks=[-0.2, 0, 0.2, 0.4],
              xlabel=bi('term / direction', '项 / 方向'), ylabel=bi('nats', '纳特'), shown=False)

    # Zero baseline
    sc.line('z-line', ax.X(-0.5), ax.Y(0), ax.X(3.5), ax.Y(0), color=GREY, sw=1.1, dash='3 3', o=0)

    bars = [
        (bi('red', '红项'), red_term, RED, f'+{red_term:.3f}'),
        (bi('blue', '蓝项'), blue_term, BLUE, f'{blue_term:.3f}'),
        ('p||q', forward, TEAL, f'{forward:.3f}'),
        ('q||p', reverse, PURPLE, f'{reverse:.3f}'),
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
    sc.rect('card', 254, 50, 134, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 321, 70, bi('Asymmetry (nats)', '非对称性（纳特）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 321, 98, f'D(p||q) = {forward:.4f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 321, 124, f'D(q||p) = {reverse:.4f}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 321, 150, bi('(.5,.5)||(1,0): ∞', '(.5,.5)||(1,0): ∞'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 321, 178, f'(1,0)||(.5,.5): {kl_ln2:.3f}', size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('KL is directed and not symmetric (nats)',
               'KL 散度有方向且不对称（单位：纳特）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Individual weighted terms (+0.304 on red, -0.173 on blue)
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'z-line': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
               'b-0': {'o': 1, 'stroke': YELLOW}, 'bl-0': {'o': 1, 'fill': YELLOW},
               'b-1': {'o': 1, 'stroke': YELLOW}, 'bl-1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'For p=({p[0]:g},{p[1]:g}) and q=({q[0]:g},{q[1]:g}), the weighted red term is +{red_term:.4f} nats while the weighted blue term is {blue_term:.4f} nats: single terms can be negative.',
                 f'对 p=({p[0]:g},{p[1]:g})、q=({q[0]:g},{q[1]:g})，加权红项为 +{red_term:.4f} 纳特，加权蓝项为 {blue_term:.4f} 纳特：单项可以为负。'), s1)

    # Step 2: Full expectation D(p||q) = 0.1308 nats >= 0
    sc.change(bi(f'Summing over target p gives D(p||q) ≈ {forward:.4f} nats ≥ 0: the expectation between valid distributions cannot be negative.',
                 f'按目标 p 求和得 D(p||q) ≈ {forward:.4f} 纳特 ≥ 0：两个合法概率分布的完整期望不能为负。'), {
        'b-0': {'stroke': RED}, 'bl-0': {'fill': RED},
        'b-1': {'stroke': BLUE}, 'bl-1': {'fill': BLUE},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Reverse direction D(q||p) = 0.1438 nats != 0.1308 nats
    sc.change(bi(f'Reversing target and reference changes both log ratio and weights: D(q||p) ≈ {reverse:.4f} nats ≠ {forward:.4f} nats.',
                 f'交换目标与参考分布会同时改变对数比与权重：D(q||p) ≈ {reverse:.4f} 纳特 ≠ {forward:.4f} 纳特。'), {
        'b-2': {'stroke': TEAL}, 'bl-2': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'bl-3': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Extreme support asymmetry: +inf vs ln 2
    sc.change(bi(f'Support mismatch makes asymmetry stark: D((0.5,0.5)||(1,0)) = +∞, whereas D((1,0)||(0.5,0.5)) = ln 2 ≈ {kl_ln2:.4f} nats.',
                 f'支持集失配使非对称性更明显：D((0.5,0.5)||(1,0)) = +∞，而 D((1,0)||(0.5,0.5)) = ln 2 ≈ {kl_ln2:.4f} 纳特。'), {
        'b-3': {'stroke': PURPLE}, 'bl-3': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_triangle_inequality_failure():
    sc = Scene(bi('KL fails the triangle inequality (nats)',
                  'KL 散度不满足三角不等式（纳特）'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=196, h=146,
              xlim=(-0.6, 3.6), ylim=(0, 0.28),
              xticks=[], yticks=[0, 0.1, 0.2],
              xlabel=bi('path', '路径'), ylabel=bi('nats', '纳特'), shown=False)

    items = [
        ('a||b', d_ab, BLUE, f'{d_ab:.4f}'),
        ('b||c', d_bc, TEAL, f'{d_bc:.4f}'),
        (bi('sum', '之和'), d_sum, PURPLE, f'{d_sum:.4f}'),
        ('a||c', d_ac, RED, f'{d_ac:.4f}'),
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
    sc.rect('card', 254, 50, 134, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 321, 70, bi('Three binary laws', '三个二元分布'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 321, 98, f'a = ({a[0]:g}, {a[1]:g})', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 321, 124, f'b = ({b[0]:g}, {b[1]:g})', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 321, 150, f'c = ({c[0]:g}, {c[1]:g})', size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 321, 178, bi('D(a||c) > sum', 'D(a||c) > 两步之和'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Fails symmetry & triangle inequality: not a metric',
               '不对称且违背三角不等式：KL 不是度量距离'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: First leg D(a||b)
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1}, 'r2': {'o': 1}, 'r3': {'o': 1},
               'b-0': {'o': 1, 'stroke': YELLOW}, 'bl-0': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'From a=({a[0]:g},{a[1]:g}) to b=({b[0]:g},{b[1]:g}), the first leg is D(a||b) ≈ {d_ab:.4f} nats.',
                 f'从 a=({a[0]:g},{a[1]:g}) 到 b=({b[0]:g},{b[1]:g})，第一段散度 D(a||b) ≈ {d_ab:.4f} 纳特。'), s1)

    # Step 2: Second leg D(b||c)
    sc.change(bi(f'From b=({b[0]:g},{b[1]:g}) to c=({c[0]:g},{c[1]:g}), the second leg is D(b||c) ≈ {d_bc:.4f} nats.',
                 f'从 b=({b[0]:g},{b[1]:g}) 到 c=({c[0]:g},{c[1]:g})，第二段散度 D(b||c) ≈ {d_bc:.4f} 纳特。'), {
        'b-0': {'stroke': BLUE}, 'bl-0': {'fill': BLUE},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'bl-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Two-step sum D(a||b) + D(b||c)
    sc.change(bi(f'The two-step sum is D(a||b) + D(b||c) ≈ {d_sum:.4f} nats.',
                 f'两段之和为 D(a||b) + D(b||c) ≈ {d_sum:.4f} 纳特。'), {
        'b-1': {'stroke': TEAL}, 'bl-1': {'fill': TEAL},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW},
        's-ref': {'o': 1},
    })

    # Step 4: Direct D(a||c) > sum -> not a metric
    sc.change(bi(f'Direct D(a||c) ≈ {d_ac:.4f} nats exceeds {d_sum:.4f} nats: KL violates the triangle inequality and is not a metric distance.',
                 f'直接散度 D(a||c) ≈ {d_ac:.4f} 纳特大于 {d_sum:.4f} 纳特：KL 违背三角不等式，不是度量距离。'), {
        'b-2': {'stroke': PURPLE}, 'bl-2': {'fill': PURPLE},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'bl-3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('directed-kl-asymmetry', scene_directed_kl_asymmetry),
                 ('triangle-inequality-failure', scene_triangle_inequality_failure)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
