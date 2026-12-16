import json, sys
from pathlib import Path
import numpy as np  # noqa: F401

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('forward-pass')
forward = ns['forward']
X = ns['x']
W1, B1, W2, B2 = ns['w1'], ns['b1'], ns['w2'], ns['b2']
Y_arr, cache = forward(X, W1, B1, W2, B2)
Z = cache['preactivation'].tolist()
H = cache['hidden'].tolist()
O = Y_arr.tolist()
single_outs = [forward([row], W1, B1, W2, B2)[0] for row in X]
single_shape = single_outs[0].shape
SPLIT = [row for arr in single_outs for row in arr.tolist()]
assert O == SPLIT
perm_idx = [2, 0, 1]
PERM = forward([X[i] for i in perm_idx], W1, B1, W2, B2)[0].tolist()
assert PERM == [O[i] for i in perm_idx]
perm_compact = '[' + ','.join(str(i) for i in perm_idx) + ']'

OUT = R / 'public' / 'anim' / 'forward-pass'
dims = {}


def fnum(v):
    s = f'{v:.1f}'.rstrip('0').rstrip('.') if v == int(v) else f'{v:.1f}'
    return s.replace('-', '−')


def fmt_row(row):
    return '[' + ', '.join(fnum(v) for v in row) + ']'


