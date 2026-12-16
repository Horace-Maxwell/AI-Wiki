import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('uncertainty-calibration')
np = ns['np']
ece = ns['ece']
p_raw = ns['p_raw']
p_ts = ns['p_ts']
test_y = ns['test_y']
temp_t = float(ns['T'])

# Final loop iteration of Part 4 (noise = 1.2) is in ns['p0'], ns['p1'], ns['yy']
p_sh_old = ns['p0']
p_sh_new = ns['p1']
y_sh = ns['yy']

acc_raw = float(np.mean(p_raw.argmax(1) == test_y))
acc_ts = float(np.mean(p_ts.argmax(1) == test_y))
conf_raw = float(p_raw.max(1).mean())
conf_ts = float(p_ts.max(1).mean())
ece_raw = float(ece(p_raw, test_y))
ece_ts = float(ece(p_ts, test_y))
ece_sh_old = float(ece(p_sh_old, y_sh))
ece_sh_new = float(ece(p_sh_new, y_sh))


def eq_mass_curve(p, y, m_bins=7):
    conf = p.max(1)
    corr = (p.argmax(1) == y).astype(float)
    edges = np.quantile(conf, np.linspace(0.0, 1.0, m_bins + 1))
    idx = np.clip(np.searchsorted(edges, conf, side='left') - 1, 0, m_bins - 1)
    xs, ys = [], []
    for b in range(m_bins):
        sel = idx == b
        xs.append(float(conf[sel].mean()))
        ys.append(float(corr[sel].mean()))
    return xs, ys


n_bins = 7
xr_raw, yr_raw = eq_mass_curve(p_raw, test_y, n_bins)
xr_ts, yr_ts = eq_mass_curve(p_ts, test_y, n_bins)
xr_sh, yr_sh = eq_mass_curve(p_sh_old, y_sh, n_bins)

OUT = R / 'public' / 'anim' / 'uncertainty-calibration'
dims = {}


def scene_reliability_temperature():
    sc = Scene(bi('Matching confidence to real accuracy',
                  '让模型的把握与真实准确率对齐'), h=296)

    ax = Axes(sc, 'ax', x=46, y=21, w=176, h=176,
              xlim=(0.0, 1.0), ylim=(0.0, 1.0),
              xticks=[0.0, 0.5, 1.0], yticks=[0.0, 0.5, 1.0],
              xlabel=bi('confidence', '预测把握'),
              ylabel=bi('accuracy', '实际准确率'),
              shown=False, equal=True)

    # Diagonal of perfect calibration
    sc.line('diag', ax.X(0.0), ax.Y(0.0), ax.X(1.0), ax.Y(1.0),
            color=GREY, sw=1.6, dash='4 3', o=0)

    # Reliability curve + 7 equal-mass bin dots
    sc.polyline('rel-line', ax.pts(xr_raw, yr_raw), color=RED, sw=2.3, o=0)
    for i in range(n_bins):
        sc.circle(f'b-{i}', ax.X(xr_raw[i]), ax.Y(yr_raw[i]), 4.0, fill=RED, o=0)

    # Dedicated right-margin readouts (x = 314, completely outside the square plot)
    sc.text('r-1', 314, 52,
            bi('honest: y = x', '诚实对角线'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r-2', 314, 92,
            bi(f'raw gap {ece_raw:.3f}', f'原始偏差 {ece_raw:.3f}'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r-3', 314, 132,
            bi(f'÷ {temp_t:.2f} → {ece_ts:.3f} ✓', f'÷ {temp_t:.2f} → {ece_ts:.3f} ✓'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r-4', 314, 172,
            bi(f'shifted: {ece_sh_old:.3f} ✗', f'偏移后: {ece_sh_old:.3f} ✗'),
            size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi('Temperature fixes confidence until data shift',
               '单个温度即可对齐置信度，但数据偏移后需重调'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Reliability chart & honest diagonal
    s1 = ax.show(1)
    s1.update({
        'diag': {'o': 1, 'stroke': YELLOW},
        'r-1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('On a reliability chart, honest predictions sit on the diagonal: 0.80 confidence means 0.80 accuracy.',
                 '在可靠性图上，诚实的预测落在对角线上：报 0.80 把握，就该有 0.80 答对。'), s1)

    # Step 2: Raw overconfident model sags below diagonal (gap 0.256)
    s2 = {
        'diag': {'stroke': GREY},
        'r-1': {'fill': GREY},
        'rel-line': {'o': 1, 'stroke': YELLOW},
        'r-2': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_bins):
        s2[f'b-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'The raw 5-class model is overconfident: average confidence is {conf_raw:.2f} while accuracy is {acc_raw:.2f} (calibration error {ece_raw:.3f}).',
                 f'原始 5 类模型过度自信：平均把握报到 {conf_raw:.2f}，实际准确率仅 {acc_raw:.2f}（校准误差 {ece_raw:.3f}）。'), s2)

    # Step 3: Divide logits by T = 2.674 -> curve glides onto diagonal (gap 0.007)
    s3 = {
        'r-2': {'fill': RED},
        'rel-line': {'points': pts_str(ax.pts(xr_ts, yr_ts)), 'stroke': YELLOW},
        'r-3': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_bins):
        s3[f'b-{i}'] = {'cx': ax.X(xr_ts[i]), 'cy': ax.Y(yr_ts[i]), 'fill': YELLOW}
    sc.change(bi(f'Dividing raw scores by temperature {temp_t:.2f} pulls points onto the diagonal (calibration error {ece_ts:.3f}) while accuracy stays {acc_ts:.2f}.',
                 f'把原始分数除以温度 {temp_t:.2f} 后，各点滑回对角线（校准误差 {ece_ts:.3f}），准确率保持 {acc_ts:.2f} 不变。'), s3)

    # Step 4: Noisier shifted data breaks the old T (gap 0.187 vs refitted 0.011)
    s4 = {
        'r-3': {'fill': TEAL},
        'rel-line': {'points': pts_str(ax.pts(xr_sh, yr_sh)), 'stroke': YELLOW},
        'r-4': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_bins):
        s4[f'b-{i}'] = {'cx': ax.X(xr_sh[i]), 'cy': ax.Y(yr_sh[i]), 'fill': YELLOW}
    sc.change(bi(f'When test data shift noisier, keeping the old temperature sags off the line again (calibration error {ece_sh_old:.3f}; refitting gives {ece_sh_new:.3f}).',
                 f'当测试数据变嘈杂而发生偏移时，沿用旧温度再次偏离对角线（校准误差 {ece_sh_old:.3f}，重调后 {ece_sh_new:.3f}）。'), s4)

    # Step 5: Takeaway (show final calibrated curve vs shifted warning cleanly)
    s5 = {
        'rel-line': {'points': pts_str(ax.pts(xr_ts, yr_ts)), 'stroke': TEAL},
        'r-4': {'fill': RED},
        'bar': {'o': 1},
        'bt': {'o': 1},
    }
    for i in range(n_bins):
        s5[f'b-{i}'] = {'cx': ax.X(xr_ts[i]), 'cy': ax.Y(yr_ts[i]), 'fill': TEAL}
    sc.change(bi('Rescaling scores on held-out data aligns confidence with accuracy without changing picks, until the data drift.',
                 '用留出数据缩放分数能在不改首选答案的前提下对齐把握，但数据漂移后会失效。'), s5)

    return sc


dims['reliability-temperature'] = scene_reliability_temperature().write(OUT, 'reliability-temperature')
print(json.dumps(dims))
