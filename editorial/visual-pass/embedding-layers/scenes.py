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


def fmt_frac(v):
    return str(v).replace('-', '−')


def fmt_vec(vec, sep=', '):
    return '(' + sep.join(fmt_frac(v) for v in vec) + ')'


def fmt_f(v, n=3):
    return f'{float(v):.{n}f}'.replace('-', '−')


OUT = R / 'public' / 'anim' / 'embedding-layers'
dims = {}


def scene_scatter_add_row_gradients():
    ids_str = '(' + ','.join(str(i) for i in ids) + ')'
    r1_a = fmt_vec(r1_res[0], ',')
    r1_b = fmt_vec(r1_res[1], ',')
    g1_c = fmt_vec(grad[1], ',')
    g2_c = fmt_vec(grad[2], ',')
    g0_c = fmt_vec(grad[0], ',')
    g3_c = fmt_vec(grad[3], ',')

    sc = Scene(bi('Repeated IDs add onto their shared row',
                  '重复索引把各处梯度累加到同一参数行'), h=320)

    # Legend
    sc.rect('lg1-b', 18, 30, 11, 11, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 34, 40, bi('gradient dim 0', '梯度第 0 维'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 152, 30, 11, 11, fill=TEAL, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 168, 40, bi('gradient dim 1', '梯度第 1 维'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=160, h=124,
              xlim=(0.4, 4.6), ylim=(-0.85, 0.55),
              xticks=[], yticks=[-0.5, 0, 0.5],
              xlabel=bi('table row', '嵌入表行号'), ylabel='∂L/∂Eᵥ', shown=False)

    y0 = ax.Y(0.0)
    y_bot = ax.Y(-0.85)
    sc.line('z0-h', ax.X(0.4), y0, ax.X(4.6), y0, color=DIM, sw=1.1, dash='3 3', o=0)

    rlabels = [bi(f'row {i}', f'行 {i}') for i in range(n_rows)]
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

    # Right summary card
    sc.rect('card', 218, 54, 174, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 305, 72, bi(f'IDs {ids_str}, K = {K}', f'索引 {ids_str}, K = {K}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 305, 96, bi(f'row 1: {r1_a}+{r1_b}', f'行 1: {r1_a}+{r1_b}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 305, 116, f'÷ {K} → {g1_c}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 305, 144, bi(f'row 2: {g2_c}', f'行 2: {g2_c}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 305, 172, bi(f'row 0 (masked): {g0_c}', f'行 0 (已屏蔽): {g0_c}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r5', 305, 196, bi(f'row 3 (unused): {g3_c}', f'行 3 (未查到): {g3_c}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 250, 376, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Repeated IDs add up on their shared row;',
               '重复索引必须将各处梯度累加到共享参数行；'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('overwriting would lose earlier uses',
               '只保留最后一次会丢掉前面的位置'),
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
    sc.change(bi(f'In a made-up lookup of IDs (1,2,1,0) masking padding zero ({K} active slots), row one appears twice and sums both errors into ({fmt_frac(grad[1][0])},{fmt_frac(grad[1][1])}).',
                 f'对虚构索引序列 (1,2,1,0) 屏蔽填充零（共 {K} 个有效位置）后，第一行被查两次，两次误差累加并除以三得梯度 ({fmt_frac(grad[1][0])},{fmt_frac(grad[1][1])})。'), s1)

    # Step 2: Row 2
    sc.change(bi(f'Row 2 is looked up only once, so dividing its vector error by {K} included positions gives row gradient ({fmt_frac(grad[2][0])},{fmt_frac(grad[2][1])}).',
                 f'第 2 行只被选中一次，将其误差除以 {K} 个有效位置后得到行梯度 ({fmt_frac(grad[2][0])},{fmt_frac(grad[2][1])})。'), {
        'b0-1': {'fill': BLUE}, 'b1-1': {'fill': TEAL}, 'r1': {'fill': WHITE}, 'r2': {'fill': WHITE},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b0-2': {'o': 1, 'fill': YELLOW}, 'b1-2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: ID 0's position is excluded from the loss; row 3 unused
    sc.change(bi(f'Padding ID {pad_id} is masked out of the loss and row 3 is never looked up, so both receive data-loss gradient (0,0).',
                 f'填充索引 {pad_id} 的位置被排除在损失之外，第 3 行从未被查到，因此这两行的数据损失梯度均为 (0,0)。'), {
        'b0-2': {'fill': BLUE}, 'b1-2': {'fill': TEAL}, 'r3': {'fill': WHITE},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'b0-0': {'o': 1, 'fill': YELLOW}, 'b1-0': {'o': 1, 'fill': YELLOW},
        'b0-3': {'o': 1, 'fill': YELLOW}, 'b1-3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Overwriting a shared row with only its last occurrence would lose earlier uses; repeated IDs must add up all their gradients on that row.',
                 '若只用最后一次出现的梯度覆盖共享行就会丢掉前面的贡献；重复索引必须把各处梯度都累加到这一行。'), {
        'b0-0': {'fill': BLUE}, 'b1-0': {'fill': TEAL},
        'b0-3': {'fill': BLUE}, 'b1-3': {'fill': TEAL},
        'r4': {'fill': GREY}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_table_update_and_loss_drop():
    lrs = fmt_frac(lr)

    sc = Scene(bi('One gradient step updates only used rows',
                  '单步梯度下降只更新参与损失的行'), h=320)

    # Legend
    sc.circle('lg1-d', 24, 36, 4.2, fill=WHITE, stroke=GREY, sw=0.8, o=0)
    sc.text('lg1-t', 34, 40, bi('before step', '更新前'), size=13, color=WHITE, weight=700, anchor='start', o=0)
    sc.circle('lg2-d', 132, 36, 4.2, fill=PURPLE, stroke=WHITE, sw=0.8, o=0)
    sc.text('lg2-t', 142, 40, bi(f'after step {lrs}', f'步长 {lrs} 更新后'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=160, h=124,
              xlim=(-1.6, 2.6), ylim=(-1.5, 2.5),
              xticks=[-1, 0, 1, 2], yticks=[-1, 0, 1, 2],
              xlabel='e₀', ylabel='e₁', equal=True, shown=False)

    sc.line('z0-h', ax.X(-1.6), ax.Y(0.0), ax.X(2.6), ax.Y(0.0), color=DIM, sw=1.0, dash='3 3', o=0)
    sc.line('z0-v', ax.X(0.0), ax.Y(-1.5), ax.X(0.0), ax.Y(2.5), color=DIM, sw=1.0, dash='3 3', o=0)

    lbl_off = [(12, -8), (-14, -4), (10, -10), (16, -2)]
    for i, (vx, vy) in enumerate(table):
        px, py = ax.X(float(vx)), ax.Y(float(vy))
        sc.circle(f'p0-{i}', px, py, 4.2, fill=WHITE, stroke=GREY, sw=0.9, o=0)
        dx, dy = lbl_off[i]
        sc.text(f'pl-{i}', px + dx, py + dy, f'r{i}', size=13, color=GREY, weight=700, o=0)

    for i in (1, 2):
        x0, y0 = ax.X(float(table[i][0])), ax.Y(float(table[i][1]))
        x1, y1 = ax.X(float(updated[i][0])), ax.Y(float(updated[i][1]))
        sc.line(f'mv-{i}', x0, y0, x1, y1, color=PURPLE, sw=2.2, o=0)
        sc.circle(f'p1-{i}', x1, y1, 4.4, fill=PURPLE, stroke=WHITE, sw=0.9, o=0)

    # Right summary card
    sc.rect('card', 218, 54, 174, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 305, 72, bi(f'Step size η = {lrs}', f'更新步长 η = {lrs}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 305, 96, bi(f'start loss = {fmt_frac(init_loss)}', f'初始损失 = {fmt_frac(init_loss)}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 305, 122, bi(f'row 1 → {fmt_vec(updated[1], ",")}', f'行 1 → {fmt_vec(updated[1], ",")}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 305, 144, bi(f'row 2 → {fmt_vec(updated[2], ",")}', f'行 2 → {fmt_vec(updated[2], ",")}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 305, 168, bi('rows 0, 3 unchanged', '行 0、行 3 保持不变'), size=13, color=GREY, weight=700, o=0)
    sc.text('r5', 305, 194, bi(f'new loss = {fmt_frac(new_loss)}', f'更新后损失 = {fmt_frac(new_loss)}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 250, 376, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Supervised vector fitting, not a language-model',
               '这是监督向量拟合，不是语言模型训练目标，'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('objective or evidence of learned word meaning',
               '也不证明学到了词汇语义'),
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
    sc.change(bi(f'Our made-up four-by-two embedding table starts with four 2D row vectors and masked average loss {fmt_frac(init_loss)} (about {fmt_f(init_loss)}).',
                 f'这张虚构四行二维嵌入表从四个初始行向量出发，屏蔽填充位后的平均初始损失为 {fmt_frac(init_loss)}（约 {fmt_f(init_loss)}）。'), s1)

    # Step 2: Row 1 and row 2 move
    s2 = {f'p0-{i}': {'fill': WHITE} for i in range(n_rows)}
    s2.update({
        'r1': {'fill': WHITE},
        'lg2-d': {'o': 1}, 'lg2-t': {'o': 1},
        'mv-1': {'o': 1, 'stroke': YELLOW}, 'p1-1': {'o': 1, 'fill': YELLOW},
        'mv-2': {'o': 1, 'stroke': YELLOW}, 'p1-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'One gradient-descent step of size {lrs} moves row one to ({fmt_frac(updated[1][0])},{fmt_frac(updated[1][1])}) and row two to ({fmt_frac(updated[2][0])},{fmt_frac(updated[2][1])}).',
                 f'按步长 {lrs} 做一次普通梯度下降后，第一行移至 ({fmt_frac(updated[1][0])},{fmt_frac(updated[1][1])})，第二行移至 ({fmt_frac(updated[2][0])},{fmt_frac(updated[2][1])})。'), s2)

    # Step 3: Rows 0 and 3 unchanged under this particular plain-SGD rule
    sc.change(bi(f'Excluded row 0 and unused row 3 do not move under this plain gradient update, and the loss drops to {fmt_frac(new_loss)} (about {fmt_f(new_loss)}).',
                 f'被屏蔽的第 0 行与未使用的第 3 行在该普通梯度更新下保持原地不动，新损失降至 {fmt_frac(new_loss)}（约 {fmt_f(new_loss)}）。'), {
        'mv-1': {'stroke': PURPLE}, 'p1-1': {'fill': PURPLE},
        'mv-2': {'stroke': PURPLE}, 'p1-2': {'fill': PURPLE},
        'r2': {'fill': PURPLE}, 'r3': {'fill': PURPLE},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Scope caveat
    sc.change(bi('This toy run fits target vectors directly—it is not a language-model objective, and integer token IDs carry no numeric meaning.',
                 '本例只是直接拟合给定目标向量，既非语言模型训练目标，也不代表整数索引大小本身带有语义。'), {
        'r4': {'fill': GREY}, 'r5': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('scatter-add-row-gradients', scene_scatter_add_row_gradients),
                 ('table-update-and-loss-drop', scene_table_update_and_loss_drop)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
