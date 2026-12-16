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


def scene_reset_before_vs_after_states():
    sc = Scene(bi('Same weights, two reset gate orders',
                  '权重完全相同，重置先后改变输出'), h=322)

    # Legend
    sc.rect('leg-b', 18, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-bt', 32, 29, bi('gate before mix', '先门控再混合'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-a', 174, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-at', 188, 29, bi('gate after mix', '先混合再门控'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=38, y=54, w=186, h=124,
              xlim=(0.40, 4.55), ylim=(0.0, 1.65),
              xticks=[], yticks=[0, 0.5, 1, 1.5],
              xlabel=bi('coordinate slot', '坐标分量'), ylabel=bi('value', '数值'), shown=False)

    y0 = ax.Y(0.0)
    cats = [bi('in 1', '输入1'), bi('in 2', '输入2'), bi('out 1', '新态1'), bi('out 2', '新态2')]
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
    sc.rect('card', 232, 48, 162, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 313, 66, bi(f'reset {R_VAL[0]:g},{R_VAL[1]:g}; keep {Z_VAL[0]:g}', f'重置 {R_VAL[0]:g},{R_VAL[1]:g}；保留 {Z_VAL[0]:g}'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 313, 94, bi(f'before in: ({PRE_B[0]:g}, {PRE_B[1]:g})', f'先门控输入：({PRE_B[0]:g}, {PRE_B[1]:g})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 313, 118, bi(f'after in: ({PRE_A[0]:g}, {PRE_A[1]:g})', f'后门控输入：({PRE_A[0]:g}, {PRE_A[1]:g})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 313, 148, bi(f'before out: ({H_B[0]:.2f}, {H_B[1]:.2f})', f'先门控新态：({H_B[0]:.2f}, {H_B[1]:.2f})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 313, 174, bi(f'after out: ({H_A[0]:.2f}, {H_A[1]:.2f})', f'后门控新态：({H_A[0]:.2f}, {H_A[1]:.2f})'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 250, 376, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Even with identical weights and gate numbers,',
               '在这个小例子里，即使权重与门数值完全相同，'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('swapping reset order changes the GRU cell here',
               '改变重置门先后顺序也会算出不同的新状态'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: reset-before preactivations
    s1 = ax.show(1)
    s1.update({
        'leg-b': {'o': 1}, 'leg-bt': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'bb-0': {'o': 1, 'stroke': YELLOW}, 'bb-1': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Made-up example: applying reset weights ({R_VAL[0]:g}, {R_VAL[1]:g}) to old memory before swapping slots feeds ({PRE_B[0]:g}, {PRE_B[1]:g}) into the candidate curve.',
                 f'虚构例子：先按重置门 ({R_VAL[0]:g}, {R_VAL[1]:g}) 缩放旧状态再交换坐标，送入候选激活的值为 ({PRE_B[0]:g}, {PRE_B[1]:g})。'), s1)

    # Step 2: reset-after preactivations
    sc.change(bi(f'Swapping the old memory to ({uh0[0]:g}, {uh0[1]:g}) first and applying the reset gate second feeds ({PRE_A[0]:g}, {PRE_A[1]:g}) instead—already different.',
                 f'若先把旧状态交换为 ({uh0[0]:g}, {uh0[1]:g}) 再乘重置门，送入候选激活的值就变成 ({PRE_A[0]:g}, {PRE_A[1]:g})，尚未混合已不同。'), {
        'bb-0': {'stroke': BLUE}, 'bb-1': {'stroke': BLUE}, 'r1': {'fill': BLUE},
        'leg-a': {'o': 1}, 'leg-at': {'o': 1},
        'ba-0': {'o': 1, 'stroke': YELLOW}, 'ba-1': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Resulting new states diverge
    sc.change(bi(f'Blending half old memory and half candidate gives ({H_B[0]:.3f}, {H_B[1]:.3f}) for gate-before versus ({H_A[0]:.3f}, {H_A[1]:.3f}) for gate-after.',
                 f'把旧状态与候选各取一半混合后，先门控得到约 ({H_B[0]:.3f}, {H_B[1]:.3f})，后门控则得到约 ({H_A[0]:.3f}, {H_A[1]:.3f})。'), {
        'ba-0': {'stroke': TEAL}, 'ba-1': {'stroke': TEAL}, 'r2': {'fill': TEAL},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1}, 'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'bb-2': {'o': 1, 'stroke': YELLOW}, 'bb-3': {'o': 1, 'stroke': YELLOW},
        'ba-2': {'o': 1, 'stroke': YELLOW}, 'ba-3': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, loading the exact same weights and gates into a different reset-order formula does not reproduce the same GRU cell.',
                 '在这个小例子里，相同的数值权重与门值放进不同重置顺序的公式后，并不能复现同一个 GRU 单元。'), {
        'bb-2': {'stroke': BLUE}, 'bb-3': {'stroke': BLUE},
        'ba-2': {'stroke': TEAL}, 'ba-3': {'stroke': TEAL},
        'r3': {'fill': BLUE}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_gru_state_jacobian_comparison():
    sc = Scene(bi('How old memory nudges the next state',
                  '旧状态对新状态的完整灵敏度对比'), h=322)

    # Legend
    sc.rect('leg-b', 18, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-bt', 32, 29, bi('gate before mix', '先门控再混合'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-a', 174, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-at', 188, 29, bi('gate after mix', '先混合再门控'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=162, h=124,
              xlim=(0.4, 4.6), ylim=(0.0, 0.58),
              xticks=[], yticks=[0, 0.2, 0.4],
              xlabel=bi('sensitivity pair', '状态灵敏度项'), ylabel=bi('slope', '导数值'), shown=False)

    y0 = ax.Y(0.0)
    cats = ['1→1', '2→1', '1→2', '2→2']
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
    sc.text('ch', 306, 62, bi('Direct keep + candidate', '直接保留项 + 候选路径项'), size=13, color=GREY, weight=700, o=0)
    sc.text('ch2', 306, 81, bi('gates ignore old state', '本例门自身对旧态导数为 0'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 106, bi(f'same-slot 1→1, 2→2: {J_B[0][0]:g}', f'同位保留 1→1, 2→2：{J_B[0][0]:g}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 306, 132, bi(f'before cross: {J_B[0][1]:.3f}, {J_B[1][0]:.3f}', f'先门控交叉：{J_B[0][1]:.3f}, {J_B[1][0]:.3f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 306, 158, bi(f'after cross: {J_A[0][1]:.3f}, {J_A[1][0]:.3f}', f'后门控交叉：{J_A[0][1]:.3f}, {J_A[1][0]:.3f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 306, 188, bi('Cross slopes track order', '交叉灵敏度随重置顺序改变'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 250, 376, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('The keep gate is only the direct carry path; here',
               '保留门只是直接传递路径；在这个例子里，'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('cross-slot sensitivities depend on reset order',
               '完整的跨坐标灵敏度取决于所选的重置顺序'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Diagonal entries = 0.5
    s1 = ax.show(1)
    s1.update({
        'leg-b': {'o': 1}, 'leg-bt': {'o': 1}, 'leg-a': {'o': 1}, 'leg-at': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1}, 'ch2': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'bb-0': {'o': 1, 'stroke': YELLOW}, 'ba-0': {'o': 1, 'stroke': YELLOW},
        'bb-3': {'o': 1, 'stroke': YELLOW}, 'ba-3': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this example with zero gate-weight slopes, both formulas share same-slot sensitivities of {J_B[0][0]:g} from the direct keep path.',
                 f'在本例门权重导数为零的设置下，两种公式的同坐标灵敏度都等于直接保留比例 {J_B[0][0]:g}。'), s1)

    # Step 2: Reset-before cross sensitivities
    sc.change(bi(f'Because the candidate swaps coordinates, gate-before adds cross-slot sensitivities (Jacobian entries) of {J_B[0][1]:.3f} and {J_B[1][0]:.3f}.',
                 f'由于候选路径交换了两个坐标，先门控方式在雅可比矩阵（灵敏度表）中产生交叉项 {J_B[0][1]:.3f} 与 {J_B[1][0]:.3f}。'), {
        'bb-0': {'stroke': BLUE}, 'ba-0': {'stroke': TEAL},
        'bb-3': {'stroke': BLUE}, 'ba-3': {'stroke': TEAL}, 'r1': {'fill': WHITE},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1}, 'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'bb-1': {'o': 1, 'stroke': YELLOW}, 'bb-2': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Reset-after cross sensitivities differ
    sc.change(bi(f'Differentiating the gate-after formula changes those cross-slot sensitivities to {J_A[0][1]:.3f} and {J_A[1][0]:.3f} instead.',
                 f'改对后门控公式求导时，这两个跨坐标灵敏度项则变成 {J_A[0][1]:.3f} 与 {J_A[1][0]:.3f}。'), {
        'bb-1': {'stroke': BLUE}, 'bb-2': {'stroke': BLUE}, 'r2': {'fill': BLUE},
        'ba-1': {'o': 1, 'stroke': YELLOW}, 'ba-2': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('The update gate gives only the direct carry route; in general, the full state sensitivity also depends on gate slopes and reset order.',
                 '更新门只给出直接保留路线；一般情形下，完整的状态灵敏度还取决于门的导数以及所采用的重置顺序。'), {
        'ba-1': {'stroke': TEAL}, 'ba-2': {'stroke': TEAL},
        'r3': {'fill': TEAL}, 'r4': {'fill': GREY},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('reset-before-vs-after-states', scene_reset_before_vs_after_states),
                 ('gru-state-jacobian-comparison', scene_gru_state_jacobian_comparison)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
