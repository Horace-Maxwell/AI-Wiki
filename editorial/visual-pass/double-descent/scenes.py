import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('double-descent')
risk_given_design = ns['risk_given_design']

# Reproduce exact experiment() RNG stream to extract median components at widths 1, 4, 12, 48
rng = np.random.default_rng(17)
beta = np.r_[np.full(4, 0.5), np.zeros(44)]
by_width = {}
for width in (1, 2, 3, 4, 6, 8, 10, 11, 12, 13, 14, 16, 20, 24, 32, 48):
    sigs, vars_, tots, trs = [], [], [], []
    for _ in range(128):
        x = rng.normal(size=(12, width))
        omitted, bias, variance, rank = risk_given_design(x, beta, 0.7)
        sigs.append(omitted + bias)
        vars_.append(variance)
        tots.append(omitted + bias + variance)
        trs.append((0.7 ** 2 + omitted) * (12 - rank) / 12)
    by_width[width] = dict(
        sig=float(np.median(sigs)),
        var=float(np.median(vars_)),
        tot=float(np.median(tots)),
        tr=float(np.mean(trs)),
    )

w1, w4, w12, w48 = by_width[1], by_width[4], by_width[12], by_width[48]

OUT = R / 'public' / 'anim' / 'double-descent'


def scene_why_risk_spikes_and_falls():
    sc = Scene(bi('Why test risk spikes at width 12, then falls',
                  '为何风险在宽度 12 处飙升，随后再降'), h=304)

    # Top width slider: 4 stops (width 1, 4, 12, 48)
    SX = {1: 58, 4: 146, 12: 244, 48: 342}
    SY = 46
    sc.text('sl-hdr', 18, 22, bi('Model width (12 training rows)', '模型宽度（12 条训练数据）'),
            size=13, fill=GREY, anchor='start', o=0)
    sc.line('sl-tr', SX[1], SY, SX[48], SY, stroke=DIM, sw=3, o=0)
    for wv, x in SX.items():
        sc.circle(f'st-{wv}', x, SY, 4.5, fill=RED if wv == 12 else GREY, o=0)
        sc.text(f'sl-{wv}', x, SY + 20, str(wv), size=13, fill=RED if wv == 12 else GREY, weight=700, o=0)
    sc.circle('knob', SX[1], SY, 7.5, fill=YELLOW, o=0)

    # Three live horizontal bars that resize in place
    BX, BW = 128, 190
    MAX_TR, MAX_SIG, MAX_VAR = 1.4, 1.4, 1.4

    def bar_w(val, cap):
        return max(2.0, min(BW, BW * (val / cap)))

    # Bar 1: Training MSE
    sc.text('l-tr', 18, 108, bi('Train error', '训练误差'), size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.rect('t-tr', BX, 92, BW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('b-tr', BX, 92, bar_w(w1['tr'], MAX_TR), 22, fill=BLUE, rx=4, o=0)
    sc.text('v-tr', BX + BW + 10, 108, f"{w1['tr']:.2f}", size=13, fill=BLUE, anchor='start', weight=700, o=0)

    # Bar 2: Signal error (omitted + projection bias)
    sc.text('l-sg', 18, 146, bi('Signal error', '信号误差'), size=13, fill=PURPLE, anchor='start', weight=700, o=0)
    sc.rect('t-sg', BX, 130, BW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('b-sg', BX, 130, bar_w(w1['sig'], MAX_SIG), 22, fill=PURPLE, rx=4, o=0)
    sc.text('v-sg', BX + BW + 10, 146, f"{w1['sig']:.2f}", size=13, fill=PURPLE, anchor='start', weight=700, o=0)

    # Bar 3: Noise blow-up (median variance term)
    sc.text('l-vr', 18, 184, bi('Noise blow-up', '噪声放大'), size=13, fill=RED, anchor='start', weight=700, o=0)
    sc.rect('t-vr', BX, 168, BW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('b-vr', BX, 168, bar_w(w1['var'], MAX_VAR), 22, fill=RED, rx=4, o=0)
    sc.text('v-vr', BX + BW + 10, 184, f"{w1['var']:.2f}", size=13, fill=RED, anchor='start', weight=700, o=0)

    # Live total median risk readout
    sc.text('tot-t', 200, 222,
            bi(f"Median test risk: {w1['tot']:.2f}", f"中位测试风险：{w1['tot']:.2f}"),
            size=14, fill=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 246, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 269,
            bi('Risk spikes where noise blows up, then falls again',
               '风险在噪声剧烈放大处飙升，更宽时再度回落'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Width 1
    s1 = {
        'sl-hdr': {'o': 1}, 'sl-tr': {'o': 1}, 'knob': {'o': 1, 'cx': SX[1], 'fill': YELLOW},
        'l-tr': {'o': 1}, 't-tr': {'o': 1}, 'b-tr': {'o': 1}, 'v-tr': {'o': 1},
        'l-sg': {'o': 1}, 't-sg': {'o': 1}, 'b-sg': {'o': 1, 'fill': YELLOW}, 'v-sg': {'o': 1, 'fill': YELLOW},
        'l-vr': {'o': 1}, 't-vr': {'o': 1}, 'b-vr': {'o': 1}, 'v-vr': {'o': 1},
        'tot-t': {'o': 1},
    }
    for wv in SX:
        s1[f'st-{wv}'] = {'o': 1}; s1[f'sl-{wv}'] = {'o': 1}
    sc.change(
        bi(f"Synthetic data, 12 training rows. Width is how many inputs the model uses. With one, median test risk is {w1['tot']:.2f}.",
           f"合成数据，12 条训练样本。宽度指模型用几个输入。只用 1 个时，中位测试风险为 {w1['tot']:.2f}。"),
        s1,
    )

    # Step 2: Slide to Width 4 -> signal error drops to 0, risk falls to 0.25
    sc.change(
        bi(f"At width 4 all the useful inputs are in: missed-signal error drops to {w4['sig']:.2f} and risk falls to {w4['tot']:.2f}.",
           f"移到宽度 4：全部真实特征进入模型，信号误差降到 {w4['sig']:.2f}，中位风险降至 {w4['tot']:.2f}。"),
        {
            'knob': {'cx': SX[4], 'fill': YELLOW},
            'b-tr': {'width': bar_w(w4['tr'], MAX_TR)}, 'v-tr': {'text': f"{w4['tr']:.2f}"},
            'b-sg': {'width': bar_w(w4['sig'], MAX_SIG), 'fill': YELLOW}, 'v-sg': {'text': f"{w4['sig']:.2f}", 'fill': YELLOW},
            'b-vr': {'width': bar_w(w4['var'], MAX_VAR)}, 'v-vr': {'text': f"{w4['var']:.2f}"},
            'tot-t': {'text': bi(f"Median test risk: {w4['tot']:.2f}", f"中位测试风险：{w4['tot']:.2f}"), 'fill': YELLOW},
        },
    )

    # Step 3: Slide to Width 12 -> train error hits 0, noise blow-up explodes to 28.43!
    sc.change(
        bi(f"At width 12 the model fits every training row, noise and all. The noise part explodes to {w12['var']:.1f}.",
           f"宽度 12 时模型把每条训练数据连噪声一起拟合，噪声部分暴涨到 {w12['var']:.1f}。"),
        {
            'knob': {'cx': SX[12], 'fill': YELLOW},
            'b-tr': {'width': bar_w(w12['tr'], MAX_TR)}, 'v-tr': {'text': f"{w12['tr']:.2f}"},
            'b-sg': {'width': bar_w(w12['sig'], MAX_SIG), 'fill': PURPLE}, 'v-sg': {'text': f"{w12['sig']:.2f}", 'fill': PURPLE},
            'b-vr': {'width': bar_w(w12['var'], MAX_VAR), 'fill': YELLOW}, 'v-vr': {'text': f"{w12['var']:.1f}!", 'fill': YELLOW},
            'tot-t': {'text': bi(f"Median test risk: {w12['tot']:.1f} (spike!)", f"中位测试风险：{w12['tot']:.1f}（尖峰！）"), 'fill': RED},
        },
    )

    # Step 4: Slide to Width 48 -> noise blow-up drops to 0.20, signal bias 0.75, total risk falls to 0.95
    sc.change(
        bi(f"At width 48 the spare inputs calm the noise part to {w48['var']:.2f}, and median risk comes back down to {w48['tot']:.2f}.",
           f"到宽度 48，多出来的输入把噪声部分压回 {w48['var']:.2f}，中位风险回落到 {w48['tot']:.2f}。"),
        {
            'knob': {'cx': SX[48], 'fill': YELLOW},
            'b-tr': {'width': bar_w(w48['tr'], MAX_TR)}, 'v-tr': {'text': f"{w48['tr']:.2f}"},
            'b-sg': {'width': bar_w(w48['sig'], MAX_SIG), 'fill': PURPLE}, 'v-sg': {'text': f"{w48['sig']:.2f}", 'fill': PURPLE},
            'b-vr': {'width': bar_w(w48['var'], MAX_VAR), 'fill': YELLOW}, 'v-vr': {'text': f"{w48['var']:.2f}", 'fill': YELLOW},
            'tot-t': {'text': bi(f"Median test risk: {w48['tot']:.2f}", f"中位测试风险：{w48['tot']:.2f}"), 'fill': YELLOW},
        },
    )

    # Step 5: Takeaway
    sc.change(
        bi(f"In this experiment risk falls, spikes at width 12, then falls again to {w48['tot']:.2f}, still far worse than at width 4.",
           f"本实验里风险先降，在宽度 12 处飙升，之后又降到 {w48['tot']:.2f}，但仍远不如宽度 4。"),
        {
            'knob': {'fill': TEAL},
            'b-vr': {'fill': RED}, 'v-vr': {'fill': RED},
            'tot-t': {'fill': TEAL},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'why-risk-spikes-and-falls': scene_why_risk_spikes_and_falls().write(OUT, 'why-risk-spikes-and-falls')}
print(json.dumps(dims))
