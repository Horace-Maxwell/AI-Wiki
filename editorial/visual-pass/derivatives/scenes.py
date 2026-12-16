import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('derivatives')
f = ns['f']
central_difference = ns['central_difference']

x0 = 4.0
y0 = f(x0)                                  # 3.0
h1, h2, h3 = 0.1, 0.01, 0.001
s1 = (f(x0 + h1) - y0) / h1                 # 2.1
s2 = (f(x0 + h2) - y0) / h2                 # 2.01
s3 = (f(x0 + h3) - y0) / h3                 # 2.001
cd_ok = central_difference(f, x0, 1e-5)     # 2.0
y_lin = y0 + 2.0 * h1                       # 3.2
y_ex = f(x0 + h1)                           # 3.21
err_lin = y_ex - y_lin                      # 0.01

cd_abs = central_difference(abs, 0, 0.001)  # 0.0
cd_tiny = central_difference(f, 4.0, 1e-20) # 0.0

OUT = R / 'public' / 'anim' / 'derivatives'
dims = {}


def scene_secant_to_tangent():
    sc = Scene(bi('Two-point slopes shrink to tangent slope 2', '两点割线斜率随步长缩小逼近切线斜率 2'), h=308)

    # Wider plot around x=4 so secants and tangent are clearly separated
    ax = Axes(sc, 'ax', x=48, y=54, w=176, h=192,
              xlim=(3.94, 4.12), ylim=(2.88, 3.26),
              xticks=[3.95, 4.0, 4.05, 4.1], yticks=[2.9, 3.0, 3.1, 3.2],
              xlabel='x', ylabel='f(x)', shown=False)

    xs = [3.94 + i * 0.18 / 45 for i in range(46)]
    sc.polyline('curve', ax.pts(xs, [f(v) for v in xs]), color=BLUE, sw=2.4, o=0)

    # Tangent line at x=4: y = 3 + 2(x - 4)
    sc.line('tan', ax.X(3.95), ax.Y(3.0 + 2 * (-0.05)), ax.X(4.11), ax.Y(3.0 + 2 * 0.11),
            color=YELLOW, sw=2.2, dash='5 3', o=0)

    # Secant line from (4, 3) to (4 + h, f(4 + h))
    sc.line('sec', ax.X(x0), ax.Y(y0), ax.X(x0 + h1), ax.Y(y_ex), color=YELLOW, sw=2.6, o=0)
    sc.circle('p0', ax.X(x0), ax.Y(y0), 4.5, fill=WHITE, o=0)
    sc.circle('p1', ax.X(x0 + h1), ax.Y(y_ex), 4.5, fill=YELLOW, o=0)
    sc.circle('plin', ax.X(x0 + h1), ax.Y(y_lin), 4.2, fill=TEAL, o=0)

    # Right readout card (top) + magnified zoom inset at x=4.1 (bottom)
    sc.rect('card', 238, 54, 148, 128, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 74, 'f(x) = (x−3)²+2', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 98, f'h = {h1:g} → {s1:.2f}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('r2', 312, 120, f'h = {h2:g} → {s2:.2f}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('r3', 312, 142, f'h = {h3:g} → {s3:.3f}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('r4', 312, 168, f"f'(4) = {cd_ok:.0f}", size=14, color=TEAL, weight=700, o=0)

    # Magnified inset at x = 4.1 showing 3.21 vs 3.20 with a red bracket for 0.01
    sc.rect('zoom', 238, 192, 148, 86, fill='#172136', stroke=RED, sw=1.3, rx=8, o=0)
    sc.text('zh', 312, 210, bi('Zoom at x = 4.1', '放大 x = 4.1 处'), size=13, color=GREY, weight=700, o=0)
    sc.circle('z-ex', 258, 228, 4.0, fill=BLUE, o=0)
    sc.text('zt-ex', 268, 232, f'{y_ex:.2f}', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.circle('z-ln', 258, 260, 4.0, fill=TEAL, o=0)
    sc.text('zt-ln', 268, 264, f'{y_lin:.1f}', size=13, color=TEAL, weight=700, anchor='start', o=0)
    # Red bracket showing 0.01 error
    sc.polyline('z-br', [(314, 228), (322, 228), (322, 260), (314, 260)], color=RED, sw=2.2, o=0)
    sc.text('zt-er', 328, 248, f'{err_lin:.2f}', size=13, color=RED, weight=700, anchor='start', o=0)

    # Step 1: h = 0.1 -> forward difference 2.1
    s1_d = ax.show(1)
    s1_d.update({
        'curve': {'o': 1}, 'tan': {'o': 1, 'stroke': TEAL},
        'p0': {'o': 1}, 'p1': {'o': 1, 'fill': YELLOW}, 'sec': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On our made-up cost curve at x = 4, a step of h = {h1:g} reaches {y_ex:.2f}, so the line through both points has slope {s1:.1f} (dashed: tangent).',
                 f'在虚构代价曲线的 x = 4 处，向右迈出步长 h = {h1:g} 升至 {y_ex:.2f}，过两点的直线（割线）斜率为 {s1:.1f}（虚线为切线）。'), s1_d)

    # Step 2: h = 0.01 -> 2.01
    sc.change(bi(f'Shrinking the step to h = {h2:g} pulls the second point closer, and the two-point slope drops to {s2:.2f}.',
                 f'把步长缩小到 h = {h2:g}，第二个点向起点靠拢，两点割线斜率随之降为 {s2:.2f}。'), {
        'r1': {'fill': GREY}, 'r2': {'o': 1, 'fill': YELLOW},
        'sec': {'x2': ax.X(x0 + h2), 'y2': ax.Y(f(x0 + h2)), 'stroke': YELLOW},
        'p1': {'cx': ax.X(x0 + h2), 'cy': ax.Y(f(x0 + h2)), 'fill': YELLOW},
    })

    # Step 3: h = 0.001 -> 2.001, tangent slope = 2
    sc.change(bi(f'At h = {h3:g} the slope is {s3:.3f}; as h approaches zero, it settles at local derivative f\'(4) = {cd_ok:.0f} (the tangent slope).',
                 f'到 h = {h3:g} 时斜率为 {s3:.3f}；当步长趋近于零，它收敛到局部导数（即切线斜率）f\'(4) = {cd_ok:.0f}。'), {
        'r2': {'fill': GREY}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
        'sec': {'o': 0}, 'p1': {'o': 0}, 'tan': {'stroke': YELLOW},
    })

    # Step 4: Local linear approximation at h = 0.1 gives 3.2 vs exact 3.21 (error 0.01)
    sc.change(bi(f'At x = 4.1, that tangent line predicts {y_lin:.1f} versus exact {y_ex:.2f}, leaving remainder h² = {err_lin:.2f}; move x and the slope changes.',
                 f'在 x = 4.1 处，切线线性近似预测 {y_lin:.1f}，真实值为 {y_ex:.2f}，余项 h² = {err_lin:.2f}；换一个点斜率还需重算。'), {
        'r3': {'fill': GREY}, 'r4': {'fill': TEAL}, 'tan': {'stroke': TEAL},
        'p1': {'o': 1, 'cx': ax.X(x0 + h1), 'cy': ax.Y(y_ex), 'fill': BLUE},
        'plin': {'o': 1}, 'card': {'stroke': TEAL},
        'zoom': {'o': 1}, 'zh': {'o': 1},
        'z-ex': {'o': 1}, 'zt-ex': {'o': 1},
        'z-ln': {'o': 1}, 'zt-ln': {'o': 1},
        'z-br': {'o': 1}, 'zt-er': {'o': 1},
    })

    return sc


def scene_central_diff_traps():
    sc = Scene(bi('Two traps in central differences', '中心差分的两个常见数值陷阱'), h=308)

    # Left: |x| at 0 (equal=True)
    axL = Axes(sc, 'axL', x=36, y=58, w=128, h=128,
               xlim=(-1.2, 1.2), ylim=(-0.3, 1.4),
               xticks=[-1, 0, 1], yticks=[0, 1],
               xlabel='x', ylabel='|x|', equal=True, shown=False)
    sc.text('hl', 100, 44, bi('Trap 1: corner at 0', '陷阱 1：0 点尖角'), size=13, color=YELLOW, weight=700, o=0)
    sc.polyline('abs-c', [(axL.X(-1.1), axL.Y(1.1)), (axL.X(0.0), axL.Y(0.0)), (axL.X(1.1), axL.Y(1.1))],
                color=BLUE, sw=2.5, o=0)
    sc.line('sym-s', axL.X(-0.7), axL.Y(0.7), axL.X(0.7), axL.Y(0.7), color=YELLOW, sw=2.4, dash='4 3', o=0)
    sc.circle('dl', axL.X(-0.7), axL.Y(0.7), 4.2, fill=YELLOW, o=0)
    sc.circle('dr', axL.X(0.7), axL.Y(0.7), 4.2, fill=YELLOW, o=0)
    sc.text('lsym', axL.X(0.0), axL.Y(0.95), f'→ {cd_abs:g}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('lh', 106, 232, bi('h = 0.001 (not to scale)', 'h = 0.001（未按比例）'),
            size=13, color=GREY, weight=600, o=0)

    # Right card: Trap 2 rounding at h = 1e-20
    sc.rect('rcard', 206, 62, 174, 132, fill='#172136', stroke=YELLOW, sw=1.3, rx=8, o=0)
    sc.text('hr', 293, 44, bi('Trap 2: step too tiny', '陷阱 2：步长过小'), size=13, color=YELLOW, weight=700, o=0)
    sc.text('t1', 293, 94, 'h = 10⁻²⁰', size=14, color=YELLOW, weight=700, o=0)
    sc.text('t2', 293, 126, '4.0 + 10⁻²⁰ → 4.0', size=13, color=RED, weight=700, o=0)
    sc.text('t3', 293, 162, bi(f'gives {cd_tiny:g} (true {cd_ok:.0f})', f'算得 {cd_tiny:g}（真值 {cd_ok:.0f}）'),
            size=13, color=RED, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 12, 250, 376, 34, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('bar-t', 200, 250 + 17 + 5,
            bi('Numerical checks help test slopes, not prove them',
               '数值差分只能辅助检查斜率，不能替代数学证明'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: |x| has kink at 0 (left slope -1, right slope +1)
    s1 = axL.show(1)
    s1.update({'hl': {'o': 1, 'fill': YELLOW}, 'abs-c': {'o': 1, 'stroke': YELLOW}})
    sc.change(bi('At x = 0, the V-shaped curve |x| has slope −1 on the left and +1 on the right, so no single two-sided derivative exists.',
                 '在 x = 0 处，V 形折线 |x| 左侧斜率为 −1、右侧为 +1，左右不一致，双侧导数不存在。'), s1)

    # Step 2: Symmetric central difference cancels to 0
    sc.change(bi(f'Yet reading the slope from points at +0.001 and −0.001 around 0 cancels both sides and returns {cd_abs:g}, hiding the sharp corner.',
                 f'但取 0 左右各 0.001 处的两个点来算斜率，升降相互抵消，返回 {cd_abs:g}，掩盖了尖角。'), {
        'abs-c': {'stroke': BLUE},
        'sym-s': {'o': 1, 'stroke': YELLOW},
        'dl': {'o': 1, 'fill': YELLOW}, 'dr': {'o': 1, 'fill': YELLOW},
        'lsym': {'o': 1, 'fill': YELLOW}, 'lh': {'o': 1},
    })

    # Step 3: Tiny step h = 1e-20 rounds away in float64 -> false 0
    sc.change(bi(f'On smooth f at x = 4, tiny step h = 10⁻²⁰ vanishes in floating-point rounding, returning {cd_tiny:g} instead of the true slope {cd_ok:.0f}.',
                 f'在光滑函数 f 的 x = 4 处，极小步长 h = 10⁻²⁰ 被浮点舍入吞没，错算成 {cd_tiny:g} 而非真实斜率 {cd_ok:.0f}。'), {
        'hl': {'fill': RED}, 'sym-s': {'stroke': RED}, 'dl': {'fill': RED}, 'dr': {'fill': RED}, 'lsym': {'fill': RED},
        'hr': {'o': 1, 'fill': YELLOW}, 'rcard': {'o': 1, 'stroke': YELLOW},
        't1': {'o': 1, 'fill': YELLOW}, 't2': {'o': 1}, 't3': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('Both traps give a false 0 for different reasons, so a numerical check can support a slope but never prove it.',
                 '两种陷阱出于不同原因，都会给出假的 0，所以数值检查只能辅助判断斜率，不能证明它。'), {
        'hr': {'fill': RED}, 'rcard': {'stroke': RED}, 't1': {'fill': GREY},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('secant-to-tangent', scene_secant_to_tangent), ('central-diff-traps', scene_central_diff_traps)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
