import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('rnn')
rnn = ns['rnn']
X = ns['x']
WX = ns['wx']
WH = ns['wh']
BIAS = ns['b']

STATES = ns['states'].tolist()
first_arr = ns['first']
second_arr = ns['second']
reset_states = ns['reset_states'].tolist()
READOUT = [s[0] - s[1] for s in STATES]
CHUNK_MATCH = (first_arr.tolist() + second_arr.tolist()) == STATES

ORANGE = '#ffa657'
OUT = R / 'public' / 'anim' / 'rnn'
dims = {}


def sminus(s):
    return str(s).replace('-', '−')


def scene_carried_state_vs_reset():
    sc = Scene(bi('Carrying memory forward vs wiping each step',
                  '把记忆往后传，与每一步都清零的差别'), h=322)

    # Legend: BLUE = carried h1, ORANGE = wiped h1
    sc.rect('leg-c', 20, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-ct', 34, 29, bi('carry memory h₁', '传递记忆 h₁'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-r', 184, 20, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-rt', 198, 29, bi('wipe to 0 each step', '每步清零重来'), size=13, color=ORANGE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=162, h=124,
              xlim=(-0.6, 3.6), ylim=(-0.65, 0.9),
              xticks=[], yticks=[-0.5, 0, 0.5],
              xlabel='', ylabel=bi('first slot h₁', '第一记忆格 h₁'), shown=False)
    sc.line('zline', ax.X(-0.6), ax.Y(0), ax.X(3.6), ax.Y(0), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.text('xl-t', 129, ax.Y(-0.65) + 34, bi('step t (1, 0, −1, 2)', '时间步 t（1, 0, −1, 2）'), size=13, color=GREY, o=0)

    y0 = ax.Y(0)
    for t in range(4):
        cx = ax.X(t)
        sc.line(f'xtk-{t}', cx, ax.Y(-0.65), cx, ax.Y(-0.65) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{t}', cx, ax.Y(-0.65) + 16, f't_{t + 1}', size=13, color=GREY, o=0)
        vc = STATES[t][0]
        vr = reset_states[t][0]
        yc = ax.Y(vc)
        sc.rect(f'bc-{t}', cx - 11, min(yc, y0), 10, abs(y0 - yc),
                fill=BLUE, fill_opacity=0.84, stroke=BLUE, sw=1.2, rx=1, o=0)
        if abs(vr) > 1e-6:
            yr = ax.Y(vr)
            sc.rect(f'br-{t}', cx + 1, min(yr, y0), 10, abs(y0 - yr),
                    fill=ORANGE, fill_opacity=0.84, stroke=ORANGE, sw=1.2, rx=1, o=0)
        else:
            sc.circle(f'br-{t}', cx + 6, y0, 3.5, fill=ORANGE, stroke=YELLOW, sw=1.3, o=0)

    # Right summary card
    sc.rect('card', 220, 48, 174, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, bi('2-slot memory layer', '两格循环记忆层'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 90, f't_1: ≈ ({STATES[0][0]:.3f}, {sminus(f"{STATES[0][1]:.3f}")})', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 114, bi(f't_2 carry: ({STATES[1][0]:.3f},{sminus(f"{STATES[1][1]:.3f}")})',
                              f't_2 传递: ({STATES[1][0]:.3f},{sminus(f"{STATES[1][1]:.3f}")})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 307, 140, bi(f't_2 wipe: (0, {reset_states[1][1]:.3f})',
                              f't_2 清零: (0, {reset_states[1][1]:.3f})'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r4', 307, 164, bi(f't_4 carry h_1 ≈ {STATES[3][0]:.3f}',
                              f't_4 传递 h_1 ≈ {STATES[3][0]:.3f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r5', 307, 188, bi(f't_4 wipe h_1 ≈ {reset_states[3][0]:.3f}',
                              f't_4 清零 h_1 ≈ {reset_states[3][0]:.3f}'), size=13, color=ORANGE, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 250, 368, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Wiping memory each step runs without any error,',
               '每一步清零重算虽然不会触发程序报错，'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('yet silently throws away past context.',
               '却会悄悄丢掉前面传下来的上下文。'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Carried state trajectory
    s1 = ax.show(1)
    s1.update({
        'leg-c': {'o': 1}, 'leg-ct': {'o': 1},
        'zline': {'o': 1}, 'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    for t in range(4):
        s1[f'xtk-{t}'] = {'o': 1}
        s1[f'xtl-{t}'] = {'o': 1}
        s1[f'bc-{t}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'In this made-up 4-step sequence, carrying memory forward starts at ({STATES[0][0]:.3f}, {sminus(f"{STATES[0][1]:.3f}")}) on step 1 and updates at every step (blue bars).',
                 f'在这段 4 步虚构序列上，把记忆往后传时，第 1 步状态约为 ({STATES[0][0]:.3f}, {sminus(f"{STATES[0][1]:.3f}")})，随后逐步更新（蓝柱）。'), s1)

    # Step 2: Wipe-each-step at t2
    s2 = {'r1': {'fill': BLUE},
          'leg-r': {'o': 1}, 'leg-rt': {'o': 1},
          'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
          'br-0': {'o': 1, 'stroke': ORANGE}, 'br-1': {'o': 1, 'stroke': YELLOW}}
    for t in range(4):
        s2[f'bc-{t}'] = {'stroke': YELLOW if t == 1 else BLUE}
    sc.change(bi(f'At step t₂ the new input is zero: carried memory still gives ({STATES[1][0]:.3f}, {sminus(f"{STATES[1][1]:.3f}")}), while wiping memory leaves (0, {reset_states[1][1]:.3f}).',
                 f'到 t₂ 时新输入为零：传递记忆仍算出 ({STATES[1][0]:.3f}, {sminus(f"{STATES[1][1]:.3f}")})，若先清零就只剩 (0, {reset_states[1][1]:.3f})。'), s2)

    # Step 3: Remaining wiped steps t3, t4
    s3 = {'r2': {'fill': BLUE}, 'r3': {'fill': ORANGE}, 'bc-1': {'stroke': BLUE}, 'br-1': {'stroke': ORANGE},
          'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
          'br-2': {'o': 1, 'stroke': YELLOW}, 'br-3': {'o': 1, 'stroke': YELLOW}}
    sc.change(bi(f'On steps t₃ and t₄, the wiped run keeps drifting: by t₄ its first memory slot hits {reset_states[3][0]:.3f} instead of carried {STATES[3][0]:.3f}.',
                 f'继续走到 t₃ 和 t₄，清零重算一路偏离：t₄ 时第一格变成 {reset_states[3][0]:.3f}，而非传递记忆的 {STATES[3][0]:.3f}。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Accidentally wiping memory before each step can still run without a crash or shape mismatch, yet silently drops past context.',
                 '不小心在每步前把记忆清零，程序可能照跑不报错，却把前文留下的记忆全丢了。'), {
        'r4': {'fill': BLUE}, 'r5': {'fill': ORANGE},
        'br-2': {'stroke': ORANGE}, 'br-3': {'stroke': ORANGE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_chunk_carry_and_readout():
    sc = Scene(bi('Handing off memory across a sequence split',
                  '把序列切成两段，交接终态就能接上整段计算'), h=322)

    # Legend: TEAL = part 1 (t1, t2), PURPLE = part 2 + handoff (t3, t4)
    sc.rect('leg-1', 18, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-1t', 32, 29, bi('part 1 (t_1, t_2)', '前半段 (t_1, t_2)'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-2', 164, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-2t', 178, 29, bi('part 2 + handoff (t_3, t_4)', '后半段接终态 (t_3, t_4)'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=162, h=124,
              xlim=(-0.6, 3.6), ylim=(-1.15, 1.45),
              xticks=[], yticks=[-1, 0, 1],
              xlabel='', ylabel=bi('output h₁−h₂', '输出 h₁−h₂'), shown=False)
    sc.line('zline', ax.X(-0.6), ax.Y(0), ax.X(3.6), ax.Y(0), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.text('xl-t', 129, ax.Y(-1.15) + 34, bi('time step t', '时间步 t'), size=13, color=GREY, o=0)

    xb = (ax.X(1) + ax.X(2)) / 2
    sc.line('split-l', xb, ax.Y(1.45), xb, ax.Y(-1.15), color=YELLOW, sw=1.4, dash='4 3', o=0)

    y0 = ax.Y(0)
    for t in range(4):
        cx = ax.X(t)
        sc.line(f'xtk-{t}', cx, ax.Y(-1.15), cx, ax.Y(-1.15) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{t}', cx, ax.Y(-1.15) + 16, f't_{t + 1}', size=13, color=GREY, o=0)
        vr = READOUT[t]
        yr = ax.Y(vr)
        col = TEAL if t < 2 else PURPLE
        sc.rect(f'ro-{t}', cx - 10, min(yr, y0), 20, abs(y0 - yr),
                fill=col, fill_opacity=0.84, stroke=col, sw=1.2, rx=2, o=0)

    # Right summary card
    sc.rect('card', 220, 48, 172, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 66, bi('split handoff check', '分段交接核对'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 90, f't_1, t_2: ≈ {READOUT[0]:.3f}, {READOUT[1]:.3f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 306, 114, bi(f'end h ≈ ({STATES[1][0]:.3f}, {sminus(f"{STATES[1][1]:.3f}")})',
                              f'终态 h ≈ ({STATES[1][0]:.3f}, {sminus(f"{STATES[1][1]:.3f}")})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 306, 140, f't_3, t_4: ≈ {sminus(f"{READOUT[2]:.3f}")}, {READOUT[3]:.3f}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 306, 164, bi('handoff = full run', '分段交接 = 一次跑完'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 306, 188, bi('same weights all 4 steps', '四步共用同一套权重'), size=13, color=WHITE, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 12, 250, 376, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Handing off part 1’s end memory matches a full run,',
               '只要权重与相关状态保持不变，'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('as long as weights and state stay unchanged',
               '把前半段终态交接给后半段就等于整段连跑'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Part 1 (t1, t2)
    s1 = ax.show(1)
    s1.update({
        'leg-1': {'o': 1}, 'leg-1t': {'o': 1},
        'zline': {'o': 1}, 'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'ro-0': {'o': 1, 'stroke': YELLOW}, 'ro-1': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Run the first half (t₁, t₂): the readout (first memory slot minus second) is {READOUT[0]:.3f} and {READOUT[1]:.3f}, ending with memory ({STATES[1][0]:.3f}, {sminus(f"{STATES[1][1]:.3f}")}).',
                 f'先跑前半段（t₁、t₂）：读出值（记忆第一格减第二格）约为 {READOUT[0]:.3f}、{READOUT[1]:.3f}，停在终态 ({STATES[1][0]:.3f}, {sminus(f"{STATES[1][1]:.3f}")})。'), s1)

    # Step 2: Split line + Part 2 with handed-off h
    s2 = {'ro-0': {'stroke': TEAL}, 'ro-1': {'stroke': TEAL},
          'r1': {'fill': TEAL}, 'r2': {'fill': TEAL},
          'leg-2': {'o': 1}, 'leg-2t': {'o': 1}, 'split-l': {'o': 1, 'stroke': YELLOW},
          'xtk-2': {'o': 1}, 'xtl-2': {'o': 1}, 'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
          'ro-2': {'o': 1, 'stroke': YELLOW}, 'ro-3': {'o': 1, 'stroke': YELLOW},
          'r3': {'o': 1, 'fill': YELLOW}}
    sc.change(bi(f'Hand that ending memory across the dashed cut as part two’s starting state: t₃ and t₄ output {sminus(f"{READOUT[2]:.3f}")} and {READOUT[3]:.3f}.',
                 f'把这份终态跨过虚线交给后半段当起点：t₃ 与 t₄ 的输出依次为 {sminus(f"{READOUT[2]:.3f}")} 与 {READOUT[3]:.3f}。'), s2)

    # Step 3: Exact match with full pass + shared parameters
    s3 = {'ro-2': {'stroke': PURPLE}, 'ro-3': {'stroke': PURPLE},
          'r3': {'fill': PURPLE}, 'split-l': {'stroke': GREY},
          'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}}
    assert CHUNK_MATCH
    sc.change(bi('Joining the two halves matches running all four steps at once, and every step reuses the exact same weight matrices and bias.',
                 '把前后两段拼起来，结果与四步一口气跑完分毫不差；而且四步始终共用同一套权重。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Handing off the first part’s final memory reproduces the full forward pass whenever the weights and all relevant state stay unchanged.',
                 '只要权重和全部相关状态没有改动，交接前一段的终态就能原样接上整段前向计算。'), {
        'r4': {'fill': PURPLE}, 'r5': {'fill': WHITE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('carried-state-vs-reset', scene_carried_state_vs_reset),
                 ('chunk-carry-and-readout', scene_chunk_carry_and_readout)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
