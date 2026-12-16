import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('bidirectional-rnn')
STATES = ns['states'].tolist()
ENDPTS = ns['endpoints'].tolist()
LAST_ROW = STATES[-1]
DELTA0 = (ns['changed'][0] - ns['states'][0]).tolist()
JAC0 = ns['jac'][0].tolist()

OUT = R / 'public' / 'anim' / 'bidirectional-rnn'
dims = {}


def sminus(s):
    return str(s).replace('-', '−')


# Shared colour convention across both scenes (one colour per meaning):
# BLUE = forward direction (→), PURPLE = backward direction (←)


def scene_aligned_states_and_endpoints():
    sc = Scene(bi('Full-pass endpoints vs the final row',
                  '读完全程的两端摘要与表格末行不同'), h=322)

    # Legend
    sc.rect('leg-f', 18, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-ft', 32, 29, bi('left-to-right →hₜ', '从左往右 →hₜ'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-b', 176, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-bt', 190, 29, bi('right-to-left ←hₜ', '从右往左 ←hₜ'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(0.4, 4.6), ylim=(-0.72, 0.85),
              xticks=[], yticks=[-0.5, 0, 0.5],
              xlabel=bi('position t', '序列位置 t'), ylabel=bi('state value', '状态值'), shown=False)
    sc.line('zline', ax.X(0.4), ax.Y(0), ax.X(4.6), ax.Y(0), color=DIM, sw=1.1, dash='3 3', o=0)

    y0 = ax.Y(0.0)
    y_bot = ax.Y(-0.72)
    bw = 13
    for i in range(4):
        cx = ax.X(i + 1)
        sc.line(f'xtk-{i}', cx, y_bot, cx, y_bot + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y_bot + 16, f't{i + 1}', size=13, color=GREY, weight=700, o=0)
        vf, vb = STATES[i][0], STATES[i][1]
        yf, yb = ax.Y(vf), ax.Y(vb)
        sc.rect(f'bf-{i}', cx - bw - 1, min(yf, y0), bw, abs(y0 - yf), fill=BLUE, fill_opacity=0.86, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.rect(f'bb-{i}', cx + 1, min(yb, y0), bw, abs(y0 - yb), fill=PURPLE, fill_opacity=0.86, stroke=PURPLE, sw=1.2, rx=2, o=0)

    # Right summary card
    sc.rect('card', 222, 48, 170, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, 'x = (1, 0, −1, 2)', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 92, f'→h₄ ≈ {ENDPTS[0]:.3f}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 116, f'←h₁ ≈ {sminus(f"{ENDPTS[1]:.3f}")}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 307, 144, bi(f'Both ends: ({ENDPTS[0]:.3f},{sminus(f"{ENDPTS[1]:.3f}")})',
                              f'两端摘要：({ENDPTS[0]:.3f},{sminus(f"{ENDPTS[1]:.3f}")})'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 307, 170, bi(f'Row 4: ({LAST_ROW[0]:.3f},{sminus(f"{LAST_ROW[1]:.3f}")})',
                              f'第 4 行：({LAST_ROW[0]:.3f},{sminus(f"{LAST_ROW[1]:.3f}")})'), size=13, color=GREY, weight=700, o=0)
    sc.text('r5', 307, 194, bi('←h₄ saw only item 4', '←h₄ 只读过末尾第 4 项'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 250, 376, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Full-sequence summary pairs forward end →h₄ with ←h₁;',
               '整段序列摘要应把正向终点 →h₄ 与反向终点 ←h₁ 配对；'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('the final row [→h₄, ←h₄] has only read item 4 backward',
               '表格最后一行里的 ←h₄ 才刚读了末尾一项，并未读完全程'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Forward states
    s1 = ax.show(1)
    s1.update({
        'leg-f': {'o': 1}, 'leg-ft': {'o': 1}, 'zline': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bf-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'On four small inputs, the left-to-right pass updates step by step and finishes at position 4 with state about {ENDPTS[0]:.3f}.',
                 f'在四个小输入上，从左往右的计算逐项推进，读完全程后在位置 4 得到终点状态约 {ENDPTS[0]:.3f}。'), s1)

    # Step 2: Backward states stored back at original positions
    s2 = {'r1': {'fill': BLUE}, 'leg-b': {'o': 1}, 'leg-bt': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f'bf-{i}'] = {'stroke': BLUE}
        s2[f'bb-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'The right-to-left pass starts at the end and walks back to position 1 (about {sminus(f"{ENDPTS[1]:.3f}")}), storing each value at its matching slot.',
                 f'从右往左的计算从末尾倒着读回位置 1（终点约 {sminus(f"{ENDPTS[1]:.3f}")}），并把每个状态放回对应的原位置。'), s2)

    # Step 3: Compare endpoints vs last aligned row
    s3 = {'r2': {'fill': PURPLE},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s3[f'bb-{i}'] = {'stroke': YELLOW if i in (0, 3) else PURPLE}
    s3['bf-3'] = {'stroke': YELLOW}
    sc.change(bi(f'A true full-pass summary pairs forward slot 4 with backward slot 1—not row 4, whose backward value ({sminus(f"{LAST_ROW[1]:.3f}")}) read only the last item.',
                 f'真正的整段摘要要把正向位置 4 和反向位置 1 配对，而不是取第 4 行——那里的反向值（{sminus(f"{LAST_ROW[1]:.3f}")}）只读了最后一项。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Always pair the end of the forward pass with the end of the reverse pass; the final aligned row has barely started going backward.',
                 '汇总整段序列时，务必把正向终点与反向终点配成一对；对齐表最后一行的反向状态其实才刚刚起步。'), {
        'bf-3': {'stroke': BLUE}, 'bb-0': {'stroke': PURPLE}, 'bb-3': {'stroke': PURPLE},
        'r3': {'fill': WHITE}, 'r4': {'fill': GREY}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_first_row_input_jacobian():
    sc = Scene(bi('How a later input reaches the first slot',
                  '后面的输入如何一路影响第一个位置'), h=322)

    # Legend
    sc.rect('leg-f', 16, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-ft', 30, 29, bi('forward pull at t₁', '正向对输入的敏感度'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-b', 188, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-bt', 202, 29, bi('backward pull at t₁', '反向对输入的敏感度'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(0.4, 4.6), ylim=(-0.48, 0.48),
              xticks=[], yticks=[-0.4, 0, 0.4],
              xlabel=bi('input slot', '输入位置'), ylabel=bi('effect on slot 1', '对位置 1 的影响'), shown=False)
    sc.line('zline', ax.X(0.4), ax.Y(0), ax.X(4.6), ax.Y(0), color=DIM, sw=1.1, dash='3 3', o=0)

    y0 = ax.Y(0.0)
    y_bot = ax.Y(-0.48)
    bw = 13
    for j in range(4):
        cx = ax.X(j + 1)
        sc.line(f'xtk-{j}', cx, y_bot, cx, y_bot + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{j}', cx, y_bot + 16, f'x{j + 1}', size=13, color=GREY, weight=700, o=0)
        vf = JAC0[0][j]
        vb = JAC0[1][j]
        if abs(vf) > 1e-9:
            yf = ax.Y(vf)
            sc.rect(f'bf-{j}', cx - bw - 1, min(yf, y0), bw, abs(y0 - yf), fill=BLUE, fill_opacity=0.86, stroke=BLUE, sw=1.2, rx=2, o=0)
        else:
            sc.circle(f'bf-{j}', cx - bw / 2 - 1, y0, 3.2, fill='none', stroke=BLUE, sw=1.3, o=0)
        yb = ax.Y(vb)
        sc.rect(f'bb-{j}', cx + 1, min(yb, y0), bw, abs(y0 - yb), fill=PURPLE, fill_opacity=0.86, stroke=PURPLE, sw=1.2, rx=2, o=0)

    # Right summary card
    sc.rect('card', 218, 48, 174, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 305, 66, bi('Slot 1 response', '第一个位置的响应'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 305, 94, bi(f'Forward: {JAC0[0][0]:.3f}, 0, 0, 0', f'正向：{JAC0[0][0]:.3f}, 0, 0, 0'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 305, 120, bi(f'Back: {sminus(f"{JAC0[1][0]:.3f}")} to {sminus(f"{JAC0[1][3]:.3f}")}',
                              f'反向：{sminus(f"{JAC0[1][0]:.3f}")} 至 {sminus(f"{JAC0[1][3]:.3f}")}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 305, 152, bi('Change item 4 (2 → 3):', '把末尾项从 2 改成 3：'), size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 305, 174, bi(f'Slot 1 shifts (0, {sminus(f"{DELTA0[1]:.3f}")})', f'位置 1 变化 (0, {sminus(f"{DELTA0[1]:.3f}")})'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 250, 376, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Joined two-way features peek ahead to later inputs,',
               '双向拼接特征在开头就能看到后面的输入，'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('so the whole sequence must exist before predicting',
               '因此预测那一刻整段输入必须已经全部到齐'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Forward sensitivity only sees x1
    s1 = ax.show(1)
    s1.update({
        'leg-f': {'o': 1}, 'leg-ft': {'o': 1}, 'zline': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    for j in range(4):
        s1[f'xtk-{j}'] = {'o': 1}
        s1[f'xtl-{j}'] = {'o': 1}
        s1[f'bf-{j}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'At position 1, the left-to-right state responds to the first input (slope about {JAC0[0][0]:.3f}) and has 0 sensitivity to later inputs.',
                 f'在第 1 个位置上，从左往右的状态只受首个输入影响（斜率约 {JAC0[0][0]:.3f}），对后面三个输入的敏感度全为 0。'), s1)

    # Step 2: Backward sensitivity sees x1..x4
    s2 = {'r1': {'fill': BLUE}, 'leg-b': {'o': 1}, 'leg-bt': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW}}
    for j in range(4):
        s2[f'bf-{j}'] = {'stroke': BLUE}
        s2[f'bb-{j}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'The right-to-left state at position 1 has already walked across every item, so all four inputs pull on it (from {sminus(f"{JAC0[1][3]:.3f}")} to {sminus(f"{JAC0[1][0]:.3f}")}).',
                 f'而第 1 个位置上从右往左的状态已经扫过整段序列，四个输入都会影响它（斜率从 {sminus(f"{JAC0[1][3]:.3f}")} 到 {sminus(f"{JAC0[1][0]:.3f}")}）。'), s2)

    # Step 3: Future-input perturbation x4: 2 -> 3
    s3 = {'r2': {'fill': PURPLE}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for j in range(4):
        s3[f'bb-{j}'] = {'stroke': YELLOW if j == 3 else PURPLE}
    sc.change(bi(f'Changing only the fourth input from 2 to 3 leaves the first forward state untouched (0), while shifting the backward one by about {sminus(f"{DELTA0[1]:.3f}")}.',
                 f'只把末尾输入从 2 改成 3，首个正向状态变化为 0，反向状态则跟着改变约 {sminus(f"{DELTA0[1]:.3f}")}。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Because joined two-way states use future items as well as past ones, every input in the window must already be present when you predict.',
                 '因为双向拼接后的状态同时用到了前后两侧的信息，在做预测的那一刻，窗口内的所有输入必须已经到齐。'), {
        'bb-3': {'stroke': PURPLE}, 'r3': {'fill': GREY}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('aligned-states-and-endpoints', scene_aligned_states_and_endpoints),
                 ('first-row-input-jacobian', scene_first_row_input_jacobian)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
