import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('posterior-predictive')
F = ns['F']
predictive_pmf = ns['predictive_pmf']
predictive_moments = ns['predictive_moments']
quantile = ns['quantile']

m_fut, a_post, b_post = 4, 5, 3
bb_mass = predictive_pmf(m_fut, a_post, b_post)     # [3/66, 10/66, 18/66, 21/66, 14/66]
mean_k, var_bb = predictive_moments(m_fut, a_post, b_post)  # 5/2, 5/4
s_post = a_post + b_post                            # 8
mu = F(a_post, s_post)                              # 5/8

plug_mass = [F(math.comb(m_fut, k)) * (mu ** k) * ((1 - mu) ** (m_fut - k)) for k in range(m_fut + 1)]
var_plug = m_fut * mu * (1 - mu)                    # 15/16
p_all_bb = bb_mass[m_fut]                           # 7/33
p_all_plug = plug_mass[m_fut]                       # 625/4096

# Quantile [1, 4] and shared-p dependence
q_lo = quantile(bb_mass, F(1, 20))                  # 1
q_hi = quantile(bb_mass, F(19, 20))                 # 4
q_cov = sum(bb_mass[q_lo:q_hi + 1])                 # 21/22
var_p = mu * (1 - mu) / (s_post + 1)                # 5/192
corr_b = F(1, s_post + 1)                           # 1/9
m1_pmf = predictive_pmf(1, a_post, b_post)          # [3/8, 5/8]

OUT = R / 'public' / 'anim' / 'posterior-predictive'
dims = {}


