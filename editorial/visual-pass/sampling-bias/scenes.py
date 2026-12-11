import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('sampling-bias')
F = ns['F']
one_draw_design = ns['one_draw_design']

vals = [0, 2, 8]
pis = [F(1, 2), F(1, 3), F(1, 6)]
n_pop = len(vals)
eq_p = F(1, n_pop)

target, ht_vals, naive_m, ht_m = one_draw_design(vals, pis)
n_exp, n_bias, n_var, n_mse = naive_m          # 2, -4/3, 8, 88/9
h_exp, h_bias, h_var, h_mse = ht_m             # 10/3, 0, 296/9, 296/9
n_bias_sq = n_bias * n_bias                    # 16/9

OUT = R / 'public' / 'anim' / 'sampling-bias'
dims = {}


def scene_selection_weights_vs_target():
    vals_s = ', '.join(str(v) for v in vals)
    sc = Scene(bi(f'Target weights vs. biased logging (y = {vals_s})',
                  f'等权目标 vs. 有偏日志概率（损失 {vals_s}）'), h=308)

    ax = Axes(sc, 'ax', x=44, y=50, w=194, h=146,
              xlim=(-0.6, 2.6), ylim=(0.0, 0.62),
              xticks=[], yticks=[0, 0.25, 0.5],
              xlabel=bi('case loss y', '案例损失 y'), ylabel=bi('prob', '概率'), shown=False)

    bw = 16
    for i, (yv, pv) in enumerate(zip(vals, pis)):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, str(yv), size=13, color=GREY, o=0)

        yt = ax.Y(float(eq_p))
        yb = ax.Y(float(pv))
        sc.rect(f'tg-{i}', cx - bw - 2, yt, bw, ax.Y(0) - yt,
                fill=TEAL, fill_opacity=0.65, stroke=TEAL, sw=1.3, rx=2, o=0)
        sc.rect(f'lg-{i}', cx + 2, yb, bw, ax.Y(0) - yb,
                fill=BLUE, fill_opacity=0.65, stroke=BLUE, sw=1.3, rx=2, o=0)
        sc.text(f'lgl-{i}', cx + bw / 2 + 2, yb - 5, str(pv), size=13, color=BLUE, weight=700, o=0)

    # Legend in upper right of plot
    sc.rect('lg1', 156, 54, 9, 9, fill=TEAL, fill_opacity=0.65, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 170, 63, bi('Target', '目标等权'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('lg2', 156, 71, 9, 9, fill=BLUE, fill_opacity=0.65, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 170, 80, bi('Logged', '日志采样'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 248, 50, 140, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 318, 70, bi('Design moments', '设计矩对比'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 318, 98, bi(f'target μ = {target}', f'目标 μ = {target}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 318, 124, bi(f'logged E = {n_exp}', f'日志期望 = {n_exp}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 318, 150, bi(f'bias = {n_bias}', f'偏差 = {n_bias}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 318, 178, bi(f'Bias² = {n_bias_sq}', f'偏差² = {n_bias_sq}'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi(f'More draws cut Var ({n_var}/n → 0), not Bias ({n_bias})',
               f'增加抽样只缩小方差（{n_var}/n → 0），不消除偏差（{n_bias}）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Equal target weights 1/3 each -> target mean 10/3
    s1 = ax.show(1)
    for i in range(n_pop):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'tg-{i}'] = {'o': 1, 'stroke': YELLOW}
    s1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Three equally weighted cases (weight {eq_p} each) with losses {", ".join(str(v) for v in vals)} have target mean μ = {target}.',
                 f'三个同等重要案例（各占 {eq_p}）的损失为 {", ".join(str(v) for v in vals)}，目标均值 μ = {target}。'), s1)

    # Step 2: Biased logging probabilities 1/2, 1/3, 1/6
    s2 = {'r1': {'fill': TEAL}, 'lg2': {'o': 1}, 'lg2t': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(n_pop):
        s2[f'tg-{i}'] = {'stroke': TEAL}
        s2[f'lg-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'lgl-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Preferential logging records them with probabilities {", ".join(str(p) for p in pis)}, pulling expected loss down to {n_exp}.',
                 f'日志系统改以 {", ".join(str(p) for p in pis)} 采样，把记录到的期望损失拉低至 {n_exp}。'), s2)

    # Step 3: Design bias -4/3, squared bias 16/9
    s3 = {'r2': {'fill': BLUE}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for i in range(n_pop):
        s3[f'lg-{i}'] = {'stroke': BLUE}
        s3[f'lgl-{i}'] = {'fill': BLUE}
    sc.change(bi(f'The design bias is {n_exp} − {target} = {n_bias}, contributing squared bias {n_bias_sq} to MSE.',
                 f'设计偏差为 {n_exp} − {target} = {n_bias}，在均方误差中留下平方偏差 {n_bias_sq}。'), s3)

    # Step 4: Larger n shrinks variance 8/n, not systematic bias
    sc.change(bi(f'Averaging n independent draws from the same biased log shrinks variance to {n_var}/n, while expectation stays at {n_exp}.',
                 f'从同一有偏日志独立多抽 n 次取平均，方差缩至 {n_var}/n，但期望仍停在 {n_exp}。'), {
        'r3': {'fill': RED}, 'r4': {'fill': PURPLE}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_ht_unbiased_vs_variance_cost():
    sc = Scene(bi('HT here: zero bias, larger one-draw MSE',
                  '此设计中 HT：零偏差，单次 MSE 更大'), h=308)

    # Left panel: HT one-draw estimates [0, 2, 16]
    ax1 = Axes(sc, 'ax1', x=40, y=58, w=142, h=128,
               xlim=(-0.6, 2.6), ylim=(0, 18.5),
               xticks=[], yticks=[0, 8, 16],
               xlabel=bi('drawn y', '抽中 y'), ylabel='', shown=False)
    sc.text('h1', 111, 48, f'HT = y / ({n_pop}π)', size=13, color=TEAL, weight=700, o=0)
    sc.line('e-line', ax1.X(-0.5), ax1.Y(float(h_exp)), ax1.X(2.5), ax1.Y(float(h_exp)), color=YELLOW, sw=1.4, dash='4 3', o=0)
    sc.text('e-lbl', ax1.X(0.15), ax1.Y(float(h_exp)) - 8, f'E = {h_exp}', size=13, color=YELLOW, weight=700, o=0)

    for i, (yv, hv) in enumerate(zip(vals, ht_vals)):
        cx = ax1.X(i)
        sc.line(f'x1t-{i}', cx, ax1.Y(0), cx, ax1.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'x1l-{i}', cx, ax1.Y(0) + 17, str(yv), size=13, color=GREY, o=0)
        yh = ax1.Y(float(hv))
        hh = max(2.0, ax1.Y(0) - yh)
        sc.rect(f'ht-{i}', cx - 12, yh, 24, hh,
                fill=TEAL, fill_opacity=0.65, stroke=TEAL, sw=1.3, rx=2, o=0)
        ly = yh + 11 if i == 1 else yh - 5
        lc = WHITE if i == 1 else TEAL
        sc.text(f'htl-{i}', cx, ly, str(hv), size=13, color=lc, weight=700, o=0)

    # Right panel: MSE = Var + Bias^2 for Naive vs HT
    ax2 = Axes(sc, 'ax2', x=238, y=58, w=144, h=128,
               xlim=(-0.6, 1.6), ylim=(0, 38),
               xticks=[], yticks=[0, 15, 30],
               xlabel=bi('estimator', '估计器'), ylabel='', shown=False)
    sc.text('h2', 310, 48, bi('MSE = Var + Bias²', 'MSE = 方差 + 偏差²'), size=13, color=PURPLE, weight=700, o=0)

    for i, lbl in enumerate([bi('Naive', '未加权'), 'HT']):
        cx = ax2.X(i)
        sc.line(f'x2t-{i}', cx, ax2.Y(0), cx, ax2.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'x2l-{i}', cx, ax2.Y(0) + 17, lbl, size=13, color=GREY, o=0)

    # Naive stacked bar: Var = 8 (BLUE), Bias^2 = 16/9 (RED) -> total 88/9
    x_nv = ax2.X(0)
    y_nv_v = ax2.Y(float(n_var))
    y_nv_t = ax2.Y(float(n_mse))
    sc.rect('nv-v', x_nv - 16, y_nv_v, 32, ax2.Y(0) - y_nv_v,
            fill=BLUE, fill_opacity=0.65, stroke=BLUE, sw=1.3, rx=2, o=0)
    sc.rect('nv-b', x_nv - 16, y_nv_t, 32, y_nv_v - y_nv_t,
            fill=RED, fill_opacity=0.75, stroke=RED, sw=1.3, rx=2, o=0)
    sc.text('nv-l', x_nv, y_nv_t - 6, str(n_mse), size=13, color=BLUE, weight=700, o=0)

    # HT bar: Var = 296/9 (PURPLE), Bias^2 = 0
    x_ht = ax2.X(1)
    y_ht_t = ax2.Y(float(h_mse))
    sc.rect('ht-m', x_ht - 16, y_ht_t, 32, ax2.Y(0) - y_ht_t,
            fill=PURPLE, fill_opacity=0.65, stroke=PURPLE, sw=1.3, rx=2, o=0)
    sc.text('ht-ml', x_ht, y_ht_t - 6, str(h_mse), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi(f'HT: bias={h_bias}, MSE={h_mse}; Naive: bias={n_bias}, MSE={n_mse}',
               f'HT 偏差={h_bias}、MSE={h_mse}；未加权偏差={n_bias}、MSE={n_mse}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: HT one-draw values 0, 2, 16
    s1 = ax1.show(1)
    s1.update({'h1': {'o': 1}})
    for i in range(n_pop):
        s1[f'x1t-{i}'] = {'o': 1}
        s1[f'x1l-{i}'] = {'o': 1}
        s1[f'ht-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'htl-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Dividing by N·π_i yields HT estimates {", ".join(str(x) for x in ht_vals)}; {ht_vals[2]} even exceeds the largest loss {vals[2]}.',
                 f'除以 N·π_i 得到 HT 单次估计值 {", ".join(str(x) for x in ht_vals)}；其中 {ht_vals[2]} 甚至大于最大损失 {vals[2]}。'), s1)

    # Step 2: HT expectation recovers 10/3 (bias 0)
    s2 = {'e-line': {'o': 1}, 'e-lbl': {'o': 1}}
    for i in range(n_pop):
        s2[f'ht-{i}'] = {'stroke': TEAL}
        s2[f'htl-{i}'] = {'fill': WHITE if i == 1 else TEAL}
    sc.change(bi(f'Weighted by ({", ".join(str(p) for p in pis)}), HT averages to {h_exp} with exact design bias {h_bias}.',
                 f'按（{", ".join(str(p) for p in pis)}）加权平均，HT 的设计期望恰好为 {h_exp}，偏差为 {h_bias}。'), s2)

    # Step 3: MSE comparison: Naive 88/9 vs HT 296/9
    s3 = ax2.show(1)
    s3.update({'h2': {'o': 1}, 'e-line': {'stroke': TEAL}, 'e-lbl': {'fill': TEAL},
               'x2t-0': {'o': 1}, 'x2l-0': {'o': 1}, 'x2t-1': {'o': 1}, 'x2l-1': {'o': 1},
               'nv-v': {'o': 1, 'stroke': YELLOW}, 'nv-b': {'o': 1, 'stroke': YELLOW}, 'nv-l': {'o': 1, 'fill': YELLOW},
               'ht-m': {'o': 1, 'stroke': YELLOW}, 'ht-ml': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'For one draw, naive MSE is {n_var} + {n_bias_sq} = {n_mse} (≈ {float(n_mse):.2f}), while unbiased HT has MSE = {h_mse} (≈ {float(h_mse):.2f}).',
                 f'单次抽样时，未加权 MSE 为 {n_var} + {n_bias_sq} = {n_mse}（约 {float(n_mse):.2f}），而无偏 HT 的 MSE 高达 {h_mse}（约 {float(h_mse):.2f}）。'), s3)

    # Step 4: Takeaway — bias-variance tradeoff
    sc.change(bi('Inverse weighting removes bias when π_i > 0 is known, but small π_i inflates variance—in this design, a real bias–variance tradeoff.',
                 '已知 π_i > 0 时逆概率加权可去偏，但小概率会放大方差，在本设计中形成真实的偏差–方差权衡。'), {
        'nv-v': {'stroke': BLUE}, 'nv-b': {'stroke': RED}, 'nv-l': {'fill': BLUE},
        'ht-m': {'stroke': PURPLE}, 'ht-ml': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('selection-weights-vs-target', scene_selection_weights_vs_target),
                 ('ht-unbiased-vs-variance-cost', scene_ht_unbiased_vs_variance_cost)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
