import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('predictive-coding')
X = ns['X']
energy_gradient = ns['energy_gradient']
precision = ns['precision']
infer = ns['infer']

n_steps = 400
z0 = np.zeros(4)
e_start, _, e0_init, e1_init = energy_gradient(z0)

mid_step = 15
z_mid, _ = infer(steps=mid_step)
e_mid, _, _, _ = energy_gradient(z_mid)

z_end, trace = infer(steps=n_steps)
e_end, _, e0_end, e1_end = energy_gradient(z_end)
exact = np.linalg.solve(precision(), np.r_[ns['A'].T @ X, [0.0, 0.0]])
e_exact, _, _, _ = energy_gradient(exact)

n_e0 = float(np.linalg.norm(e0_end))
n_e1 = float(np.linalg.norm(e1_end))
r_end, s_end = z_end[:2], z_end[2:]
r_mid, s_mid = z_mid[:2], z_mid[2:]

OUT = R / 'public' / 'anim' / 'predictive-coding'


def fmt_pair(v, digits=2):
    a = float(v[0]) + 0.0
    b = float(v[1]) + 0.0
    if abs(a) < 0.5 * 10 ** (-digits):
        a = 0.0
    if abs(b) < 0.5 * 10 ** (-digits):
        b = 0.0
    return f'({a:.{digits}f}, {b:.{digits}f})'


