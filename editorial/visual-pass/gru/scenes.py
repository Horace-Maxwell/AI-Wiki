import ast, json, re, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('gru')
gru = ns['gru']
wi, wh, bi_v, bh_v = ns['wi'], ns['wh'], ns['bi'], ns['bh']

mdx_code = re.findall(r'```python\n(.*?)```', (R / 'src' / 'content' / 'articles' / 'en' / 'gru.mdx').read_text(), re.S)[0]
call_m = re.search(r'gru\((\[[^\]]+\]),\s*(\[[^\]]+\])', mdx_code)
x0 = ast.literal_eval(call_m.group(1))
h0 = ast.literal_eval(call_m.group(2))
uh0 = (wh[2 * len(h0):] @ np.array(h0, dtype=float)).tolist()

res_bef = gru(x0, h0, wi, wh, bi_v, bh_v, 'before')
res_aft = gru(x0, h0, wi, wh, bi_v, bh_v, 'after')

PRE_B = res_bef['pre'].tolist()
PRE_A = res_aft['pre'].tolist()
H_B = res_bef['h'].tolist()
H_A = res_aft['h'].tolist()
J_B = res_bef['jacobian'].tolist()
J_A = res_aft['jacobian'].tolist()
R_VAL = res_bef['r'].tolist()
Z_VAL = res_bef['z'].tolist()

OUT = R / 'public' / 'anim' / 'gru'
dims = {}


# Shared colour convention across both scenes (one colour per meaning):
# BLUE = reset-before (Cho 2014), TEAL = reset-after (PyTorch 2.8)


