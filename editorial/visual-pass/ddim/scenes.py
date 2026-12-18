import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ddim')
mu = float(ns['MU'])
target_var = float(ns['VAR'])
target_sd = math.sqrt(target_var)

step_counts = [1, 4, 16, 256]
vars_map = {n: float(ns['moments'](n, 0.0)[1]) for n in step_counts}
sds_map = {n: math.sqrt(vars_map[n]) for n in step_counts}

OUT = R / 'public' / 'anim' / 'ddim'
dims = {}


def scene_steps_and_variance_collapse():
    sc = Scene(bi('Why bigger DDIM jumps lose output spread',
                  '为什么大步跳越会压缩 DDIM 输出方差'), h=290)

    # Top panel: 1D spread centered at mu=0.7 (range 0.0 to 1.4)
    sc.text('h-spread', 20, 26, bi('Output spread around mean 0.7 (±1 SD)',
                                   '均值 0.7 附近的输出范围（±1 标准差）'),
            size=13, color=GREY, anchor='start', weight=600, o=0)

    # Number line from x=36 (val=0.0) to x=364 (val=1.4)
    x0, x1 = 36, 364
    def Xv(v):
        return x0 + (v - 0.0) / 1.4 * (x1 - x0)

    cx = Xv(mu)
    sc.line('axis', x0, 88, x1, 88, color=GREY, sw=1.5, o=0)
    sc.line('mid', cx, 42, cx, 94, color=GREY, sw=1.2, dash='3 3', o=0)
    sc.text('t-lo', Xv(0.1), 106, '0.1', size=13, color=GREY, o=0)
    sc.text('t-mu', cx, 106, f'{mu:.1f}', size=13, color=WHITE, weight=700, o=0)
    sc.text('t-hi', Xv(1.3), 106, '1.3', size=13, color=GREY, o=0)

    # Target spread outline (mu - target_sd to mu + target_sd)
    tx_l, tx_r = Xv(mu - target_sd), Xv(mu + target_sd)
    sc.rect('tgt-band', tx_l, 48, tx_r - tx_l, 32, fill='#143330', fill_opacity=0.5,
            stroke=TEAL, sw=1.8, dash='4 3', rx=5, o=0)

    # Animated current spread bar (starts tiny at 1 step)
    def band_geom(sd):
        xl = Xv(mu - sd)
        xr = Xv(mu + sd)
        w = max(6.0, xr - xl)
        return cx - w / 2, w

    bx1, bw1 = band_geom(sds_map[1])
    sc.rect('cur-band', bx1, 52, bw1, 24, fill=YELLOW, rx=4, o=0)

    # Middle panel: Variance bar meter (0 to 0.36)
    sc.text('h-var', 20, 140, bi('Output variance vs. target', '输出方差对比目标值'),
            size=13, color=GREY, anchor='start', weight=600, o=0)
    mx, mw = 20, 270
    sc.rect('var-bg', mx, 152, mw, 26, fill='#172136', stroke=DIM, sw=1.3, rx=5, o=0)
    sc.line('var-tgt', mx + mw, 146, mx + mw, 184, color=TEAL, sw=2.0, dash='3 2', o=0)
    sc.text('var-tgt-lbl', mx + mw, 200, bi(f'target {target_var:.2f}', f'目标 {target_var:.2f}'),
            size=13, color=TEAL, anchor='end', weight=700, o=0)

    def var_w(v):
        return max(4.0, mw * (v / target_var))

    sc.rect('var-bar', mx, 152, var_w(vars_map[1]), 26, fill=YELLOW, rx=5, o=0)
    sc.text('step-lbl', 20, 200, bi('1 step (η = 0)', '1 步（η = 0）'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)
    sc.text('var-val', 302, 170, f'{vars_map[1]:.6f}', size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 232, 368, 42, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 232 + 21 + 5,
            bi('More steps recover spread, yet stay approximate',
               '增加步数可恢复方差，但有限步仍只是近似'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Target distribution
    sc.change(bi(f'In this synthetic Gaussian example, the target data has mean {mu:.1f} and variance {target_var:.2f}.',
                 f'在这个合成高斯例子里，目标数据的均值为 {mu:.1f}，方差为 {target_var:.2f}。'), {
        'h-spread': {'o': 1}, 'axis': {'o': 1}, 'mid': {'o': 1},
        't-lo': {'o': 1}, 't-mu': {'o': 1}, 't-hi': {'o': 1},
        'tgt-band': {'o': 1, 'stroke': YELLOW},
        'h-var': {'o': 1}, 'var-bg': {'o': 1},
        'var-tgt': {'o': 1, 'stroke': YELLOW}, 'var-tgt-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: 1 step collapses variance to 0.0009
    sc.change(bi(f'A single jump collapses almost all spread: variance drops to {vars_map[1]:.6f}, even with an exact denoiser.',
                 f'单步大跳跃几乎压缩掉全部方差：即使去噪器精确，输出方差也只剩 {vars_map[1]:.6f}。'), {
        'tgt-band': {'stroke': TEAL}, 'var-tgt': {'stroke': TEAL}, 'var-tgt-lbl': {'fill': TEAL},
        'cur-band': {'o': 1, 'fill': YELLOW},
        'var-bar': {'o': 1, 'fill': YELLOW},
        'step-lbl': {'o': 1, 'fill': YELLOW},
        'var-val': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 4 steps -> 0.044
    bx4, bw4 = band_geom(sds_map[4])
    sc.change(bi(f'Splitting the path into 4 smaller steps widens the output variance to {vars_map[4]:.4f}.',
                 f'把路径拆成 4 个较小步骤后，输出方差扩大到 {vars_map[4]:.4f}。'), {
        'cur-band': {'x': bx4, 'width': bw4, 'fill': YELLOW},
        'var-bar': {'width': var_w(vars_map[4]), 'fill': YELLOW},
        'step-lbl': {'text': bi('4 steps (η = 0)', '4 步（η = 0）'), 'fill': YELLOW},
        'var-val': {'text': f'{vars_map[4]:.4f}', 'fill': YELLOW},
    })

    # Step 4: 16 steps -> 0.165
    bx16, bw16 = band_geom(sds_map[16])
    sc.change(bi(f'Using 16 steps expands the spread further, bringing output variance up to {vars_map[16]:.3f}.',
                 f'增至 16 步时输出范围进一步张开，方差升至 {vars_map[16]:.3f}。'), {
        'cur-band': {'x': bx16, 'width': bw16, 'fill': YELLOW},
        'var-bar': {'width': var_w(vars_map[16]), 'fill': YELLOW},
        'step-lbl': {'text': bi('16 steps (η = 0)', '16 步（η = 0）'), 'fill': YELLOW},
        'var-val': {'text': f'{vars_map[16]:.3f}', 'fill': YELLOW},
    })

    # Step 5: 256 steps -> 0.331
    bx256, bw256 = band_geom(sds_map[256])
    sc.change(bi(f'At 256 steps, variance reaches {vars_map[256]:.3f}—close to {target_var:.2f}, yet still not exact.',
                 f'到 256 步时方差达到 {vars_map[256]:.3f}，已接近 {target_var:.2f}，但仍不精确。'), {
        'cur-band': {'x': bx256, 'width': bw256, 'fill': YELLOW},
        'var-bar': {'width': var_w(vars_map[256]), 'fill': YELLOW},
        'step-lbl': {'text': bi('256 steps (η = 0)', '256 步（η = 0）'), 'fill': YELLOW},
        'var-val': {'text': f'{vars_map[256]:.3f}', 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi('In this small example, large jumps lose conditional spread; smaller steps reduce step error without removing it.',
                 '在这个小例子里，大步跳越会丢掉条件不确定性；更小的步长能减轻误差，但无法完全消除。'), {
        'cur-band': {'fill': BLUE},
        'var-bar': {'fill': BLUE},
        'step-lbl': {'fill': BLUE},
        'var-val': {'fill': WHITE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['steps-and-variance-collapse'] = scene_steps_and_variance_collapse().write(OUT, 'steps-and-variance-collapse')
print(json.dumps(dims))
