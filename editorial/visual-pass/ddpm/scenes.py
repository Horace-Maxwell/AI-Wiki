import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ddpm')
mu0 = float(ns['MU'])
var0 = float(ns['VAR'])
beta, alpha, abar, prev = ns['schedule'](24)

def state_at(t):
    if t == 0:
        a = 1.0
    else:
        a = float(abar[t - 1])
    return a, 1.0 - a, math.sqrt(a) * mu0, a * var0 + (1.0 - a)

a0, n0, m0, v0 = state_at(0)
a6, n6, m6, v6 = state_at(6)
a12, n12, m12, v12 = state_at(12)
a24, n24, m24, v24 = state_at(24)

OUT = R / 'public' / 'anim' / 'ddpm'
dims = {}


def scene_forward_noise_schedule():
    sc = Scene(bi('How forward noise replaces signal',
                  '前向加噪如何逐步盖过原始信号'), h=292)

    # Top: Signal vs Noise stacked bar
    sc.text('h-mix', 20, 28, bi('Signal power A_t vs. added noise (1 − A_t)',
                                '保留信号功率 A_t 与累计噪声 (1 − A_t)'),
            size=13, color=GREY, anchor='start', weight=600, o=0)

    bx, bw = 20, 360
    sc.rect('sig-bar', bx, 40, bw, 30, fill=BLUE, rx=5, o=0)
    sc.rect('noi-bar', bx + bw, 40, 0, 30, fill=RED, rx=5, o=0)

    sc.text('sig-lbl', 20, 90, bi(f'signal {a0*100:.0f}%', f'信号 {a0*100:.0f}%'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('noi-lbl', 380, 90, bi(f'noise {n0*100:.0f}%', f'噪声 {n0*100:.0f}%'),
            size=13, color=RED, anchor='end', weight=700, o=0)

    # Middle: Mean & Variance moving toward N(0, 1)
    sc.text('h-dist', 20, 128, bi('Distribution shifts toward standard Gaussian',
                                  '分布逐步靠近标准高斯 N(0, 1)'),
            size=13, color=GREY, anchor='start', weight=600, o=0)

    # Number line for mean & ±1 SD (range -1.2 to 1.6)
    x0, x1 = 30, 370
    def Xv(v):
        return x0 + (v - (-1.2)) / 2.8 * (x1 - x0)

    sc.line('axis', x0, 178, x1, 178, color=GREY, sw=1.5, o=0)
    sc.line('z-mark', Xv(0.0), 140, Xv(0.0), 184, color=GREY, sw=1.2, dash='3 3', o=0)
    sc.text('t-m1', Xv(-1.0), 198, '-1', size=13, color=GREY, o=0)
    sc.text('t-0', Xv(0.0), 198, '0', size=13, color=WHITE, weight=700, o=0)
    sc.text('t-1', Xv(1.0), 198, '1', size=13, color=GREY, o=0)

    # Standard N(0,1) reference band: [-1, 1]
    sc.rect('ref-band', Xv(-1.0), 144, Xv(1.0) - Xv(-1.0), 28,
            fill='none', stroke=GREY, sw=1.5, dash='4 3', rx=5, o=0)

    # Current distribution band [m - sd, m + sd] + mean dot
    def cur_band(m, v):
        sd = math.sqrt(v)
        xl, xr = Xv(m - sd), Xv(m + sd)
        return xl, xr - xl

    cx0, cw0 = cur_band(m0, v0)
    sc.rect('cur-band', cx0, 148, cw0, 20, fill=BLUE, fill_opacity=0.65, stroke=BLUE, sw=1.5, rx=4, o=0)
    sc.circle('m-dot', Xv(m0), 158, 5.5, fill=YELLOW, o=0)

    # Step & moments readout
    sc.text('step-lbl', 20, 224, bi('Step t = 0 (clean)', '第 0 步（原始数据）'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)
    sc.text('mv-lbl', 380, 224, bi(f'mean {m0:.2f}, var {v0:.2f}', f'均值 {m0:.2f}，方差 {v0:.2f}'),
            size=13, color=WHITE, anchor='end', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 240, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 240 + 19 + 5,
            bi('Closed-form A_t jumps to any noise level directly',
               '利用累计系数 A_t 可一步跳到任意噪声级'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Clean data at t=0
    sc.change(bi(f'In this synthetic Gaussian example, clean data starts at t = 0 with mean {m0:.1f} and variance {v0:.2f}.',
                 f'在这个合成高斯例子里，t = 0 的干净数据均值为 {m0:.1f}，方差为 {v0:.2f}。'), {
        'h-mix': {'o': 1}, 'sig-bar': {'o': 1, 'fill': YELLOW}, 'noi-bar': {'o': 1},
        'sig-lbl': {'o': 1, 'fill': YELLOW}, 'noi-lbl': {'o': 1},
        'h-dist': {'o': 1}, 'axis': {'o': 1}, 'z-mark': {'o': 1},
        't-m1': {'o': 1}, 't-0': {'o': 1}, 't-1': {'o': 1},
        'ref-band': {'o': 1}, 'cur-band': {'o': 1, 'stroke': YELLOW},
        'm-dot': {'o': 1, 'fill': YELLOW},
        'step-lbl': {'o': 1, 'fill': YELLOW}, 'mv-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: t = 6
    cx6, cw6 = cur_band(m6, v6)
    sc.change(bi(f'By step 6, signal power falls to {a6*100:.0f}%, pulling the mean down to {m6:.2f} and widening variance to {v6:.2f}.',
                 f'到第 6 步时，信号功率降至 {a6*100:.0f}%，均值滑向 {m6:.2f}，方差扩至 {v6:.2f}。'), {
        'sig-bar': {'width': bw * a6, 'fill': BLUE},
        'noi-bar': {'x': bx + bw * a6, 'width': bw * n6, 'fill': YELLOW},
        'sig-lbl': {'text': bi(f'signal {a6*100:.0f}%', f'信号 {a6*100:.0f}%'), 'fill': BLUE},
        'noi-lbl': {'text': bi(f'noise {n6*100:.0f}%', f'噪声 {n6*100:.0f}%'), 'fill': YELLOW},
        'cur-band': {'x': cx6, 'width': cw6, 'stroke': YELLOW},
        'm-dot': {'cx': Xv(m6), 'fill': YELLOW},
        'step-lbl': {'text': bi('Step t = 6', '第 6 步'), 'fill': YELLOW},
        'mv-lbl': {'text': bi(f'mean {m6:.2f}, var {v6:.2f}', f'均值 {m6:.2f}，方差 {v6:.2f}'), 'fill': YELLOW},
    })

    # Step 3: t = 12
    cx12, cw12 = cur_band(m12, v12)
    sc.change(bi(f'Halfway at step 12, noise already makes up {n12*100:.0f}% of the mix, and variance grows to {v12:.2f}.',
                 f'走到一半的第 12 步，噪声已占 {n12*100:.0f}%，方差增至 {v12:.2f}。'), {
        'sig-bar': {'width': bw * a12},
        'noi-bar': {'x': bx + bw * a12, 'width': bw * n12, 'fill': YELLOW},
        'sig-lbl': {'text': bi(f'signal {a12*100:.0f}%', f'信号 {a12*100:.0f}%')},
        'noi-lbl': {'text': bi(f'noise {n12*100:.0f}%', f'噪声 {n12*100:.0f}%'), 'fill': YELLOW},
        'cur-band': {'x': cx12, 'width': cw12, 'stroke': YELLOW},
        'm-dot': {'cx': Xv(m12), 'fill': YELLOW},
        'step-lbl': {'text': bi('Step t = 12', '第 12 步'), 'fill': YELLOW},
        'mv-lbl': {'text': bi(f'mean {m12:.2f}, var {v12:.2f}', f'均值 {m12:.2f}，方差 {v12:.2f}'), 'fill': YELLOW},
    })

    # Step 4: t = 24
    cx24, cw24 = cur_band(m24, v24)
    sc.change(bi(f'At step 24, noise reaches {n24*100:.0f}%; the state sits near a standard Gaussian with mean {m24:.2f} and variance {v24:.2f}.',
                 f'第 24 步噪声达到 {n24*100:.0f}%；分布接近标准高斯，均值 {m24:.2f}、方差 {v24:.2f}。'), {
        'sig-bar': {'width': max(6.0, bw * a24)},
        'noi-bar': {'x': bx + max(6.0, bw * a24), 'width': bw - max(6.0, bw * a24), 'fill': YELLOW},
        'sig-lbl': {'text': bi(f'signal {a24*100:.0f}%', f'信号 {a24*100:.0f}%')},
        'noi-lbl': {'text': bi(f'noise {n24*100:.0f}%', f'噪声 {n24*100:.0f}%'), 'fill': YELLOW},
        'cur-band': {'x': cx24, 'width': cw24, 'stroke': YELLOW},
        'm-dot': {'cx': Xv(m24), 'fill': YELLOW},
        'step-lbl': {'text': bi('Step t = 24 (end)', '第 24 步（终点）'), 'fill': YELLOW},
        'mv-lbl': {'text': bi(f'mean {m24:.2f}, var {v24:.2f}', f'均值 {m24:.2f}，方差 {v24:.2f}'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this 24-step chain, Aₜ lets training jump straight to any noise level, though the end still differs slightly from N(0, 1).',
                 '在这个 24 步小例子里，累计系数能一步到达任意噪声级，但有限步终点仍与标准高斯略有差异。'), {
        'noi-bar': {'fill': RED},
        'noi-lbl': {'fill': RED},
        'cur-band': {'stroke': TEAL, 'fill': TEAL},
        'm-dot': {'fill': TEAL},
        'step-lbl': {'fill': TEAL},
        'mv-lbl': {'fill': WHITE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['forward-noise-schedule'] = scene_forward_noise_schedule().write(OUT, 'forward-noise-schedule')
print(json.dumps(dims))
