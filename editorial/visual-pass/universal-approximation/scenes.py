import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('universal-approximation')
interpolate_square = ns['interpolate_square']
audit = ns['audit']

err1, bnd1 = audit(1)  # 1/4
err2, bnd2 = audit(2)  # 1/16
err4, bnd4 = audit(4)  # 1/64
err5, bnd5 = audit(5)  # 1/100
err8, bnd8 = audit(8)  # 1/256
m_strict = next(m for m in range(1, 20) if audit(m)[0] < F(1, 100))  # 6
slope_jump_2 = (interpolate_square(F(1), 2) - 2 * interpolate_square(F(1, 2), 2) + interpolate_square(F(0), 2)) / F(1, 2)

x_chk = F(3, 8)
pred_chk = interpolate_square(x_chk, 4)   # 5/32
truth_chk = x_chk * x_chk                 # 9/64
err_chk = pred_chk - truth_chk            # 1/64

OUT = R / 'public' / 'anim' / 'universal-approximation'
dims = {}


def scene_relu_chords_approximate_square():
    sc = Scene(bi('ReLU chords approximate f(x) = x² on [0, 1]',
                  'ReLU 弦线折线逼近 [0, 1] 上的 f(x) = x²'), h=320)

    # Legend including x^2 curve
    sc.line('lg0-l', 18, 36, 36, 36, color=WHITE, sw=2.4, o=0)
    sc.text('lg0-t', 42, 40, 'f(x)=x²', size=13, color=WHITE, weight=700, anchor='start', o=0)
    sc.line('lg1-l', 102, 36, 120, 36, color=RED, sw=2.1, dash='4 3', o=0)
    sc.text('lg1-t', 126, 40, 'm=1', size=13, color=RED, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 166, 36, 184, 36, color=BLUE, sw=2.2, o=0)
    sc.text('lg2-t', 190, 40, 'm=2', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg3-l', 230, 36, 248, 36, color=TEAL, sw=2.3, o=0)
    sc.text('lg3-t', 254, 40, 'm=4', size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=44, y=70, w=174, h=124,
              xlim=(0.0, 1.0), ylim=(0.0, 1.05),
              xticks=[0, 0.5, 1], yticks=[0, 0.5, 1],
              xlabel='x', ylabel=bi('value', '函数值'), shown=False)

    xs_s = [F(k, 40) for k in range(41)]
    sc.polyline('f-sq', ax.pts([float(x) for x in xs_s], [float(x * x) for x in xs_s]),
                color=WHITE, sw=2.4, o=0)

    g1_pts = [(float(x), float(interpolate_square(x, 1))) for x in (F(0), F(1))]
    g2_pts = [(float(x), float(interpolate_square(x, 2))) for x in (F(0), F(1, 2), F(1))]
    g4_pts = [(float(x), float(interpolate_square(x, 4))) for x in (F(0), F(1, 4), F(1, 2), F(3, 4), F(1))]

    sc.polyline('g1', ax.pts([p[0] for p in g1_pts], [p[1] for p in g1_pts]), color=RED, sw=2.1, dash='4 3', o=0)
    sc.polyline('g2', ax.pts([p[0] for p in g2_pts], [p[1] for p in g2_pts]), color=BLUE, sw=2.2, o=0)
    sc.polyline('g4', ax.pts([p[0] for p in g4_pts], [p[1] for p in g4_pts]), color=TEAL, sw=2.3, o=0)

    sc.line('gap1', ax.X(0.5), ax.Y(0.25), ax.X(0.5), ax.Y(0.5), color=YELLOW, sw=2.4, o=0)
    sc.circle('p-chk', ax.X(float(x_chk)), ax.Y(float(pred_chk)), 4.5, fill=TEAL, stroke=WHITE, sw=1.0, o=0)

    # Right summary card (r5 revealed in step 4)
    sc.rect('card', 228, 56, 166, 160, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 74, bi('Exact chord error', '精确弦线误差'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 100, bi(f'm=1 max err: {err1}', f'm=1 最大误差: {err1}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 311, 124, bi(f'm=2 max err: {err2}', f'm=2 最大误差: {err2}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 311, 150, bi(f'm=4 max err: {err4}', f'm=4 最大误差: {err4}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 311, 172, f'x={x_chk}: {pred_chk} vs {truth_chk}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 311, 196, bi('For x² only, not general', '仅针对 x²，非一般定理'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar (removed added "中点达到" in ZH)
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('1/(4m²) is for x²; existence ≠ general size bound',
               'x² 的 1/(4m²) 界；存在定理不给通用规模界'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: f(x) = x^2 and m = 1 chord
    s1 = ax.show(1)
    s1.update({
        'lg0-l': {'o': 1}, 'lg0-t': {'o': 1}, 'lg1-l': {'o': 1}, 'lg1-t': {'o': 1},
        'lg2-l': {'o': 1}, 'lg2-t': {'o': 1}, 'lg3-l': {'o': 1}, 'lg3-t': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'f-sq': {'o': 1},
        'g1': {'o': 1, 'stroke': YELLOW}, 'gap1': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'For f(x) = x² on [0, 1], one chord g₁(x) = x (m = 1) has its largest error {err1} at midpoint x = 1/2.',
                 f'对 [0, 1] 上的 f(x) = x²，单段弦线 g₁(x) = x（m = 1）在中点 x = 1/2 处达到最大误差 {err1}。'), s1)

    # Step 2: m = 2 ReLU chords
    sc.change(bi(f'Adding a ReLU hinge at x = 1/2 (m = 2) raises the slope by 2/m = {slope_jump_2} and cuts uniform max error to {err2}.',
                 f'在 x = 1/2 加一个 ReLU 折点（m = 2），斜率增加 2/m = {slope_jump_2}，一致最大误差降至 {err2}。'), {
        'g1': {'stroke': RED}, 'gap1': {'o': 0}, 'r1': {'fill': RED},
        'g2': {'o': 1, 'stroke': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: With m = 4 intervals (not hinges!)
    sc.change(bi(f'With m = 4 intervals, uniform error drops to {err4}: at midpoint x = {x_chk}, prediction {pred_chk} vs truth {truth_chk} differs by {err_chk}.',
                 f'取 m = 4 个区间，一致误差降至 {err4}：中点 x = {x_chk} 处插值 {pred_chk} 对真值 {truth_chk}，差 {err_chk}。'), {
        'g2': {'stroke': BLUE}, 'r2': {'fill': BLUE},
        'g4': {'o': 1, 'stroke': YELLOW}, 'p-chk': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway & reveal r5 ("For x^2 only, not general")
    sc.change(bi('This sharp 1/(4m²) error bound is for x² only, not from Cybenko\'s general continuous-sigmoidal existence theorem.',
                 '这个精确的 1/(4m²) 误差界仅针对具体目标 x²，并非来自 Cybenko 的一般连续 S 形存在定理。'), {
        'g4': {'stroke': TEAL}, 'p-chk': {'fill': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_uniform_error_decay_1_over_4m2():
    sc = Scene(bi('Uniform error 1/(4m²) as intervals m double',
                  '分段数 m 加倍时一致误差 1/(4m²) 缩为四分之一'), h=318)

    ax = Axes(sc, 'ax', x=48, y=54, w=170, h=124,
              xlim=(-0.6, 3.6), ylim=(0.0, 0.30),
              xticks=[], yticks=[0, 0.1, 0.2, 0.3],
              xlabel='', ylabel=bi('max error', '一致最大误差'), shown=False)
    sc.text('xl-t', 133, ax.Y(0) + 34, bi('intervals m', '分段数 m'), size=13, color=GREY, o=0)

    items = [
        (0, 'm=1', err1, RED),
        (1, 'm=2', err2, BLUE),
        (2, 'm=4', err4, TEAL),
        (3, 'm=8', err8, PURPLE),
    ]
    for i, lbl, err, col in items:
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, o=0)
        y0 = ax.Y(0)
        # Draw every bar at its true height (no artificial floor!)
        bh = y0 - ax.Y(float(err))
        sc.rect(f'b-{i}', cx - 13, y0 - bh, 26, bh,
                fill=col, fill_opacity=0.82, stroke=col, sw=1.2, rx=1, o=0)
        sc.text(f'l-{i}', cx, y0 - bh - 6, f'{err}', size=13, color=col, weight=700, o=0)

    # Right summary card (r5 revealed in step 4; ZH "缩为 1/4")
    sc.rect('card', 226, 48, 168, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 310, 68, bi('‖gₘ − x²‖∞ = 1/(4m²)', '‖gₘ − x²‖∞ = 1/(4m²)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 310, 94, bi(f'm=1 → {err1}, m=2 → {err2}', f'm=1→{err1}, m=2→{err2}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 310, 118, bi(f'm=4 → {err4}', f'm=4 → {err4}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 310, 142, bi(f'm=8 → {err8} (÷4)', f'm=8 → {err8}（缩为 1/4）'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 310, 166, bi(f'Err < 0.01 needs m={m_strict}', f'误差 < 0.01 需 m={m_strict}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 310, 188, bi('Grid alone ≠ proof', '单靠采样网格 ≠ 证明'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar matching step 4 (two lines so exact wording fits with margin)
    sc.rect('bar', 16, 246, 368, 48, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 265,
            bi('Analytic proof puts x²\'s maxima at midpoints;',
               '解析公式保证 x² 中点取最值；'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 284,
            bi('arbitrary nets need more',
               '任意网络需另行验证'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: m=1 (1/4) -> m=2 (1/16)
    s1 = ax.show(1)
    s1.update({
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'For m = 1, the proved uniform max error is {err1}; doubling to m = 2 quarters it to {err2}.',
                 f'm = 1 时证明的一致最大误差为 {err1}；分段加倍到 m = 2 后缩小到四分之一，即 {err2}。'), s1)

    # Step 2: m=4 (1/64)
    sc.change(bi(f'Doubling again to m = 4 quarters the uniform error to {err4}, attained at every cell midpoint (2m + 1 audit points).',
                 f'再加倍到 m = 4，一致误差缩小到 {err4}，在每个小区间中点同时达到（共核对 2m + 1 个网格点）。'), {
        'b-0': {'stroke': RED}, 'l-0': {'fill': RED},
        'b-1': {'stroke': BLUE}, 'l-1': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: m=8 (1/256) and threshold m=6 for < 0.01 (computed from code)
    sc.change(bi(f'Increasing m from 4 to 8 quarters the error again to {err8}; strict error < 0.01 needs m = {m_strict} (since m = 5 gives {err5} = 0.01).',
                 f'm 从 4 增至 8，误差再缩为四分之一至 {err8}；要严格小于 0.01 需取 m = {m_strict}（m = 5 恰好为 {err5}）。'), {
        'b-2': {'stroke': TEAL}, 'l-2': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'l-3': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway & reveal r5 ("Grid alone ≠ proof")
    sc.change(bi('The midpoint grid checks uniformity here only because the cell formula proves maxima sit at midpoints; grid alone does not prove uniform error for arbitrary networks.',
                 '这里网格核对成立是因为解析公式证明最大值必在中点；对任意拟合网络，单靠采样网格不能证明一致误差。'), {
        'b-3': {'stroke': PURPLE}, 'l-3': {'fill': PURPLE},
        'r3': {'fill': PURPLE}, 'r4': {'fill': WHITE},
        'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('relu-chords-approximate-square', scene_relu_chords_approximate_square),
                 ('uniform-error-decay-1-over-4m2', scene_uniform_error_decay_1_over_4m2)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
