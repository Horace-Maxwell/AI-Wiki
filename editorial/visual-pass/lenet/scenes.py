import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('lenet')
C3 = ns['C3']
init_lenet = ns['init_lenet']
parameter_count = ns['parameter_count']
forward = ns['forward']

model = init_lenet()
total_params = parameter_count(model)
c3_links = sum(map(len, C3))
c3_full = 6 * 16
c3_params = sum(w.size for w in model['c3w']) + 16
sub_params = model['s2a'].size + model['s2b'].size + model['s4a'].size + model['s4b'].size

image = np.zeros((32, 32, 1))
image[8:24, 14:18, 0] = 1.0
dists, trace = forward(image, model)
zero_dists, _ = forward(np.zeros_like(image), model)

assert total_params == 60000 and c3_links == 60 and c3_params == 1516 and sub_params == 44
assert int(round(zero_dists[0])) == 84
min_d = round(float(dists.min()), 1)
f6_dim = trace[5][1][0]
n_classes = trace[6][1][0]

OUT = R / 'public' / 'anim' / 'lenet'
dims = {}


def scene_lenet5_distinctive_stages():
    sc = Scene(bi('Inside LeNet-5: sparse maps and distances',
                  'LeNet-5 的稀疏连接与距离输出'), h=244)

    # Stage blocks shrinking spatially from 32x32 down to 84 features -> 10 RBF distances
    # Positions carefully spaced across W = 400
    stages = [
        ('in', 14, 48, 38, 92, '#182b49', BLUE, '32²'),
        ('c1', 64, 54, 42, 80, '#172136', BLUE, 'C1'),
        ('s2', 118, 66, 44, 56, '#231b36', PURPLE, 'S2'),
        ('c3', 174, 72, 52, 44, '#231b36', PURPLE, 'C3'),
        ('f6', 238, 60, 52, 68, '#172136', BLUE, f'{f6_dim}'),
        ('rbf', 304, 48, 82, 92, '#142c2e', TEAL, bi('10 dist', '10 距离')),
    ]
    for sid, x, y, w, h, fill, stroke, lbl in stages:
        sc.rect(f'b-{sid}', x, y, w, h, fill=fill, stroke=stroke, sw=1.5, rx=6, o=0)
        sc.text(f't-{sid}', x + w / 2, y + h / 2 + 5, lbl, size=13, color=WHITE, weight=700, o=0)

    # Connecting arrows between blocks
    pairs = [('a1', 53, 63), ('a2', 107, 117), ('a3', 163, 173), ('a4', 227, 237), ('a5', 291, 303)]
    for aid, x1, x2 in pairs:
        sc.arrow(aid, x1, 94, x2, 94, stroke=GREY, width=1.6, o=0)

    # Bottom detail card highlighting each stage's distinctive 1998 design choice
    sc.rect('info', 18, 168, 364, 48, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)
    sc.text('info-txt', 200, 168 + 24 + 5,
            bi('5×5 shared kernels shrink 32×32 to 28×28×6',
               '共享 5×5 卷积核把 32×32 输入变为 28×28×6'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Input 32x32 -> C1 (6 maps of 28x28)
    sc.change(bi('A character image enters 6 shared filters, shrinking each side from 32 down to 28.',
                 '单张字符图像经过 6 个共享滤波器，边长从 32 缩小到 28。'), {
        'b-in': {'o': 1}, 't-in': {'o': 1},
        'a1': {'o': 1, 'stroke': YELLOW},
        'b-c1': {'o': 1, 'stroke': YELLOW}, 't-c1': {'o': 1, 'fill': YELLOW},
        'info': {'o': 1, 'stroke': YELLOW}, 'info-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: S2 trainable subsampling (learned scale and bias, not fixed average pool!)
    sc.change(bi(f'Subsampling halves width and height, using {sub_params} learned scale and bias weights.',
                 f'下采样把长宽减半，共使用 {sub_params} 个可学习的缩放与偏置参数，而非固定均值池化。'), {
        'a1': {'stroke': GREY}, 'b-c1': {'stroke': BLUE}, 't-c1': {'fill': WHITE},
        'a2': {'o': 1, 'stroke': YELLOW},
        'b-s2': {'o': 1, 'stroke': YELLOW}, 't-s2': {'o': 1, 'fill': YELLOW},
        'info-txt': {'fill': YELLOW,
                     'text': bi(f'learned 2×2 subsampling ({sub_params} weights)',
                                f'可学习 2×2 下采样（共 {sub_params} 个可训参数）')},
    })

    # Step 3: C3 sparse connection table (60 of 96 pairs -> 1516 parameters)
    sc.change(bi(f'The third stage connects only {c3_links} of {c3_full} map pairs, keeping its weights down to {c3_params}.',
                 f'第三阶段仅连接 {c3_full} 对特征图中的 {c3_links} 对，把该层参数控制在 {c3_params} 个。'), {
        'a2': {'stroke': GREY}, 'b-s2': {'stroke': PURPLE}, 't-s2': {'fill': WHITE},
        'a3': {'o': 1, 'stroke': YELLOW},
        'b-c3': {'o': 1, 'stroke': YELLOW}, 't-c3': {'o': 1, 'fill': YELLOW},
        'info-txt': {'fill': YELLOW,
                     'text': bi(f'sparse C3: {c3_links} of {c3_full} map links ({c3_params} weights)',
                                f'稀疏 C3：{c3_full} 对中仅连 {c3_links} 对（{c3_params} 个参数）')},
    })

    # Step 4: Collapse through S4, C5, F6 (84-dim) -> 10 squared distances to fixed +-1 prototypes
    sc.change(bi(f'Further stages compress to {f6_dim} features and measure {n_classes} squared distances—smaller means closer, not probability.',
                 f'后续层压缩出 {f6_dim} 维特征并计算到 {n_classes} 个原型的平方距离——数值越小越接近，并非概率。'), {
        'a3': {'stroke': GREY}, 'b-c3': {'stroke': PURPLE}, 't-c3': {'fill': WHITE},
        'a4': {'o': 1, 'stroke': YELLOW}, 'b-f6': {'o': 1, 'stroke': BLUE}, 't-f6': {'o': 1},
        'a5': {'o': 1, 'stroke': YELLOW},
        'b-rbf': {'o': 1, 'stroke': YELLOW}, 't-rbf': {'o': 1, 'fill': YELLOW},
        'info-txt': {'fill': YELLOW,
                     'text': bi(f'zero input ties at {f6_dim}; stroke min = {min_d}',
                                f'全零输入并列距离 {f6_dim}；笔画最近距离 {min_d}')},
    })

    # Step 5: Takeaway (60000 free parameters)
    sc.change(bi(f'The original design totals {total_params} free weights; changing pooling, sparse links, or the head changes the model.',
                 f'原版设计共 {total_params} 个自由参数；改动池化、稀疏连接或输出头都会变成不同模型。'), {
        'a4': {'stroke': TEAL}, 'a5': {'stroke': TEAL},
        'b-rbf': {'stroke': TEAL}, 't-rbf': {'fill': TEAL},
        'info': {'stroke': TEAL, 'fill': '#142c2e'},
        'info-txt': {'fill': TEAL,
                     'text': bi(f'✓ {total_params} trainable weights + distance head',
                                f'✓ 共 {total_params} 个可训练参数 + 原型距离输出')},
    })

    return sc


dims['lenet5-distinctive-stages'] = scene_lenet5_distinctive_stages().write(OUT, 'lenet5-distinctive-stages')
print(json.dumps(dims))