def scene_batch_shapes_and_relu_cache():
    sc = Scene(bi('Tracing three inputs through a network',
                  '追踪三条样本穿过两层网络'), h=322)

    # Colour legend at top (O in TEAL, never RED)
    sc.rect('leg-x', 16, 20, 10, 10, fill=GREY, rx=2, o=0)
    sc.text('leg-xt', 30, 29, bi('inputs', '输入'), size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.rect('leg-z', 94, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-zt', 108, 29, bi('layer 1 sum', '加权求和'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('leg-h', 206, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-ht', 220, 29, bi('after ReLU', '截零后'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-o', 308, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-ot', 322, 29, bi('outputs', '输出'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Four stage columns: X (x=12..86), Z (x=102..194), H (x=210..292), O (x=308..390)
    cols = [
        ('X', 12, 74, GREY, bi('In (3×2)', '输入 (3×2)'), X),
        ('Z', 102, 92, PURPLE, bi('Sum (3×3)', '加权和 (3×3)'), Z),
        ('H', 210, 82, BLUE, bi('ReLU (3×3)', '截零 (3×3)'), H),
        ('O', 308, 82, TEAL, bi('Out (3×2)', '输出 (3×2)'), O),
    ]
    row_ys = [78, 118, 158]

    for tag, bx, bw, col, hdr, mat in cols:
        sc.text(f'h-{tag}', bx + bw / 2, 66, hdr, size=13, color=col, weight=700, o=0)
        for i, row in enumerate(mat):
            yy = row_ys[i]
            sc.rect(f'b-{tag}-{i}', bx, yy, bw, 30, fill='#172136', stroke=col, sw=1.3, rx=5, o=0)
            sc.text(f't-{tag}-{i}', bx + bw / 2, yy + 20, fmt_row(row), size=13, color=WHITE, weight=700, o=0)

    # Arrows between stages
    sc.arrow('ar-1', 88, 133, 100, 133, stroke=GREY, width=1.8, o=0)
    sc.arrow('ar-2', 196, 133, 208, 133, stroke=GREY, width=1.8, o=0)
    sc.arrow('ar-3', 294, 133, 306, 133, stroke=GREY, width=1.8, o=0)

    # Bottom info card
    sc.rect('card', 16, 200, 368, 52, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    b1_str = '(' + ','.join(fnum(v) for v in B1) + ')'
    b2_str = '(' + ','.join(fnum(v) for v in B2) + ')'
    sc.text('c1', 200, 220, bi(f'Shared offsets {b1_str} and {b2_str} add to each row',
                               f'共享偏置 {b1_str} 与 {b2_str} 加到每一行'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('c2', 114, 241, bi('ReLU clips negatives to 0', '负值截为 0'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('c3', 292, 241, bi('No labels needed here', '无需标签即可算出'),
            size=13, color=TEAL, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 262, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 262 + 19 + 5,
            bi('Save intermediate steps now; loss comes afterward',
               '前向计算保留中间结果；损失与反向求导在之后进行'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show input batch X (3x2)
    s1 = {
        'leg-x': {'o': 1}, 'leg-xt': {'o': 1},
        'h-X': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'c1': {'o': 1, 'fill': YELLOW},
    }
    for i in range(3):
        s1[f'b-X-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f't-X-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Made-up example: stack 3 inputs of 2 features each into a 3×2 table; each layer adds its shared offset vector to every row.',
                 '虚构例子：把 3 条各含 2 个特征的样本叠成 3×2 表格；每层的共享偏置都会加到每一行上。'), s1)

    # Step 2: Z = XW1 + b1 (3x3)
    s2 = {'h-X': {'fill': GREY}, 'c1': {'fill': GREY},
          'leg-z': {'o': 1}, 'leg-zt': {'o': 1},
          'ar-1': {'o': 1}, 'h-Z': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s2[f'b-X-{i}'] = {'stroke': GREY}
        s2[f't-X-{i}'] = {'fill': WHITE}
        s2[f'b-Z-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f't-Z-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Multiplying by the first weight table and adding the first offset turns each 2-number input row into 3 numbers (before ReLU).',
                 '乘上第一层权重并加上第一组偏置后，每行从 2 个输入数变成 3 个激活前数值。'), s2)

    # Step 3: H = ReLU(Z) (3x3)
    s3 = {'h-Z': {'fill': PURPLE}, 'leg-h': {'o': 1}, 'leg-ht': {'o': 1},
          'ar-2': {'o': 1}, 'h-H': {'o': 1, 'fill': YELLOW},
          'c2': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s3[f'b-Z-{i}'] = {'stroke': PURPLE}
        s3[f't-Z-{i}'] = {'fill': WHITE}
        s3[f'b-H-{i}'] = {'o': 1, 'stroke': YELLOW}
        s3[f't-H-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('The ReLU rule replaces negative numbers (−1 and −2 here) with 0 while keeping positive numbers, and saves this table for later.',
                 'ReLU 激活规则只把其中的负数（这里的 −1 和 −2）改成 0，正数原样保留并缓存下来。'), s3)

    # Step 4: O = HW2 + b2 (3x2)
    s4 = {'h-H': {'fill': BLUE}, 'c2': {'fill': BLUE},
          'leg-o': {'o': 1}, 'leg-ot': {'o': 1},
          'ar-3': {'o': 1}, 'h-O': {'o': 1, 'fill': YELLOW}, 'c3': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s4[f'b-H-{i}'] = {'stroke': BLUE}
        s4[f't-H-{i}'] = {'fill': WHITE}
        s4[f'b-O-{i}'] = {'o': 1, 'stroke': YELLOW}
        s4[f't-O-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('The second weight table and offset combine those hidden rows into 3×2 real-number outputs — no target labels are needed yet.',
                 '第二层权重和偏置再把隐藏行合成 3×2 的实数输出——整个过程完全不需要真实标签。'), s4)

    # Step 5: Takeaway
    s5 = {'h-O': {'fill': TEAL}, 'c3': {'fill': TEAL}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in range(3):
        s5[f'b-O-{i}'] = {'stroke': TEAL}
        s5[f't-O-{i}'] = {'fill': WHITE}
    sc.change(bi('With weights fixed, changing the training loss later leaves these forward outputs unchanged; inspect saved steps first when debugging.',
                 '权重固定时，之后换什么损失函数都不会改变这些前向输出；调试出错时应先核对保存的中间结果。'), s5)

    return sc


def scene_row_wise_batch_invariance():
    sc = Scene(bi('Batch vs row-by-row: when do they match?',
                  '整批一起算与逐行单独算何时完全一致？'), h=318)

    # Legend at top
    sc.rect('leg-b', 46, 22, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-bt', 60, 31, bi('all rows at once', '整批一起算'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-s', 200, 22, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-st', 214, 31, bi('one row at a time', '逐行单独算'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=56, w=170, h=124,
              xlim=(-0.6, 2.6), ylim=(-4.0, 14.0),
              xticks=[], yticks=[0, 6, 12],
              xlabel='', ylabel=bi('first output', '首个输出值'), shown=False)
    sc.line('zline', ax.X(-0.6), ax.Y(0), ax.X(2.6), ax.Y(0), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.text('xl-t', 133, ax.Y(-4.0) + 34, bi('input row', '输入样本行'), size=13, color=GREY, o=0)

    for i in range(3):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(-4.0), cx, ax.Y(-4.0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(-4.0) + 16, bi(f'row {i}', f'行 {i}'), size=13, color=GREY, o=0)
        yb = ax.Y(O[i][0])
        ys = ax.Y(SPLIT[i][0])
        y0 = ax.Y(0)
        sc.rect(f'bb-{i}', cx - 14, yb, 12, y0 - yb, fill=BLUE, fill_opacity=0.82, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.rect(f'bs-{i}', cx + 2, ys, 12, y0 - ys, fill=TEAL, fill_opacity=0.82, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.text(f'vl-{i}', cx, yb - 6, fnum(O[i][0]), size=13, color=WHITE, weight=700, o=0)

    # Right summary card
    sc.rect('card', 224, 44, 168, 174, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 62, bi('Row-by-row check', '逐行核对'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 86, bi(f'row 0: {fmt_row(O[0])}', f'行 0：{fmt_row(O[0])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 308, 108, bi(f'row 1: {fmt_row(O[1])}', f'行 1：{fmt_row(O[1])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 308, 130, bi(f'row 2: {fmt_row(O[2])}', f'行 2：{fmt_row(O[2])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 308, 154, bi(f'1-row {single_shape}: same', f'单行 {single_shape}：完全相等'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4b', 308, 176, bi(f'reorder {perm_compact}: same', f'打乱 {perm_compact}：顺序同步'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 308, 200, bi('batch stats can break', '跨行统计或随机层会打破'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Rows stay independent here, not in every layer type',
               '本网络各行互不干扰，但跨行归一化或随机层并非如此'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Full batch outputs
    s1 = ax.show(1)
    s1.update({
        'leg-b': {'o': 1}, 'leg-bt': {'o': 1},
        'zline': {'o': 1}, 'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bb-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'vl-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Running all 3 rows of our made-up batch together produces first-column outputs {fnum(O[0][0])}, {fnum(O[1][0])}, and {fnum(O[2][0])}.',
                 f'把虚构例子里的 3 行样本整批送入网络，首个输出值依次为 {fnum(O[0][0])}、{fnum(O[1][0])} 和 {fnum(O[2][0])}。'), s1)

    # Step 2: Single-row evaluations + row permutation [2,0,1] match exactly
    s2 = {'r1': {'fill': BLUE}, 'r2': {'fill': BLUE}, 'r3': {'fill': BLUE},
          'leg-s': {'o': 1}, 'leg-st': {'o': 1},
          'r4': {'o': 1, 'fill': YELLOW}, 'r4b': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s2[f'bb-{i}'] = {'stroke': BLUE}
        s2[f'vl-{i}'] = {'fill': WHITE}
        s2[f'bs-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Running each row alone as a 1×2 table and stacking the results gives identical outputs; reordering inputs reorders outputs to match.',
                 '把每行单独作为 1×2 表格送入再拼起来，结果分毫不差；调换输入行顺序，输出行也跟着同步调换。'), s2)

    # Step 3: Caveat
    s3 = {'r4': {'fill': TEAL}, 'r4b': {'fill': TEAL}, 'r5': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s3[f'bs-{i}'] = {'stroke': TEAL}
    sc.change(bi('That match holds because these layers are fixed and treat each row separately; batch-wide normalization or random dropout can mix rows.',
                 '这种一致性成立，是因为本例各层确定且逐行独立；使用整批统计的归一化或未固定随机丢弃都会打破它。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Comparing one-row and shuffled-row runs is a cheap check, as long as your layers are meant to keep examples independent.',
                 '在原本应当逐行独立的层里，对比单行与打乱顺序是一种简便的检查。'), {
        'r5': {'fill': RED}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('batch-shapes-and-relu-cache', scene_batch_shapes_and_relu_cache),
                 ('row-wise-batch-invariance', scene_row_wise_batch_invariance)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
