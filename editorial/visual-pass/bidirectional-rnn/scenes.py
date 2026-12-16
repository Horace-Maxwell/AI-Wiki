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
    sc = Scene(bi('Aligned states: endpoints vs last row',
                  '对齐双向状态：整段端点摘要与末行对比'), h=322)

    # Legend
    sc.rect('leg-f', 18, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-ft', 32, 29, bi('forward →hₜ', '正向 →hₜ'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-b', 150, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-bt', 164, 29, bi('backward ←hₜ', '反向 ←hₜ'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(0.4, 4.6), ylim=(-0.72, 0.85),
              xticks=[], yticks=[-0.5, 0, 0.5],
              xlabel=bi('position t', '位置 t'), ylabel=bi('state value', '状态值'), shown=False)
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
    sc.text('r3', 307, 144, bi(f'endpts: ({ENDPTS[0]:.3f},{sminus(f"{ENDPTS[1]:.3f}")})',
                              f'端点: ({ENDPTS[0]:.3f},{sminus(f"{ENDPTS[1]:.3f}")})'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 307, 170, bi(f'last: ({LAST_ROW[0]:.3f},{sminus(f"{LAST_ROW[1]:.3f}")})',
                              f'末行: ({LAST_ROW[0]:.3f},{sminus(f"{LAST_ROW[1]:.3f}")})'), size=13, color=GREY, weight=700, o=0)
    sc.text('r5', 307, 194, bi('←h₄ reads only x₄', '←h₄ 只读过最后输入'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar (matches step 4 caption)
    sc.rect('bar', 12, 250, 376, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Whole-sequence endpoints pair →h₄ with ←h₁;',
               '整段端点摘要取正向 →h₄ 与反向 ←h₁；'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('last aligned row [→h₄, ←h₄] is not both full passes',
               '最后一行 [→h₄, ←h₄] 不代表两方向均已读完'),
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
    sc.change(bi(f'The forward pass reads left to right and leaves a state at each position, ≈ {STATES[0][0]:.3f}, {STATES[1][0]:.3f}, {sminus(f"{STATES[2][0]:.3f}")}, {STATES[3][0]:.3f}.',
                 f'正向递推从左到右读入，在每个位置留下一个状态，依次约为 {STATES[0][0]:.3f}、{STATES[1][0]:.3f}、{sminus(f"{STATES[2][0]:.3f}")}、{STATES[3][0]:.3f}。'), s1)

    # Step 2: Backward states stored back at original positions
    s2 = {'r1': {'fill': BLUE}, 'leg-b': {'o': 1}, 'leg-bt': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f'bf-{i}'] = {'stroke': BLUE}
        s2[f'bb-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'The backward pass reads from the end to the start; each state goes back to its own input position, ≈ {sminus(f"{STATES[0][1]:.3f}")}, {STATES[1][1]:.3f}, {STATES[2][1]:.3f}, {sminus(f"{STATES[3][1]:.3f}")}.',
                 f'反向递推从末尾读向开头，每个状态放回自己的输入位置，依次约为 {sminus(f"{STATES[0][1]:.3f}")}、{STATES[1][1]:.3f}、{STATES[2][1]:.3f}、{sminus(f"{STATES[3][1]:.3f}")}。'), s2)

    # Step 3: Compare endpoints vs last aligned row
    s3 = {'r2': {'fill': PURPLE},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s3[f'bb-{i}'] = {'stroke': YELLOW if i in (0, 3) else PURPLE}
    s3['bf-3'] = {'stroke': YELLOW}
    sc.change(bi(f'Whole-sequence endpoints [→h₄, ←h₁] ≈ ({ENDPTS[0]:.3f}, {sminus(f"{ENDPTS[1]:.3f}")}) differ from last row [→h₄, ←h₄] ≈ ({LAST_ROW[0]:.3f}, {sminus(f"{LAST_ROW[1]:.3f}")}), where ←h₄ saw only x₄.',
                 f'整段端点 [→h₄,←h₁]≈({ENDPTS[0]:.3f},{sminus(f"{ENDPTS[1]:.3f}")})异于末行 [→h₄,←h₄]≈({LAST_ROW[0]:.3f},{sminus(f"{LAST_ROW[1]:.3f}")})；←h₄ 只读了 x₄。'), s3)

    # Step 4: Takeaway (matches bar)
    sc.change(bi('Whole-sequence endpoints pair →h₄ with ←h₁; taking the last aligned row [→h₄, ←h₄] does not mean both directions finished the sequence.',
                 '整段端点摘要取正向 →h₄ 与反向 ←h₁；最后一行对齐特征 [→h₄, ←h₄] 并不代表两个方向都已读完整段序列。'), {
        'bf-3': {'stroke': BLUE}, 'bb-0': {'stroke': PURPLE}, 'bb-3': {'stroke': PURPLE},
        'r3': {'fill': WHITE}, 'r4': {'fill': GREY}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_first_row_input_jacobian():
    sc = Scene(bi('First-row input Jacobian ∂z₁ / ∂xⱼ',
                  '第一行输入雅可比 ∂z₁ / ∂xⱼ'), h=322)

    # Legend
    sc.rect('leg-f', 18, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-ft', 32, 29, bi('∂(→h₁)/∂xⱼ', '正向 ∂(→h₁)/∂xⱼ'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-b', 156, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-bt', 170, 29, bi('∂(←h₁)/∂xⱼ', '反向 ∂(←h₁)/∂xⱼ'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(0.4, 4.6), ylim=(-0.48, 0.48),
              xticks=[], yticks=[-0.4, 0, 0.4],
              xlabel=bi('input position j', '输入位置 j'), ylabel=bi('sensitivity', '输入敏感度'), shown=False)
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
    sc.rect('card', 222, 48, 170, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, bi('row 1 (t = 1)', '第一行 (t = 1)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 94, bi(f'→h₁: ≈{JAC0[0][0]:.3f}, 0, 0, 0', f'正向: ≈{JAC0[0][0]:.3f}, 0, 0, 0'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 120, bi(f'←h₁: ≈{sminus(f"{JAC0[1][0]:.3f}")}..{sminus(f"{JAC0[1][3]:.3f}")}',
                              f'反向: ≈{sminus(f"{JAC0[1][0]:.3f}")}..{sminus(f"{JAC0[1][3]:.3f}")}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 307, 152, bi('x₄: 2 → 3 test:', '改 x₄ (2 → 3):'), size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 307, 174, f'Δz₁ ≈ (0, {sminus(f"{DELTA0[1]:.3f}")})', size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar (matches step 4 caption)
    sc.rect('bar', 12, 250, 376, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Concatenated states depend on both sides;',
               '拼接状态同时依赖两侧输入；'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('all inputs must be available at prediction time',
               '预测截止时刻所有输入必须已经存在'),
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
    sc.change(bi(f'At position 1, forward sensitivity ∂(→h₁)/∂xⱼ is ≈ {JAC0[0][0]:.3f} at x₁ and exactly 0 for future inputs x₂, x₃, x₄.',
                 f'在位置 1，正向敏感度 ∂(→h₁)/∂xⱼ 仅在 x₁ 处约为 {JAC0[0][0]:.3f}，对未来输入 x₂、x₃、x₄ 均为 0。'), s1)

    # Step 2: Backward sensitivity sees x1..x4
    s2 = {'r1': {'fill': BLUE}, 'leg-b': {'o': 1}, 'leg-bt': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW}}
    for j in range(4):
        s2[f'bf-{j}'] = {'stroke': BLUE}
        s2[f'bb-{j}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Backward sensitivity ∂(←h₁)/∂xⱼ is nonzero for all four inputs: ≈ {sminus(f"{JAC0[1][0]:.3f}")}, {sminus(f"{JAC0[1][1]:.3f}")}, {sminus(f"{JAC0[1][2]:.3f}")}, {sminus(f"{JAC0[1][3]:.3f}")}.',
                 f'反向敏感度 ∂(←h₁)/∂xⱼ 对四个输入均非零：依次约为 {sminus(f"{JAC0[1][0]:.3f}")}、{sminus(f"{JAC0[1][1]:.3f}")}、{sminus(f"{JAC0[1][2]:.3f}")}、{sminus(f"{JAC0[1][3]:.3f}")}。'), s2)

    # Step 3: Future-input perturbation x4: 2 -> 3
    s3 = {'r2': {'fill': PURPLE}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for j in range(4):
        s3[f'bb-{j}'] = {'stroke': YELLOW if j == 3 else PURPLE}
    sc.change(bi(f'Changing only x₄ from 2 to 3 leaves →h₁ unchanged (0) and shifts ←h₁ by ≈ {sminus(f"{DELTA0[1]:.3f}")} — a direct information-access test.',
                 f'只把末尾输入 x₄ 从 2 改为 3，→h₁ 变化为 0，而 ←h₁ 变化约 {sminus(f"{DELTA0[1]:.3f}")}，直接检验了信息可达性。'), s3)

    # Step 4: Takeaway (matches bar)
    sc.change(bi('Concatenated bidirectional states depend on both sides, so all inputs must be available at prediction time.',
                 '拼接后的双向状态同时依赖两侧，因此预测截止时刻所有输入必须已经存在。'), {
        'bb-3': {'stroke': PURPLE}, 'r3': {'fill': GREY}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('aligned-states-and-endpoints', scene_aligned_states_and_endpoints),
                 ('first-row-input-jacobian', scene_first_row_input_jacobian)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