def scene_reset_before_vs_after_states():
    sc = Scene(bi('Same weights, two reset orders: pre vs new h',
                  '相同权重、两种重置顺序：预激活与新状态'), h=322)

    # Legend
    sc.rect('leg-b', 18, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-bt', 32, 29, bi('reset-before', '前置重置'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-a', 156, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-at', 170, 29, bi('reset-after', '后置重置'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=38, y=54, w=188, h=124,
              xlim=(0.40, 4.55), ylim=(0.0, 1.65),
              xticks=[], yticks=[0, 0.5, 1, 1.5],
              xlabel=bi('coordinate', '坐标分量'), ylabel=bi('value', '数值'), shown=False)

    y0 = ax.Y(0.0)
    cats = [bi('pre₀', '预激活₀'), bi('pre₁', '预激活₁'), bi('new h[0]', '新 h[0]'), bi('new h[1]', '新 h[1]')]
    cxs = [0.88, 1.93, 2.96, 4.16]
    vb = [PRE_B[0], PRE_B[1], H_B[0], H_B[1]]
    va = [PRE_A[0], PRE_A[1], H_A[0], H_A[1]]
    bw = 11
    for i, lbl in enumerate(cats):
        cx = ax.X(cxs[i])
        sc.line(f'xtk-{i}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y0 + 16, lbl, size=13, color=GREY, o=0)
        yb = ax.Y(vb[i])
        ya = ax.Y(va[i])
        sc.rect(f'bb-{i}', cx - bw - 1, yb, bw, y0 - yb, fill=BLUE, fill_opacity=0.86, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.rect(f'ba-{i}', cx + 1, ya, bw, y0 - ya, fill=TEAL, fill_opacity=0.86, stroke=TEAL, sw=1.2, rx=2, o=0)

    # Right summary card
    sc.rect('card', 236, 48, 158, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 66, f'r=({R_VAL[0]:g},{R_VAL[1]:g}), z=({Z_VAL[0]:g},{Z_VAL[1]:g})', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 94, bi(f'bef pre: ({PRE_B[0]:g}, {PRE_B[1]:g})', f'前置预激活: ({PRE_B[0]:g}, {PRE_B[1]:g})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 315, 118, bi(f'aft pre: ({PRE_A[0]:g}, {PRE_A[1]:g})', f'后置预激活: ({PRE_A[0]:g}, {PRE_A[1]:g})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 315, 148, bi(f'bef h≈({H_B[0]:.3f},{H_B[1]:.3f})', f'前置 h≈({H_B[0]:.3f},{H_B[1]:.3f})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 315, 174, bi(f'aft h≈({H_A[0]:.3f},{H_A[1]:.3f})', f'后置 h≈({H_A[0]:.3f},{H_A[1]:.3f})'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar (matches step 4 caption)
    sc.rect('bar', 12, 250, 376, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('In this example, same weights and gates do not',
               '本例中，相同的数值权重与门值在改变重置顺序后'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('reproduce the same cell across reset orders',
               '并没有复现同一个 GRU 单元'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: reset-before preactivations (1.5, 0.25)
    s1 = ax.show(1)
    s1.update({
        'leg-b': {'o': 1}, 'leg-bt': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'bb-0': {'o': 1, 'stroke': YELLOW}, 'bb-1': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With h = ({h0[0]:g}, {h0[1]:g}), r = ({R_VAL[0]:g}, {R_VAL[1]:g}), and swap matrix U, reset-before gates first then swaps, giving preactivations ({PRE_B[0]:g}, {PRE_B[1]:g}).',
                 f'在 h = ({h0[0]:g}, {h0[1]:g})、r = ({R_VAL[0]:g}, {R_VAL[1]:g}) 与交换矩阵 U 下，前置重置先门控再交换，得预激活 ({PRE_B[0]:g}, {PRE_B[1]:g})。'), s1)

    # Step 2: reset-after preactivations (0.5, 0.75)
    sc.change(bi(f'Reset-after swaps h to ({uh0[0]:g}, {uh0[1]:g}) first and then multiplies by r, giving different preactivations ({PRE_A[0]:g}, {PRE_A[1]:g}) before tanh.',
                 f'后置重置先把 h 交换为 ({uh0[0]:g}, {uh0[1]:g}) 再乘以 r，在进 tanh 之前预激活就已变为 ({PRE_A[0]:g}, {PRE_A[1]:g})。'), {
        'bb-0': {'stroke': BLUE}, 'bb-1': {'stroke': BLUE}, 'r1': {'fill': BLUE},
        'leg-a': {'o': 1}, 'leg-at': {'o': 1},
        'ba-0': {'o': 1, 'stroke': YELLOW}, 'ba-1': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Resulting new states diverge
    sc.change(bi(f'Blending with z = ({Z_VAL[0]:g}, {Z_VAL[1]:g}) gives new state ≈ ({H_B[0]:.3f}, {H_B[1]:.3f}) for reset-before versus ≈ ({H_A[0]:.3f}, {H_A[1]:.3f}) for reset-after.',
                 f'按 z = ({Z_VAL[0]:g}, {Z_VAL[1]:g}) 混合后，前置重置新状态约为 ({H_B[0]:.3f}, {H_B[1]:.3f})，后置重置则约为 ({H_A[0]:.3f}, {H_A[1]:.3f})。'), {
        'ba-0': {'stroke': TEAL}, 'ba-1': {'stroke': TEAL}, 'r2': {'fill': TEAL},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1}, 'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'bb-2': {'o': 1, 'stroke': YELLOW}, 'bb-3': {'o': 1, 'stroke': YELLOW},
        'ba-2': {'o': 1, 'stroke': YELLOW}, 'ba-3': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (matches bar)
    sc.change(bi('In this example, the same numerical weights and gates do not reproduce the same GRU cell when the reset placement changes.',
                 '本例中，相同的数值权重与门值在重置顺序改变后并没有复现同一个 GRU 单元。'), {
        'bb-2': {'stroke': BLUE}, 'bb-3': {'stroke': BLUE},
        'ba-2': {'stroke': TEAL}, 'ba-3': {'stroke': TEAL},
        'r3': {'fill': BLUE}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_gru_state_jacobian_comparison():
    sc = Scene(bi('Full 2×2 state Jacobian: before vs after',
                  '完整 2×2 状态雅可比：前置与后置对比'), h=322)

    # Legend
    sc.rect('leg-b', 18, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-bt', 32, 29, bi('reset-before', '前置重置'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-a', 156, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-at', 170, 29, bi('reset-after', '后置重置'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(0.4, 4.6), ylim=(0.0, 0.58),
              xticks=[], yticks=[0, 0.2, 0.4],
              xlabel=bi('Jacobian entry', '雅可比元素'), ylabel=bi('entry value', '元素值'), shown=False)

    y0 = ax.Y(0.0)
    cats = ['J₀₀', 'J₀₁', 'J₁₀', 'J₁₁']
    vb = [J_B[0][0], J_B[0][1], J_B[1][0], J_B[1][1]]
    va = [J_A[0][0], J_A[0][1], J_A[1][0], J_A[1][1]]
    bw = 13
    for i, lbl in enumerate(cats):
        cx = ax.X(i + 1)
        sc.line(f'xtk-{i}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y0 + 16, lbl, size=13, color=GREY, weight=700, o=0)
        yb = ax.Y(vb[i])
        ya = ax.Y(va[i])
        sc.rect(f'bb-{i}', cx - bw - 1, yb, bw, y0 - yb, fill=BLUE, fill_opacity=0.86, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.rect(f'ba-{i}', cx + 1, ya, bw, y0 - ya, fill=TEAL, fill_opacity=0.86, stroke=TEAL, sw=1.2, rx=2, o=0)

    # Right summary card
    sc.rect('card', 220, 44, 172, 174, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 62, 'J = diag(z) + diag(1−z)Dₙ', size=13, color=GREY, weight=700, o=0)
    sc.text('ch2', 306, 81, bi('here D_z = 0', '本例 D_z = 0'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 106, f'J₀₀ = J₁₁ = {J_B[0][0]:g}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 306, 132, bi(f'bef off: ≈{J_B[0][1]:.3f}, {J_B[1][0]:.3f}', f'前置非对角: ≈{J_B[0][1]:.3f},{J_B[1][0]:.3f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 306, 158, bi(f'aft off: ≈{J_A[0][1]:.3f}, {J_A[1][0]:.3f}', f'后置非对角: ≈{J_A[0][1]:.3f},{J_A[1][0]:.3f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 306, 188, bi('Dₙ tracks reset order', 'Dₙ 随重置顺序改变'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar (matches step 4 caption)
    sc.rect('bar', 12, 250, 376, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('diag(z) is only the direct carry term; here',
               'diag(z) 只是直接保留项；本例中完整雅可比'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('full Jacobian off-diagonals reflect reset order',
               '的非对角项取决于所选的重置顺序'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Diagonal entries J00 = J11 = 0.5 from diag(z)
    s1 = ax.show(1)
    s1.update({
        'leg-b': {'o': 1}, 'leg-bt': {'o': 1}, 'leg-a': {'o': 1}, 'leg-at': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1}, 'ch2': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'bb-0': {'o': 1, 'stroke': YELLOW}, 'ba-0': {'o': 1, 'stroke': YELLOW},
        'bb-3': {'o': 1, 'stroke': YELLOW}, 'ba-3': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With D_z = 0 here, both conventions share diagonal entries J₀₀ = J₁₁ = {J_B[0][0]:g} from the direct carry term diag(z).',
                 f'本例 D_z = 0，两种约定的对角项 J₀₀ = J₁₁ = {J_B[0][0]:g} 相同，都来自直接保留项 diag(z)。'), s1)

    # Step 2: Reset-before off-diagonals
    sc.change(bi(f'In reset-before, candidate differentiation Dₙ adds off-diagonal entries J₀₁ ≈ {J_B[0][1]:.3f} and J₁₀ ≈ {J_B[1][0]:.3f}.',
                 f'前置重置下，候选导数 Dₙ 带来非对角项 J₀₁ ≈ {J_B[0][1]:.3f} 与 J₁₀ ≈ {J_B[1][0]:.3f}。'), {
        'bb-0': {'stroke': BLUE}, 'ba-0': {'stroke': TEAL},
        'bb-3': {'stroke': BLUE}, 'ba-3': {'stroke': TEAL}, 'r1': {'fill': WHITE},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1}, 'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'bb-1': {'o': 1, 'stroke': YELLOW}, 'bb-2': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Reset-after off-diagonals differ
    sc.change(bi(f'In reset-after, differentiating the reset-after order shifts those entries to J₀₁ ≈ {J_A[0][1]:.3f} and J₁₀ ≈ {J_A[1][0]:.3f}.',
                 f'后置重置按不同顺序求导，这两项变为 J₀₁ ≈ {J_A[0][1]:.3f} 与 J₁₀ ≈ {J_A[1][0]:.3f}。'), {
        'bb-1': {'stroke': BLUE}, 'bb-2': {'stroke': BLUE}, 'r2': {'fill': BLUE},
        'ba-1': {'o': 1, 'stroke': YELLOW}, 'ba-2': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (matches bar)
    sc.change(bi('diag(z) is only the direct carry term; here the full state Jacobian’s off-diagonal entries depend on the chosen reset order.',
                 'diag(z) 只是直接保留项；本例中完整状态雅可比的非对角项取决于所选的重置顺序。'), {
        'ba-1': {'stroke': TEAL}, 'ba-2': {'stroke': TEAL},
        'r3': {'fill': TEAL}, 'r4': {'fill': GREY},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('reset-before-vs-after-states', scene_reset_before_vs_after_states),
                 ('gru-state-jacobian-comparison', scene_gru_state_jacobian_comparison)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
