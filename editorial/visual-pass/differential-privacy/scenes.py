import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('differential-privacy')
c = int(ns['c'])           # 285
c_nb = int(ns['c_nb'])     # 284
eps = float(ns['eps'])     # 0.5
exact_ratio = float(ns['exact'])  # e^0.5 = 1.6487...

eps_init = 1.0
err_1 = 1.0 / eps_init
err_05 = 1.0 / eps
cut_t = c + 2              # 287

OUT = R / 'public' / 'anim' / 'differential-privacy'
dims = {}


def lap_density(z, mu, ep):
    return 0.5 * ep * math.exp(-ep * abs(z - mu))


def scene_laplace_hides_one_person():
    sc = Scene(bi('How noise hides one person in a count',
                  '随机噪声如何把一个人藏进计数里'), h=252)

    x_lo, x_hi = 278.5, 290.5
    ax = Axes(sc, 'ax', x=48, y=20, w=326, h=164,
              xlim=(x_lo, x_hi), ylim=(0, 0.55),
              xticks=[280, 282, 284, 286, 288, 290],
              yticks=[0, 0.25, 0.5],
              xlabel=bi('published survey count', '公布的调查计数'),
              shown=False)

    # Exact-count pins at 284 and 285
    sc.line('pin-nb', ax.X(c_nb), ax.Y(0), ax.X(c_nb), ax.Y(0.50),
            color=TEAL, sw=2.2, dash='5 3', o=0)
    sc.line('pin-d', ax.X(c), ax.Y(0), ax.X(c), ax.Y(0.50),
            color=BLUE, sw=2.4, o=0)

    # 121 grid points from 278.5 to 290.5 (step 0.1 -> 284.0 and 285.0 are exact vertices)
    zs = [round(x_lo + 0.1 * i, 2) for i in range(121)]

    def curve_pts(mu, ep):
        return [(ax.X(z), ax.Y(lap_density(z, mu, ep))) for z in zs]

    # Right-tail shaded region for z >= 287 under D (285) at eps = 0.5
    tail_zs = [z for z in zs if z >= cut_t]
    tail_d = ('M ' + f'{round(ax.X(cut_t), 2)},{round(ax.Y(0), 2)} ' +
              ' '.join(f'L {round(ax.X(z), 2)},{round(ax.Y(lap_density(z, c, eps)), 2)}' for z in tail_zs) +
              f' L {round(ax.X(tail_zs[-1]), 2)},{round(ax.Y(0), 2)} Z')
    sc.path('tail-fill', tail_d, stroke='none', width=0, fill=YELLOW, fill_opacity=0.26, o=0)

    sc.polyline('cur-nb', curve_pts(c_nb, eps_init), color=TEAL, sw=2.3, dash='5 3', o=0)
    sc.polyline('cur-d', curve_pts(c, eps_init), color=BLUE, sw=2.5, o=0)

    sc.line('ln-cut', ax.X(cut_t), ax.Y(0), ax.X(cut_t), ax.Y(0.21),
            color=YELLOW, sw=1.6, dash='3 3', o=0)
    sc.text('lbl-cut', ax.X(cut_t) + 6, ax.Y(0.17),
            f'> {cut_t}', size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Upper-left dataset labels
    sc.text('lbl-nb', 58, 42,
            bi(f'without person: {c_nb}', f'不含此人：{c_nb}'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('lbl-d', 58, 64,
            bi(f'with person: {c}', f'含此人：{c}'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Upper-right noise/error and probability-ratio bound labels
    sc.text('lbl-err', 372, 42,
            bi(f'ε = {eps_init:.1f}, err {err_1:.2f}', f'ε = {eps_init:.1f}，误差 {err_1:.2f}'),
            size=13, color=WHITE, anchor='end', weight=700, o=0)
    sc.text('lbl-rat', 372, 64,
            bi(f'✓ ratio ≤ {exact_ratio:.3f}×', f'✓ 概率比 ≤ {exact_ratio:.3f}×'),
            size=13, color=TEAL, anchor='end', weight=700, o=0)

    # Step 1: Exact counts 284 vs 285 expose the one person
    s1 = ax.show(1)
    s1.update({
        'pin-nb': {'o': 1, 'stroke': YELLOW},
        'pin-d': {'o': 1, 'stroke': YELLOW},
        'lbl-nb': {'o': 1, 'fill': YELLOW},
        'lbl-d': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Invented example: a survey of 1,000 people counts yes answers. One more person moves the exact count from {c_nb} to {c}, giving them away.',
                 f'虚构例子：一项 1000 人的调查统计回答“是”的人数。多了一个人，精确人数就从 {c_nb} 变成 {c}，他的回答就暴露了。'), s1)

    # Step 2: Add Laplace noise at eps = 1.0 (average error 1.00)
    sc.change(bi(f'Random noise blurs each count into a curve, and the curves for {c_nb} and {c} overlap. The privacy setting ε is {eps_init:.1f}; average error {err_1:.2f}.',
                 f'随机噪声把每个计数变成一条曲线，{c_nb} 和 {c} 的曲线互相重叠。隐私参数 ε 为 {eps_init:.1f}，平均误差 {err_1:.2f}。'), {
        'pin-nb': {'o': 0.15, 'stroke': TEAL},
        'pin-d': {'o': 0.15, 'stroke': BLUE},
        'lbl-nb': {'fill': TEAL},
        'lbl-d': {'fill': BLUE},
        'cur-nb': {'o': 1, 'stroke': YELLOW},
        'cur-d': {'o': 1, 'stroke': YELLOW},
        'lbl-err': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Tighten privacy to eps = 0.5 -> wider curves, closer overlap, average error 2.00
    sc.change(bi(f'A smaller ε means more noise and more privacy. At ε = {eps:.1f} the curves overlap even more, and the average error grows to {err_05:.2f}.',
                 f'ε 越小，噪声越大，隐私越强。ε = {eps:.1f} 时两条曲线重叠得更多，平均误差升到 {err_05:.2f}。'), {
        'cur-nb': {'points': pts_str(curve_pts(c_nb, eps)), 'stroke': TEAL},
        'cur-d': {'points': pts_str(curve_pts(c, eps)), 'stroke': BLUE},
        'lbl-err': {'fill': YELLOW,
                    'text': bi(f'ε = {eps:.1f}, err {err_05:.2f}', f'ε = {eps:.1f}，误差 {err_05:.2f}')},
    })

    # Step 4: Provable tail ratio bound <= e^0.5 = 1.649x
    sc.change(bi(f'At ε = {eps:.1f}, one person joining makes any result, such as a published count above {cut_t}, at most {exact_ratio:.3f} times as likely.',
                 f'ε = {eps:.1f} 时，多一个人，任何结果（比如公布的计数大于 {cut_t}）出现的可能性最多是原来的 {exact_ratio:.3f} 倍。'), {
        'lbl-err': {'fill': WHITE},
        'tail-fill': {'o': 1, 'fill': YELLOW},
        'ln-cut': {'o': 1, 'stroke': YELLOW},
        'lbl-cut': {'o': 1, 'fill': YELLOW},
        'lbl-rat': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway frame
    sc.change(bi(f'In this small example, enough noise means one person changes the odds by at most {exact_ratio:.3f} times. The price is an average error of {err_05:.2f}.',
                 f'在这个小例子里，噪声够大时，一个人最多让可能性变化 {exact_ratio:.3f} 倍。代价是平均误差 {err_05:.2f}。'), {
        'tail-fill': {'fill': TEAL},
        'ln-cut': {'stroke': TEAL},
        'lbl-cut': {'fill': TEAL},
        'lbl-rat': {'fill': TEAL},
    })

    return sc


dims['laplace-hides-one-person'] = scene_laplace_hides_one_person().write(OUT, 'laplace-hides-one-person')
print(json.dumps(dims))
