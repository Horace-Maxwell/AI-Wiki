import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('mixed-precision')
small_gradient = ns['small_gradient']
master_updates = ns['master_updates']

raw_g, rescued_g, too_late_g = small_gradient()
steps_n = 64
half_end, master_end, cast_end = master_updates(steps_n)
scale_s = 256
w_start = 1.0

OUT = R / 'public' / 'anim' / 'mixed-precision'


def scene_loss_scaling_and_master_weights():
    sc = Scene(bi('Two ways 16-bit training loses tiny changes',
                  '16 位训练丢失微小变化的两种情况'), h=254)

    # ---- Top half: Tiny gradient & Loss scaling (log2 exponent -28 .. -16) ----
    gx0, gw = 36.0, 328.0
    e_lo, e_hi = -28.0, -16.0

    def GX(exp_val):
        return gx0 + (exp_val - e_lo) / (e_hi - e_lo) * gw

    x_raw = GX(-26.0)
    x_floor = GX(-24.0)
    x_scaled = GX(-18.0)

    sc.rect('zero-zone', gx0, 44, x_floor - gx0, 38, fill=RED, fill_opacity=0.14, rx=3, o=0)
    sc.text('hdr-1', 30, 20, bi(f'1. Tiny slope (×{scale_s} loss scale)', f'1. 微小斜率（×{scale_s} 损失缩放）'),
            size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.line('g-scale', gx0, 82, gx0 + gw, 82, stroke=GREY, width=1.5, o=0)
    sc.line('floor-ln', x_floor, 40, x_floor, 87, stroke=RED, width=1.6, dash='3 3', o=0)
    sc.text('floor-lbl', x_floor, 104, bi('16-bit floor 2⁻²⁴', '16 位下限 2⁻²⁴'),
            size=13, fill=RED, o=0)

    sc.circle('g-raw-dot', x_raw, 65, 5.2, fill=YELLOW, o=0)
    sc.text('g-raw-lbl', x_raw, 47, f'2⁻²⁶ → {raw_g:.0f} ×', size=13, fill=YELLOW, weight=700, o=0)

    sc.arrow('g-arr', x_raw + 9, 65, x_scaled - 9, 65, stroke=YELLOW, width=2.0, o=0)
    sc.circle('g-resc-dot', x_raw, 65, 5.8, fill=YELLOW, o=0)
    sc.text('g-resc-lbl', x_scaled, 47, '2⁻¹⁸ ✓', size=13, fill=YELLOW, weight=700, o=0)

    # ---- Bottom half: 64 tiny updates on 16-bit vs 32-bit master weight ----
    wx0, ww = 36.0, 316.0
    w_lo, w_hi = 0.991, 1.001

    def WX(val):
        return wx0 + (val - w_lo) / (w_hi - w_lo) * ww

    x_w0 = WX(w_start)
    x_wm = WX(master_end)

    sc.text('hdr-2', 30, 134, bi(f'2. Small weight steps ({steps_n} updates)', f'2. 微小权重步长（{steps_n} 次更新）'),
            size=13, fill=PURPLE, anchor='start', weight=700, o=0)

    # 16-bit stuck track
    y_16 = 168
    sc.line('rail-16', WX(0.992), y_16, x_w0, y_16, stroke=DIM, width=1.4, dash='3 3', o=0)
    sc.circle('dot-16', x_w0, y_16, 5.4, fill=YELLOW, o=0)
    sc.text('lbl-16', 370, 154, bi(f'16-bit: stuck at {half_end:.0f} ×', f'16 位：卡在 {half_end:.0f} ×'),
            size=13, fill=YELLOW, anchor='end', weight=700, o=0)

    # 32-bit master track
    y_32 = 205
    sc.line('rail-32', WX(0.992), y_32, x_w0, y_32, stroke=DIM, width=1.4, dash='3 3', o=0)
    sc.circle('ghost-32', x_w0, y_32, 3.8, fill=DIM, o=0)
    sc.arrow('arr-32', x_w0 - 8, y_32, x_wm + 9, y_32, stroke=YELLOW, width=2.0, o=0)
    sc.circle('dot-32', x_w0, y_32, 5.8, fill=YELLOW, o=0)
    sc.text('lbl-32', 56, 190, bi(f'32-bit master: {master_end:.4f} ✓', f'32 位主权重：{master_end:.4f} ✓'),
            size=13, fill=YELLOW, anchor='start', weight=700, o=0)

    # Weight number line
    y_wax = 223
    sc.line('w-scale', wx0, y_wax, wx0 + ww, y_wax, stroke=GREY, width=1.5, o=0)
    for i, tv in enumerate((0.992, 0.996, 1.000)):
        tx = WX(tv)
        sc.line(f'wtk-{i}', tx, y_wax, tx, y_wax + 4, stroke=GREY, width=1.5, o=0)
        sc.text(f'wtl-{i}', tx, y_wax + 19, f'{tv:.3f}', size=13, fill=GREY, o=0)

    # Step 1: Tiny gradient 2^-26 falls below 16-bit floor 2^-24 and rounds to 0
    sc.change(bi(f'First trap: in 16-bit numbers, a very tiny slope falls below the smallest mark and rounds to {raw_g:.0f}.',
                 f'第一个陷阱：在 16 位格式中，过小的斜率低于最小刻度，直接舍入成 {raw_g:.0f}。'), {
        'zero-zone': {'o': 1}, 'hdr-1': {'o': 1}, 'g-scale': {'o': 1},
        'floor-ln': {'o': 1}, 'floor-lbl': {'o': 1},
        'g-raw-dot': {'o': 1, 'fill': YELLOW},
        'g-raw-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Scaling the loss by 256 shifts gradient right to 2^-18 inside safe 16-bit range
    sc.change(bi(f'Scaling the loss by {scale_s} before the backward pass lifts that slope above the smallest mark, then divides back.',
                 f'反向计算前先把损失放大 {scale_s} 倍，抬到最小刻度之上，之后再除回去。'), {
        'g-raw-dot': {'fill': RED}, 'g-raw-lbl': {'fill': RED},
        'g-arr': {'o': 1, 'stroke': YELLOW},
        'g-resc-dot': {'o': 1, 'cx': x_scaled, 'fill': YELLOW},
        'g-resc-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Subtracting 2^-13 64 times from 16-bit weight 1.000 stays stuck at 1
    s3 = {
        'g-arr': {'stroke': TEAL}, 'g-resc-dot': {'fill': TEAL}, 'g-resc-lbl': {'fill': TEAL},
        'hdr-2': {'o': 1}, 'rail-16': {'o': 1}, 'w-scale': {'o': 1},
        'dot-16': {'o': 1, 'fill': YELLOW},
        'lbl-16': {'o': 1, 'fill': YELLOW},
    }
    for i in range(3):
        s3[f'wtk-{i}'] = {'o': 1}
        s3[f'wtl-{i}'] = {'o': 1}
    sc.change(bi(f'Second trap: subtracting a tiny step {steps_n} times from a 16-bit weight at {w_start:.0f} rounds back to {half_end:.0f} every time.',
                 f'第二个陷阱：从 16 位权重 {w_start:.0f} 连续 {steps_n} 次减去微小步长，每次都被舍入回 {half_end:.0f}。'), s3)

    # Step 4: 32-bit master copy accumulates all 64 steps to 0.9922
    sc.change(bi(f'A 32-bit master weight keeps all {steps_n} tiny steps to reach {master_end:.4f}, then refreshes the 16-bit copy.',
                 f'32 位主权重能累加全部 {steps_n} 次微小更新到达 {master_end:.4f}，随后刷新 16 位副本。'), {
        'dot-16': {'fill': RED}, 'lbl-16': {'fill': RED},
        'rail-32': {'o': 1}, 'ghost-32': {'o': 1},
        'arr-32': {'o': 1, 'stroke': YELLOW},
        'dot-32': {'o': 1, 'cx': x_wm, 'fill': YELLOW},
        'lbl-32': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Mixed precision pairs two fixes: scale losses so tiny slopes survive, and keep 32-bit master weights for updates.',
                 '混合精度需要两项配合：放大损失保住微小斜率，并用 32 位主权重累加微小更新。'), {
        'arr-32': {'stroke': TEAL},
        'dot-32': {'fill': TEAL},
        'lbl-32': {'fill': TEAL},
    })

    return sc


dims = {'loss-scaling-and-master-weights': scene_loss_scaling_and_master_weights().write(OUT, 'loss-scaling-and-master-weights')}
print(json.dumps(dims))
