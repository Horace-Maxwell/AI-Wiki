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
    sc = Scene(bi('Separating AND corners in at most 51 steps',
                  '用直线分开四个角点，最多更新 51 次'), h=320)

    # Legend (learned line in PURPLE, reference line in BLUE)
    sc.line('lg1-l', 18, 36, 36, 36, color=PURPLE, sw=2.4, o=0)
    sc.text('lg1-t', 42, 40, bi('learned line', '学出的直线'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 142, 36, 160, 36, color=BLUE, sw=2.0, dash='4 3', o=0)
    sc.text('lg2-t', 166, 40, bi('reference line', '参照分隔线'), size=13, color=BLUE, weight=700, anchor='start', o=0)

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
        (0, (0, 0), -1, RED,  '(0,0)−',  2, 16, 'start'),
        (1, (0, 1), -1, RED,  '(0,1)−',  7, 15, 'start'),
        (2, (1, 0), -1, RED,  '(1,0)−', -2, 16, 'end'),
        (3, (1, 1),  1, TEAL, '(1,1)+',  0, -9, 'middle'),
    ]
    for i, (x1, x2), y, col, txt, dx, dy, anc in pt_specs:
        sc.circle(f'pt-{i}', ax.X(x1), ax.Y(x2), 5.0, fill=col, stroke=WHITE, sw=1.1, o=0)
        sc.text(f'lb-{i}', ax.X(x1) + dx, ax.Y(x2) + dy, txt, size=13, color=col, weight=700, anchor=anc, o=0)

    # Right summary card
    sc.rect('card', 208, 52, 186, 174, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 301, 70, bi('With bias: (1, x₁, x₂)', '加上偏置: (1, x₁, x₂)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r0', 301, 92, bi(f'Max size R² = {r2_max}', f'最大平方长 R² = {r2_max}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 301, 114, bi(f'Line: ({fmt_int(theta_and[0])}, {fmt_int(theta_and[1])}, {fmt_int(theta_and[2])})',
                               f'权重: ({fmt_int(theta_and[0])}, {fmt_int(theta_and[1])}, {fmt_int(theta_and[2])})'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 301, 134, bi(f'Done in {upd_and} updates', f'{upd_and} 次更新后分开'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 301, 158, bi(f'Ref scores: ({scores_zh})', f'参照得分: ({scores_zh})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 301, 180, bi(f'Step cap: {r2_max}×{int(q_norm2)} = {bound_and}', f'步数上限: {r2_max}×{int(q_norm2)} = {bound_and}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r5', 301, 202, bi(f'1D case: {upd_1d} ≤ {bound_1d}', f'一维例子: {upd_1d} ≤ {bound_1d}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 258, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 258 + 19 + 5,
            bi('A clean gap guarantees stopping within the cap',
               '只要存在分隔空隙，就必在步数上限内停下'),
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
    sc.change(bi(f'Four corners represent AND: only (1, 1) is + and the rest are −. Including the bias term 1, the largest squared length is {r2_max}.',
                 f'四个角点表示“与”规则：只有 (1, 1) 为 +，其余为 −。连同常数 1 算在内，最大平方长度为 {r2_max}。'), s1)

    # Step 2: Perceptron stops at (-4, 3, 2) after 18 updates
    sc.change(bi(f'Starting from all zeros, nudging after each mistake finds weights ({fmt_int(theta_and[0])}, {fmt_int(theta_and[1])}, {fmt_int(theta_and[2])}) in {upd_and} updates and separates all corners.',
                 f'从全零出发，每次判错就调整一次，经 {upd_and} 次更新找到 ({fmt_int(theta_and[0])}, {fmt_int(theta_and[1])}, {fmt_int(theta_and[2])})，把四角完全分开。'), {
        'r0': {'fill': GREY},
        'pt-0': {'fill': RED}, 'lb-0': {'fill': RED},
        'pt-1': {'fill': RED}, 'lb-1': {'fill': RED},
        'pt-2': {'fill': RED}, 'lb-2': {'fill': RED},
        'pt-3': {'fill': TEAL}, 'lb-3': {'fill': TEAL},
        'l-and': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Reference line -> bound 51
    sc.change(bi(f'Any clean reference line sets a ceiling on how many updates training can take: here at most {bound_and} updates (and {upd_1d} ≤ {bound_1d} in one dimension).',
                 f'任一条能留出空隙的参照线，都能算出更新次数上限：此例最多 {bound_and} 次（一维例子是 {upd_1d} ≤ {bound_1d}）。'), {
        'l-and': {'stroke': PURPLE}, 'r1': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'l-cert': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Both length and gap include the bias coordinate, and training stops on its own without ever being told the reference line.',
                 '长度和间隔都要把偏置项算进去；训练过程会自动停下，并不需要事先知道那条参照线。'), {
        'l-cert': {'stroke': BLUE}, 'r3': {'fill': BLUE}, 'r4': {'fill': BLUE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_xor_cycle_and_sign_contradiction():
    sc = Scene(bi('Why one straight line cannot separate XOR',
                  '为什么一条直线分不开异或四个角'), h=308)

    ax = Axes(sc, 'ax', x=44, y=50, w=146, h=146,
              xlim=(-0.25, 1.25), ylim=(-0.25, 1.25),
              xticks=[0, 0.5, 1], yticks=[0, 0.5, 1],
              xlabel='x₁', ylabel='x₂', shown=False, equal=True)

    sc.line('d-neg', ax.X(0), ax.Y(0), ax.X(1), ax.Y(1), color=RED, sw=2.0, dash='4 3', o=0)
    sc.line('d-pos', ax.X(0), ax.Y(1), ax.X(1), ax.Y(0), color=TEAL, sw=2.0, dash='4 3', o=0)

    pt_specs = [
        (0, (0, 0), RED,  '(0,0)−',  2, 16, 'start'),
        (1, (0, 1), TEAL, '(0,1)+',  2, -9, 'start'),
        (2, (1, 0), TEAL, '(1,0)+', -2, 16, 'end'),
        (3, (1, 1), RED,  '(1,1)−', -2, -9, 'end'),
    ]
    for i, (x1, x2), col, txt, dx, dy, anc in pt_specs:
        sc.circle(f'pt-{i}', ax.X(x1), ax.Y(x2), 5.0, fill=col, stroke=WHITE, sw=1.1, o=0)
        sc.text(f'lb-{i}', ax.X(x1) + dx, ax.Y(x2) + dy, txt, size=13, color=col, weight=700, anchor=anc, o=0)

    # Right summary card
    sc.rect('card', 210, 48, 184, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 302, 68, bi('Why no line works', '为什么直线办不到'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 302, 94, bi('+ sum: 2b+w₁+w₂ > 0', '+ 总分: 2b+w₁+w₂ > 0'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 302, 118, bi('− sum: 2b+w₁+w₂ < 0', '− 总分: 2b+w₁+w₂ < 0'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 302, 144, bi('Same sum → impossible', '同一式子正负矛盾'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 302, 166, bi(f'{ep_xor} passes: {upd_xor} updates', f'{ep_xor} 轮共 {upd_xor} 次更新'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r5', 302, 188, bi(f'Back to ({fmt_int(theta_xor[0])}, {fmt_int(theta_xor[1])}, {fmt_int(theta_xor[2])}) each pass',
                               f'每轮回到 ({fmt_int(theta_xor[0])}, {fmt_int(theta_xor[1])}, {fmt_int(theta_xor[2])})'),
            size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Stopping a loop ≠ proof; the sum clash proves it',
               '轮数上限只负责停机，代数矛盾才证明真分不开'),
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
    sc.change(bi('In XOR ("one, not both"), opposite corners match: (0, 0) and (1, 1) are −, while the other two corners are +.',
                 '在异或规则（“恰好一个为真”）下，对角同号：(0, 0) 与 (1, 1) 为 −，另外两个对角为 +。'), s1)

    # Step 2: Crossing diagonals & algebraic contradiction
    sc.change(bi('The two diagonals cross: the + pair and − pair have the exact same total linear score, so it cannot be both above and below zero.',
                 '两条对角线交叉：+ 对角与 − 对角的线性总分是同一个式子，不可能既大于零又小于零。'), {
        'pt-0': {'fill': RED}, 'lb-0': {'fill': RED},
        'pt-1': {'fill': TEAL}, 'lb-1': {'fill': TEAL},
        'pt-2': {'fill': TEAL}, 'lb-2': {'fill': TEAL},
        'pt-3': {'fill': RED}, 'lb-3': {'fill': RED},
        'd-neg': {'o': 1, 'stroke': YELLOW}, 'd-pos': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 20 passes -> 80 updates, returns to (0, 0, 0) every pass
    sc.change(bi(f'In this pass order, each full pass makes {upd_per_ep} updates and lands back at all zeros—{upd_xor} updates across {ep_xor} passes, still unseparated.',
                 f'按此扫描顺序，每轮更新 {upd_per_ep} 次又回到全零：{ep_xor} 轮共更新 {upd_xor} 次，依然无法分开。'), {
        'd-neg': {'stroke': RED}, 'd-pos': {'stroke': TEAL},
        'r1': {'fill': TEAL}, 'r2': {'fill': RED}, 'r3': {'fill': PURPLE},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Hitting a pass limit only stops the computer from looping; the score-sum clash is what proves no straight line can separate XOR.',
                 '达到轮数上限只是让程序停下；真正证明直线分不开异或的，是正负总分自相矛盾。'), {
        'r4': {'fill': BLUE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('and-separator-and-update-bound', scene_and_separator_and_update_bound),
                 ('xor-cycle-and-sign-contradiction', scene_xor_cycle_and_sign_contradiction)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
