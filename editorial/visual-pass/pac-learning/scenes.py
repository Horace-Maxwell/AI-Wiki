import json, math, sys
from fractions import Fraction
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('pac-learning')
learn = ns['learn']
audit = ns['audit']
ORANGE = '#ffa657'

weights = (1, 2, 1, 3, 2, 1)
target = 4
eps = Fraction(1, 5)
delta = Fraction(1, 20)
total_w = sum(weights)
masses = [Fraction(w, total_w) for w in weights]

sample = ((0, 0), (2, 0), (4, 1))
t_hat = learn(len(weights), sample)                         # 3
r_hat = audit(weights, target, 0, eps)['risks'][t_hat]      # 3/10

ms = list(range(16))
exact_fails = [audit(weights, target, m, eps)['failure'] for m in ms]
exp_risks = [audit(weights, target, m, eps)['expected_risk'] for m in ms]
first_m = next(m for m in ms if exact_fails[m] <= delta)    # 9
univ_m = math.ceil(math.log(1 / float(delta)) / float(eps)) # 15

OUT = R / 'public' / 'anim' / 'pac-learning'
dims = {}


def scene_bad_interval_and_threshold_risk():
    sc = Scene(bi('Missing one key item causes the failure',
                  '漏掉一个关键项就会学砸'), h=318)

    # Legend clear below title (y=44) and above ax-yl (y=62)
    sc.rect('leg-n', 16, 35, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-nt', 30, 44, bi('negatives', '负例'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-p', 116, 35, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-pt', 130, 44, bi('positives', '正例'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-c', 214, 35, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-ct', 228, 44, bi('key negative', '关键负例'), size=13, color=ORANGE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=74, w=178, h=110,
              xlim=(-0.6, 5.6), ylim=(0.0, 0.36),
              xticks=[0, 1, 2, 3, 4, 5], yticks=[0, 0.1, 0.2, 0.3],
              xlabel='x', ylabel=bi('chance pₓ', '抽中率 pₓ'), shown=False)

    sc.line('tstar', ax.X(3.5), ax.Y(0), ax.X(3.5), ax.Y(0.35), color=PURPLE, sw=1.5, dash='4 3', o=0)
    sc.text('tstar-l', ax.X(3.5), ax.Y(0.35) - 6, bi('true cutoff 4', '真实门槛 4'), size=13, color=PURPLE, weight=700, o=0)

    for i, mval in enumerate(masses):
        cx = ax.X(i)
        col = BLUE if i < target else TEAL
        yv = ax.Y(float(mval))
        sc.rect(f'b-{i}', cx - 9, yv, 18, ax.Y(0) - yv,
                fill=col, fill_opacity=0.82, stroke=col, sw=1.2, rx=2, o=0)

    for idx, (sx, sy) in enumerate(sample):
        sc.circle(f'sm-{idx}', ax.X(sx), ax.Y(float(masses[sx])) - 7, 3.8,
                  fill=WHITE, stroke=WHITE, sw=0.9, o=0)

    # Right summary card
    sc.rect('card', 232, 60, 160, 154, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 80, bi('allowed error 1/5', '允许的错误率 1/5'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 106, bi(f'cutoff learned: {t_hat}', f'学出的门槛：{t_hat}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 312, 130, bi(f'error {r_hat} > 1/5', f'错误率 {r_hat} > 1/5'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r3', 312, 156, bi('key item: 3', '关键项：3'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r4', 312, 178, bi(f'its chance {masses[3]} > 1/5', f'被抽中概率 {masses[3]} > 1/5'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r5', 312, 202, bi('fail chance (7/10)ᵐ', '失败概率 (7/10)ᵐ'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Failure needs every draw to miss the key item',
               '只有每次都漏掉关键项，才会学砸'),
            size=13, color=WHITE, weight=700, o=0)

    # Step 1: Six input masses and true threshold t*=4
    s1 = ax.show(1)
    s1.update({
        'leg-n': {'o': 1}, 'leg-nt': {'o': 1}, 'leg-p': {'o': 1}, 'leg-pt': {'o': 1},
        'tstar': {'o': 1, 'stroke': YELLOW}, 'tstar-l': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
    })
    for i in range(6):
        s1[f'b-{i}'] = {'o': 1}
    sc.change(bi(f'Made-up six items; bar height is the chance each is drawn. The true cutoff {target} splits negatives (left) from positives (right).',
                 f'虚构的 6 个输入，柱高是各项被抽到的概率；真实门槛 {target} 把左边的负例和右边的正例分开。'), s1)

    # Step 2: Handpicked sample -> threshold 3, error 3/10 > 1/5
    sc.change(bi(f'Negatives zero and two and a positive four give cutoff {t_hat}: right on the sample, wrong on {r_hat} of new items (allowed: {eps}).',
                 f'抽到负例零、二和正例四，学出门槛 {t_hat}：对样本全对，新数据上错 {r_hat}（允许 {eps}）。'), {
        'tstar': {'stroke': PURPLE}, 'tstar-l': {'fill': PURPLE},
        'sm-0': {'o': 1, 'fill': YELLOW}, 'sm-1': {'o': 1, 'fill': YELLOW}, 'sm-2': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Critical interval is x=3 with q=3/10 -> missing it gives (7/10)^m
    sc.change(bi(f'Item 3 is drawn with chance {masses[3]} and is the one key negative. Missing it in all m draws has chance (7/10)ᵐ.',
                 f'3 号输入每次被抽到的概率是 {masses[3]}，是唯一的关键负例；m 次全漏掉它的概率恰好是 (7/10)ᵐ。'), {
        'sm-0': {'o': 0}, 'sm-1': {'o': 0}, 'sm-2': {'o': 0},
        'r1': {'fill': BLUE}, 'r2': {'fill': ORANGE},
        'leg-c': {'o': 1}, 'leg-ct': {'o': 1},
        'b-3': {'fill': ORANGE, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this example, drawing item 3 just once moves the learned cutoff past every bad choice, so a failure needs all m draws to miss it.',
                 '在这个例子里，只要抽到 3 号一次，学出的门槛就越过所有坏选择，所以要学砸就得 m 次都漏掉它。'), {
        'b-3': {'stroke': ORANGE}, 'r3': {'fill': ORANGE}, 'r4': {'fill': ORANGE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_exact_failure_vs_pac_bound():
    sc = Scene(bi('Exact failure chance vs the general bound',
                  '精确失败概率与通用上界'), h=318)

    # Legend clear below title (y=44) and above ax-yl (y=62)
    sc.rect('leg-e', 100, 35, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-et', 114, 44, bi('exact chance', '精确概率'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-b', 224, 35, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-bt', 238, 44, bi('general bound', '通用上界'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=74, w=166, h=110,
              xlim=(4.0, 16.0), ylim=(0.0, 0.25),
              xticks=[4, 8, 12, 16], yticks=[0, 0.1, 0.2],
              xlabel=bi('samples m', '样本量 m'), ylabel=bi('fail chance', '失败概率'), shown=False)

    sc.line('dline', ax.X(4.0), ax.Y(float(delta)), ax.X(16.0), ax.Y(float(delta)),
            color=GREY, sw=1.3, dash='4 3', o=0)
    sc.text('dline-l', ax.X(4.3), ax.Y(float(delta)) + 15, bi('limit 1/20', '上限 1/20'), size=13, color=GREY, weight=700, anchor='start', o=0)

    ms_ex = [m for m in ms if m >= 4]
    exact_pts = ax.pts(ms_ex, [float(exact_fails[m]) for m in ms_ex])
    m_top = math.log(4.0) / float(eps)
    ms_bnd = [m_top] + [m for m in ms if m >= 7]
    bound_pts = ax.pts(ms_bnd, [math.exp(-m * float(eps)) for m in ms_bnd])
    sc.polyline('c-bnd', bound_pts, color=BLUE, sw=2.2, dash='5 3', o=0)
    sc.polyline('c-ex', exact_pts, color=TEAL, sw=2.3, o=0)

    sc.circle('p-8', ax.X(8), ax.Y(float(exact_fails[8])), 4.4, fill=ORANGE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p-9', ax.X(first_m), ax.Y(float(exact_fails[first_m])), 4.6, fill=TEAL, stroke=WHITE, sw=1.1, o=0)
    sc.circle('p-15', ax.X(univ_m), ax.Y(math.exp(-univ_m * float(eps))), 4.6, fill=BLUE, stroke=WHITE, sw=1.1, o=0)

    # Right summary card
    sc.rect('card', 232, 60, 160, 154, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 80, bi('error 1/5, fail 1/20', '误差 1/5，失败 1/20'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 106, bi(f'8 samples: {float(exact_fails[8]):.4f}', f'8 个样本：{float(exact_fails[8]):.4f}'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r2', 312, 130, bi(f'{first_m} samples: {float(exact_fails[first_m]):.4f}', f'{first_m} 个样本：{float(exact_fails[first_m]):.4f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 312, 156, bi(f'general bound: {univ_m}', f'通用上界：{univ_m} 个'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 312, 180, bi(f'average error: {float(exp_risks[first_m]):.4f}', f'平均错误：{float(exp_risks[first_m]):.4f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 312, 202, bi('not what is limited', '这不是被限制的量'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('ε: error allowed;  δ: failure chance allowed',
               'ε：允许的错误率；δ：允许的失败概率'),
            size=13, color=WHITE, weight=700, o=0)

    # Step 1: Exact failure curve and m=8 (> 0.05) vs m=9 (<= 0.05)
    s1 = ax.show(1)
    s1.update({
        'leg-e': {'o': 1}, 'leg-et': {'o': 1},
        'dline': {'o': 1}, 'dline-l': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'c-ex': {'o': 1, 'stroke': YELLOW},
        'p-8': {'o': 1, 'fill': YELLOW}, 'p-9': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Goal: the chance of a bad learned cutoff stays under δ = {delta}. Here it is {float(exact_fails[8]):.4f} with 8 samples (too high); with {first_m} it is low enough.',
                 f'目标：学出坏门槛的概率不超过 δ = {delta}。这里 8 个样本时是 {float(exact_fails[8]):.4f}（太高），{first_m} 个才够低。'), s1)

    # Step 2: Distribution-free upper bound exp(-m*eps) -> m = 15
    sc.change(bi(f'A general bound, exp(−mε), needs no knowledge of the item chances. It gets under {delta} only at {univ_m} samples: safe, but not the tightest.',
                 f'通用上界 exp(−mε) 不需要知道各项的概率，要到 {univ_m} 个样本才低于 {delta}：安全，但不是最紧。'), {
        'c-ex': {'stroke': TEAL}, 'p-8': {'fill': ORANGE}, 'p-9': {'fill': TEAL},
        'r1': {'fill': ORANGE}, 'r2': {'fill': TEAL},
        'leg-b': {'o': 1}, 'leg-bt': {'o': 1},
        'c-bnd': {'o': 1, 'stroke': YELLOW}, 'p-15': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Expected risk at m=9 (~0.0132) is separate from PAC failure probability
    sc.change(bi(f'With {first_m} samples the average error is tiny ({float(exp_risks[first_m]):.4f}). But the guarantee limits the chance of a bad run, not the average error.',
                 f'{first_m} 个样本时平均错误很小（{float(exp_risks[first_m]):.4f}），但这个保证限制的是“学砸”的概率，不是平均错误。'), {
        'c-bnd': {'stroke': BLUE}, 'p-15': {'fill': BLUE}, 'r3': {'fill': BLUE},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Keep the two limits apart: ε is the error allowed on a future item; δ is how often a fresh training sample may give a bad rule.',
                 '要分清两个限度：ε 是新数据上允许的错误率，δ 是换一份训练样本时允许“学砸”的频率。'), {
        'r4': {'fill': PURPLE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('bad-interval-and-threshold-risk', scene_bad_interval_and_threshold_risk),
                 ('exact-failure-vs-pac-bound', scene_exact_failure_vs_pac_bound)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