def scene_hierarchy_inference():
    sc = Scene(bi('Predictions down, error corrections up',
                  '向下发预测，向上传误差'), h=256)

    bx, bw, bh = 18, 180, 30
    bcx = bx + bw / 2
    ys_s, ys_r, ys_x = 44, 112, 180

    px0, px1 = 226, 376
    py0, py1 = 190, 56
    elo, ehi = 0.22, 0.66

    def ex(step_idx):
        return px0 + (step_idx / n_steps) * (px1 - px0)

    def ey(val):
        return py0 - ((float(val) - elo) / (ehi - elo)) * (py0 - py1)

    # All rects first so no rect ever covers text
    sc.rect('box-s', bx, ys_s, bw, bh, fill='#172136', stroke=DIM, sw=1.4, rx=6, o=0)
    sc.rect('box-r', bx, ys_r, bw, bh, fill='#172136', stroke=DIM, sw=1.4, rx=6, o=0)
    sc.rect('box-x', bx, ys_x, bw, bh, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)

    # Downward prediction arrows (left) & upward error arrows (right)
    sc.arrow('dn-1', 80, ys_s + bh + 4, 80, ys_r - 4, stroke=PURPLE, width=2.2, o=0)
    sc.arrow('up-1', 136, ys_r - 4, 136, ys_s + bh + 4, stroke=RED, width=2.2, o=0)
    sc.arrow('dn-0', 80, ys_r + bh + 4, 80, ys_x - 4, stroke=PURPLE, width=2.2, o=0)
    sc.arrow('up-0', 136, ys_x - 4, 136, ys_r + bh + 4, stroke=RED, width=2.6, o=0)

    # Right energy plot
    sc.line('ax-x', px0, py0, px1, py0, stroke=DIM, width=1.4, o=0)
    sc.line('ax-y', px0, py1, px0, py0, stroke=DIM, width=1.4, o=0)
    sc.line('exact-ln', px0, ey(e_exact), px1, ey(e_exact), stroke=TEAL, width=1.4, dash='4 3', o=0)

    full_energy = list(trace) + [e_end]
    sample_steps = [int(round(k)) for k in np.linspace(0, n_steps, 26)]
    curve_pts = [(ex(k), ey(full_energy[k])) for k in sample_steps]
    sc.polyline('ecurve', curve_pts, stroke=BLUE, width=2.2, o=0)
    sc.circle('edot', ex(0), ey(e_start), 5.2, fill=YELLOW, o=0)

    # 6 short labels total
    sc.text('t-s', bcx, ys_s + 20, bi('upper s = (0, 0)', '高层 s = (0, 0)'), size=13, fill=WHITE, weight=600, o=0)
    sc.text('t-r', bcx, ys_r + 20, bi('lower r = (0, 0)', '低层 r = (0, 0)'), size=13, fill=WHITE, weight=600, o=0)
    sc.text('t-x', bcx, ys_x + 20,
            bi(f'input x = ({X[0]:.1f}, {X[1]:.1f})', f'观测 x = ({X[0]:.1f}, {X[1]:.1f})'),
            size=13, fill=BLUE, weight=700, o=0)

    sc.text('r-hdr', 301, 32, bi('Total energy', '总能量变化'), size=14, fill=GREY, weight=600, o=0)
    sc.text('r-val', 301, 210, bi(f'energy {e_start:.3f}', f'能量 {e_start:.3f}'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('bot', 200, 240,
            bi(f'errors stay nonzero: {n_e0:.2f} and {n_e1:.2f}',
               f'最优处两层误差仍非零：{n_e0:.2f} 与 {n_e1:.2f}'),
            size=13, fill=RED, weight=600, o=0)

    z_zero = 0

    # Step 1: Observation arrives at bottom while r and s start at (0, 0)
    sc.change(bi(f'Observation ({X[0]:.1f}, {X[1]:.1f}) arrives at the bottom while lower state r and upper state s start at ({z_zero}, {z_zero}).',
                 f'底部收到观测 ({X[0]:.1f}, {X[1]:.1f})，低层 r 与高层 s 起初都为 ({z_zero}, {z_zero})。'), {
        'box-s': {'o': 1}, 't-s': {'o': 1},
        'box-r': {'o': 1}, 't-r': {'o': 1},
        'box-x': {'o': 1, 'stroke': YELLOW}, 't-x': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Zero prediction misses x -> upward error arrow and starting energy 0.625
    sc.change(bi(f'Predicting zero misses the input, sending an upward error signal; mismatch energy starts at {e_start:.3f}.',
                 f'零预测与观测不符，向上送出误差信号；初始总能量为 {e_start:.3f}。'), {
        'box-x': {'stroke': BLUE}, 't-x': {'fill': BLUE},
        'dn-0': {'o': 1},
        'up-0': {'o': 1, 'stroke': YELLOW},
        'ax-x': {'o': 1}, 'ax-y': {'o': 1},
        'r-hdr': {'o': 1},
        'edot': {'o': 1, 'fill': YELLOW},
        'r-val': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Intermediate updates propagate errors up to s and predictions down to r
    sc.change(bi('As r shifts toward the input, it disagrees with s above: downward predictions and upward errors trade.',
                 '低层 r 向观测靠拢后又与高层 s 产生分歧：向下预测与向上误差来回修正。'), {
        'up-0': {'stroke': RED},
        'dn-1': {'o': 1, 'stroke': YELLOW},
        'up-1': {'o': 1, 'stroke': YELLOW},
        'box-r': {'stroke': YELLOW}, 'box-s': {'stroke': YELLOW},
        't-r': {'fill': YELLOW, 'text': bi(f'lower r = {fmt_pair(r_mid)}', f'低层 r = {fmt_pair(r_mid)}')},
        't-s': {'fill': YELLOW, 'text': bi(f'upper s = {fmt_pair(s_mid)}', f'高层 s = {fmt_pair(s_mid)}')},
        'edot': {'cx': ex(mid_step), 'cy': ey(e_mid), 'fill': YELLOW},
        'r-val': {'fill': WHITE, 'text': bi(f'energy {e_mid:.3f}', f'能量 {e_mid:.3f}')},
    })

    # Step 4: After 400 updates, r and s settle on the direct linear-system solution (energy 0.281)
    sc.change(bi(f'After {n_steps} updates, r reaches {fmt_pair(r_end)} and energy settles at {e_end:.3f}, matching the direct equation solve.',
                 f'经 {n_steps} 次更新，低层 r 到 {fmt_pair(r_end)}，总能量停在 {e_end:.3f}，与直接解方程一致。'), {
        'dn-1': {'stroke': PURPLE}, 'up-1': {'stroke': RED},
        'box-r': {'stroke': TEAL}, 'box-s': {'stroke': TEAL},
        't-r': {'fill': TEAL, 'text': bi(f'lower r = {fmt_pair(r_end)}', f'低层 r = {fmt_pair(r_end)}')},
        't-s': {'fill': TEAL, 'text': bi(f'upper s = {fmt_pair(s_end)}', f'高层 s = {fmt_pair(s_end)}')},
        'exact-ln': {'o': 1},
        'ecurve': {'o': 1},
        'edot': {'cx': ex(n_steps), 'cy': ey(e_end), 'fill': YELLOW},
        'r-val': {'fill': YELLOW, 'text': bi(f'{e_start:.3f} → {e_end:.3f} ✓', f'{e_start:.3f} → {e_end:.3f} ✓')},
    })

    # Step 5: Neither prediction error hits zero at the optimum (norms 0.51 and 0.25)
    sc.change(bi(f'Both error arrows remain nonzero ({n_e0:.2f} and {n_e1:.2f}): the best state compromises among competing terms.',
                 f'两层误差最终都不归零（范数 {n_e0:.2f} 与 {n_e1:.2f}）：最优状态是多项约束的折中。'), {
        'edot': {'fill': TEAL},
        'r-val': {'fill': TEAL},
        'up-0': {'stroke': YELLOW},
        'up-1': {'stroke': YELLOW},
        'bot': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi('Predictive coding revises hidden states through downward guesses and upward errors until competing clues balance.',
                 '预测编码靠向下猜想与向上纠错反复修正隐状态，直到上下线索达成平衡。'), {
        'up-0': {'stroke': RED},
        'up-1': {'stroke': RED},
        'bot': {'fill': RED},
    })

    return sc


dims = {'hierarchy-error-inference': scene_hierarchy_inference().write(OUT, 'hierarchy-error-inference')}
print(json.dumps(dims))