def scene_betabinom_vs_plugin_pmf():
    sc = Scene(bi('Why plugging in one average hides tail risk',
                  '只代入平均概率，会低估极端结果的可能'), h=308)

    ax = Axes(sc, 'ax', x=44, y=50, w=176, h=146,
              xlim=(-0.6, 4.6), ylim=(0.0, 0.42),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 0.2, 0.4],
              xlabel=bi('successes k (out of 4)', '成功次数 k（共 4 次）'),
              ylabel=bi('chance', '概率'), shown=False)

    bw = 10
    for k in range(m_fut + 1):
        cx = ax.X(k)
        yp = ax.Y(float(plug_mass[k]))
        yb = ax.Y(float(bb_mass[k]))
        sc.rect(f'pl-{k}', cx - bw - 1, yp, bw, ax.Y(0) - yp,
                fill=BLUE, fill_opacity=0.65, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.rect(f'bb-{k}', cx + 1, yb, bw, ax.Y(0) - yb,
                fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.2, rx=2, o=0)

    # Legend in upper-left of plot
    sc.rect('lg1', 52, 47, 9, 9, fill=BLUE, fill_opacity=0.65, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 66, 56, bi('fixed 5/8', '固定取 5/8'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg2', 52, 63, 9, 9, fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 66, 72, bi('uncertain p', '保留 p 不确定'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 228, 50, 162, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 309, 70, bi(f'Beta({a_post},{b_post}), {m_fut} tries', f'Beta({a_post},{b_post})，未来 {m_fut} 次'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 309, 98, bi(f'both avg = {mean_k}', f'两者均值同为 {mean_k}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 309, 124, bi(f'fixed spread = {var_plug}', f'固定代入方差 = {var_plug}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 309, 150, bi(f'full spread = {var_bb}', f'完整预测方差 = {var_bb}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 309, 178, bi(f'all 4: {p_all_bb} vs {p_all_plug}', f'全中: {p_all_bb} 对 {p_all_plug}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 246 + 19 + 5,
            bi('Uncertain shared p widens spread and extreme tails',
               '共享未知的 p 不会改均值，却会让极端次数更常见'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plug-in binomial with fixed p = 5/8
    s1 = ax.show(1)
    s1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW}})
    for k in range(m_fut + 1):
        s1[f'pl-{k}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'In this made-up 4-trial plan, pretending success chance is fixed at its average {mu} gives expected count {mean_k} and variance {var_plug}.',
                 f'在这个未来 4 次试验的虚构例子里，若把成功率当成固定均值 {mu}，期望次数为 {mean_k}，方差仅 {var_plug}。'), s1)

    # Step 2: Beta-binomial predictive distribution has larger variance 5/4
    s2 = {'lg2': {'o': 1}, 'lg2t': {'o': 1},
          'r2': {'fill': BLUE}, 'r3': {'o': 1, 'fill': YELLOW}}
    for k in range(m_fut + 1):
        s2[f'pl-{k}'] = {'stroke': BLUE}
        s2[f'bb-{k}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Averaging over the full Beta({a_post}, {b_post}) belief curve keeps expected count {mean_k}, yet widens variance (spread) to {var_bb}.',
                 f'把 Beta({a_post}, {b_post}) 上所有可能的 p 加权平均后，期望仍是 {mean_k}，方差却扩大到 {var_bb}。'), s2)

    # Step 3: Extreme count K = 4 tail jump: 7/33 vs 625/4096
    s3 = {'r3': {'fill': TEAL}, 'r4': {'o': 1, 'fill': YELLOW}}
    for k in range(m_fut):
        s3[f'bb-{k}'] = {'stroke': TEAL}
    s3[f'pl-{m_fut}'] = {'stroke': YELLOW}
    s3[f'bb-{m_fut}'] = {'stroke': YELLOW}
    sc.change(bi(f'Look at all 4 succeeding: keeping uncertainty in p raises the chance to {p_all_bb}, up from {p_all_plug} under a fixed rate.',
                 f'看 4 次全中的一端：保留 p 的不确定性后概率升到 {p_all_bb}，明显高于固定概率算出的 {p_all_plug}。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Because all future tries share the same unknown rate p, its uncertainty pushes them up or down together and thickens both tails.',
                 '因为未来几次试验共用同一个未知概率 p，它偏高或偏低会带着整批一起走，令两端更厚。'), {
        f'pl-{m_fut}': {'stroke': BLUE}, f'bb-{m_fut}': {'stroke': TEAL}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_predictive_quantiles_and_shared_p():
    sc = Scene(bi('Count ranges and linked future trials',
                  '未来次数的区间，与共享概率带来的联动'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=182, h=146,
              xlim=(-0.6, 4.6), ylim=(0.0, 0.38),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 0.15, 0.3],
              xlabel=bi('successes k (out of 4)', '成功次数 k（共 4 次）'),
              ylabel=bi('chance', '概率'), shown=False)

    for k in range(m_fut + 1):
        cx = ax.X(k)
        yb = ax.Y(float(bb_mass[k]))
        col = TEAL if q_lo <= k <= q_hi else GREY
        sc.rect(f'b-{k}', cx - 10, yb, 20, ax.Y(0) - yb,
                fill=col, fill_opacity=0.65, stroke=col, sw=1.4, rx=2, o=0)

    # Bracket over [1, 4]
    sc.line('br', ax.X(q_lo) - 10, ax.Y(0.35), ax.X(q_hi) + 10, ax.Y(0.35), color=YELLOW, sw=1.8, o=0)
    sc.text('brl', ax.X(2.5), ax.Y(0.35) - 6, bi(f'[{q_lo},{q_hi}]: {q_cov} ({float(q_cov)*100:.2f}%)',
                                                  f'[{q_lo},{q_hi}]: {q_cov} ({float(q_cov)*100:.2f}%)'),
            size=13, color=YELLOW, weight=700, o=0)

    # Right summary card
    sc.rect('card', 238, 50, 152, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 314, 70, bi('Sharing one p', '共用一个 p 的影响'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 314, 98, bi(f'1 try: P(1) = {m1_pmf[1]}', f'单次: P(1) = {m1_pmf[1]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 314, 124, bi(f'Cov = {var_p}', f'协方差 = {var_p}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 314, 150, bi(f'Corr = {corr_b}', f'相关度 = {corr_b}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 314, 178, bi('count ≠ p range', '次数区间 ≠ p 区间'), size=13, color=RED, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 18, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 246 + 19 + 5,
            bi('Draw one p per batch; whole-number jumps overshoot',
               '每批只抽一个 p；整次数分位点往往超出目标比例'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Full Beta-binomial predictive distribution
    s1 = ax.show(1)
    for k in range(m_fut + 1):
        s1[f'b-{k}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Here are the exact chances for 0 through {m_fut} successes when p follows the Beta({a_post}, {b_post}) belief curve.',
                 f'先看未知概率 p 服从 Beta({a_post}, {b_post}) 时，未来 {m_fut} 次试验各个成功次数的精确概率。'), s1)

    # Step 2: 5% cutoff on each tail -> [1, 4] has mass 21/22 (~95.5%)
    s2 = {'br': {'o': 1, 'stroke': YELLOW}, 'brl': {'o': 1, 'fill': YELLOW}}
    for k in range(m_fut + 1):
        s2[f'b-{k}'] = {'stroke': YELLOW if q_lo <= k <= q_hi else GREY}
    sc.change(bi(f'Cutting 5% from each tail lands on counts {q_lo} through {q_hi}, which hold {q_cov} of the chance—whole-number jumps can exceed the target.',
                 f'从两端各按 5% 截取落在 {q_lo} 到 {q_hi} 次之间，实际装下 {q_cov} 的概率——离散整次数往往会超出目标比例。'), s2)

    # Step 3: Shared p creates Cov = 5/192 and Corr = 1/9 for m > 1 (while m = 1 matches 5/8)
    s3 = {'br': {'stroke': TEAL}, 'brl': {'fill': TEAL},
          'card': {'o': 1}, 'ch': {'o': 1},
          'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for k in range(q_lo, q_hi + 1):
        s3[f'b-{k}'] = {'stroke': TEAL}
    sc.change(bi(f'On a single try, both models give {m1_pmf[1]}; across multiple tries, sharing p links them with covariance {var_p} and correlation {corr_b}.',
                 f'只预测单次时两者都给 {m1_pmf[1]}；预测多次时共用 p 会带来协方差 {var_p} 与相关度 {corr_b}。'), s3)

    # Step 4: Future count interval != range for p
    sc.change(bi('This range predicts a future count, not p itself—and when simulating a batch, draw one p for the whole batch rather than one per try.',
                 '这个区间预测的是未来成功次数而非参数 p 本身；模拟整批试验时应先抽一个 p 用到底，不能逐次重抽。'), {
        'r1': {'fill': BLUE}, 'r2': {'fill': TEAL}, 'r3': {'fill': PURPLE},
        'r4': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('betabinom-vs-plugin-pmf', scene_betabinom_vs_plugin_pmf),
                 ('predictive-quantiles-and-shared-p', scene_predictive_quantiles_and_shared_p)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
