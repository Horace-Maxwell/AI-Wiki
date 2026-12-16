import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('relu')
F = ns['F']
objective = ns['objective']
fit_bias = ns['fit_bias']

relu_path = fit_bias(F(0), 20)
leaky_path = fit_bias(F(1, 4), 20)

r_b0 = relu_path[0]
_, r_l0, r_db0, _ = objective(r_b0, F(0))
r_b20 = relu_path[-1]

l_b0 = leaky_path[0]
_, l_l0, l_db0, _ = objective(l_b0, F(1, 4))
l_b1 = leaky_path[1]
first_pos = next(s for s, b in enumerate(leaky_path) if b > 0)
b_pos = leaky_path[first_pos]
hit_one = next(s for s, b in enumerate(leaky_path) if b == 1)
_, l_hit, _, _ = objective(leaky_path[hit_one], F(1, 4))

# Slope-only PReLU step at fixed b = -1
alpha0 = F(1, 4)
v0, loss0, db0, da0 = objective(F(-1), alpha0)
rate = F(1, 4)
new_alpha = alpha0 - rate * da0
v1, loss1, db1, da1 = objective(F(-1), new_alpha)


def fmt_frac(fr):
    if fr.denominator == 1:
        s = str(fr.numerator)
    else:
        s = f'{fr.numerator}/{fr.denominator}'
    return s.replace('-', '−')


OUT = R / 'public' / 'anim' / 'relu'
dims = {}


