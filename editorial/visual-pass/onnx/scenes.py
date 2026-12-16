import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('onnx')
loaded = ns['loaded']
fused = ns['fused']
n_nodes = len(loaded[1])                                    # 4
n_fused = len(fused[1])                                     # 3
n_weights = int(sum(c.size for c in loaded[2].values()))    # 131
opset_base = int(loaded[0]['opset_import'][0]['version'])   # 13
opset_bad = 17
opset_gelu = int(ns['REGISTRY'][('', 'Gelu')][0][0])        # 20

in_dim = int(ns['params'][0].shape[0])                      # 4
out_dim = int(ns['params'][2].shape[1])                     # 3
b_small, b_large, b_fixed, b_reject = 1, 7, 5, 3

OUT = R / 'public' / 'anim' / 'onnx'
dims = {}


def scene_portable_graph():
    sc = Scene(bi('Exporting, checking, and fusing a graph',
                  '导出、校验并融合一张 ONNX 计算图'), h=212)

    # Top metadata row
    sc.text('wt-lbl', 24, 30,
            bi(f'{n_weights} weights', f'{n_weights} 个已训练权重'),
            size=13, color=PURPLE, anchor='start', weight=600, o=0)
    sc.text('op-lbl', 376, 30,
            bi(f'operator set {opset_base}', f'算子集 {opset_base}'),
            size=13, color=GREY, anchor='end', weight=700, o=0)

    # Four ordered operator nodes across the stage
    ny, nh = 78, 42
    ym = ny + nh / 2 + 5
    boxes = [
        ('n1', 24, 72, bi('Gemm', '矩阵乘加')),
        ('n2', 116, 72, bi('Relu', 'ReLU 激活')),
        ('n3', 208, 72, bi('Gemm', '矩阵乘加')),
        ('n4', 300, 76, bi('Softmax', '概率归一化')),
    ]
    for tag, x, w, lbl in boxes:
        sc.rect(f'b-{tag}', x, ny, w, nh, fill='#172136', stroke=BLUE, sw=1.8, rx=6, o=0)
        sc.text(f't-{tag}', x + w / 2, ym, lbl, size=13, color=WHITE, weight=600, o=0)

    sc.arrow('a-12', 98, ny + nh / 2, 114, ny + nh / 2, color=GREY, width=1.8, o=0)
    sc.arrow('a-23', 190, ny + nh / 2, 206, ny + nh / 2, color=GREY, width=1.8, o=0)
    sc.arrow('a-34', 282, ny + nh / 2, 298, ny + nh / 2, color=GREY, width=1.8, o=0)

    # Weight feed lines into the two Gemm nodes
    sc.line('w-f1', 60, 40, 60, 74, color=PURPLE, sw=1.5, dash='3 2', o=0)
    sc.line('w-f3', 60, 52, 244, 52, color=PURPLE, sw=1.5, dash='3 2', o=0)
    sc.line('w-f3d', 244, 52, 244, 74, color=PURPLE, sw=1.5, dash='3 2', o=0)

    # Dynamic input/output shape badges below
    sc.text('in-shp', 24, 174,
            bi(f'input: [{b_small}, {in_dim}]', f'输入形状：[{b_small}, {in_dim}]'),
            size=13, color=BLUE, anchor='start', weight=600, o=0)
    sc.text('out-shp', 376, 174,
            bi(f'output: [{b_small}, {out_dim}]', f'输出形状：[{b_small}, {out_dim}]'),
            size=13, color=TEAL, anchor='end', weight=600, o=0)

    # Step 1: Exported 4-node graph + 131 weights under operator set 13
    sc.change(bi(f'Exporting writes the network as {n_nodes} steps in order, saved with {n_weights} weights and a version tag (operator set {opset_base}).',
                 f'导出会把网络写成按顺序相连的 {n_nodes} 个步骤，连同 {n_weights} 个权重和一个版本标记（算子集 {opset_base}）一起保存。'), {
        'wt-lbl': {'o': 1},
        'op-lbl': {'o': 1, 'fill': YELLOW},
        'w-f1': {'o': 1}, 'w-f3': {'o': 1}, 'w-f3d': {'o': 1},
        'b-n1': {'o': 1, 'stroke': YELLOW}, 't-n1': {'o': 1},
        'b-n2': {'o': 1, 'stroke': YELLOW}, 't-n2': {'o': 1},
        'b-n3': {'o': 1, 'stroke': YELLOW}, 't-n3': {'o': 1},
        'b-n4': {'o': 1, 'stroke': YELLOW}, 't-n4': {'o': 1},
        'a-12': {'o': 1}, 'a-23': {'o': 1}, 'a-34': {'o': 1},
    })

    # Step 2: Dynamic batch variable lets 1 row or 7 rows run (fixed 5 rejects 3)
    sc.change(bi(f'A variable batch dimension lets the same file accept {b_small} input row or {b_large}, whereas a fixed batch of {b_fixed} rejects {b_reject} rows.',
                 f'把批量维度设为变量后，同一文件能接 {b_small} 行也能接 {b_large} 行；若固定为 {b_fixed} 行则会拒绝 {b_reject} 行。'), {
        'op-lbl': {'fill': GREY},
        'b-n1': {'stroke': BLUE}, 'b-n2': {'stroke': BLUE},
        'b-n3': {'stroke': BLUE}, 'b-n4': {'stroke': BLUE},
        'in-shp': {'o': 1, 'text': bi(f'input: [{b_large}, {in_dim}]', f'输入形状：[{b_large}, {in_dim}]'), 'fill': YELLOW},
        'out-shp': {'o': 1, 'text': bi(f'output: [{b_large}, {out_dim}]', f'输出形状：[{b_large}, {out_dim}]'), 'fill': YELLOW},
    })

    # Step 3: Version check rejects Gelu under operator set 17 (requires 20)
    sc.change(bi(f'Operators carry version rules: using Gelu under set {opset_bad} is rejected upfront because Gelu first appeared in set {opset_gelu}.',
                 f'算子绑定起始版本：在算子集 {opset_bad} 下使用 Gelu 会被直接拒绝，因为 Gelu 到算子集 {opset_gelu} 才有。'), {
        'in-shp': {'fill': BLUE},
        'out-shp': {'fill': TEAL},
        'op-lbl': {'text': bi(f'✗ set {opset_bad} < {opset_gelu}', f'✗ 算子集 {opset_bad} < {opset_gelu}'), 'fill': YELLOW},
        'b-n2': {'stroke': RED},
        't-n2': {'text': bi('Gelu ✗', '新算子 ✗'), 'fill': YELLOW},
    })

    # Step 4: Restore valid graph and fuse Gemm + Relu from 4 nodes into 3
    sc.change(bi(f'Before running, a runtime can fuse Gemm and Relu into one step, shrinking the graph from {n_nodes} nodes to {n_fused} with identical output.',
                 f'执行前运行时可把相邻的矩阵乘加和激活融合成一步，节点从 {n_nodes} 个减为 {n_fused} 个而输出不变。'), {
        'op-lbl': {'text': bi(f'✓ operator set {opset_base}', f'✓ 算子集 {opset_base}'), 'fill': TEAL},
        'b-n2': {'o': 0},
        't-n2': {'o': 0},
        'a-12': {'o': 0},
        'b-n1': {'width': 164, 'stroke': YELLOW},
        't-n1': {'x': 24 + 82, 'text': bi('Gemm + Relu', '融合乘加与激活'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('A versioned operator graph decouples training from deployment: one tool exports the file, and compatible runtimes fuse and run it.',
                 '带版本的算子图把训练与部署解耦：一个工具导出文件，兼容的运行时即可校验、融合并执行。'), {
        'b-n1': {'stroke': TEAL},
        't-n1': {'fill': TEAL},
    })

    return sc


dims['portable-graph'] = scene_portable_graph().write(OUT, 'portable-graph')
print(json.dumps(dims))
