import json, math, sys
from pathlib import Path
import numpy as np  # noqa: F401

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('batch-normalization')
batchnorm = ns['batchnorm']
training_jacobians = ns['training_jacobians']

X = [[1, 2], [2, 4], [3, 6]]
GAMMA = [2.0, math.sqrt(3.0)]
BETA = [1.0, -1.0]
EPS = 1.0 / 3.0
MOM = 0.5

y_tr_arr, run_mean_arr, run_var_arr = batchnorm(X, GAMMA, BETA, [0, 0], [1, 1], training=True, eps=EPS, momentum=MOM)
y_ev_arr, _, _ = batchnorm(X, GAMMA, BETA, run_mean_arr.tolist(), run_var_arr.tolist(), training=False, eps=EPS, momentum=MOM)
J0 = training_jacobians(X, GAMMA, EPS)[0].tolist()

Y_TR = y_tr_arr.tolist()
Y_EV = y_ev_arr.tolist()
RUN_MEAN = run_mean_arr.tolist()
RUN_VAR = run_var_arr.tolist()

for row in J0:
    assert abs(sum(row)) < 1e-12

ORANGE = '#ffa657'
OUT = R / 'public' / 'anim' / 'batch-normalization'
dims = {}


def sminus(s):
    return str(s).replace('-', '−')


def fmt_j(v):
    if abs(v) < 1e-9:
        return '0'
    if abs(v - 2.0 / 3.0) < 1e-9:
        return '2/3'
    if abs(v + 2.0 / 3.0) < 1e-9:
        return '−2/3'
    if abs(v - 4.0 / 3.0) < 1e-9:
        return '4/3'
    return sminus(f'{v:.2f}')


