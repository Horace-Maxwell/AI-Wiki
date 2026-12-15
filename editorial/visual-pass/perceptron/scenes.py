import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('perceptron')
perceptron = ns['perceptron']
square = ns['square']

# Compute all values from article code
theta_and, upd_and, ep_and, sep_and = perceptron(square, [-1, -1, -1, 1])
theta_xor, upd_xor, ep_xor, sep_xor = perceptron(square, [-1, 1, 1, -1], max_epochs=20)
upd_per_ep = upd_xor // ep_xor
sep_and_en = 'separated' if sep_and else 'not separated'
sep_and_zh = '已分离' if sep_and else '未分离'
sep_xor_en = 'separated' if sep_xor else 'not separated'
sep_xor_zh = '已分离' if sep_xor else '未分离'

pts_1d = [(-1,), (1,)]
lbls_1d = [-1, 1]
upd_1d = perceptron(pts_1d, lbls_1d)[1]
q_1d = (F(0), F(1))
r2_1d = max(1 + x[0] * x[0] for x in pts_1d)
q1d_norm2 = sum(c * c for c in q_1d)
min_c1d = min(y * (q_1d[0] + q_1d[1] * x[0]) for x, y in zip(pts_1d, lbls_1d))
bound_1d = int(r2_1d * q1d_norm2 / (min_c1d * min_c1d))

# Certificate q = (-3, 2, 2) on augmented square points
q_cert = (F(-3), F(2), F(2))
and_labels = [-1, -1, -1, 1]
cert_scores = [y * (q_cert[0] + q_cert[1] * x1 + q_cert[2] * x2)
               for (x1, x2), y in zip(square, and_labels)]
scores_en = ', '.join(str(int(s)) for s in cert_scores)
scores_zh = ','.join(str(int(s)) for s in cert_scores)
q_norm2 = sum(c * c for c in q_cert)          # 17
r2_max = max(1 + x1 * x1 + x2 * x2 for x1, x2 in square)  # 3
min_cert = min(cert_scores)                   # 1
bound_and = int(r2_max * q_norm2 / (min_cert * min_cert))  # 51


def fmt_int(v):
    return str(int(v)).replace('-', '−')


OUT = R / 'public' / 'anim' / 'perceptron'
dims = {}


