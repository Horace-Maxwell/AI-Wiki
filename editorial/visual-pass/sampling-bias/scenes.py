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


def sminus(s):
    return str(s).replace('-', '−')


def scene_selection_weights_vs_target():
    sc = Scene(bi('Equal target shares vs skewed logging',
                  '等权真实目标与偏向性采集的对比'), h=308)

    ax = Axes(sc, 'ax', x=44, y=50, w=194, h=146,
              xlim=(-0.6, 2.6), ylim=(0.0, 0.62),
              xticks=[], yticks=[0, 0.25, 0.5],
              xlabel=bi('case error y', '案例误差 y'), ylabel=bi('share', '占比'), shown=False)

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
    sc.text('lg2t', 170, 80, bi('Logged', '实际采集'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 248, 50, 140, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 318, 70, bi('Average comparison', '平均值对比'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 318, 98, bi(f'true avg = {target}', f'真实均值 = {target}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 318, 124, bi(f'logged avg = {n_exp}', f'采集均值 = {n_exp}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 318, 150, bi(f'offset = {sminus(n_bias)}', f'系统偏差 = {sminus(n_bias)}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 318, 178, bi(f'offset² = {n_bias_sq}', f'偏差平方 = {n_bias_sq}'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi(f'More data cuts bounce {n_var}/n, never bias {sminus(n_bias)}',
               f'多采集只减小波动 {n_var}/n，消不掉偏差 {sminus(n_bias)}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Equal target weights 1/3 each -> target mean 10/3
    s1 = ax.show(1)
    for i in range(n_pop):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'tg-{i}'] = {'o': 1, 'stroke': YELLOW}
    s1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In a toy population of three equally important cases with errors 0, 2, and 8, the true target average is {target}.',
                 f'在三个同等重要案例的玩具总体中，误差分别为 0、2、8，真实目标均值是 {target}。'), s1)

    # Step 2: Biased logging probabilities 1/2, 1/3, 1/6
    s2 = {'r1': {'fill': TEAL}, 'lg2': {'o': 1}, 'lg2t': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(n_pop):
        s2[f'tg-{i}'] = {'stroke': TEAL}
        s2[f'lg-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'lgl-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'A skewed logger records easy cases more often with chances 1/2, 1/3, and 1/6, pulling the logged average down to {n_exp}.',
                 f'偏向简单案例的日志按 1/2、1/3、1/6 的概率记录，把采集到的平均误差拉低到 {n_exp}。'), s2)

    # Step 3: Design bias -4/3, squared bias 16/9
    s3 = {'r2': {'fill': BLUE}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for i in range(n_pop):
        s3[f'lg-{i}'] = {'stroke': BLUE}
        s3[f'lgl-{i}'] = {'fill': BLUE}
    sc.change(bi(f'That leaves a systematic offset (bias) of {n_exp} − {target} = {sminus(n_bias)}, adding squared bias {n_bias_sq} to total squared error.',
                 f'这留下了 {n_exp} − {target} = {sminus(n_bias)} 的系统偏差，给总平方误差带来 {n_bias_sq} 的偏差平方项。'), s3)

    # Step 4: Larger n shrinks variance 8/n, not systematic bias
    sc.change(bi(f'Averaging n independent draws from the same skewed log shrinks random bounce to {n_var}/n, while the average stays stuck at {n_exp}.',
                 f'从同一有偏日志独立多抽 n 次取平均，随机波动缩至 {n_var}/n，但均值仍卡在 {n_exp}。'), {
        'r3': {'fill': RED}, 'r4': {'fill': PURPLE}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_ht_unbiased_vs_variance_cost():
    sc = Scene(bi('Reweighting fixes bias, raises 1-draw error',
                  '逆概率重加权能消偏，但放大单次波动'), h=308)

    # Left panel: HT one-draw estimates [0, 2, 16]
    ax1 = Axes(sc, 'ax1', x=40, y=58, w=142, h=128,
               xlim=(-0.6, 2.6), ylim=(0, 18.5),
               xticks=[], yticks=[0, 8, 16],
               xlabel=bi('drawn y', '抽中 y'), ylabel='', shown=False)
    sc.text('h1', 111, 48, bi(f'reweighted y/({n_pop}π)', f'重加权 y/({n_pop}π)'), size=13, color=TEAL, weight=700, o=0)
    sc.line('e-line', ax1.X(-0.5), ax1.Y(float(h_exp)), ax1.X(2.5), ax1.Y(float(h_exp)), color=YELLOW, sw=1.4, dash='4 3', o=0)
    sc.text('e-lbl', ax1.X(0.25), ax1.Y(float(h_exp)) - 8, bi(f'avg = {h_exp}', f'均值 = {h_exp}'), size=13, color=YELLOW, weight=700, o=0)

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

    # Right panel: total squared error = spread + bias^2
    ax2 = Axes(sc, 'ax2', x=238, y=58, w=144, h=128,
               xlim=(-0.6, 1.6), ylim=(0, 38),
               xticks=[], yticks=[0, 15, 30],
               xlabel=bi('method', '方法'), ylabel='', shown=False)
    sc.text('h2', 310, 48, bi('spread + bias²', '方差 + 偏差²'), size=13, color=PURPLE, weight=700, o=0)

    for i, lbl in enumerate([bi('Plain', '不加权'), bi('Weighted', '重加权')]):
        cx = ax2.X(i)
        sc.line(f'x2t-{i}', cx, ax2.Y(0), cx, ax2.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'x2l-{i}', cx, ax2.Y(0) + 17, lbl, size=13, color=GREY, o=0)

    # Plain stacked bar: Var = 8 (BLUE), Bias^2 = 16/9 (RED) -> total 88/9
    x_nv = ax2.X(0)
    y_nv_v = ax2.Y(float(n_var))
    y_nv_t = ax2.Y(float(n_mse))
    sc.rect('nv-v', x_nv - 16, y_nv_v, 32, ax2.Y(0) - y_nv_v,
            fill=BLUE, fill_opacity=0.65, stroke=BLUE, sw=1.3, rx=2, o=0)
    sc.rect('nv-b', x_nv - 16, y_nv_t, 32, y_nv_v - y_nv_t,
            fill=RED, fill_opacity=0.75, stroke=RED, sw=1.3, rx=2, o=0)
    sc.text('nv-l', x_nv, y_nv_t - 6, str(n_mse), size=13, color=BLUE, weight=700, o=0)

    # Weighted bar: Var = 296/9 (PURPLE), Bias^2 = 0
    x_ht = ax2.X(1)
    y_ht_t = ax2.Y(float(h_mse))
    sc.rect('ht-m', x_ht - 16, y_ht_t, 32, ax2.Y(0) - y_ht_t,
            fill=PURPLE, fill_opacity=0.65, stroke=PURPLE, sw=1.3, rx=2, o=0)
    sc.text('ht-ml', x_ht, y_ht_t - 6, str(h_mse), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi(f'1 draw here: weighted {h_mse} > plain {n_mse}',
               f'本例单次抽样：重加权误差 {h_mse} > 不加权 {n_mse}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: HT one-draw values 0, 2, 16
    s1 = ax1.show(1)
    s1.update({'h1': {'o': 1}})
    for i in range(n_pop):
        s1[f'x1t-{i}'] = {'o': 1}
        s1[f'x1l-{i}'] = {'o': 1}
        s1[f'ht-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'htl-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Dividing each drawn error by 3 times its draw chance (Horvitz–Thompson reweighting) gives single-draw estimates 0, 2, and 16.',
                 '把抽到的误差除以 3 倍抽中概率（Horvitz–Thompson 重加权），单次估计值变成 0、2、16。'), s1)

    # Step 2: HT expectation recovers 10/3 (bias 0)
    s2 = {'e-line': {'o': 1, 'stroke': YELLOW}, 'e-lbl': {'o': 1, 'fill': YELLOW}}
    for i in range(n_pop):
        s2[f'ht-{i}'] = {'stroke': TEAL}
        s2[f'htl-{i}'] = {'fill': WHITE if i == 1 else TEAL}
    sc.change(bi(f'Averaged with logging chances 1/2, 1/3, and 1/6, this reweighted estimate hits the true target {h_exp} with zero bias.',
                 f'按 1/2、1/3、1/6 的采集概率取平均，重加权估计的期望恰好回到真实目标 {h_exp}，偏差为零。'), s2)

    # Step 3: MSE comparison: Naive 88/9 vs HT 296/9
    s3 = ax2.show(1)
    s3.update({'h2': {'o': 1}, 'e-line': {'stroke': TEAL}, 'e-lbl': {'fill': TEAL},
               'x2t-0': {'o': 1}, 'x2l-0': {'o': 1}, 'x2t-1': {'o': 1}, 'x2l-1': {'o': 1},
               'nv-v': {'o': 1, 'stroke': YELLOW}, 'nv-b': {'o': 1, 'stroke': YELLOW}, 'nv-l': {'o': 1, 'fill': YELLOW},
               'ht-m': {'o': 1, 'stroke': YELLOW}, 'ht-ml': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Yet with one draw here, the plain estimate has total squared error {n_var} + {n_bias_sq} = {n_mse}, while the unbiased reweighted one reaches {h_mse}.',
                 f'但在本例单次抽样下，不加权总平方误差为 {n_var} + {n_bias_sq} = {n_mse}，无偏重加权反而升至 {h_mse}。'), s3)

    # Step 4: Takeaway — bias-variance tradeoff
    sc.change(bi('Known draw chances let inverse weights erase bias, yet rare cases get huge weights that can inflate spread in small samples.',
                 '只要抽中概率已知且大于零，逆概率加权就能消除偏差，但小概率会放大权重，在小样本下可能显著推高波动。'), {
        'nv-v': {'stroke': BLUE}, 'nv-b': {'stroke': RED}, 'nv-l': {'fill': BLUE},
        'ht-m': {'stroke': PURPLE}, 'ht-ml': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('selection-weights-vs-target', scene_selection_weights_vs_target),
                 ('ht-unbiased-vs-variance-cost', scene_ht_unbiased_vs_variance_cost)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
