import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('mobilenet')
costs = ns['costs']
v2 = ns['v2']
norm = ns['norm']

c = costs(8, 8, 4, 8, expansion=2)
w_std = c['standard_weights']
w_sep = c['separable_weights']
w_dw = 3 * 3 * 4
w_pw = 4 * 8
w_inv = c['inverted_weights']
assert w_std == 288 and w_dw == 36 and w_pw == 32 and w_sep == 68 and w_inv == 168

# Verify zero-residual stride-1 V2 block preserves negative input values (no final ReLU)
x_neg = np.full((5, 5, 4), -2.0)
zero_w = (np.zeros((4, 8)), np.zeros((3, 3, 8)), np.zeros((8, 4)))
y_neg = v2(x_neg, zero_w, (norm(8), norm(8), norm(4)), stride=1)
assert np.allclose(y_neg, x_neg)
neg_sample = int(x_neg[0, 0, 0])

OUT = R / 'public' / 'anim' / 'mobilenet'
dims = {}


def scene_factorized_and_inverted_block():
    sc = Scene(bi('Splitting convolutions and linear bottlenecks',
                  '分解卷积省权重与线性瓶颈保符号'), h=246)

    # Top half: V1 weight bar comparison (288 vs 36 + 32 = 68 for 4->8 channels)
    sc.text('h-v1', 200, 24, bi('4 → 8 channels (3×3 filter weights)', '4 → 8 通道（3×3 卷积权重对比）'),
            size=13, color=WHITE, weight=700, o=0)

    # Dense bar: width 260 -> 288 weights
    sc.rect('b-std', 24, 38, 260, 26, fill='#2b1922', stroke=RED, sw=1.5, rx=5, o=0)
    sc.text('t-std', 294, 38 + 13 + 5, bi(f'dense: {w_std}', f'普通：{w_std}'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Separable split bar: depthwise 36 + pointwise 32 = 68 weights
    w36 = round(260 * (w_dw / w_std), 1)
    w32 = round(260 * (w_pw / w_std), 1)
    sc.rect('b-dw', 24, 74, w36, 26, fill='#182b49', stroke=BLUE, sw=1.5, rx=4, o=0)
    sc.rect('b-pw', 24 + w36 + 3, 74, w32, 26, fill='#142c2e', stroke=TEAL, sw=1.5, rx=4, o=0)
    sc.text('t-sep', 24 + w36 + w32 + 12, 74 + 13 + 5,
            bi(f'split: {w_dw} + {w_pw} = {w_sep}', f'拆分：{w_dw} + {w_pw} = {w_sep}'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Bottom half: V2 inverted residual (narrow 4 -> expanded 8 with ReLU6 -> narrow 4 linear, + shortcut)
    sc.rect('v2-in', 24, 152, 68, 36, fill='#182b49', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('v2-tin', 58, 152 + 18 + 5, bi('narrow 4', '窄入 4'), size=13, color=BLUE, weight=700, o=0)

    sc.arrow('v2-a1', 94, 170, 128, 170, stroke=GREY, width=1.7, o=0)

    sc.rect('v2-mid', 130, 134, 132, 72, fill='#231b36', stroke=PURPLE, sw=1.5, rx=7, o=0)
    sc.text('v2-tmid', 196, 134 + 36 + 5, bi('wide 8 (ReLU6)', '宽中间层 8'), size=13, color=WHITE, weight=700, o=0)

    sc.arrow('v2-a2', 264, 170, 298, 170, stroke=GREY, width=1.7, o=0)

    sc.rect('v2-out', 300, 152, 78, 36, fill='#142c2e', stroke=TEAL, sw=1.5, rx=6, o=0)
    sc.text('v2-tout', 339, 152 + 18 + 5, bi('linear 4', '线性窄出 4'), size=13, color=TEAL, weight=700, o=0)

    # Shortcut arc over the wide middle block connecting narrow 4 -> narrow 4
    sc.path('v2-skip', 'M 58 150 Q 198 104 339 150', stroke=TEAL, width=2.0, o=0)

    # Step 1: Standard 4->8 3x3 conv uses 288 weights
    sc.change(bi(f'Going from 4 to 8 channels with dense square filters takes {w_std} weights.',
                 f'用普通方形卷积把 4 通道变成 8 通道，一共需要 {w_std} 个权重。'), {
        'h-v1': {'o': 1},
        'b-std': {'o': 1, 'stroke': YELLOW},
        't-std': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: V1 depthwise (36) + pointwise 1x1 (32) = 68 weights!
    sc.change(bi(f'Filter each channel separately ({w_dw} weights), then mix channels ({w_pw} weights) for {w_sep} in total.',
                 f'先逐通道独立滤波（{w_dw} 个权重），再逐点混合通道（{w_pw} 个权重），合计仅需 {w_sep} 个。'), {
        'b-std': {'stroke': RED}, 't-std': {'fill': RED},
        'b-dw': {'o': 1, 'stroke': YELLOW},
        'b-pw': {'o': 1, 'stroke': YELLOW},
        't-sep': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: V2 expands narrow 4 to wide 8 for nonlinear filtering
    sc.change(bi('MobileNetV2 starts narrow (4 channels) and expands to 8 so nonlinear gates work in a wider space.',
                 'MobileNetV2 从窄的 4 通道起步，先扩宽到 8 通道，在更宽的空间里做非线性滤波。'), {
        'b-dw': {'stroke': BLUE}, 'b-pw': {'stroke': TEAL}, 't-sep': {'fill': TEAL},
        'v2-in': {'o': 1, 'stroke': YELLOW}, 'v2-tin': {'o': 1, 'fill': YELLOW},
        'v2-a1': {'o': 1, 'stroke': YELLOW},
        'v2-mid': {'o': 1, 'stroke': YELLOW}, 'v2-tmid': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Project back to narrow 4 WITHOUT final ReLU + connect narrow shortcut!
    sc.change(bi(f'It projects back to 4 channels with no final ReLU, so a negative value like {neg_sample} is not cut to zero.',
                 f'随后投影回 4 通道且末尾不加 ReLU，这样 {neg_sample} 这类负值不会被截成零。'), {
        'v2-in': {'stroke': BLUE}, 'v2-tin': {'fill': BLUE},
        'v2-a1': {'stroke': GREY}, 'v2-mid': {'stroke': PURPLE}, 'v2-tmid': {'fill': WHITE},
        'v2-a2': {'o': 1, 'stroke': YELLOW},
        'v2-out': {'o': 1, 'stroke': YELLOW}, 'v2-tout': {'o': 1, 'fill': YELLOW},
        'v2-skip': {'o': 1, 'stroke': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Separate spatial filtering from channel mixing to cut weights, and omit the final ReLU on narrow bottlenecks.',
                 '把空间滤波与通道混合拆开以缩减权重，并在窄瓶颈末端省去非线性激活以防截断负特征。'), {
        'v2-a2': {'stroke': TEAL},
        'v2-out': {'stroke': TEAL}, 'v2-tout': {'fill': TEAL},
        'v2-skip': {'stroke': TEAL},
    })

    return sc


dims['factorized-and-inverted-block'] = scene_factorized_and_inverted_block().write(OUT, 'factorized-and-inverted-block')
print(json.dumps(dims))
