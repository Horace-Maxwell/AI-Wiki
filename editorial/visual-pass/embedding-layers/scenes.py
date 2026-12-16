import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('embedding-layers')
loss_gradient = ns['loss_gradient']
table = ns['table']
ids = ns['ids']
targets = ns['targets']
updated = ns['updated']
init_loss = ns['loss']
grad = ns['g']

pad_id = 0
_, new_loss, _ = loss_gradient(updated, ids, targets, pad=pad_id)
K = sum(1 for i in ids if i != pad_id)
n_rows, n_dims = len(table), len(table[0])
lr = (F(table[2][0]) - updated[2][0]) / grad[2][0]

# Compute row-1 occurrence residuals and sum directly from ns table/ids/targets
r1_res = [
    tuple(F(table[i][d]) - F(targets[pos][d]) for d in range(n_dims))
    for pos, i in enumerate(ids) if i == 1
]
r1_sum = tuple(sum(r[d] for r in r1_res) for d in range(n_dims))


def fmt_frac(v):
    return str(v).replace('-', '−')


def fmt_vec(vec, sep=', '):
    return '(' + sep.join(fmt_frac(v) for v in vec) + ')'


def fmt_f(v, n=3):
    return f'{float(v):.{n}f}'.replace('-', '−')


OUT = R / 'public' / 'anim' / 'embedding-layers'
dims = {}

# Shared colour convention across both scenes (one colour per meaning):
# BLUE = grad coord 0, TEAL = grad coord 1, WHITE = table before step, PURPLE = table after step


