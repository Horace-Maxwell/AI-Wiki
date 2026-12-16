import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('deep-ensembles')
np = ns['np']
nll_nets = ns['nll_nets']
predict = ns['predict']
gaussian_nll = ns['gaussian_nll']
mixture_nll = ns['mixture_nll']
x_tr, y_tr = ns['x_tr'], ns['y_tr']
x_out, y_out = ns['x_out'], ns['y_out']
m_nets = int(ns['M'])

# Out-of-range NLL comparison (3 < |x| < 5)
mo, vo = predict(nll_nets, x_out)
nll_1 = float(np.mean([gaussian_nll(mo[k], vo[k], y_out) for k in range(m_nets)]))
nll_e = float(mixture_nll(mo, vo, y_out))

# Exact numbers at x = 2.0 and x = 6.0 from grid = [0, 2, 3, 4, 5, 6]
qpts = np.array([2.0, 6.0])
mq, vq = predict(nll_nets, qpts)
sd1_q = np.sqrt(vq[0])
sde_q = np.sqrt(vq.mean(0) + mq.var(0))
sp_q = mq.std(0)
mu_q = mq.mean(0)

sd1_2, sd1_6 = float(sd1_q[0]), float(sd1_q[1])
sde_2, sde_6 = float(sde_q[0]), float(sde_q[1])
sp_2, sp_6 = float(sp_q[0]), float(sp_q[1])
mu_6 = float(mu_q[1])
tr_6 = float(np.sin(6.0))
err_6 = abs(mu_6 - tr_6)

OUT = R / 'public' / 'anim' / 'deep-ensembles'
dims = {}


def band_path(ax, xs, lo, hi):
    top = [f'{round(float(ax.X(x)), 2)},{round(float(ax.Y(y)), 2)}' for x, y in zip(xs, hi)]
    bot = [f'{round(float(ax.X(x)), 2)},{round(float(ax.Y(y)), 2)}' for x, y in zip(reversed(xs), reversed(lo))]
    return 'M ' + ' L '.join(top + bot) + ' Z'