def scene_relu_vs_leaky():
    sc = Scene(bi('Why a flat negative side freezes updates',
                  '负半边完全躺平时，更新为什么会卡住'), h=320)

    # Legend
    sc.line('lg1-l', 16, 36, 34, 36, color=RED, sw=2.4, o=0)
    sc.text('lg1-t', 40, 40, bi('flat left (0)', '左侧平直 (0)'), size=13, color=RED, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 152, 36, 170, 36, color=TEAL, sw=2.4, o=0)
    sc.text('lg2-t', 176, 40, bi('tilted left (1/4)', '左侧微斜 (1/4)'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=170, h=124,
              xlim=(-0.45, 6.2), ylim=(-1.2, 1.25),
              xticks=[0, 2, 4, 6], yticks=[-1, 0, 1],
              xlabel=bi('step', '步数'), ylabel=bi('bias b', '偏置 b'), shown=False)

    sc.line('b0-line', ax.X(-0.45), ax.Y(0.0), ax.X(6.2), ax.Y(0.0), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.line('b1-line', ax.X(-0.45), ax.Y(1.0), ax.X(6.2), ax.Y(1.0), color=GREY, sw=1.0, dash='4 3', o=0)

    r_xs = [float(s) for s in range(7)]
    r_ys = [float(b) for b in relu_path[:7]]
    sc.polyline('relu-c', ax.pts(r_xs, r_ys), color=RED, sw=2.4, o=0)
    sc.circle('relu-d0', ax.X(0.0), ax.Y(float(r_b0)), 4.5, fill=RED, stroke=WHITE, sw=1.0, o=0)
    sc.circle('relu-d6', ax.X(6.0), ax.Y(float(r_b20)), 4.5, fill=RED, stroke=WHITE, sw=1.0, o=0)

    # Split leaky path: step 0->1 revealed in S2; steps 1->6 revealed in S3
    l1_xs = [0.0, 1.0]
    l1_ys = [float(leaky_path[0]), float(leaky_path[1])]
    l2_xs = [float(s) for s in range(1, 7)]
    l2_ys = [float(b) for b in leaky_path[1:7]]
    sc.polyline('leaky-c1', ax.pts(l1_xs, l1_ys), color=TEAL, sw=2.4, o=0)
    sc.polyline('leaky-c2', ax.pts(l2_xs, l2_ys), color=TEAL, sw=2.4, o=0)
    sc.circle('leaky-d1', ax.X(1.0), ax.Y(float(l_b1)), 4.5, fill=TEAL, stroke=WHITE, sw=1.0, o=0)
    sc.circle('leaky-d4', ax.X(float(first_pos)), ax.Y(float(b_pos)), 4.8, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('leaky-d5', ax.X(float(hit_one)), ax.Y(1.0), 4.8, fill=TEAL, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 226, 56, 166, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 309, 74, bi('start b=−1, goal 1', '起点 b=−1，目标 1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 309, 100, bi(f'flat: pull {fmt_frac(r_db0)}, err {fmt_frac(r_l0)}', f'平直: 推力 {fmt_frac(r_db0)}，误差 {fmt_frac(r_l0)}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 309, 126, bi(f'tilted pull = {fmt_frac(l_db0)}', f'微斜推力 = {fmt_frac(l_db0)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 309, 146, bi(f'step 1: b = {fmt_frac(l_b1)}', f'第 1 步: b = {fmt_frac(l_b1)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 309, 172, bi(f'step {first_pos}: b > 0', f'第 {first_pos} 步: b > 0'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 309, 194, bi(f'step {hit_one}: b=1, err {fmt_frac(l_hit)}', f'第 {hit_one} 步: b=1，误差 {fmt_frac(l_hit)}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('A nonzero left tilt lets b climb past zero here',
               '在此例中，左侧留一点斜率能让 b 爬过零点'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: ReLU stays stuck at b = -1
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'b0-line': {'o': 1}, 'b1-line': {'o': 1},
        'relu-c': {'o': 1, 'stroke': YELLOW},
        'relu-d0': {'o': 1, 'fill': YELLOW}, 'relu-d6': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up unit aiming for one from bias b = {fmt_frac(r_b0)}, ReLU is flat on negatives (slope 0): feedback is {fmt_frac(r_db0)}, stuck at error {fmt_frac(r_l0)}.',
                 f'在这个目标为一、从 b = {fmt_frac(r_b0)} 出发的虚构单元里，ReLU 负侧平直（斜率 0），反馈为 {fmt_frac(r_db0)}，一直卡在误差 {fmt_frac(r_l0)}。'), s1)

    # Step 2: Leaky ReLU starts moving (only up to step 1)
    sc.change(bi(f'Giving the negative side a 1/4 tilt (leaky ReLU) sends feedback {fmt_frac(l_db0)} (error {fmt_frac(l_l0)}), nudging b up to {fmt_frac(l_b1)} on the first step.',
                 f'把负侧改成 1/4 微斜后，反馈变为 {fmt_frac(l_db0)}（初始误差 {fmt_frac(l_l0)}），第一步就把 b 推高到 {fmt_frac(l_b1)}。'), {
        'relu-c': {'stroke': RED}, 'relu-d0': {'fill': RED}, 'relu-d6': {'fill': RED},
        'r1': {'fill': RED},
        'leaky-c1': {'o': 1, 'stroke': YELLOW}, 'leaky-d1': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Crosses zero at step 4 and reaches b = 1 at step 5
    sc.change(bi(f'Keep stepping: b climbs above zero on step {first_pos} and lands right on goal 1 with error {fmt_frac(l_hit)} on step {hit_one}.',
                 f'继续走下去：偏置 b 在第 {first_pos} 步越过零点，第 {hit_one} 步到达目标 1，误差降为 {fmt_frac(l_hit)}。'), {
        'leaky-c1': {'stroke': TEAL}, 'leaky-d1': {'fill': TEAL},
        'r2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'leaky-c2': {'o': 1, 'stroke': YELLOW},
        'leaky-d4': {'o': 1, 'fill': YELLOW}, 'leaky-d5': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway & corner caveat
    sc.change(bi('The slope jumps at b = 0, so the usual smooth-curve guarantee misses that corner; we check directly that each step lowers the error.',
                 '斜率在 b = 0 处突然变化，平滑曲线常用的下降保证管不到这个折角，所以逐步直接核对误差确实在下降。'), {
        'leaky-c2': {'stroke': TEAL},
        'leaky-d4': {'fill': PURPLE}, 'leaky-d5': {'fill': TEAL},
        'r4': {'fill': PURPLE}, 'r5': {'fill': TEAL},
        'b0-line': {'stroke': YELLOW, 'sw': 2.0},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_slope_only_prelu():
    sc = Scene(bi('Learning the left tilt while bias stays at −1',
                  '偏置锁在 −1 不动，只调左侧斜率会怎样'), h=320)

    # Legend
    sc.line('lg1-l', 16, 36, 34, 36, color=BLUE, sw=2.4, o=0)
    sc.text('lg1-t', 40, 40, bi('tilt 1/4', '斜率 1/4'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 120, 36, 138, 36, color=PURPLE, sw=2.4, o=0)
    sc.text('lg2-t', 144, 40, bi(f'tilt {fmt_frac(new_alpha)}', f'斜率 {fmt_frac(new_alpha)}'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=170, h=124,
              xlim=(-1.5, 1.5), ylim=(-0.45, 1.5),
              xticks=[-1, 0, 1], yticks=[0, 0.5, 1],
              xlabel=bi('input z', '输入 z'), ylabel=bi('output', '输出'), shown=False)

    sc.line('z0-h', ax.X(-1.5), ax.Y(0.0), ax.X(1.5), ax.Y(0.0), color=DIM, sw=1.0, dash='3 3', o=0)
    sc.line('bm1-v', ax.X(-1.0), ax.Y(-0.45), ax.X(-1.0), ax.Y(1.5), color=RED, sw=1.3, dash='4 3', o=0)

    xs_neg = [-1.5, 0.0]
    xs_pos = [0.0, 1.5]
    c0_pts = ax.pts(xs_neg + xs_pos[1:], [float(alpha0) * x for x in xs_neg] + xs_pos[1:])
    c1_pts = ax.pts(xs_neg + xs_pos[1:], [float(new_alpha) * x for x in xs_neg] + xs_pos[1:])
    sc.polyline('c0', c0_pts, color=BLUE, sw=2.3, o=0)
    sc.polyline('c1', c1_pts, color=PURPLE, sw=2.3, o=0)

    sc.circle('d0', ax.X(-1.0), ax.Y(float(v0)), 4.8, fill=BLUE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('d1', ax.X(-1.0), ax.Y(float(v1)), 4.8, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 226, 56, 166, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 309, 74, bi('Locked b = −1', '固定偏置 b = −1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 309, 98, bi(f'tilt {fmt_frac(alpha0)} → out {fmt_frac(v0)}', f'斜率 {fmt_frac(alpha0)} → 输出 {fmt_frac(v0)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 309, 118, bi(f'err {fmt_frac(loss0)}, pull {fmt_frac(da0)}', f'误差 {fmt_frac(loss0)}，推力 {fmt_frac(da0)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 309, 144, bi(f'step {fmt_frac(rate)} → tilt {fmt_frac(new_alpha)}', f'步长 {fmt_frac(rate)} → 斜率 {fmt_frac(new_alpha)}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 309, 170, bi(f'out {fmt_frac(v1)}, err {fmt_frac(loss1)}', f'输出 {fmt_frac(v1)}，误差 {fmt_frac(loss1)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 309, 196, bi('b stays −1 (< 0)', 'b 仍停在 −1 (< 0)'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Tilting the left side cuts error without crossing 0',
               '只调左侧斜率也能降误差，但输入仍留在负半边'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial state at b = -1, alpha = 1/4
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'z0-h': {'o': 1}, 'bm1-v': {'o': 1},
        'c0': {'o': 1, 'stroke': YELLOW}, 'd0': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Lock b = −1 and let the left tilt learn instead. At tilt {fmt_frac(alpha0)}, output is {fmt_frac(v0)} and error is {fmt_frac(loss0)} (highlighted).',
                 f'把 b = −1 锁住，改让左侧斜率自己学习：斜率为 {fmt_frac(alpha0)} 时，输出是 {fmt_frac(v0)}，误差为 {fmt_frac(loss0)}。'), s1)

    # Step 2: Slope-only PReLU update
    sc.change(bi(f'With tilt pull {fmt_frac(da0)} and step size {fmt_frac(rate)}, one update flips the left tilt from {fmt_frac(alpha0)} to {fmt_frac(new_alpha)}, swinging the left arm upward.',
                 f'按推力 {fmt_frac(da0)} 与步长 {fmt_frac(rate)} 更新一次，左侧斜率从 {fmt_frac(alpha0)} 翻为 {fmt_frac(new_alpha)}，左半支向上翘起。'), {
        'c0': {'stroke': BLUE}, 'd0': {'fill': BLUE},
        'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'c1': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Output and loss improve
    sc.change(bi(f'At z = −1, that flipped arm lifts output to {fmt_frac(v1)} and cuts error from {fmt_frac(loss0)} down to {fmt_frac(loss1)}.',
                 f'在 z = −1 处，翻起的左半支把输出抬到 {fmt_frac(v1)}，误差也从 {fmt_frac(loss0)} 降到 {fmt_frac(loss1)}。'), {
        'c1': {'stroke': PURPLE}, 'r3': {'fill': PURPLE},
        'd1': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Preactivation remains negative
    sc.change(bi('Notice b stays at −1 (below 0): adjusting the left tilt cuts error on the negative side without moving the unit onto the positive side.',
                 '注意 b 仍停在 −1（小于 0）：只调左斜率是在负半边降误差，并没有把单元推回正半边。'), {
        'd1': {'fill': PURPLE}, 'r4': {'fill': TEAL},
        'bm1-v': {'stroke': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('relu-stuck-vs-leaky-escape', scene_relu_vs_leaky),
                 ('slope-only-prelu-vs-bias-update', scene_slope_only_prelu)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
