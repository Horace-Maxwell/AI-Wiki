import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *

# Exact hand check from factorization-machines.mdx
x_vec = np.array([1.0, 2.0])
b_val = 0.2
w_vec = np.array([0.5, -0.5])
lin_val = float(b_val + w_vec @ x_vec)    # -0.3

v1 = np.array([1.0, 2.0])
v2_pos = np.array([2.0, 1.0])
v2_ort = np.array([2.0, -1.0])

dot_pos = float(v1 @ v2_pos)               # 4.0
inter_pos = dot_pos * x_vec[0] * x_vec[1]  # 8.0
tot_pos = lin_val + inter_pos              # 7.7

dot_ort = float(v1 @ v2_ort)               # 0.0
inter_ort = dot_ort * x_vec[0] * x_vec[1]  # 0.0
tot_ort = lin_val + inter_ort              # -0.3

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'factorization-machines'
dims = {}


def scene_latent_dot_interaction():
    sc = Scene(bi('How two short lists set a pair\'s effect',
                  '两串短数字如何决定特征搭配的作用'), h=290)

    # Top banner
    sc.rect('hdr', 18, 10, 364, 28, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('htxt', 200, 29, bi('inputs (1, 2), start 0.2, weights (0.5, −0.5)',
                                '输入 (1, 2)，起始值 0.2，权重 (0.5, −0.5)'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Zero line at zx = 98; value range [-1.0, +8.5], scale = 25 px per 1.0 -> +8.0 is 200 px (ends at 298)
    zx = 114.0
    sc_x = 24.0
    sc.line('zln', zx, 54, zx, 212, stroke=GREY, width=1.4, dash='3 3', o=0)
    sc.text('zlbl', zx, 226, '0', size=13, fill=GREY, o=0)

    def hbar(v):
        w = max(4.0, abs(v) * sc_x)
        x = zx if v >= 0 else zx - w
        return x, w

    # Row 1: Linear base (-0.3)
    y1, y2, y3 = 64, 118, 172
    bh = 28
    x_l, w_l = hbar(lin_val)
    sc.text('l1', 102, y1 + 19, bi('linear', '线性项'), size=13, fill=BLUE, anchor='end', weight=700, o=0)
    sc.rect('b1', x_l, y1, w_l, bh, fill=BLUE, rx=4, o=0)
    sc.text('v1', zx + 10, y1 + 19, f'{lin_val:.1f}', size=13, fill=WHITE, anchor='start', weight=700, o=0)

    # Row 2: Pair interaction <v1, v2> x1 x2 (starts at 0, jumps to +8.0, then drops to 0.0!)
    sc.text('l2', 102, y2 + 19, bi('pair term', '交互项'), size=13, fill=PURPLE, anchor='end', weight=700, o=0)
    sc.rect('b2', zx, y2, 4.0, bh, fill=PURPLE, rx=4, o=0)
    sc.text('v2', zx + 12, y2 + 19, '0.0', size=13, fill=GREY, anchor='start', weight=700, o=0)

    # Row 3: Total prediction y_hat (starts at -0.3, jumps to +7.7, drops to -0.3!)
    sc.text('l3', 102, y3 + 19, bi('total ŷ', '总预测 ŷ'), size=13, fill=TEAL, anchor='end', weight=700, o=0)
    sc.rect('b3', x_l, y3, w_l, bh, fill=TEAL, rx=4, o=0)
    sc.text('v3', zx + 10, y3 + 19, f'{lin_val:.1f}', size=13, fill=TEAL, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 18, 240, 364, 34, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('ttxt', 200, 262, bi('dot product 4 → +8.0, dot product 0 → 0.0',
                                 '点积 4 → +8.0，点积 0 → 0.0'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Linear base alone = -0.3
    s1 = {'hdr': {'o': 1, 'stroke': YELLOW}, 'htxt': {'o': 1},
          'zln': {'o': 1}, 'zlbl': {'o': 1},
          'l1': {'o': 1}, 'b1': {'o': 1, 'fill': YELLOW}, 'v1': {'o': 1, 'fill': YELLOW},
          'l2': {'o': 1}, 'b2': {'o': 1}, 'v2': {'o': 1},
          'l3': {'o': 1}, 'b3': {'o': 1}, 'v3': {'o': 1}}
    sc.change(bi(f'A hand example with two inputs. A start value plus each input times its own weight gives {lin_val:.1f}. No pairing yet.',
                 f'手算例子，两个输入。起始值加上每个输入乘自己的权重，得到 {lin_val:.1f}。还没考虑两者搭配。'), s1)

    # Step 2: Aligned factors v1=(1,2), v2=(2,1) -> dot product 4 -> interaction +8.0 -> total 7.7!
    x_i, w_i = hbar(inter_pos)
    x_t, w_t = hbar(tot_pos)
    sc.change(bi('Each input also has a short list. Multiply matching places and add (dot product): 4. Times inputs 1 and 2, the pair adds 8.',
                 '每个输入还有一串短数字。对应位置相乘再相加（点积）得 4；再乘输入 1 和 2，搭配项加上 8。'), {
        'htxt': {'text': bi('v₁ = (1, 2), v₂ = (2, 1) → dot = 4', 'v₁ = (1, 2), v₂ = (2, 1) → 点积 = 4'), 'fill': YELLOW},
        'b1': {'fill': BLUE}, 'v1': {'fill': WHITE},
        'b2': {'x': x_i, 'width': w_i, 'fill': YELLOW},
        'v2': {'x': x_i + w_i + 8, 'text': f'+{inter_pos:.1f}', 'fill': YELLOW},
        'b3': {'x': x_t, 'width': w_t, 'fill': YELLOW},
        'v3': {'x': x_t + w_t + 8, 'text': f'{tot_pos:.1f}', 'fill': YELLOW},
    })

    # Step 3: Change v2 to orthogonal (2, -1) -> dot product 0 -> interaction collapses to 0 -> total -0.3!
    sc.change(bi(f'Change the second list: now the dot product is zero, the pair term vanishes and the total drops back to {tot_ort:.1f}.',
                 f'换掉第二串数字：这次点积为零，搭配项消失，总预测回落到 {tot_ort:.1f}。'), {
        'htxt': {'text': bi('v₁ = (1, 2), v₂ = (2, −1) → dot = 0', 'v₁ = (1, 2), v₂ = (2, −1) → 点积 = 0'), 'fill': YELLOW},
        'b2': {'x': zx, 'width': 4.0, 'fill': YELLOW},
        'v2': {'x': zx + 12, 'text': '0.0', 'fill': YELLOW},
        'b3': {'x': x_l, 'width': w_l, 'fill': YELLOW},
        'v3': {'x': zx + 10, 'text': f'{tot_ort:.1f}', 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('A factorization machine gets every pair\'s weight from the two lists, and each list is reused across many pairs.',
                 '因子分解机用两串数字算出每一对特征的权重，同一串数字会在许多搭配中重复使用。'), {
        'hdr': {'stroke': TEAL}, 'htxt': {'fill': WHITE},
        'b2': {'fill': PURPLE}, 'v2': {'fill': GREY},
        'b3': {'fill': TEAL}, 'v3': {'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['latent-dot-interaction'] = scene_latent_dot_interaction().write(OUT, 'latent-dot-interaction')
print(json.dumps(dims))
