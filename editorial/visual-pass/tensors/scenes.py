import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

import numpy as np  # noqa: F401
ns = article_ns('tensors')
X = ns['x'].tolist()
W = ns['w'].tolist()
Y = ns['y'].tolist()
SWAPPED = ns['swapped'].tolist()
REGROUPED = ns['regrouped'].tolist()

OUT = R / 'public' / 'anim' / 'tensors'
dims = {}


def scene_einsum_token_projection():
    sc = Scene(bi('Transform each word slot without mixing',
                  '用同一组权重处理每个词位且互不混杂'), h=310)

    sc.text('hX', 83, 58, bi('Input X (2×3×2)', '输入 X (2×3×2)'), size=13, color=BLUE, weight=700, o=0)
    sc.text('hW', 196, 98, bi('Shared W', '共享权重 W'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('hY', 324, 58, bi('Output Y (2×3×2)', '输出 Y (2×3×2)'), size=13, color=TEAL, weight=700, o=0)
    sc.text('mul', 136, 148, '×', size=18, color=WHITE, weight=700, o=0)
    sc.text('arr', 256, 148, '→', size=18, color=WHITE, weight=700, o=0)

    # Sentence labels in GREY
    sc.text('lb0', 18, 112, 'b=0', size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.text('lb1', 18, 204, 'b=1', size=13, color=GREY, weight=700, anchor='start', o=0)

    x_ids, y_ids, w_ids = [], [], []
    by = [72, 164]
    rh = 24
    for b in range(2):
        for t in range(3):
            yy = by[b] + t * (rh + 3)
            xb, xt = f'xb-{b}-{t}', f'xt-{b}-{t}'
            sc.rect(xb, 46, yy, 74, rh, fill='#172136', stroke=BLUE, sw=1.3, rx=5, o=0)
            sc.text(xt, 83, yy + rh / 2 + 5, f'[{X[b][t][0]}, {X[b][t][1]}]',
                    size=13, color=WHITE, weight=700, o=0)
            x_ids.extend([xb, xt])

            yb, yt = f'yb-{b}-{t}', f'yt-{b}-{t}'
            sc.rect(yb, 276, yy, 96, rh, fill='#172136', stroke=TEAL, sw=1.3, rx=5, o=0)
            sc.text(yt, 324, yy + rh / 2 + 5, f'[{Y[b][t][0]}, {Y[b][t][1]}]',
                    size=13, color=WHITE, weight=700, o=0)
            y_ids.extend([yb, yt])

    # Shared weight matrix W (2x2) in PURPLE
    wcw, wch = 40, 34
    wx0, wy0 = 158, 112
    for i in range(2):
        for j in range(2):
            wb, wt = f'wb-{i}-{j}', f'wt-{i}-{j}'
            sc.rect(wb, wx0 + j * wcw, wy0 + i * wch, wcw - 4, wch - 4,
                    fill='#172136', stroke=PURPLE, sw=1.3, rx=5, o=0)
            sc.text(wt, wx0 + j * wcw + (wcw - 4) / 2, wy0 + i * wch + (wch - 4) / 2 + 5,
                    f'{W[i][j]}', size=14, color=WHITE, weight=700, o=0)
            w_ids.extend([wb, wt])

    # Bottom formula bar
    sc.rect('fbar', 16, 254, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ft1', 200, 254 + 18 + 5,
            bi(f'Slot 0 of b=0: [{X[0][0][0]}, {X[0][0][1]}] × W = [{Y[0][0][0]}, {Y[0][0][1]}]',
               f'句 0 词位 0：[{X[0][0][0]}, {X[0][0][1]}] × W = [{Y[0][0][0]}, {Y[0][0][1]}]'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('ft2', 200, 254 + 18 + 5,
            bi(f'Slot 1 of b=0: [{X[0][1][0]}, {X[0][1][1]}] × W = [{Y[0][1][0]}, {Y[0][1][1]}]',
               f'句 0 词位 1：[{X[0][1][0]}, {X[0][1][1]}] × W = [{Y[0][1][0]}, {Y[0][1][1]}]'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('ft3', 200, 254 + 18 + 5,
            bi('Only a slot\'s 2 features combine; slots never mix',
               '只合并每个词位自己的 2 个数，句子与位置互不混杂'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show X (2 sentences x 3 slots) and shared W
    s1 = {oid: {'o': 1} for oid in x_ids + w_ids + ['hX', 'hW', 'lb0', 'lb1', 'mul']}
    s1['hX'] = {'o': 1, 'fill': YELLOW}
    for b in range(2):
        for t in range(3):
            s1[f'xb-{b}-{t}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('In this made-up two-by-three-by-two grid X, sentences b = 0 and b = 1 each hold three word slots, beside shared weights W.',
                 '在这个两句三词位双通道的虚构网格 X 里，b = 0 与 b = 1 各有三个词位，旁边是共享权重表 W。'), s1)

    # Step 2: Transform first slot (b=0, t=0)
    s2 = {'hX': {'fill': BLUE}, 'arr': {'o': 1}, 'hY': {'o': 1},
          'yb-0-0': {'o': 1, 'stroke': YELLOW}, 'yt-0-0': {'o': 1, 'fill': YELLOW},
          'fbar': {'o': 1}, 'ft1': {'o': 1}}
    for b in range(2):
        for t in range(3):
            s2[f'xb-{b}-{t}'] = {'stroke': BLUE}
    s2['xb-0-0'] = {'stroke': YELLOW}
    for i in range(2):
        for j in range(2):
            s2[f'wb-{i}-{j}'] = {'stroke': YELLOW}
    sc.change(bi(f'Take the first word slot [{X[0][0][0]}, {X[0][0][1]}] and multiply its two numbers by W to get its output [{Y[0][0][0]}, {Y[0][0][1]}].',
                 f'先看第一个词位 [{X[0][0][0]}, {X[0][0][1]}]：把它的两个数乘上权重表 W，算出输出 [{Y[0][0][0]}, {Y[0][0][1]}]。'), s2)

    # Step 3: Transform second slot (b=0, t=1)
    s3 = {'xb-0-0': {'stroke': BLUE}, 'yb-0-0': {'stroke': TEAL}, 'yt-0-0': {'fill': WHITE},
          'xb-0-1': {'stroke': YELLOW},
          'yb-0-1': {'o': 1, 'stroke': YELLOW}, 'yt-0-1': {'o': 1, 'fill': YELLOW},
          'ft1': {'o': 0}, 'ft2': {'o': 1}}
    sc.change(bi(f'Apply the exact same weight table W to the second word slot [{X[0][1][0]}, {X[0][1][1]}] to get [{Y[0][1][0]}, {Y[0][1][1]}].',
                 f'把同一张权重表 W 独立套用到第二个词位 [{X[0][1][0]}, {X[0][1][1]}]，算出 [{Y[0][1][0]}, {Y[0][1][1]}]。'), s3)

    # Step 4: Reveal remaining outputs highlighted in YELLOW
    s4 = {oid: {'o': 1} for oid in y_ids}
    s4.update({'xb-0-1': {'stroke': BLUE}, 'yb-0-1': {'stroke': TEAL}, 'yt-0-1': {'fill': WHITE},
               'ft2': {'o': 0}, 'ft3': {'o': 1}})
    for b, t in [(0, 2), (1, 0), (1, 1), (1, 2)]:
        s4[f'yb-{b}-{t}'] = {'o': 1, 'stroke': YELLOW}
        s4[f'yt-{b}-{t}'] = {'o': 1, 'fill': YELLOW}
    for i in range(2):
        for j in range(2):
            s4[f'wb-{i}-{j}'] = {'stroke': PURPLE}
    sc.change(bi('Do the same for the remaining four word slots: each slot combines only its own two numbers with W.',
                 '其余四个词位同样各自独立乘以 W：每次只合并当前词位自己的两个数。'), s4)

    # Step 5: Takeaway
    s5 = {}
    for b, t in [(0, 2), (1, 0), (1, 1), (1, 2)]:
        s5[f'yb-{b}-{t}'] = {'stroke': TEAL}
        s5[f'yt-{b}-{t}'] = {'fill': WHITE}
    sc.change(bi('In this small example, naming each axis keeps the operation clear: features combine inside each slot, while sentences never mix.',
                 '在这个小例子里，给每根轴起个明确的名字，运算就一目了然：词位内部做组合，不同句子和位置绝不混杂。'), s5)

    return sc


def scene_transpose_vs_reshape():
    sc = Scene(bi('Same 3×2×2 shape, different numbers inside',
                  '同样是 3×2×2 形状，里面的数却不同'), h=308)

    # Top: Flat memory 0..11
    sc.text('hflat', 200, 56, bi('Stored order in memory: 0 to 11', '内存里的连续存放顺序：0 到 11'),
            size=13, color=BLUE, weight=700, o=0)
    f_ids = []
    FLAT = ns['x'].ravel().tolist()
    for i, val in enumerate(FLAT):
        bx = 22 + i * 30
        fb, ft = f'fb-{i}', f'ft-{i}'
        sc.rect(fb, bx, 66, 28, 28, fill='#172136', stroke=BLUE, sw=1.2, rx=4, o=0)
        sc.text(ft, bx + 14, 66 + 14 + 5, str(val), size=13, color=WHITE, weight=700, o=0)
        f_ids.extend([fb, ft])

    # Left panel: Swap axes (transpose) -> (3, 2, 2)
    sc.text('htr', 110, 122, bi('Swap axes (transpose)', '交换两轴（转置）'), size=13, color=TEAL, weight=700, o=0)
    tr_ids = []
    for s in range(3):
        yy = 132 + s * 36
        sc.text(f'tl-{s}', 20, yy + 15 + 5, f'[{s}]', size=13, color=GREY, weight=700, anchor='start', o=0)
        tr_ids.append(f'tl-{s}')
        for j in range(2):
            bx = 48 + j * 74
            bid, tid = f'trb-{s}-{j}', f'trt-{s}-{j}'
            sc.rect(bid, bx, yy, 68, 30, fill='#172136', stroke=TEAL, sw=1.2, rx=5, o=0)
            sc.text(tid, bx + 34, yy + 15 + 5, f'[{SWAPPED[s][j][0]}, {SWAPPED[s][j][1]}]',
                    size=13, color=WHITE, weight=700, o=0)
            tr_ids.extend([bid, tid])

    # Right panel: Re-slice flat list (reshape) -> (3, 2, 2)
    sc.text('hre', 298, 122, bi('Re-slice list (reshape)', '按顺序重切（重塑）'), size=13, color=RED, weight=700, o=0)
    re_ids = []
    for s in range(3):
        yy = 132 + s * 36
        sc.text(f'rl-{s}', 210, yy + 15 + 5, f'[{s}]', size=13, color=GREY, weight=700, anchor='start', o=0)
        re_ids.append(f'rl-{s}')
        for j in range(2):
            bx = 238 + j * 74
            bid, tid = f'reb-{s}-{j}', f'ret-{s}-{j}'
            sc.rect(bid, bx, yy, 68, 30, fill='#172136', stroke=RED, sw=1.2, rx=5, o=0)
            sc.text(tid, bx + 34, yy + 15 + 5, f'[{REGROUPED[s][j][0]}, {REGROUPED[s][j][1]}]',
                    size=13, color=WHITE, weight=700, o=0)
            re_ids.extend([bid, tid])

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 254 + 17 + 5,
            bi(f'Both are 3×2×2, yet slot [1,0,0] holds {SWAPPED[1][0][0]} vs {REGROUPED[1][0][0]}',
               f'形状都是 3×2×2，但位置 [1,0,0] 分别是 {SWAPPED[1][0][0]} 和 {REGROUPED[1][0][0]}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Flat memory of X
    s1 = {oid: {'o': 1} for oid in f_ids + ['hflat']}
    s1['hflat'] = {'o': 1, 'fill': YELLOW}
    for i in range(12):
        s1[f'fb-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('In this made-up example, our two-by-three-by-two grid stores the numbers 0 through 11 one after another in flat memory.',
                 '在这个虚构例子里，两句三词位双通道的网格在内存里依次连续存放 0 到 11。'), s1)

    # Step 2: Swap axes (transpose) -> [1,0,0] = 2
    s2 = {oid: {'o': 1} for oid in tr_ids + ['htr']}
    s2['hflat'] = {'fill': BLUE}
    for i in range(12):
        s2[f'fb-{i}'] = {'stroke': BLUE}
    s2['fb-2'] = {'stroke': YELLOW}
    s2['htr'] = {'o': 1, 'fill': YELLOW}
    s2['trb-1-0'] = {'o': 1, 'stroke': YELLOW}
    s2['trt-1-0'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Swapping the sentence and position axes (a transpose) keeps every token intact, placing value {SWAPPED[1][0][0]} into slot [1, 0, 0].',
                 f'交换句子轴与词位轴（转置）会保留每个词位原本的归属，把数字 {SWAPPED[1][0][0]} 放到位置 [1, 0, 0]。'), s2)

    # Step 3: Re-slice flat list (reshape) -> [1,0,0] = 4
    s3 = {oid: {'o': 1} for oid in re_ids + ['hre']}
    s3['htr'] = {'fill': TEAL}
    s3['trb-1-0'] = {'stroke': TEAL}
    s3['trt-1-0'] = {'fill': WHITE}
    s3['fb-2'] = {'stroke': BLUE}
    s3['fb-4'] = {'stroke': YELLOW}
    s3['hre'] = {'o': 1, 'fill': YELLOW}
    s3['reb-1-0'] = {'o': 1, 'stroke': YELLOW}
    s3['ret-1-0'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Re-slicing the flat list into three chunks (a reshape) ignores the old axes and puts value {REGROUPED[1][0][0]} into slot [1, 0, 0] instead.',
                 f'直接把一维序列重切成三段（重塑）会无视原来的轴含义，把数字 {REGROUPED[1][0][0]} 塞进位置 [1, 0, 0]。'), s3)

    # Step 4: Highlight both [1, 0, 0] slots
    s4 = {'fb-2': {'stroke': YELLOW}, 'fb-4': {'stroke': YELLOW},
          'hre': {'fill': RED},
          'trb-1-0': {'stroke': YELLOW}, 'trt-1-0': {'fill': YELLOW},
          'reb-1-0': {'stroke': YELLOW}, 'ret-1-0': {'fill': YELLOW}}
    sc.change(bi(f'Both results have the exact same three-by-two-by-two shape, yet that same slot holds {SWAPPED[1][0][0]} on the left and {REGROUPED[1][0][0]} on the right.',
                 f'两边得到的形状同为三乘二乘二，但同一个格子左边是 {SWAPPED[1][0][0]}，右边却是 {REGROUPED[1][0][0]}。'), s4)

    # Step 5: Takeaway
    sc.change(bi('In this small example, checking shape alone misses the mix-up—always check what each axis means on a few real entries.',
                 '在这个小例子里，只检查形状尺寸抓不到错位；务必核对每根轴的含义和具体格子的数值。'), {
        'fb-2': {'stroke': TEAL}, 'fb-4': {'stroke': RED},
        'trb-1-0': {'stroke': TEAL}, 'trt-1-0': {'fill': WHITE},
        'reb-1-0': {'stroke': RED}, 'ret-1-0': {'fill': WHITE},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('einsum-token-projection', scene_einsum_token_projection),
                 ('transpose-vs-reshape', scene_transpose_vs_reshape)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
