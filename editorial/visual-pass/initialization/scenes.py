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

# Shared colour convention across both scenes:
# RED = zero start, BLUE = matched (v1=v2), TEAL = different start, PURPLE = unequal outgoing (v1!=v2)


def scene_symmetry_and_zero_stationary():
    sc = Scene(bi('Three starts over 40 steps (η = 0.2)',
                  '同一更新规则下三种起点的 40 步损失轨迹'), h=320)

    # Legend
    sc.line('lg1-l', 18, 36, 36, 36, color=RED, sw=2.4, o=0)
    sc.text('lg1-t', 42, 40, bi('zero', '全零'), size=13, color=RED, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 100, 36, 118, 36, color=BLUE, sw=2.4, o=0)
    sc.text('lg2-t', 124, 40, bi('matched', '相同单元'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg3-l', 206, 36, 224, 36, color=TEAL, sw=2.4, o=0)
    sc.text('lg3-t', 230, 40, bi('different', '不同起点'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=150, h=124,
              xlim=(0.0, 40.0), ylim=(0.0, 0.56),
              xticks=[0, 10, 20, 30, 40], yticks=[0, 0.25, 0.5],
              xlabel=bi('step', '步数'), ylabel=bi('loss L', '损失 L'), shown=False)

    steps = list(range(41))
    sc.polyline('c-zero', ax.pts(steps, [l for _, l in h_zero]), color=RED, sw=2.3, o=0)
    sc.polyline('c-match', ax.pts(steps, [l for _, l in h_matched]), color=BLUE, sw=2.3, o=0)
    sc.polyline('c-diff', ax.pts(steps, [l for _, l in h_diff]), color=TEAL, sw=2.3, o=0)

    sc.circle('d-zero', ax.X(40), ax.Y(h_zero[-1][1]), 4.4, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('d-match', ax.X(40), ax.Y(h_matched[-1][1]), 4.4, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('d-diff', ax.X(40), ax.Y(h_diff[-1][1]), 4.4, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 224, 56, 168, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 74, bi('40 steps, η = 0.2', '40 步，η = 0.2'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 98, bi('zero: 0.5 → 0.5 (∇=0)', '全零: 0.5 → 0.5 (∇=0)'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 308, 122, bi(f'match: ≈{fmt_f(h_matched[0][1])}→≈{fmt_f(h_matched[-1][1])}', f'相同: ≈{fmt_f(h_matched[0][1])}→≈{fmt_f(h_matched[-1][1])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 308, 142, bi(f'w₁ = w₂ kept: {"yes" if eq_matched else "no"}', f'保持 w₁=w₂: {"是" if eq_matched else "否"}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 308, 168, bi(f'diff: ≈{fmt_f(h_diff[0][1])}→≈{fmt_f(h_diff[-1][1])}', f'不同: ≈{fmt_f(h_diff[0][1])}→≈{fmt_f(h_diff[-1][1])}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 308, 188, bi(f'w₁ = w₂ kept: {"yes" if eq_diff else "no"}', f'保持 w₁=w₂: {"是" if eq_diff else "否"}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Matched triples stay copies; all-zero stalls here',
               '全同三元组保持复制；本模型全零为驻点'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Zero start stays stationary at 0.5
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1},
        'c-zero': {'o': 1, 'stroke': YELLOW}, 'd-zero': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('On [(−1, −1), (1, 1)], all-zero has ∇L(0) = 0 (vⱼ = 0 blocks hidden grads, residuals cancel), so loss stays at 0.5.',
                 '在 [(−1, −1), (1, 1)] 上，全零起点满足 ∇L(0) = 0（vⱼ = 0 阻断隐藏层梯度，残差相互抵消），损失始终停在 0.5。'), s1)

    # Step 2: Matched nonzero units move yet stay identical
    sc.change(bi(f'Matched units drop loss from ≈ {fmt_f(h_matched[0][1])} to ≈ {fmt_f(h_matched[-1][1])}, yet matching (w, b, v) triples keep w₁ = w₂ across all 40 steps.',
                 f'相同非零单元损失从约 {fmt_f(h_matched[0][1])} 降至约 {fmt_f(h_matched[-1][1])}，但匹配的三元组使 w₁ = w₂ 始终保持。'), {
        'c-zero': {'stroke': RED}, 'd-zero': {'fill': RED}, 'r1': {'fill': RED},
        'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'c-match': {'o': 1, 'stroke': YELLOW}, 'd-match': {'o': 1},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Different units break symmetry and drop to ~0.023
    sc.change(bi(f'Different units drop from ≈ {fmt_f(h_diff[0][1])} to ≈ {fmt_f(h_diff[-1][1])} with w₁ ≠ w₂; this does not prove universal convergence or that random init beats a structured one.',
                 f'不同起点损失从约 {fmt_f(h_diff[0][1])} 降至约 {fmt_f(h_diff[-1][1])} 且 w₁ ≠ w₂；这不证明普遍收敛，或随机初始化必然优于结构化初始化。'), {
        'c-match': {'stroke': BLUE}, 'd-match': {'fill': BLUE}, 'r2': {'fill': BLUE}, 'r3': {'fill': BLUE},
        'lg3-l': {'o': 1}, 'lg3-t': {'o': 1},
        'c-diff': {'o': 1, 'stroke': YELLOW}, 'd-diff': {'o': 1},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Scope caveat
    sc.change(bi('All-zero stationarity is proved for this balanced data and loss, not a theorem that every zero-initialized model fails; biases can start at zero when weights differ.',
                 '全零驻点针对本平衡数据与损失证明，不是所有零初始化都失败；权重不同时偏置也可从零开始。'), {
        'c-diff': {'stroke': TEAL}, 'd-diff': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_unequal_outgoing_breaks_symmetry():
    sc = Scene(bi('Unequal outgoing v splits hidden gradients',
                  '输出权重不同时，相同输入权重立即收到不同梯度'), h=320)

    # Legend
    sc.rect('lg1-b', 18, 30, 12, 12, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 36, 40, bi('v = (0.1, 0.1)', '输出 v=(0.1, 0.1)'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 168, 30, 12, 12, fill=PURPLE, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 186, 40, bi('v = (0.1, 0.3)', '输出 v=(0.1, 0.3)'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=52, y=72, w=160, h=124,
              xlim=(0.4, 2.6), ylim=(-0.085, 0.01),
              xticks=[1, 2], yticks=[-0.08, -0.04, 0],
              xlabel=bi('unit j', '隐藏单元 j'), ylabel='∂L/∂wⱼ', shown=False)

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
    sc.rect('card', 222, 56, 170, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 74, bi('Same w=(0.2, 0.2)', '同输入 w=(0.2, 0.2)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 98, f'v=(.1,.1): ≈{fmt_f(g_matched[0])}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 124, f'v=(.1,.3): g₁≈{fmt_f(g_unequal[0])}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 307, 144, f'g₂ ≈ {fmt_f(g_unequal[1])} (3×)', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 307, 170, bi('∂L/∂wⱼ contains vⱼ', '隐藏梯度含输出权重 vⱼ'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 307, 196, bi('Seed ≠ good scale', '种子不决定尺度是否合适'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Symmetry needs matching (w, b, v), not just w',
               '对称性要求 (w, b, v) 全匹配，不只看输入权重'),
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
    sc.change(bi(f'With w = (0.2, 0.2), b = (0, 0), and matched v = (0.1, 0.1), both units receive identical step-0 gradient ≈ {fmt_f(g_matched[0])}.',
                 f'输入 w=(0.2, 0.2)、b=(0, 0) 且输出 v=(0.1, 0.1) 相同时，两单元第 0 步梯度同为约 {fmt_f(g_matched[0])}。'), s1)

    # Step 2: Unequal outgoing v=(0.1, 0.3) -> gradients split 3x immediately
    sc.change(bi(f'Keeping w = (0.2, 0.2) but setting v = (0.1, 0.3) splits gradients on step 0 to ≈ {fmt_f(g_unequal[0])} and ≈ {fmt_f(g_unequal[1])} (3× larger).',
                 f'保持 w=(0.2, 0.2) 但令 v=(0.1, 0.3)，第 0 步梯度立即分裂为约 {fmt_f(g_unequal[0])} 与约 {fmt_f(g_unequal[1])}（是 3 倍）。'), {
        'bm0': {'fill': BLUE}, 'bm1': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'bu0': {'o': 1, 'fill': YELLOW}, 'bu1': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Why: ∂L/∂wⱼ contains vⱼ
    sc.change(bi('Because ∂L/∂wⱼ multiplies by the outgoing weight vⱼ, equal incoming weights alone do not guarantee the units stay equal.',
                 '因为 ∂L/∂wⱼ 乘以输出权重 vⱼ，仅输入权重相等并不能保证两单元一直相等。'), {
        'bu0': {'fill': PURPLE}, 'bu1': {'fill': PURPLE}, 'r2': {'fill': PURPLE}, 'r3': {'fill': PURPLE},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Seed vs rule caveat
    sc.change(bi('Units stay copies only if whole (w, b, v) triples match; a random seed controls a draw, not whether the distribution or scale is appropriate.',
                 '只有整组 (w, b, v) 完全相同时单元才保持为副本；随机种子控制一次抽取，不决定分布或尺度是否合适。'), {
        'r4': {'fill': PURPLE},
        'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('symmetry-and-zero-stationary', scene_symmetry_and_zero_stationary),
                 ('unequal-outgoing-breaks-symmetry', scene_unequal_outgoing_breaks_symmetry)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