def scene_cross_example_training_jacobian():
    sc = Scene(bi('Nudging one batch item shifts its neighbors',
                  '训练时微调一个样本会影响同批邻居'), h=328)

    sc.rect('leg-d', 16, 12, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-dt', 30, 21, bi('own effect (i = j)', '自身影响 (i = j)'), size=13, color=ORANGE, weight=700, anchor='start', o=0)
    sc.rect('leg-o', 164, 12, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-ot', 178, 21, bi('neighbor pull (i ≠ j)', '对邻居影响 (i ≠ j)'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('leg-e', 16, 30, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-et', 30, 39, bi('test mode', '测试评估态'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    gx, gy, cw, ch_cell, gap = 52, 74, 48, 40, 6
    for j in range(3):
        sc.text(f'ch-{j}', gx + j * (cw + gap) + cw / 2, gy - 8, bi(f'item {j}', f'输入 {j}'), size=13, color=GREY, weight=700, o=0)
    for i in range(3):
        sc.text(f'rh-{i}', gx - 24, gy + i * (ch_cell + gap) + ch_cell / 2 + 5, bi(f'out {i}', f'输出 {i}'), size=13, color=GREY, weight=700, o=0)
        for j in range(3):
            v = J0[i][j]
            col = ORANGE if i == j else (PURPLE if abs(v) > 1e-9 else DIM)
            tcol = WHITE if (i == j or abs(v) > 1e-9) else GREY
            bx = gx + j * (cw + gap)
            by = gy + i * (ch_cell + gap)
            sc.rect(f'c-{i}-{j}', bx, by, cw, ch_cell, fill='#172136', stroke=col, sw=1.4, rx=5, o=0)
            sc.text(f't-{i}-{j}', bx + cw / 2, by + ch_cell / 2 + 5, fmt_j(v), size=13, color=tcol, weight=700, o=0)

    sc.rect('card', 222, 54, 170, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 72, bi('Batch (1, 2, 3), scale 2', '同批 (1, 2, 3)，缩放 2'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 98, bi('Own: 2/3, 4/3, 2/3', '自身斜率：2/3, 4/3, 2/3'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r2', 307, 124, bi('Neighbor: −2/3 ≠ 0', '邻居斜率：−2/3 ≠ 0'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 307, 150, bi('Each row adds to 0', '每一行相加都等于 0'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 307, 176, bi('Test mode: rows separate', '评估态：各样本互不影响'), size=13, color=TEAL, weight=700, o=0)

    sc.rect('bar', 12, 260, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 260 + 19 + 5,
            bi('Training links batchmates; test mode treats rows alone',
               '训练态把同批样本绑在一起；评估态每条样本各自独立'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Diagonal entries
    s1 = {
        'leg-d': {'o': 1}, 'leg-dt': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    }
    for k in range(3):
        s1[f'ch-{k}'] = {'o': 1}
        s1[f'rh-{k}'] = {'o': 1}
        s1[f'c-{k}-{k}'] = {'o': 1, 'stroke': YELLOW}
        s1[f't-{k}-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('In this small three-item batch, the orange diagonal shows how nudging each input shifts its own output: 2/3, 4/3, and 2/3.',
                 '在这个三条样本的小批次里，橙色对角格显示微调每个输入对自身输出的影响：2/3、4/3 和 2/3。'), s1)

    # Step 2: Off-diagonal nonzero entries
    s2 = {'r1': {'fill': ORANGE}, 'leg-o': {'o': 1}, 'leg-ot': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW}}
    for k in range(3):
        s2[f'c-{k}-{k}'] = {'stroke': ORANGE}
        s2[f't-{k}-{k}'] = {'fill': WHITE}
    for i, j in [(0, 1), (1, 0), (1, 2), (2, 1)]:
        s2[f'c-{i}-{j}'] = {'o': 1, 'stroke': YELLOW}
        s2[f't-{i}-{j}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Off the diagonal, the purple −2/3 entries show cross-talk: changing one item shifts the batch mean and spread, moving its neighbors too.',
                 '对角线外的紫色 −2/3 说明样本间会串扰：改动一条数据会改变整批的均值和分散度，连带影响邻居。'), s2)

    # Step 3: Opposite corners are 0 and row sums = 0
    s3 = {'r2': {'fill': PURPLE}, 'r3': {'o': 1, 'fill': YELLOW}}
    for i, j in [(0, 1), (1, 0), (1, 2), (2, 1)]:
        s3[f'c-{i}-{j}'] = {'stroke': PURPLE}
        s3[f't-{i}-{j}'] = {'fill': WHITE}
    for i, j in [(0, 2), (2, 0)]:
        s3[f'c-{i}-{j}'] = {'o': 1, 'stroke': YELLOW}
        s3[f't-{i}-{j}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('The two opposite corners are 0, and every row adds up to 0: adding the same constant to the whole batch leaves every output unchanged.',
                 '对角两端的格为 0，且每一行加起来都等于 0：给整批数据同时加上同一常数，输出一点也不变。'), s3)

    # Step 4: Evaluation mode contrast + takeaway
    sc.change(bi('During training, batchmates pull on one another; at test time, frozen running numbers let each item run on its own.',
                 '训练时同批数据会互相牵动；到了测试评估时，改用固定的历史统计量，每条数据就能单独计算了。'), {
        'c-0-2': {'stroke': DIM}, 't-0-2': {'fill': GREY},
        'c-2-0': {'stroke': DIM}, 't-2-0': {'fill': GREY},
        'r3': {'fill': WHITE},
        'leg-e': {'o': 1}, 'leg-et': {'o': 1}, 'r4': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_train_vs_eval_and_running_var():
    sc = Scene(bi('Why train and test outputs differ on one batch',
                  '同一批数据为何在训练与测试时输出不同'), h=318)

    sc.rect('leg-tr', 24, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-trt', 38, 29, bi('training (divide by 3)', '训练态（除以 3）'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-ev', 206, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-evt', 220, 29, bi('test (stored stats)', '测试态（历史统计）'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(-0.6, 2.6), ylim=(-2.0, 5.6),
              xticks=[], yticks=[-1, 2, 5],
              xlabel='', ylabel=bi('feature 1 output', '第 1 列输出'), shown=False)
    sc.line('zline', ax.X(-0.6), ax.Y(0), ax.X(2.6), ax.Y(0), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.text('xl-t', 130, ax.Y(-2.0) + 34, bi('input row', '样本行'), size=13, color=GREY, o=0)

    y0 = ax.Y(0)
    for i in range(3):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(-2.0), cx, ax.Y(-2.0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(-2.0) + 16, bi(f'row {i}', f'行 {i}'), size=13, color=GREY, o=0)
        v_tr = Y_TR[i][0]
        v_ev = Y_EV[i][0]
        y_tr = ax.Y(v_tr)
        y_ev = ax.Y(v_ev)
        sc.rect(f'bt-{i}', cx - 15, min(y_tr, y0), 13, abs(y0 - y_tr),
                fill=BLUE, fill_opacity=0.82, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.rect(f'be-{i}', cx + 2, min(y_ev, y0), 13, abs(y0 - y_ev),
                fill=TEAL, fill_opacity=0.82, stroke=TEAL, sw=1.2, rx=2, o=0)
        lt_y = y_tr - 6 if v_tr >= 0 else y_tr + 14
        sc.text(f'lt-{i}', cx - 8, lt_y, sminus(f'{v_tr:.0f}'), size=13, color=BLUE, weight=700, o=0)
        ev_lbl = f'{v_ev:.0f}' if abs(v_ev - round(v_ev)) < 1e-6 else f'≈{v_ev:.2f}'
        sc.text(f'le-{i}', cx + 10, y_ev - 6, ev_lbl, size=13, color=TEAL, weight=700, o=0)

    sc.rect('card', 222, 48, 170, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, bi('3 rows, blend 0.5, ε=1/3', '3 行，权重 0.5，ε=1/3'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 90, bi('Train spread: (2/3, 8/3)', '训练方差：(2/3, 8/3)'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 114, bi('× 3/2 fix: (1, 4)', '乘 3/2 修正后：(1, 4)'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 307, 138, bi(f'Stored mean: ({RUN_MEAN[0]:.0f}, {RUN_MEAN[1]:.0f})', f'存储均值：({RUN_MEAN[0]:.0f}, {RUN_MEAN[1]:.0f})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 307, 164, bi(f'Stored spread: ({RUN_VAR[0]:.0f}, {RUN_VAR[1]:.1f})', f'存储方差：({RUN_VAR[0]:.0f}, {RUN_VAR[1]:.1f})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 307, 188, bi('Row 0: (−1,−3) → (1,−1)', '第 0 行：(−1,−3) → (1,−1)'), size=13, color=WHITE, weight=700, o=0)

    sc.rect('bar', 12, 254, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Train: this batch; test: stored memory',
               '训练用本批统计，测试用存储的历史统计'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Training outputs with divisor m = 3
    s1 = ax.show(1)
    s1.update({
        'leg-tr': {'o': 1}, 'leg-trt': {'o': 1},
        'zline': {'o': 1}, 'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bt-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'lt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('In training mode on three small rows, spread divides by batch size 3, giving first-column outputs −1, 1, and 3.',
                 '在三行小数据的训练模式下，方差除以批量大小 3，算出的第一列输出依次为 −1、1 和 3。'), s1)

    # Step 2: Running stats update with m/(m-1) = 3/2 correction
    s2 = {'r1': {'fill': BLUE}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s2[f'bt-{i}'] = {'stroke': BLUE}
        s2[f'lt-{i}'] = {'fill': BLUE}
    sc.change(bi(f'Before blending into stored memory (weight 0.5), batch spread is multiplied by 3/2, updating stored variance to ({RUN_VAR[0]:.0f}, {RUN_VAR[1]:.1f}).',
                 f'按 0.5 权重混入历史记忆前，本批方差会先乘上 3/2 修正，使存储方差更新为 ({RUN_VAR[0]:.0f}, {RUN_VAR[1]:.1f})。'), s2)

    # Step 3: Evaluation outputs on the same 3 rows
    s3 = {'r2': {'fill': WHITE}, 'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
          'leg-ev': {'o': 1}, 'leg-evt': {'o': 1}, 'r5': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s3[f'be-{i}'] = {'o': 1, 'stroke': YELLOW}
        s3[f'le-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In test mode, the stored stats shift those same first-column outputs to {Y_EV[0][0]:.0f}, about {Y_EV[1][0]:.2f}, and about {Y_EV[2][0]:.2f}.',
                 f'切到测试模式后改用这套存储统计量，同一列输出变成 {Y_EV[0][0]:.0f}、约 {Y_EV[1][0]:.2f} 和约 {Y_EV[2][0]:.2f}。'), s3)

    # Step 4: Takeaway
    s4 = {'r5': {'fill': WHITE}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in range(3):
        s4[f'be-{i}'] = {'stroke': TEAL}
        s4[f'le-{i}'] = {'fill': TEAL}
    sc.change(bi('Training uses the mean and spread of its own batch, but test mode uses stored ones, so the same row gets a different output.',
                 '训练用的是本批自己的均值和方差，测试用的是存储的历史统计，所以同一行数据的输出不同。'), s4)

    return sc


for name, fn in [('cross-example-training-jacobian', scene_cross_example_training_jacobian),
                 ('train-vs-eval-and-running-var', scene_train_vs_eval_and_running_var)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
