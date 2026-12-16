import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('distributed-training')
T_F = float(ns['T_F'])
T_B = float(ns['T_B'])
ring_allreduce = ns['ring_allreduce']
step_time = ns['step_time']

t_1 = T_F + T_B
ks = [1, 8, 64, 512]
eff_no = [float(t_1 / step_time(k, False) / k) for k in ks]
eff_ov = [float(t_1 / step_time(k, True) / k) for k in ks]

c_8 = float(ring_allreduce(8))
c_64 = float(ring_allreduce(64))
c_512 = float(ring_allreduce(512))

tb_8 = T_B / 8.0
tb_64 = T_B / 64.0
tc_512 = t_1 / 512.0

e0_8, e1_8 = eff_no[1], eff_ov[1]
e0_64, e1_64 = eff_no[2], eff_ov[2]
e1_512 = eff_ov[3]

OUT = R / 'public' / 'anim' / 'distributed-training'
dims = {}


def scene_overlap_and_comm_wall():
    sc = Scene(bi('Adding GPUs hits a communication wall',
                  '增加设备为何会撞上通信墙'), h=298)

    # Left chart: scaling efficiency E(K) across K = 1, 8, 64, 512 (equal log8 spacing)
    x0, y0, cw, ch = 46.0, 26.0, 174.0, 166.0

    def X(idx):
        return x0 + (idx / 3.0) * cw

    def Y(val):
        return y0 + ch - val * ch

    sc.line('ax-y', x0, y0, x0, y0 + ch, color=GREY, width=1.5, o=0)
    sc.line('ax-x', x0, y0 + ch, x0 + cw, y0 + ch, color=GREY, width=1.5, o=0)
    for ti, kl in enumerate(('1', '8', '64', '512')):
        sc.text(f'xt-{ti}', X(ti), y0 + ch + 17, kl, size=13, color=GREY, o=0)
    for ti, yv in enumerate((0.0, 0.5, 1.0)):
        sc.text(f'yt-{ti}', x0 - 6, Y(yv) + 4, f'{yv:.1f}', size=13, color=GREY, anchor='end', o=0)
    sc.text('xl', x0 + cw / 2, y0 + ch + 35, bi('GPUs (K)', 'GPU 数 (K)'), size=13, color=GREY, o=0)
    sc.text('yl', x0, y0 - 8, bi('efficiency', '扩展效率'), size=13, color=GREY, anchor='start', o=0)

    pts_no = [(X(i), Y(eff_no[i])) for i in range(4)]
    pts_ov = [(X(i), Y(eff_ov[i])) for i in range(4)]
    sc.polyline('c-no', pts_no, color=RED, sw=2.0, dash='4 3', o=0)
    sc.polyline('c-ov', pts_ov, color=TEAL, sw=2.4, o=0)
    for i in range(4):
        sc.circle(f'p-no-{i}', X(i), Y(eff_no[i]), 3.8, fill=RED, o=0)
        sc.circle(f'p-ov-{i}', X(i), Y(eff_ov[i]), 4.3, fill=TEAL, o=0)

    # Right panel (x = 244..386): step timeline bars (forward, backward, and sliding sync bar)
    rx0 = 246.0
    sc.text('tl-head', 316, 40, bi('K = 8 step', '8 卡单步耗时'), size=13, color=WHITE, weight=700, o=0)

    # Normalised bar widths per K so relative share of forward, backward and sync is crystal clear
    def step_bars(k, overlapped):
        tf, tb, cm = T_F / k, T_B / k, float(ring_allreduce(k))
        tot_ref = tf + tb + cm
        u = 132.0 / tot_ref
        wf = max(3.0, tf * u)
        wb = max(4.0, tb * u)
        wc = max(4.0, cm * u)
        xf = rx0
        xb = rx0 + wf
        xc = xb if overlapped else xb + wb
        return xf, wf, xb, wb, xc, wc

    xf1, wf1, xb1, wb1, xc1, wc1 = step_bars(8, False)
    sc.rect('b-fwd', xf1, 66, wf1, 22, fill=BLUE, rx=3, o=0)
    sc.rect('b-bwd', xb1, 66, wb1, 22, fill=PURPLE, rx=3, o=0)
    sc.rect('b-com', xc1, 96, wc1, 22, fill=RED, rx=3, o=0)

    sc.text('lg-comp', 316, 146,
            bi('compute (fwd + bwd)', '前向 + 后向计算'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('lg-comm', 316, 174,
            bi(f'sync: {c_8:.3f} s', f'同步: {c_8:.3f} 秒'),
            size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 252, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 252 + 17 + 5,
            bi('Compute shrinks with GPUs; sync cost stays',
               '算力分摊随设备数缩小，但同步通信开销不会同步缩小'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 8 GPUs without overlap (0.88 efficiency)
    s1 = {
        'ax-x': {'o': 1}, 'ax-y': {'o': 1}, 'xl': {'o': 1}, 'yl': {'o': 1},
        'xt-0': {'o': 1}, 'xt-1': {'o': 1}, 'xt-2': {'o': 1}, 'xt-3': {'o': 1},
        'yt-0': {'o': 1}, 'yt-1': {'o': 1}, 'yt-2': {'o': 1},
        'p-no-0': {'o': 1, 'fill': GREY},
        'p-no-1': {'o': 1, 'fill': YELLOW},
        'tl-head': {'o': 1},
        'b-fwd': {'o': 1}, 'b-bwd': {'o': 1},
        'b-com': {'o': 1, 'fill': YELLOW},
        'lg-comp': {'o': 1},
        'lg-comm': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Splitting a {t_1:.1f} s step across 8 GPUs shrinks compute, while adding {c_8:.3f} s of update sharing lowers efficiency to {e0_8:.2f}.',
                 f'把 {t_1:.1f} 秒的一步拆给 8 块 GPU 可均摊计算，但加上 {c_8:.3f} 秒同步会使效率降为 {e0_8:.2f}。'), s1)

    # Step 2: Slide sync bar underneath backward at K = 8 -> perfect 1.00 efficiency
    _, _, _, _, xc2, wc2 = step_bars(8, True)
    s2 = {
        'p-no-1': {'fill': RED},
        'p-ov-0': {'o': 1, 'fill': TEAL},
        'p-ov-1': {'o': 1, 'fill': YELLOW},
        'b-com': {'x': xc2, 'width': wc2, 'fill': YELLOW},
        'lg-comm': {'text': bi(f'hidden → {e1_8:.2f} ✓', f'全藏住 → {e1_8:.2f} ✓'), 'fill': YELLOW},
    }
    sc.change(bi(f'Sending finished layers while earlier ones still compute hides all {c_8:.3f} s under the {tb_8:.2f} s backward pass (efficiency {e1_8:.2f}).',
                 f'边算后向传播边传已算好的层，能把 {c_8:.3f} 秒通信全藏进 {tb_8:.2f} 秒后向计算里（效率 {e1_8:.2f}）。'), s2)

    # Step 3: K = 64 -> sync (0.062 s) outlasts backward (0.031 s), efficiency 0.61
    xf3, wf3, xb3, wb3, xc3, wc3 = step_bars(64, True)
    s3 = {
        'p-ov-1': {'fill': TEAL},
        'p-no-2': {'o': 1, 'fill': RED},
        'p-ov-2': {'o': 1, 'fill': YELLOW},
        'tl-head': {'text': bi('K = 64 step', '64 卡单步耗时'), 'fill': YELLOW},
        'b-fwd': {'x': xf3, 'width': wf3},
        'b-bwd': {'x': xb3, 'width': wb3},
        'b-com': {'x': xc3, 'width': wc3, 'fill': YELLOW},
        'lg-comm': {'text': bi(f'sync {c_64:.3f} s → {e1_64:.2f}', f'同步 {c_64:.3f} 秒 → {e1_64:.2f}'), 'fill': YELLOW},
    }
    sc.change(bi(f'At 64 GPUs, sharing ({c_64:.3f} s) outlasts backward compute ({tb_64:.3f} s), so efficiency reaches {e1_64:.2f} even with overlap.',
                 f'扩至 64 块 GPU 时，通信（{c_64:.3f} 秒）长于后向计算（{tb_64:.3f} 秒），重叠后效率也仅 {e1_64:.2f}。'), s3)

    # Step 4: K = 512 -> compute sliver (0.006 s) vs sync (0.070 s), efficiency plunges to 0.07
    xf4, wf4, xb4, wb4, xc4, wc4 = step_bars(512, True)
    s4 = {
        'p-ov-2': {'fill': TEAL},
        'c-no': {'o': 1}, 'c-ov': {'o': 1},
        'p-no-3': {'o': 1, 'fill': RED},
        'p-ov-3': {'o': 1, 'fill': YELLOW},
        'tl-head': {'text': bi('K = 512 step', '512 卡单步耗时'), 'fill': YELLOW},
        'b-fwd': {'x': xf4, 'width': wf4},
        'b-bwd': {'x': xb4, 'width': wb4},
        'b-com': {'x': xc4, 'width': wc4, 'fill': YELLOW},
        'lg-comm': {'text': bi(f'sync {c_512:.3f} s → {e1_512:.2f}', f'同步 {c_512:.3f} 秒 → {e1_512:.2f}'), 'fill': YELLOW},
    }
    sc.change(bi(f'At 512 GPUs, compute shrinks to {tc_512:.3f} s while sharing stays {c_512:.3f} s, dropping efficiency to {e1_512:.2f}.',
                 f'到 512 块 GPU 时，计算仅剩 {tc_512:.3f} 秒而通信仍需 {c_512:.3f} 秒，扩展效率跌至 {e1_512:.2f}。'), s4)

    # Step 5: Takeaway
    s5 = {
        'p-ov-3': {'fill': TEAL},
        'tl-head': {'fill': WHITE},
        'b-com': {'fill': RED},
        'lg-comm': {'fill': RED},
        'bar': {'o': 1},
        'bt': {'o': 1},
    }
    sc.change(bi('Splitting work shrinks compute per device, not gradient-sharing traffic; overlap helps until communication dominates.',
                 '增加设备能缩小单卡计算时间，却省不掉同步通信；一旦通信占大头，重叠也藏不住它。'), s5)

    return sc


dims['overlap-and-comm-wall'] = scene_overlap_and_comm_wall().write(OUT, 'overlap-and-comm-wall')
print(json.dumps(dims))
