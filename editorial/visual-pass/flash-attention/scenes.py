import json, math, sys
from fractions import Fraction as F
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('flash-attention')
blocked = ns['blocked']
dense = ns['dense']

# Run the exact 3-key opening / Exercise 2 example through blocked(block=2)
# q = [1], k = [[0], [ln 2], [ln 4]], v = [[1], [3], [8]] -> scores = [0, ln 2, ln 4]
q3 = np.array([[1.0]])
k3 = np.array([[0.0], [math.log(2.0)], [math.log(4.0)]])
v3 = np.array([[1.0], [3.0], [8.0]])
mask3 = np.ones((1, 3), dtype=bool)

out_blk, info_blk = blocked(q3, k3, v3, mask3, block=2)
out_dns = dense(q3, k3, v3, mask3)
tr0, tr1 = info_blk['traces'][0]

# Exact rational checks matching article text (7/3, 7/4, 39/4, 39/7)
o_b1 = float(tr0['output'][0])               # 7/3 ≈ 2.333
l_b1 = float(tr0['normalizer'])              # 3/2 = 1.50
u_b1 = l_b1 * o_b1                           # 7/2 = 3.50
rescale = math.exp(tr0['max'] - tr1['max'])  # 0.50
l_rescaled = rescale * l_b1                  # 0.75
u_rescaled = rescale * u_b1                  # 1.75
l_b2 = float(tr1['normalizer'])              # 7/4 = 1.75
o_final = float(out_blk[0, 0])               # 39/7 ≈ 5.571
u_b2 = l_b2 * o_final                        # 39/4 = 9.75
naive_avg = 0.5 * (o_b1 + 8.0)               # 31/6 ≈ 5.167

f_b1 = F(o_b1).limit_denominator(16)         # 7/3
f_l2 = F(l_b2).limit_denominator(16)         # 7/4
f_u2 = F(u_b2).limit_denominator(16)         # 39/4
f_out = F(o_final).limit_denominator(16)     # 39/7

OUT = R / 'public' / 'anim' / 'flash-attention'
dims = {}


