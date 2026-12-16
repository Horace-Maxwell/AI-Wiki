import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'perceptron-history'
dims = {}

# Article's XOR representation example: s(x1, x2) = x1 + x2 - 2*x1*x2 - 1/2
inputs = [(0, 0), (0, 1), (1, 0), (1, 1)]
targets = [0, 1, 1, 0]
scores_f = [x1 + x2 - 2 * x1 * x2 - F(1, 2) for x1, x2 in inputs]
scores = [float(s) for s in scores_f]
s_pos = float(F(1, 2))
s_neg = float(-F(1, 2))
assert scores == [s_neg, s_pos, s_pos, s_neg]


def scene_xor_representation():
    sc = Scene(bi('Features decide what a line can separate',
                  '为什么特征决定直线能分开什么'), h=296)

    # Panel headers
    sc.text('lhdr', 104, 24, bi('Raw bits (x₁, x₂)', '原始输入 (x₁, x₂)'),
            size=13, color=GREY, weight=600, o=0)
    sc.text('rhdr', 298, 24, bi('Add x₁x₂ → score s', '加乘积特征 → 分数 s'),
            size=13, color=GREY, weight=600, o=0)

    # Left axes: raw 2-bit input space (equal=True for geometry/slopes)
    ax1 = Axes(sc, 'a1', x=42, y=46, w=124, h=124,
               xlim=(-0.25, 1.25), ylim=(-0.25, 1.25),
               xticks=[0, 1], yticks=[0, 1],
               xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    # Candidate linear cut on raw (x1, x2) that slides and still fails
    sc.line('cut', ax1.X(0.0), ax1.Y(0.55), ax1.X(0.55), ax1.Y(0.0),
            color=YELLOW, sw=2.2, dash='4 3', o=0)

    # Four XOR corners with non-color-only labels ('✗ 0' and '✓ 1' kept short & clear)
    lbl_pos = [
        (ax1.X(0) + 20, ax1.Y(0) + 13, '✗0', RED),
        (ax1.X(0), ax1.Y(1) - 12, '✓1', TEAL),
        (ax1.X(1) + 18, ax1.Y(0) + 5, '✓1', TEAL),
        (ax1.X(1), ax1.Y(1) - 12, '✗0', RED),
    ]
    for idx, ((x1, x2), (lx, ly, txt, col)) in enumerate(zip(inputs, lbl_pos)):
        sc.circle(f'p{idx}', ax1.X(x1), ax1.Y(x2), 5.2, fill=col, o=0)
        sc.text(f'pl{idx}', lx, ly, txt, size=13, color=col, weight=700, o=0)

    # Right axes: score s(x1, x2) = x1 + x2 - 2*x1*x2 - 1/2
    ax2 = Axes(sc, 'a2', x=226, y=46, w=156, h=124,
               xlim=(0.5, 4.5), ylim=(-1.0, 1.0),
               xticks=[], yticks=[-0.5, 0.0, 0.5],
               ylabel='s', shown=False)

    y0 = ax2.Y(0.0)
    sc.line('thr', 226, y0, 382, y0, color=GREY, sw=1.6, dash='4 3', o=0)

    for idx, ((x1, x2), sv, t) in enumerate(zip(inputs, scores, targets)):
        col = TEAL if t == 1 else RED
        xp = ax2.X(idx + 1)
        yp = ax2.Y(sv)
        sc.line(f'st{idx}', xp, y0, xp, y0, color=col, sw=3.0, o=0)
        sc.circle(f'sp{idx}', xp, y0, 5.0, fill=col, o=0)
        sc.text(f'xl{idx}', xp, 188, f'{x1}{x2}', size=13, color=GREY, weight=600, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 238, 360, 38, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('bt', 200, 262,
            bi('Expressing a rule ≠ learning it automatically',
               '手工特征能表达异或，但不等于机器能自动学到它'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show the 4 XOR inputs on raw (x1, x2)
    s1 = ax1.show(1)
    s1.update({'lhdr': {'o': 1}})
    for idx in range(4):
        s1[f'p{idx}'] = {'o': 1, 'fill': YELLOW}
        s1[f'pl{idx}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('In XOR, opposite corners of the two-bit square belong together: mixed pairs get label 1, matching pairs get label 0.',
                 '异或问题中，两比特正方形的对角点同属一类：两数不同判为 1，两数相同判为 0。'), s1)

    # Step 2: Try a straight boundary near (0,0)
    s2 = {f'p{i}': {'fill': lbl_pos[i][3]} for i in range(4)}
    s2.update({f'pl{i}': {'fill': lbl_pos[i][3]} for i in range(4)})
    s2.update({'cut': {'o': 1, 'stroke': YELLOW}, 'p3': {'fill': YELLOW}, 'pl3': {'fill': YELLOW}})
    sc.change(bi('Draw one straight line on the raw bits to isolate (0,0): the opposite corner (1,1) stays trapped with the 1s.',
                 '在原始两比特平面画一条直线隔开 (0,0)：对角的 (1,1) 仍与正例困在同一侧。'), s2)

    # Step 3: Slide the straight line toward (1,1) — still impossible
    sc.change(bi('Slide the straight line to isolate (1,1) instead, and (0,0) is left on the wrong side. No raw-bit line works.',
                 '把直线平移去隔开 (1,1)，左下角的 (0,0) 又落到错误一侧；原始平面上无解。'), {
        'p3': {'fill': RED}, 'pl3': {'fill': RED},
        'cut': {'x1': ax1.X(0.45), 'y1': ax1.Y(1.0), 'x2': ax1.X(1.0), 'y2': ax1.Y(0.45), 'stroke': YELLOW},
        'p0': {'fill': YELLOW}, 'pl0': {'fill': YELLOW},
    })

    # Step 4: Add hand-built product feature x1*x2 -> scores -1/2 and +1/2 separated by 0
    s4 = ax2.show(1)
    s4.update({
        'p0': {'fill': RED}, 'pl0': {'fill': RED}, 'cut': {'stroke': RED},
        'rhdr': {'o': 1}, 'thr': {'o': 1, 'stroke': YELLOW},
    })
    for idx, sv in enumerate(scores):
        yp = ax2.Y(sv)
        s4[f'xl{idx}'] = {'o': 1}
        s4[f'st{idx}'] = {'o': 1, 'y2': yp, 'stroke': YELLOW}
        s4[f'sp{idx}'] = {'o': 1, 'cy': yp, 'fill': YELLOW}
    sc.change(bi('Adding the product of the two bits moves positive cases to +1/2 and negative cases to −1/2, split cleanly at 0.',
                 '加入两比特乘积特征后，正例得分升至 +1/2，负例降至 −1/2，被阈值 0 干净分开。'), s4)

    # Step 5: Takeaway — representation vs learnability
    s5 = {'thr': {'stroke': GREY}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for idx, t in enumerate(targets):
        col = TEAL if t == 1 else RED
        s5[f'st{idx}'] = {'stroke': col}
        s5[f'sp{idx}'] = {'fill': col}
    sc.change(bi('A limit on raw inputs is not a limit on every feature set, though hand-adding a feature does not show how to learn it.',
                 '原始输入上的限制不等于一切特征下的限制，但手工加特征也不等于机器能自动学出它。'), s5)

    return sc


dims['xor-representation'] = scene_xor_representation().write(OUT, 'xor-representation')
print(json.dumps(dims))