def scene_and_separator_and_update_bound():
    sc = Scene(bi(f'AND separator θ = ({fmt_int(theta_and[0])}, {fmt_int(theta_and[1])}, {fmt_int(theta_and[2])}) & bound {bound_and}',
                  f'AND 分离边界 θ = ({fmt_int(theta_and[0])}, {fmt_int(theta_and[1])}, {fmt_int(theta_and[2])}) 与上界 {bound_and}'), h=320)

    # Legend (theta in PURPLE, cert q in BLUE)
    sc.line('lg1-l', 18, 36, 36, 36, color=PURPLE, sw=2.4, o=0)
    sc.text('lg1-t', 42, 40, bi('learned θ', '学得边界 θ'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 130, 36, 148, 36, color=BLUE, sw=2.0, dash='4 3', o=0)
    sc.text('lg2-t', 154, 40, bi('cert q', '证书 q'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=44, y=68, w=144, h=144,
              xlim=(-0.25, 1.25), ylim=(-0.25, 1.25),
              xticks=[0, 0.5, 1], yticks=[0, 0.5, 1],
              xlabel='x₁', ylabel='x₂', shown=False, equal=True)

    # Learned boundary in PURPLE
    b0, w1, w2 = float(theta_and[0]), float(theta_and[1]), float(theta_and[2])
    x_a1 = (-b0 - w2 * 1.25) / w1
    x_a2 = 1.25
    y_a2 = (-b0 - w1 * x_a2) / w2
    sc.line('l-and', ax.X(x_a1), ax.Y(1.25), ax.X(x_a2), ax.Y(y_a2), color=PURPLE, sw=2.4, o=0)

    # Certificate boundary in BLUE dashed
    sc.line('l-cert', ax.X(0.25), ax.Y(1.25), ax.X(1.25), ax.Y(0.25), color=BLUE, sw=2.0, dash='4 3', o=0)

    pt_specs = [
        (0, (0, 0), -1, RED,  '(0,0)', 8, -7, 'start'),
        (1, (0, 1), -1, RED,  '(0,1)', 8, 15, 'start'),
        (2, (1, 0), -1, RED,  '(1,0)', -8, -7, 'end'),
        (3, (1, 1),  1, TEAL, '(1,1)', 0, -10, 'middle'),
    ]
    for i, (x1, x2), y, col, txt, dx, dy, anc in pt_specs:
        sc.circle(f'pt-{i}', ax.X(x1), ax.Y(x2), 5.0, fill=col, stroke=WHITE, sw=1.1, o=0)
        sc.text(f'lb-{i}', ax.X(x1) + dx, ax.Y(x2) + dy, txt, size=13, color=col, weight=700, anchor=anc, o=0)

    # Right summary card
    sc.rect('card', 208, 52, 186, 174, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 301, 70, bi('Augmented (1, x₁, x₂)', '增广空间 (1, x₁, x₂)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r0', 301, 92, f'R² = {r2_max}', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 301, 114, f'θ = ({fmt_int(theta_and[0])}, {fmt_int(theta_and[1])}, {fmt_int(theta_and[2])})',
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 301, 134, bi(f'{upd_and} updates ({sep_and_en})', f'{upd_and} 次更新（{sep_and_zh}）'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 301, 158, bi(f'q: ({scores_zh})', f'q 分数: ({scores_zh})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 301, 180, f'γ=1/√{int(q_norm2)} → ≤{bound_and}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r5', 301, 202, bi(f'1D opening: {upd_1d} ≤ {bound_1d}', f'一维开篇: {upd_1d} ≤ {bound_1d}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 258, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 258 + 19 + 5,
            bi('R and γ live in augmented space; no cert needed',
               'R 与 γ 均在增广空间度量；训练无需预先知道证书'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Four AND points + R^2 = 3 on stage
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r0': {'o': 1, 'fill': YELLOW},
        'pt-0': {'o': 1, 'fill': YELLOW}, 'lb-0': {'o': 1, 'fill': YELLOW},
        'pt-1': {'o': 1, 'fill': YELLOW}, 'lb-1': {'o': 1, 'fill': YELLOW},
        'pt-2': {'o': 1, 'fill': YELLOW}, 'lb-2': {'o': 1, 'fill': YELLOW},
        'pt-3': {'o': 1, 'fill': YELLOW}, 'lb-3': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'AND assigns −1 to (0, 0), (0, 1), (1, 0) and +1 to (1, 1); in augmented space a = (1, x₁, x₂), the largest squared norm is R² = {r2_max}.',
                 f'AND 将 (0,0)、(0,1)、(1,0) 标为 −1，(1,1) 标为 +1；增广空间 a=(1,x₁,x₂) 最大平方范数 R²={r2_max}。'), s1)

    # Step 2: Perceptron stops at (-4, 3, 2) after 18 updates
    sc.change(bi(f'Starting from (0, 0, 0), the perceptron returns θ = ({fmt_int(theta_and[0])}, {fmt_int(theta_and[1])}, {fmt_int(theta_and[2])}) after {upd_and} updates, strictly separating all four points.',
                 f'从 (0, 0, 0) 出发，感知机经 {upd_and} 次更新返回 θ = ({fmt_int(theta_and[0])}, {fmt_int(theta_and[1])}, {fmt_int(theta_and[2])})，严格分离四点。'), {
        'r0': {'fill': GREY},
        'pt-0': {'fill': RED}, 'lb-0': {'fill': RED},
        'pt-1': {'fill': RED}, 'lb-1': {'fill': RED},
        'pt-2': {'fill': RED}, 'lb-2': {'fill': RED},
        'pt-3': {'fill': TEAL}, 'lb-3': {'fill': TEAL},
        'l-and': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Certificate q -> scores (3, 1, 1, 1) on stage, bound 51
    sc.change(bi(f'An independent certificate q = ({fmt_int(q_cert[0])}, {fmt_int(q_cert[1])}, {fmt_int(q_cert[2])}) gives signed scores ({scores_en}), γ = 1/√{int(q_norm2)}, and bound R²/γ² = {bound_and} (1D: {upd_1d} ≤ {bound_1d}).',
                 f'独立证书 q=({fmt_int(q_cert[0])},{fmt_int(q_cert[1])},{fmt_int(q_cert[2])}) 带符号分数 ({scores_zh})，γ=1/√{int(q_norm2)}，上界 R²/γ²={bound_and}（一维 {upd_1d}≤{bound_1d}）。'), {
        'l-and': {'stroke': PURPLE}, 'r1': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'l-cert': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('The update bound uses augmented-space norm R and margin γ; the algorithm does not need to know any certificate during training.',
                 '更新上界使用增广空间半径 R 与间隔 γ；程序训练时并不需要提前知道这个证书。'), {
        'l-cert': {'stroke': BLUE}, 'r3': {'fill': BLUE}, 'r4': {'fill': BLUE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_xor_cycle_and_sign_contradiction():
    sc = Scene(bi('XOR: sign contradiction & 20-epoch cycle',
                  'XOR：符号矛盾与 20 轮零参数循环'), h=308)

    ax = Axes(sc, 'ax', x=44, y=50, w=146, h=146,
              xlim=(-0.25, 1.25), ylim=(-0.25, 1.25),
              xticks=[0, 0.5, 1], yticks=[0, 0.5, 1],
              xlabel='x₁', ylabel='x₂', shown=False, equal=True)

    sc.line('d-neg', ax.X(0), ax.Y(0), ax.X(1), ax.Y(1), color=RED, sw=2.0, dash='4 3', o=0)
    sc.line('d-pos', ax.X(0), ax.Y(1), ax.X(1), ax.Y(0), color=TEAL, sw=2.0, dash='4 3', o=0)

    pt_specs = [
        (0, (0, 0), RED,  '(0,0)', 8, 14, 'start'),
        (1, (0, 1), TEAL, '(0,1)', 8, -7, 'start'),
        (2, (1, 0), TEAL, '(1,0)', -8, 14, 'end'),
        (3, (1, 1), RED,  '(1,1)', -8, -7, 'end'),
    ]
    for i, (x1, x2), col, txt, dx, dy, anc in pt_specs:
        sc.circle(f'pt-{i}', ax.X(x1), ax.Y(x2), 5.0, fill=col, stroke=WHITE, sw=1.1, o=0)
        sc.text(f'lb-{i}', ax.X(x1) + dx, ax.Y(x2) + dy, txt, size=13, color=col, weight=700, anchor=anc, o=0)

    # Right summary card
    sc.rect('card', 210, 48, 184, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 302, 68, bi('Nonseparability proof', '线性不可分证明'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 302, 94, bi('Pos sum: 2b+w₁+w₂ > 0', '正点和: 2b+w₁+w₂ > 0'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 302, 118, bi('Neg sum: 2b+w₁+w₂ < 0', '负点和: 2b+w₁+w₂ < 0'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 302, 144, bi('Same sum → impossible', '同一表达式 → 矛盾'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 302, 166, bi(f'{ep_xor} epochs: {upd_xor} updates', f'{ep_xor} 轮共 {upd_xor} 次更新'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r5', 302, 188, bi(f'θ = ({fmt_int(theta_xor[0])}, {fmt_int(theta_xor[1])}, {fmt_int(theta_xor[2])}) every epoch',
                               f'每轮回到 θ = ({fmt_int(theta_xor[0])}, {fmt_int(theta_xor[1])}, {fmt_int(theta_xor[2])})'),
            size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Epoch cap stops the loop; algebra proves it',
               '轮数上限只停止计算；代数矛盾才证明不可分'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: XOR labels on unit square
    s1 = ax.show(1)
    s1.update({
        'card': {'o': 1}, 'ch': {'o': 1},
        'pt-0': {'o': 1, 'fill': YELLOW}, 'lb-0': {'o': 1, 'fill': YELLOW},
        'pt-1': {'o': 1, 'fill': YELLOW}, 'lb-1': {'o': 1, 'fill': YELLOW},
        'pt-2': {'o': 1, 'fill': YELLOW}, 'lb-2': {'o': 1, 'fill': YELLOW},
        'pt-3': {'o': 1, 'fill': YELLOW}, 'lb-3': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('XOR labels (0, 0) and (1, 1) as −1, and (0, 1) and (1, 0) as +1 on the unit square.',
                 'XOR 将单位正方形的 (0, 0) 与 (1, 1) 标为 −1，将 (0, 1) 与 (1, 0) 标为 +1。'), s1)

    # Step 2: Crossing diagonals & algebraic contradiction
    sc.change(bi('Opposite-class diagonals cross; strict separation demands 2b + w₁ + w₂ > 0 for positives and < 0 for negatives — impossible.',
                 '异类对角线相交；严格分离要求正点和 2b + w₁ + w₂ > 0、负点和 < 0，二者无法同时成立。'), {
        'pt-0': {'fill': RED}, 'lb-0': {'fill': RED},
        'pt-1': {'fill': TEAL}, 'lb-1': {'fill': TEAL},
        'pt-2': {'fill': TEAL}, 'lb-2': {'fill': TEAL},
        'pt-3': {'fill': RED}, 'lb-3': {'fill': RED},
        'd-neg': {'o': 1, 'stroke': YELLOW}, 'd-pos': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 20 epochs -> 80 updates, returns to (0, 0, 0) every epoch
    sc.change(bi(f'In the code\'s order, XOR triggers {upd_per_ep} updates per epoch and returns to θ = (0, 0, 0) each pass: {upd_xor} updates in {ep_xor} epochs ({sep_xor_en}).',
                 f'按代码次序，XOR 每轮触发 {upd_per_ep} 次更新并回到 θ = (0, 0, 0)：{ep_xor} 轮共 {upd_xor} 次更新（{sep_xor_zh}）。'), {
        'd-neg': {'stroke': RED}, 'd-pos': {'stroke': TEAL},
        'r1': {'fill': TEAL}, 'r2': {'fill': RED}, 'r3': {'fill': PURPLE},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (exact wording from batch-50.md)
    sc.change(bi('Hitting an iteration limit only stops computation; the algebraic contradiction supplies the proof that XOR is linearly nonseparable.',
                 '达到迭代上限只是停止计算；代数矛盾给出了证明，说明 XOR 线性不可分。'), {
        'r4': {'fill': BLUE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('and-separator-and-update-bound', scene_and_separator_and_update_bound),
                 ('xor-cycle-and-sign-contradiction', scene_xor_cycle_and_sign_contradiction)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
