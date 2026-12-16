import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('initialization')
loss_gradient = ns['loss_gradient']
train = ns['train']

p_zero = [0] * 7
p_matched = [0.2, 0.2, 0, 0, 0.1, 0.1, 0]
p_diff = [-0.5, 0.5, 0, 0, -0.5, 0.5, 0]
p_unequal_v = [0.2, 0.2, 0, 0, 0.1, 0.3, 0]

h_zero = train(p_zero, 40)
h_matched = train(p_matched, 40)
h_diff = train(p_diff, 40)

eq_zero = h_zero[-1][0][0] == h_zero[-1][0][1]
eq_matched = h_matched[-1][0][0] == h_matched[-1][0][1]
eq_diff = h_diff[-1][0][0] == h_diff[-1][0][1]

_, g_matched = loss_gradient(p_matched)
_, g_unequal = loss_gradient(p_unequal_v)


def fmt_f(v, n=3):
    return f'{v:.{n}f}'.replace('-', '−')


OUT = R / 'public' / 'anim' / 'initialization'
dims = {}


def scene_symmetry_and_zero_stationary():
    sc = Scene(bi('Identical units stay stuck as twins',
                  '起点完全相同的神经元会一直同步变化'), h=320)

    # Legend
    sc.line('lg1-l', 18, 36, 36, 36, color=RED, sw=2.4, o=0)
    sc.text('lg1-t', 42, 40, bi('all zero', '全零起点'), size=13, color=RED, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 112, 36, 130, 36, color=BLUE, sw=2.4, o=0)
    sc.text('lg2-t', 136, 40, bi('identical twins', '完全同值'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg3-l', 252, 36, 270, 36, color=TEAL, sw=2.4, o=0)
    sc.text('lg3-t', 276, 40, bi('different', '不同起点'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=150, h=124,
              xlim=(0.0, 40.0), ylim=(0.0, 0.56),
              xticks=[0, 10, 20, 30, 40], yticks=[0, 0.25, 0.5],
              xlabel=bi('step', '更新步数'), ylabel=bi('error L', '误差 L'), shown=False)

    steps = list(range(41))
    sc.polyline('c-zero', ax.pts(steps, [l for _, l in h_zero]), color=RED, sw=2.3, o=0)
    sc.polyline('c-match', ax.pts(steps, [l for _, l in h_matched]), color=BLUE, sw=2.3, o=0)
    sc.polyline('c-diff', ax.pts(steps, [l for _, l in h_diff]), color=TEAL, sw=2.3, o=0)

    sc.circle('d-zero', ax.X(40), ax.Y(h_zero[-1][1]), 4.4, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('d-match', ax.X(40), ax.Y(h_matched[-1][1]), 4.4, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('d-diff', ax.X(40), ax.Y(h_diff[-1][1]), 4.4, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 220, 56, 172, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 74, bi('40 steps, rate 0.2', '40 步，步长 0.2'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 98, bi('all zero: stays 0.5', '全零: 停在 0.5'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 306, 122, bi(f'twins: {fmt_f(h_matched[0][1])} → {fmt_f(h_matched[-1][1])}', f'同值: {fmt_f(h_matched[0][1])} → {fmt_f(h_matched[-1][1])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 306, 142, bi(f'still copies: {"yes" if eq_matched else "no"}', f'仍是副本: {"是" if eq_matched else "否"}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 306, 168, bi(f'diff: {fmt_f(h_diff[0][1])} → {fmt_f(h_diff[-1][1])}', f'不同: {fmt_f(h_diff[0][1])} → {fmt_f(h_diff[-1][1])}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 306, 188, bi(f'still copies: {"yes" if eq_diff else "no"}', f'仍是副本: {"是" if eq_diff else "否"}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Matching units act like one; break ties at the start',
               '完全相同的单元只相当于一个；初始化需打破对称'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Zero start stays stationary at 0.5
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1},
        'c-zero': {'o': 1, 'stroke': YELLOW}, 'd-zero': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('In this made-up two-point, two-unit network, starting every weight at 0 cancels all updates, leaving error stuck at 0.5.',
                 '在这个两点两单元的虚构网络里，把所有参数都设成 0 会让更新量全为 0，误差一直卡在 0.5。'), s1)

    # Step 2: Matched nonzero units move yet stay identical
    sc.change(bi(f'Starting both units with identical nonzero weights cuts error from {fmt_f(h_matched[0][1])} to {fmt_f(h_matched[-1][1])}, yet the two units stay identical copies for all 40 steps.',
                 f'给两个单元相同的非零初值虽能把误差从 {fmt_f(h_matched[0][1])} 降到 {fmt_f(h_matched[-1][1])}，但整整 40 步它们始终是同一个副本。'), {
        'c-zero': {'stroke': RED}, 'd-zero': {'fill': RED}, 'r1': {'fill': RED},
        'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'c-match': {'o': 1, 'stroke': YELLOW}, 'd-match': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Different units break symmetry and drop to ~0.023
    sc.change(bi(f'Starting the two units differently lets them specialize, cutting error from {fmt_f(h_diff[0][1])} down to {fmt_f(h_diff[-1][1])} on this tiny task.',
                 f'让两个单元从不同起点出发，它们才能分工不同，在这个小任务上把误差从 {fmt_f(h_diff[0][1])} 降到 {fmt_f(h_diff[-1][1])}。'), {
        'c-match': {'stroke': BLUE}, 'd-match': {'fill': BLUE}, 'r2': {'fill': BLUE}, 'r3': {'fill': BLUE},
        'lg3-l': {'o': 1}, 'lg3-t': {'o': 1},
        'c-diff': {'o': 1, 'stroke': YELLOW}, 'd-diff': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Scope caveat
    sc.change(bi('In this small example, all-zero stalls because the data balance out; in general, biases can start at zero when weights differ.',
                 '在这个小例子里，全零停滞源于数据恰好对称抵消；一般只要连接权重不同，偏置仍可以从零开始。'), {
        'c-diff': {'stroke': TEAL}, 'd-diff': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_unequal_outgoing_breaks_symmetry():
    sc = Scene(bi('Different output weights split twin inputs',
                  '只要输出权重不同，相同输入也会立刻分化'), h=320)

    # Legend
    sc.rect('lg1-b', 18, 30, 12, 12, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 36, 40, bi('output (0.1, 0.1)', '输出权重 (0.1, 0.1)'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 186, 30, 12, 12, fill=PURPLE, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 204, 40, bi('output (0.1, 0.3)', '输出权重 (0.1, 0.3)'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=52, y=72, w=156, h=124,
              xlim=(0.4, 2.6), ylim=(-0.085, 0.01),
              xticks=[1, 2], yticks=[-0.08, -0.04, 0],
              xlabel=bi('hidden unit', '隐藏单元'), ylabel=bi('weight slope', '权重梯度'), shown=False)

    y0 = ax.Y(0.0)
    sc.line('z0-h', ax.X(0.4), y0, ax.X(2.6), y0, color=DIM, sw=1.1, dash='3 3', o=0)

    bw = 18
    for j in range(2):
        cx = ax.X(j + 1)
        ym = ax.Y(g_matched[j])
        yu = ax.Y(g_unequal[j])
        sc.rect(f'bm{j}', cx - bw - 2, y0, bw, ym - y0, fill=BLUE, stroke=WHITE, sw=0.8, rx=2, o=0)
        sc.rect(f'bu{j}', cx + 2, y0, bw, yu - y0, fill=PURPLE, stroke=WHITE, sw=0.8, rx=2, o=0)

    # Right summary card
    sc.rect('card', 220, 56, 172, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 74, bi('Input weights both 0.2', '输入权重同为 0.2'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 98, bi(f'same out: {fmt_f(g_matched[0])}', f'同输出: {fmt_f(g_matched[0])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 306, 124, bi(f'0.1 vs 0.3: {fmt_f(g_unequal[0])}', f'0.1 对 0.3: {fmt_f(g_unequal[0])}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 306, 144, bi(f'and {fmt_f(g_unequal[1])} (3×)', f'与 {fmt_f(g_unequal[1])}（3 倍）'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 306, 170, bi('slope × output weight', '梯度会乘上输出权重'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 306, 196, bi('seed ≠ right scale', '固定种子 ≠ 尺度合适'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Units stay twins only if every connection matches',
               '只有输入、偏置与输出连接全相同时，单元才会锁死'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Matched outgoing v=(0.1, 0.1) -> equal gradients
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'z0-h': {'o': 1},
        'bm0': {'o': 1, 'fill': YELLOW}, 'bm1': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In our made-up two-unit layer, give both units input weight 0.2 and output weight 0.1: both get the same first slope, {fmt_f(g_matched[0])}.',
                 f'在这个双单元虚构层里，若输入权重都是 0.2、输出权重都是 0.1，两单元第一步收到的梯度同为 {fmt_f(g_matched[0])}。'), s1)

    # Step 2: Unequal outgoing v=(0.1, 0.3) -> gradients split 3x immediately
    sc.change(bi(f'Keep inputs at 0.2, but change the second output weight to 0.3: the first-step slopes split right away to {fmt_f(g_unequal[0])} and {fmt_f(g_unequal[1])}.',
                 f'保持输入权重 0.2 不变，仅把第二个输出权重改成 0.3，第一步梯度立刻分化为 {fmt_f(g_unequal[0])} 与 {fmt_f(g_unequal[1])}。'), {
        'bm0': {'fill': BLUE}, 'bm1': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'bu0': {'o': 1, 'fill': YELLOW}, 'bu1': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Why: slope scales by outgoing weight
    sc.change(bi('Because each hidden unit’s update multiplies by its outgoing weight, equal input weights alone do not lock two units together.',
                 '因为每个隐藏单元的更新量都要乘上它的输出权重，仅输入权重相等并不会把两个单元锁死。'), {
        'bu0': {'fill': PURPLE}, 'bu1': {'fill': PURPLE}, 'r2': {'fill': PURPLE}, 'r3': {'fill': PURPLE},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Seed vs rule caveat
    sc.change(bi('In this small example, symmetry needs every connection to match; also, fixing a random seed repeats a draw without fixing bad scale.',
                 '在这个小例子里，只有全部连接都相同才会锁死对称；另外，固定随机种子只保证复现，不代表初值尺度合适。'), {
        'r4': {'fill': PURPLE},
        'r5': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('symmetry-and-zero-stationary', scene_symmetry_and_zero_stationary),
                 ('unequal-outgoing-breaks-symmetry', scene_unequal_outgoing_breaks_symmetry)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