def scene_scatter_add_row_gradients():
    ids_str = '(' + ','.join(str(i) for i in ids) + ')'
    r1_a = fmt_vec(r1_res[0], ',')
    r1_b = fmt_vec(r1_res[1], ',')
    r1_a_sp = fmt_vec(r1_res[0])
    r1_b_sp = fmt_vec(r1_res[1])
    r1_s_sp = fmt_vec(r1_sum)
    g1_sp = fmt_vec(grad[1])
    g2_sp = fmt_vec(grad[2])
    g0_sp = fmt_vec(grad[0])
    g3_sp = fmt_vec(grad[3])

    sc = Scene(bi('Row gradients with repeated ID 1 and pad 0',
                  '重复 ID 1 与排除 ID 0 的位置时的各行梯度'), h=320)

    # Legend
    sc.rect('lg1-b', 18, 30, 11, 11, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 34, 40, bi('grad coord 0', '梯度第 0 维'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 152, 30, 11, 11, fill=TEAL, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 168, 40, bi('grad coord 1', '梯度第 1 维'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=164, h=124,
              xlim=(0.4, 4.6), ylim=(-0.85, 0.55),
              xticks=[], yticks=[-0.5, 0, 0.5],
              xlabel=bi('table row', '嵌入表行'), ylabel='∂L/∂Eᵥ', shown=False)

    y0 = ax.Y(0.0)
    y_bot = ax.Y(-0.85)
    sc.line('z0-h', ax.X(0.4), y0, ax.X(4.6), y0, color=DIM, sw=1.1, dash='3 3', o=0)

    rlabels = [bi(f'r{i}', f'行{i}') for i in range(n_rows)]
    bw = 13
    for i, lbl in enumerate(rlabels):
        cx = ax.X(i + 1)
        sc.line(f'xtk-{i}', cx, y_bot, cx, y_bot + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y_bot + 16, lbl, size=13, color=GREY, weight=700, o=0)
        g0, g1 = float(grad[i][0]), float(grad[i][1])

        if g0 > 0:
            sc.rect(f'b0-{i}', cx - bw - 1, ax.Y(g0), bw, y0 - ax.Y(g0), fill=BLUE, stroke=WHITE, sw=0.8, rx=2, o=0)
        elif g0 < 0:
            sc.rect(f'b0-{i}', cx - bw - 1, y0, bw, ax.Y(g0) - y0, fill=BLUE, stroke=WHITE, sw=0.8, rx=2, o=0)
        else:
            sc.rect(f'b0-{i}', cx - bw - 1, y0 - 2, bw, 3, fill=BLUE, stroke=WHITE, sw=0.7, rx=1, o=0)

        if g1 > 0:
            sc.rect(f'b1-{i}', cx + 1, ax.Y(g1), bw, y0 - ax.Y(g1), fill=TEAL, stroke=WHITE, sw=0.8, rx=2, o=0)
        elif g1 < 0:
            sc.rect(f'b1-{i}', cx + 1, y0, bw, ax.Y(g1) - y0, fill=TEAL, stroke=WHITE, sw=0.8, rx=2, o=0)
        else:
            sc.rect(f'b1-{i}', cx + 1, y0 - 2, bw, 3, fill=TEAL, stroke=WHITE, sw=0.7, rx=1, o=0)

    # Right summary card (row text in WHITE/GREY; BLUE/TEAL reserved for grad coords!)
    sc.rect('card', 222, 54, 170, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 72, bi(f'ids={ids_str}, K={K}', f'索引{ids_str}, K={K}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 96, bi(f'r1: {r1_a}+{r1_b}', f'行1: {r1_a}+{r1_b}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 307, 116, f'÷{K} → {g1_sp}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 307, 144, bi(f'r2: {g2_sp}', f'行2: {g2_sp}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 307, 172, bi(f'r0 (excl.): {g0_sp}', f'行0 (排除): {g0_sp}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r5', 307, 196, bi(f'r3 (unused): {g3_sp}', f'行3 (未用): {g3_sp}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar (matches step 4 caption)
    sc.rect('bar', 16, 250, 368, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Repeated IDs need scatter-add onto the shared row;',
               '重复 ID 必须散射累加到共享参数行；'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('overwriting drops earlier occurrences',
               '用最后一次覆盖会丢掉前面位置'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Row 1
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'z0-h': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'b0-1': {'o': 1, 'fill': YELLOW}, 'b1-1': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With ID {pad_id}\'s position excluded (K = {K}), row 1 receives {r1_a_sp} + {r1_b_sp} = {r1_s_sp}, giving gradient {g1_sp} after dividing by {K}.',
                 f'排除 ID {pad_id} 的位置（K = {K}）后，第 1 行收到 {r1_a_sp} + {r1_b_sp} = {r1_s_sp}，除以 {K} 得梯度 {g1_sp}。'), s1)

    # Step 2: Row 2 (no uncomputed position/residual claim)
    sc.change(bi(f'Row 2 appears once, so dividing by K = {K} gives row gradient {g2_sp}.',
                 f'第 2 行出现一次，除以 K = {K} 得行梯度 {g2_sp}。'), {
        'b0-1': {'fill': BLUE}, 'b1-1': {'fill': TEAL}, 'r1': {'fill': WHITE}, 'r2': {'fill': WHITE},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b0-2': {'o': 1, 'fill': YELLOW}, 'b1-2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: ID 0's position is excluded from the loss; row 3 unused
    sc.change(bi(f'ID {pad_id}\'s position is excluded from the loss, and row 3 is never selected, so both have data-loss gradient {g0_sp}.',
                 f'ID {pad_id} 的位置被排除在损失之外，第 3 行未被选中，因此两行的数据损失梯度均为 {g0_sp}。'), {
        'b0-2': {'fill': BLUE}, 'b1-2': {'fill': TEAL}, 'r3': {'fill': WHITE},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'b0-0': {'o': 1, 'fill': YELLOW}, 'b1-0': {'o': 1, 'fill': YELLOW},
        'b0-3': {'o': 1, 'fill': YELLOW}, 'b1-3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (matches bar)
    sc.change(bi('Overwriting with the last occurrence would drop earlier positions; repeated IDs require scatter-add onto the shared parameter row.',
                 '若用最后一次出现的梯度覆盖就会丢掉前面位置；重复 ID 必须散射累加到共享参数行。'), {
        'b0-0': {'fill': BLUE}, 'b1-0': {'fill': TEAL},
        'b0-3': {'fill': BLUE}, 'b1-3': {'fill': TEAL},
        'r4': {'fill': GREY}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_table_update_and_loss_drop():
    lrs = fmt_frac(lr)
    shape_str = f'{n_rows}×{n_dims}'
    rows_en = ', '.join(f'r{i}={fmt_vec(table[i], ",")}' for i in range(n_rows))
    rows_zh = '、'.join(f'r{i}={fmt_vec(table[i], ",")}' for i in range(n_rows))

    sc = Scene(bi(f'One η = {lrs} plain-SGD step on the {shape_str} table',
                  f'{shape_str} 嵌入表在 η = {lrs} 普通 SGD 下的单步更新'), h=320)

    # Legend
    sc.circle('lg1-d', 24, 36, 4.2, fill=WHITE, stroke=GREY, sw=0.8, o=0)
    sc.text('lg1-t', 34, 40, bi('before step', '更新前'), size=13, color=WHITE, weight=700, anchor='start', o=0)
    sc.circle('lg2-d', 132, 36, 4.2, fill=PURPLE, stroke=WHITE, sw=0.8, o=0)
    sc.text('lg2-t', 142, 40, bi(f'after η={lrs}', f'更新后 (η={lrs})'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=160, h=124,
              xlim=(-1.6, 2.6), ylim=(-1.5, 2.5),
              xticks=[-1, 0, 1, 2], yticks=[-1, 0, 1, 2],
              xlabel='e₀', ylabel='e₁', equal=True, shown=False)

    sc.line('z0-h', ax.X(-1.6), ax.Y(0.0), ax.X(2.6), ax.Y(0.0), color=DIM, sw=1.0, dash='3 3', o=0)
    sc.line('z0-v', ax.X(0.0), ax.Y(-1.5), ax.X(0.0), ax.Y(2.5), color=DIM, sw=1.0, dash='3 3', o=0)

    # Before points (WHITE) and labels placed clearly off their dots (r3 moved well right/up)
    lbl_off = [(12, -8), (-14, -4), (10, -10), (16, -2)]
    for i, (vx, vy) in enumerate(table):
        px, py = ax.X(float(vx)), ax.Y(float(vy))
        sc.circle(f'p0-{i}', px, py, 4.2, fill=WHITE, stroke=GREY, sw=0.9, o=0)
        dx, dy = lbl_off[i]
        sc.text(f'pl-{i}', px + dx, py + dy, f'r{i}', size=13, color=GREY, weight=700, o=0)

    # Shift segments and updated points for row 1 and row 2
    for i in (1, 2):
        x0, y0 = ax.X(float(table[i][0])), ax.Y(float(table[i][1]))
        x1, y1 = ax.X(float(updated[i][0])), ax.Y(float(updated[i][1]))
        sc.line(f'mv-{i}', x0, y0, x1, y1, color=PURPLE, sw=2.2, o=0)
        sc.circle(f'p1-{i}', x1, y1, 4.4, fill=PURPLE, stroke=WHITE, sw=0.9, o=0)

    # Right summary card
    sc.rect('card', 222, 54, 170, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 72, bi(f'η = {lrs} plain SGD', f'η = {lrs} 普通 SGD'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 96, bi(f'init loss = {fmt_frac(init_loss)}', f'初始损失 = {fmt_frac(init_loss)}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 307, 122, f'r1 → {fmt_vec(updated[1])}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 307, 144, f'r2 → {fmt_vec(updated[2])}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 307, 168, bi('r0, r3 unchanged', '行0、行3 保持不变'), size=13, color=GREY, weight=700, o=0)
    sc.text('r5', 307, 194, bi(f'new loss = {fmt_frac(new_loss)}', f'新损失 = {fmt_frac(new_loss)}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar (matches step 4 verbatim scope caveat)
    sc.rect('bar', 16, 250, 368, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Supervised vector fitting, not a language-model',
               '这是监督向量拟合，不是语言模型目标，'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('objective or evidence of learned semantics',
               '也不证明学到了语义'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial 4 rows and initial loss
    s1 = ax.show(1)
    s1.update({
        'lg1-d': {'o': 1}, 'lg1-t': {'o': 1},
        'z0-h': {'o': 1}, 'z0-v': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    for i in range(n_rows):
        s1[f'p0-{i}'] = {'o': 1, 'fill': YELLOW}
        s1[f'pl-{i}'] = {'o': 1}
    sc.change(bi(f'The {shape_str} table starts at {rows_en} with initial loss {fmt_frac(init_loss)} ≈ {fmt_f(init_loss)}.',
                 f'{shape_str} 表初始为 {rows_zh}，初始损失为 {fmt_frac(init_loss)} ≈ {fmt_f(init_loss)}。'), s1)

    # Step 2: Row 1 and row 2 move
    s2 = {f'p0-{i}': {'fill': WHITE} for i in range(n_rows)}
    s2.update({
        'r1': {'fill': WHITE},
        'lg2-d': {'o': 1}, 'lg2-t': {'o': 1},
        'mv-1': {'o': 1, 'stroke': YELLOW}, 'p1-1': {'o': 1, 'fill': YELLOW},
        'mv-2': {'o': 1, 'stroke': YELLOW}, 'p1-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'One η = {lrs} step moves r1 to {fmt_vec(updated[1])} and r2 to {fmt_vec(updated[2])}.',
                 f'以 η = {lrs} 更新一步，r1 移至 {fmt_vec(updated[1])}，r2 移至 {fmt_vec(updated[2])}。'), s2)

    # Step 3: Rows 0 and 3 unchanged under this particular plain-SGD rule
    sc.change(bi(f'Rows r0 and r3 stay unchanged under this particular plain-SGD rule, and the loss drops to {fmt_frac(new_loss)} ≈ {fmt_f(new_loss)}.',
                 f'在这一具体普通 SGD 规则下，行 r0 与 r3 保持不变，新损失降至 {fmt_frac(new_loss)} ≈ {fmt_f(new_loss)}。'), {
        'mv-1': {'stroke': PURPLE}, 'p1-1': {'fill': PURPLE},
        'mv-2': {'stroke': PURPLE}, 'p1-2': {'fill': PURPLE},
        'r2': {'fill': PURPLE}, 'r3': {'fill': PURPLE},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Scope caveat (matches bar)
    sc.change(bi('This is supervised vector fitting, not a language-model objective or evidence of learned semantics.',
                 '这是监督向量拟合，不是语言模型目标，也不证明学到了语义。'), {
        'r4': {'fill': GREY}, 'r5': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('scatter-add-row-gradients', scene_scatter_add_row_gradients),
                 ('table-update-and-loss-drop', scene_table_update_and_loss_drop)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