def scene_online_rescale_blocks():
    sc = Scene(bi('Rescaling totals when the max score jumps',
                  '遇到更大分数时如何重缩放累计量'), h=306)

    # Top tiles: Block 1 (keys 1-2: scores 0, ln 2; values 1, 3) and Block 2 (key 3: score ln 4; value 8)
    sc.rect('b1', 20, 42, 184, 48, fill='#172136', stroke=BLUE, sw=1.5, rx=7, o=0)
    sc.text('tb1-1', 112, 61, bi('Tile 1: scores 0, ln 2', '块 1: 分数 0, ln 2'),
            size=13, fill=BLUE, weight=700, o=0)
    sc.text('tb1-2', 112, 80, bi('values 1, 3 → avg 7/3', '值 1, 3 → 均值 7/3'),
            size=13, fill=WHITE, weight=700, o=0)

    sc.rect('b2', 216, 42, 164, 48, fill='#172136', stroke=PURPLE, sw=1.5, rx=7, o=0)
    sc.text('tb2-1', 298, 61, bi('Tile 2: score ln 4', '块 2: 分数 ln 4'),
            size=13, fill=PURPLE, weight=700, o=0)
    sc.text('tb2-2', 298, 80, bi('value 8 (new max!)', '值 8（新最大值！）'),
            size=13, fill=WHITE, weight=700, o=0)

    # Middle running state bars: normalizer l and numerator u (scale: 1 unit = 18 px, x0 = 114)
    bx0, sc_u = 114, 18.0
    sc.text('rl-l', 104, 122, bi('denom ℓ', '分母 ℓ'), size=13, fill=GREY, anchor='end', weight=700, o=0)
    sc.rect('bar-l', bx0, 108, round(l_b1 * sc_u, 2), 18, fill=BLUE, rx=3, o=0)
    sc.text('val-l', bx0 + round(l_b1 * sc_u, 2) + 8, 122, f'{l_b1:.2f}',
            size=13, fill=WHITE, anchor='start', weight=700, o=0)

    sc.text('rl-u', 104, 154, bi('numer u', '分子 u'), size=13, fill=GREY, anchor='end', weight=700, o=0)
    sc.rect('bar-u', bx0, 140, round(u_b1 * sc_u, 2), 18, fill=TEAL, rx=3, o=0)
    sc.text('val-u', bx0 + round(u_b1 * sc_u, 2) + 8, 154, f'{u_b1:.2f}',
            size=13, fill=WHITE, anchor='start', weight=700, o=0)

    # Output comparison cards (y = 182..232): Wrong equal average (5.17) vs Exact rescaled ratio (39/7 = 5.57)
    sc.rect('c-bad', 20, 182, 172, 50, fill='#172136', stroke=RED, sw=1.4, rx=7, o=0)
    sc.text('tbad', 106, 212, bi(f'plain avg: {naive_avg:.2f} ✗', f'直接平均: {naive_avg:.2f} ✗'),
            size=13, fill=RED, weight=700, o=0)

    sc.rect('c-ok', 204, 182, 176, 50, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)
    sc.text('tok', 292, 212, bi(f'u/ℓ = {f_out} ≈ {o_final:.2f} ✓', f'u/ℓ = {f_out} ≈ {o_final:.2f} ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 18 + 5,
            bi('Rescaling old sums gives exact softmax by tiles',
               '按新最大值重缩放旧累计量，分块也能算出精确结果'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Tile 1 initializes running max ln 2, denom l = 1.50, numer u = 3.50 -> 7/3
    sc.change(bi(f'In this worked example, the first tile sets running denominator {l_b1:.2f}, numerator {u_b1:.2f}, and partial ratio {f_b1}.',
                 f'在正文算例中，第一块算出累计分母 {l_b1:.2f}、分子 {u_b1:.2f}，当前局部比值为 {f_b1}。'), {
        'b1': {'o': 1, 'stroke': YELLOW}, 'tb1-1': {'o': 1}, 'tb1-2': {'o': 1, 'fill': YELLOW},
        'rl-l': {'o': 1}, 'bar-l': {'o': 1, 'fill': YELLOW}, 'val-l': {'o': 1, 'fill': YELLOW},
        'rl-u': {'o': 1}, 'bar-u': {'o': 1, 'fill': YELLOW}, 'val-u': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Tile 2 arrives with higher score ln 4 (value 8); naive equal average 5.17 is wrong
    sc.change(bi(f'Tile 2 brings a higher score (ln 4, value 8); simply averaging the two tile results gives {naive_avg:.2f}, ignoring each tile’s total weight.',
                 f'第 2 块带来更大的分数（ln 4，值为 8）；若把两块输出直接等权平均会得 {naive_avg:.2f}，忽略了两块各自的总权重。'), {
        'b1': {'stroke': BLUE}, 'tb1-2': {'fill': WHITE},
        'bar-l': {'fill': BLUE}, 'val-l': {'fill': WHITE},
        'bar-u': {'fill': TEAL}, 'val-u': {'fill': WHITE},
        'b2': {'o': 1, 'stroke': YELLOW}, 'tb2-1': {'o': 1}, 'tb2-2': {'o': 1, 'fill': YELLOW},
        'c-bad': {'o': 1, 'stroke': YELLOW}, 'tbad': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Multiply old (l, u) by exp(ln 2 - ln 4) = 0.50 -> shrink bars in place to (0.75, 1.75)!
    w_lr = round(l_rescaled * sc_u, 2)
    w_ur = round(u_rescaled * sc_u, 2)
    sc.change(bi(f'Before adding tile 2, multiply old ℓ and u by {rescale:.2f} so they share the new max scale ({l_rescaled:.2f} and {u_rescaled:.2f}).',
                 f'在并入第 2 块前，先把旧的 ℓ 和 u 同乘缩放因子 {rescale:.2f}，换算到新最大值尺度（{l_rescaled:.2f} 与 {u_rescaled:.2f}）。'), {
        'b2': {'stroke': PURPLE}, 'tb2-2': {'fill': WHITE},
        'c-bad': {'stroke': RED}, 'tbad': {'fill': RED},
        'bar-l': {'width': w_lr, 'fill': YELLOW},
        'val-l': {'x': bx0 + w_lr + 8, 'text': f'{l_rescaled:.2f}', 'fill': YELLOW},
        'bar-u': {'width': w_ur, 'fill': YELLOW},
        'val-u': {'x': bx0 + w_ur + 8, 'text': f'{u_rescaled:.2f}', 'fill': YELLOW},
    })

    # Step 4: Add Tile 2's (1.00, 8.00) -> l' = 1.75 (7/4), u' = 9.75 (39/4), exact ratio 39/7 ≈ 5.57
    w_lf = round(l_b2 * sc_u, 2)
    w_uf = round(u_b2 * sc_u, 2)
    sc.change(bi(f'Adding the second tile yields ℓ = {l_b2:.2f} and u = {u_b2:.2f}, whose ratio matches exact full attention ({f_out} ≈ {o_final:.2f}).',
                 f'并入第二块后得 ℓ = {l_b2:.2f}、u = {u_b2:.2f}，比值与整表注意力完全一致（{f_out} ≈ {o_final:.2f}）。'), {
        'bar-l': {'width': w_lf, 'fill': BLUE},
        'val-l': {'x': bx0 + w_lf + 8, 'text': f'{l_b2:.2f}', 'fill': WHITE},
        'bar-u': {'width': w_uf, 'fill': TEAL},
        'val-u': {'x': bx0 + w_uf + 8, 'text': f'{u_b2:.2f}', 'fill': WHITE},
        'c-ok': {'o': 1, 'stroke': YELLOW}, 'tok': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, rescaling running totals lets tiled attention compute exact softmax without holding every score at once.',
                 '在这个小例子里，随时重缩放累计分子与分母，就能在不保存整张分数表的前提下算出精确加权结果。'), {
        'c-ok': {'stroke': TEAL}, 'tok': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['online-rescale-blocks'] = scene_online_rescale_blocks().write(OUT, 'online-rescale-blocks')
print(json.dumps(dims))