def scene_deep_ensemble_band():
    sc = Scene(bi('Combining five networks for uncertainty',
                  '组合五个独立网络估计不确定性'), h=294)

    ax = Axes(sc, 'ax', x=42, y=22, w=232, h=172,
              xlim=(-1.0, 6.4), ylim=(-3.2, 2.0),
              xticks=[0, 2, 4, 6], yticks=[-2, 0, 2],
              xlabel='x', ylabel='y', shown=False)

    # Training boundary at x = 3.0
    sc.line('cut-3', ax.X(3.0), ax.Y(-3.05), ax.X(3.0), ax.Y(1.85),
            color=DIM, sw=1.4, dash='4 3', o=0)

    xs = np.linspace(-0.9, 6.1, 42)
    mus_g, vars_g = predict(nll_nets, xs)
    sd0_g = np.sqrt(vars_g[0])
    mu_ens_g = mus_g.mean(0)
    sd_ens_g = np.sqrt(vars_g.mean(0) + mus_g.var(0))

    # Uncertainty band (starts as single member ±1 sd, morphs to ensemble ±1 sd)
    d_single = band_path(ax, xs, mus_g[0] - sd0_g, mus_g[0] + sd0_g)
    d_ens = band_path(ax, xs, mu_ens_g - sd_ens_g, mu_ens_g + sd_ens_g)
    sc.path('band', d_single, stroke='none', width=0, fill=BLUE, fill_opacity=0.24, o=0)

    # True curve sin(x)
    sc.polyline('true-c', ax.pts(xs, np.sin(xs)), color=GREY, sw=1.8, dash='4 3', o=0)

    # Sample of training dots on [-0.9, 3.0]
    keep = [i for i in range(0, len(x_tr), 3) if -0.85 <= x_tr[i] <= 2.95][:36]
    for j, idx in enumerate(keep):
        sc.circle(f'pt-{j}', ax.X(float(x_tr[idx])), ax.Y(float(y_tr[idx])),
                  2.5, fill=BLUE, fill_opacity=0.7, o=0)

    # 5 member mean curves
    for k in range(m_nets):
        sc.polyline(f'net-{k}', ax.pts(xs, mus_g[k]), color=PURPLE, sw=1.6, o=0)

    # Ensemble mean curve
    sc.polyline('ens-c', ax.pts(xs, mu_ens_g), color=TEAL, sw=2.3, o=0)

    # Error marker at x = 6.0 (between ensemble mean -2.063 and true sin(6) = -0.279)
    sc.arrow('err-6', ax.X(6.0), ax.Y(mu_6), ax.X(6.0), ax.Y(tr_6),
             color=RED, width=2.3, o=0)
    sc.circle('dot-6', ax.X(6.0), ax.Y(mu_6), 4.0, fill=RED, o=0)

    # Clean labels in dedicated right margin (never crossed by curves)
    sc.text('lbl-l', 336, 66,
            bi(f'1 net: ±{sd1_6:.2f}', f'单网: ±{sd1_6:.2f}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('lbl-r1', 336, 112,
            bi('no data > 3', '3 右侧无数据'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('lbl-r2', 336, 158,
            bi(f'5 nets: ±{sde_6:.2f}', f'五网: ±{sde_6:.2f}'),
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 248, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 17 + 5,
            bi('Combine noise and spread; watch out far away',
               '融合单网噪声与多网分歧，但远离数据仍可能同向出错'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: One network and its learned noise band
    s1 = ax.show(1)
    s1.update({
        'cut-3': {'o': 1}, 'true-c': {'o': 1}, 'lbl-r1': {'o': 1},
        'band': {'o': 1, 'fill': YELLOW},
        'net-0': {'o': 1, 'stroke': YELLOW},
        'lbl-l': {'o': 1, 'fill': YELLOW},
    })
    for j in range(len(keep)):
        s1[f'pt-{j}'] = {'o': 1}
    sc.change(bi(f'On synthetic data up to 3, one network predicts a noise spread that grows only mildly from {sd1_2:.2f} inside to {sd1_6:.2f} out at 6.',
                 f'在合成数据（训练范围到 3）上，单个网络会预测噪声宽度，但从内部 {sd1_2:.2f} 到远处 6 仅扩至 {sd1_6:.2f}。'), s1)

    # Step 2: 5 independent networks agree inside, fan apart past x = 3
    s2 = {'band': {'fill': BLUE, 'fill_opacity': 0.14}, 'net-0': {'stroke': YELLOW}}
    for j in range(len(keep)):
        s2[f'pt-{j}'] = {'o': 0.4}
    for k in range(1, m_nets):
        s2[f'net-{k}'] = {'o': 1, 'stroke': YELLOW}
    s2['lbl-l'] = {'text': bi(f'spread {sp_6:.2f}', f'分歧 {sp_6:.2f}'),
                   'fill': YELLOW}
    sc.change(bi(f'Train {m_nets} networks from random starts: their curves agree inside (spread {sp_2:.3f}) but fan apart to {sp_6:.2f} out at 6.',
                 f'从不同起点训练 {m_nets} 个网络：内部曲线几乎重合（分歧 {sp_2:.3f}），到 6 处则散开至 {sp_6:.2f}。'), s2)

    # Step 3: Combined ensemble band widens (noise + disagreement)
    s3 = {f'net-{k}': {'stroke': PURPLE, 'o': 0.55} for k in range(m_nets)}
    s3.update({
        'band': {'d': d_ens, 'fill': YELLOW, 'fill_opacity': 0.26},
        'ens-c': {'o': 1, 'stroke': YELLOW},
        'lbl-l': {'text': bi(f'loss {nll_1:.2f} → {nll_e:.2f}', f'损失 {nll_1:.2f} → {nll_e:.2f}'),
                  'fill': TEAL},
        'lbl-r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Adding curve disagreement to member noise widens the band to {sde_6:.2f} at 6 and cuts out-of-range surprise from {nll_1:.2f} to {nll_e:.2f}.',
                 f'把曲线分歧叠加上单网噪声后，6 处带宽扩至 {sde_6:.2f}，范围外意外损失从 {nll_1:.2f} 降到 {nll_e:.2f}。'), s3)

    # Step 4: Far away at x = 6, all 5 still drift downward together (error 1.78 > 2 * 0.82)
    s4 = {
        'band': {'fill': TEAL, 'fill_opacity': 0.22},
        'ens-c': {'stroke': TEAL},
        'err-6': {'o': 1, 'stroke': YELLOW},
        'dot-6': {'o': 1, 'fill': YELLOW},
        'lbl-r2': {'text': bi(f'off by {err_6:.2f} ✗', f'偏差 {err_6:.2f} ✗'), 'fill': YELLOW},
    }
    sc.change(bi(f'Still, at 6 all {m_nets} curves drift down together to {mu_6:.2f} while truth is {tr_6:.2f}, missing by more than twice the band.',
                 f'但在 6 处，{m_nets} 条曲线一起向下偏到 {mu_6:.2f}（真值 {tr_6:.2f}），误差超过带宽两倍。'), s4)

    # Step 5: Takeaway
    s5 = {
        'err-6': {'stroke': RED},
        'dot-6': {'fill': RED},
        'lbl-r2': {'fill': RED},
        'bar': {'o': 1},
        'bt': {'o': 1},
    }
    sc.change(bi('Averaging independent networks combines learned noise with disagreement, yet offers no guarantee far from data.',
                 '对多个独立网络取平均能兼顾数据噪声与模型分歧，但在远离数据处仍没有把握保证。'), s5)

    return sc


dims['deep-ensemble-band'] = scene_deep_ensemble_band().write(OUT, 'deep-ensemble-band')
print(json.dumps(dims))
