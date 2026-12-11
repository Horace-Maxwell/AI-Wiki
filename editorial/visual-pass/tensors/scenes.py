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
    sc = Scene(bi('Contract only C in einsum btc,co→bto', '仅沿通道轴缩并：btc,co→bto'), h=310)

    sc.text('hX', 78, 58, 'X (2×3×2)', size=13, color=BLUE, weight=700, o=0)
    sc.text('hW', 196, 98, 'W (2×2)', size=13, color=PURPLE, weight=700, o=0)
    sc.text('hY', 324, 58, 'Y (2×3×2)', size=13, color=TEAL, weight=700, o=0)
    sc.text('mul', 136, 148, '×', size=18, color=WHITE, weight=700, o=0)
    sc.text('arr', 256, 148, '→', size=18, color=WHITE, weight=700, o=0)

    # Batch labels in GREY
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
    sc.rect('fbar', 20, 254, 360, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ft1', 200, 254 + 18 + 5,
            f'(b=0,t=0): [{X[0][0][0]}, {X[0][0][1]}] · W = [{Y[0][0][0]}, {Y[0][0][1]}]',
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('ft2', 200, 254 + 18 + 5,
            f'(b=0,t=1): [{X[0][1][0]}, {X[0][1][1]}] · W = [{Y[0][1][0]}, {Y[0][1][1]}]',
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('ft3', 200, 254 + 18 + 5,
            bi('Only C sums out; B and T never mix', '只有通道 C 求和，批次 B 与位置 T 互不混合'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show X (2 batches x 3 tokens) and shared W
    s1 = {oid: {'o': 1} for oid in x_ids + w_ids + ['hX', 'hW', 'lb0', 'lb1', 'mul']}
    s1['hX'] = {'o': 1, 'fill': YELLOW}
    for b in range(2):
        for t in range(3):
            s1[f'xb-{b}-{t}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Start with X of shape (2, 3, 2)—two sentences (b=0, 1) of three 2-channel tokens—and shared weights W.',
                 '从形状 (2, 3, 2) 的 X 出发：两个句子（b=0, 1）、各含三个 2 通道词元，以及共享权重 W。'), s1)

    # Step 2: Contract (b=0, t=0)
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
    sc.change(bi(f'For token (b=0, t=0), contract only the channel axis: [{X[0][0][0]}, {X[0][0][1]}]·W = [{Y[0][0][0]}, {Y[0][0][1]}].',
                 f'对词元 (b=0, t=0)，仅沿通道轴缩并：[{X[0][0][0]}, {X[0][0][1]}]·W = [{Y[0][0][0]}, {Y[0][0][1]}]。'), s2)

    # Step 3: Contract (b=0, t=1)
    s3 = {'xb-0-0': {'stroke': BLUE}, 'yb-0-0': {'stroke': TEAL}, 'yt-0-0': {'fill': WHITE},
          'xb-0-1': {'stroke': YELLOW},
          'yb-0-1': {'o': 1, 'stroke': YELLOW}, 'yt-0-1': {'o': 1, 'fill': YELLOW},
          'ft1': {'o': 0}, 'ft2': {'o': 1}}
    sc.change(bi(f'Apply the same W independently to (b=0, t=1): [{X[0][1][0]}, {X[0][1][1]}]·W = [{Y[0][1][0]}, {Y[0][1][1]}].',
                 f'用同一个 W 独立作用于 (b=0, t=1)：[{X[0][1][0]}, {X[0][1][1]}]·W = [{Y[0][1][0]}, {Y[0][1][1]}]。'), s3)

    # Step 4: Reveal remaining outputs (b=0,t=2 and b=1,t=0..2) highlighted in YELLOW
    s4 = {oid: {'o': 1} for oid in y_ids}
    s4.update({'xb-0-1': {'stroke': BLUE}, 'yb-0-1': {'stroke': TEAL}, 'yt-0-1': {'fill': WHITE},
               'ft2': {'o': 0}, 'ft3': {'o': 1}})
    for b, t in [(0, 2), (1, 0), (1, 1), (1, 2)]:
        s4[f'yb-{b}-{t}'] = {'o': 1, 'stroke': YELLOW}
        s4[f'yt-{b}-{t}'] = {'o': 1, 'fill': YELLOW}
    for i in range(2):
        for j in range(2):
            s4[f'wb-{i}-{j}'] = {'stroke': PURPLE}
    sc.change(bi('Every (b, t) position projects independently across C: batches and tokens never mix.',
                 '每个 (b, t) 位置只沿通道 C 独立投影，不同句子与不同位置互不混合。'), s4)

    return sc


def scene_transpose_vs_reshape():
    sc = Scene(bi('Same shape (3, 2, 2), different data', '形状同为 (3, 2, 2)，数据却不同'), h=308)

    # Top: Flat C-order memory 0..11
    sc.text('hflat', 200, 56, bi('Flat memory of X (2, 3, 2)', 'X (2, 3, 2) 的一维内存顺序'),
            size=13, color=BLUE, weight=700, o=0)
    f_ids = []
    FLAT = ns['x'].ravel().tolist()
    for i, val in enumerate(FLAT):
        bx = 22 + i * 30
        fb, ft = f'fb-{i}', f'ft-{i}'
        sc.rect(fb, bx, 66, 28, 28, fill='#172136', stroke=BLUE, sw=1.2, rx=4, o=0)
        sc.text(ft, bx + 14, 66 + 14 + 5, str(val), size=13, color=WHITE, weight=700, o=0)
        f_ids.extend([fb, ft])

    # Left panel: transpose(1, 0, 2) -> (3, 2, 2)
    sc.text('htr', 105, 122, bi('transpose(1,0,2)', 'transpose(1,0,2) 转置'), size=13, color=TEAL, weight=700, o=0)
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

    # Right panel: reshape(3, 2, 2) -> (3, 2, 2)
    sc.text('hre', 295, 122, bi('reshape(3,2,2)', 'reshape(3,2,2) 重塑'), size=13, color=RED, weight=700, o=0)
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
    sc.rect('bar', 20, 254, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 254 + 17 + 5,
            bi(f'Both are (3,2,2), yet [1,0,0]: {SWAPPED[1][0][0]} ≠ {REGROUPED[1][0][0]}',
               f'形状同为 (3,2,2)，但 [1,0,0]：{SWAPPED[1][0][0]} ≠ {REGROUPED[1][0][0]}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Flat memory of X (2, 3, 2)
    s1 = {oid: {'o': 1} for oid in f_ids + ['hflat']}
    s1['hflat'] = {'o': 1, 'fill': YELLOW}
    for i in range(12):
        s1[f'fb-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('In memory, X of shape (2, 3, 2) stores integers 0 through 11 in row-major order.',
                 '在内存中，形状为 (2, 3, 2) 的 X 按行优先顺序连续存放 0 到 11。'), s1)

    # Step 2: transpose(1, 0, 2) reorders axes -> [1,0,0] = 2
    s2 = {oid: {'o': 1} for oid in tr_ids + ['htr']}
    s2['hflat'] = {'fill': BLUE}
    for i in range(12):
        s2[f'fb-{i}'] = {'stroke': BLUE}
    s2['fb-2'] = {'stroke': YELLOW}
    s2['htr'] = {'o': 1, 'fill': YELLOW}
    s2['trb-1-0'] = {'o': 1, 'stroke': YELLOW}
    s2['trt-1-0'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'transpose(1, 0, 2) swaps batch and token axes: entry [1, 0, 0] moves X[0, 1, 0] = {SWAPPED[1][0][0]}.',
                 f'transpose(1, 0, 2) 交换批次轴与词元轴：[1, 0, 0] 处是原 X[0, 1, 0] = {SWAPPED[1][0][0]}。'), s2)

    # Step 3: reshape(3, 2, 2) regroups flat order -> [1,0,0] = 4
    s3 = {oid: {'o': 1} for oid in re_ids + ['hre']}
    s3['htr'] = {'fill': TEAL}
    s3['fb-2'] = {'stroke': BLUE}
    s3['fb-4'] = {'stroke': YELLOW}
    s3['hre'] = {'o': 1, 'fill': YELLOW}
    s3['reb-1-0'] = {'o': 1, 'stroke': YELLOW}
    s3['ret-1-0'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'reshape(3, 2, 2) keeps flat order and cuts into 3 groups of 4: entry [1, 0, 0] becomes {REGROUPED[1][0][0]}.',
                 f'reshape(3, 2, 2) 保持一维顺序重新分组：[1, 0, 0] 处变成了 {REGROUPED[1][0][0]}。'), s3)

    # Step 4: Both have shape (3, 2, 2) yet differ at [1, 0, 0]
    s4 = {'fb-2': {'stroke': TEAL}, 'fb-4': {'stroke': RED},
          'hre': {'fill': RED}, 'trb-1-0': {'stroke': YELLOW}, 'reb-1-0': {'stroke': YELLOW},
          'bar': {'o': 1}, 'bar-t': {'o': 1}}
    sc.change(bi(f'Both outputs have shape (3, 2, 2), yet {SWAPPED[1][0][0]} ≠ {REGROUPED[1][0][0]}—a shape check alone misses the bug.',
                 f'两个结果形状都是 (3, 2, 2)，但 {SWAPPED[1][0][0]} ≠ {REGROUPED[1][0][0]}，仅做形状断言抓不到这个错误。'), s4)

    return sc


for name, fn in [('einsum-token-projection', scene_einsum_token_projection),
                 ('transpose-vs-reshape', scene_transpose_vs_reshape)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
