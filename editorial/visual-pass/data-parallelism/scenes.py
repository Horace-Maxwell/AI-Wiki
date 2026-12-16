import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('data-parallelism')
sizes = ns['sizes']
ready = ns['ready']
ALPHA = float(ns['ALPHA'])
BETA = float(ns['BETA'])
backward_latency = ns['backward_latency']

n_tens = len(sizes)
tot_mb = float(sizes.sum())
t_bwd = float(ready[-1])
t_no = float(ns['no_overlap'])
alpha_ms = ALPHA

caps = [0.0, 5.0, 25.0, 100.0]
lat_by_cap = {c: float(backward_latency(c)) for c in caps}
t_c0 = lat_by_cap[0.0]
t_c5 = lat_by_cap[5.0]
t_c25 = lat_by_cap[25.0]
t_c100 = lat_by_cap[100.0]


def comm_span(cap):
    if cap is None:
        return t_bwd, t_no
    t_comm, size, first_start = 0.0, 0.0, None
    for i, s in enumerate(sizes[::-1]):
        size += float(s)
        if size >= cap or i == len(sizes) - 1:
            st = max(float(ready[i]), t_comm)
            if first_start is None:
                first_start = st
            t_comm = st + ALPHA + BETA * size
            size = 0.0
    return first_start, t_comm


OUT = R / 'public' / 'anim' / 'data-parallelism'
dims = {}


def scene_bucketing_and_overlap():
    sc = Scene(bi('Averaging gradients in overlapped buckets',
                  '平均梯度并用分桶隐藏通信'), h=298)

    # Top timeline (0 to 240 ms across x = 74..376)
    tx0, tw_max, t_scale = 76.0, 296.0, 240.0

    def TX(ms):
        return tx0 + (ms / t_scale) * tw_max

    sc.text('tl-bwd-l', 68, 42, bi('bwd', '后向'), size=13, color=BLUE, anchor='end', weight=700, o=0)
    sc.text('tl-com-l', 68, 70, bi('sync', '同步'), size=13, color=RED, anchor='end', weight=700, o=0)

    sc.rect('tl-bwd', TX(0), 27, TX(t_bwd) - TX(0), 20, fill=BLUE, rx=3, o=0)
    st0, en0 = comm_span(None)
    sc.rect('tl-com', TX(st0), 55, TX(en0) - TX(st0), 20, fill=RED, rx=3, o=0)
    sc.line('tl-end', TX(t_no), 22, TX(t_no), 82, color=YELLOW, sw=1.6, dash='3 3', o=0)

    # Bottom bar chart comparing the 5 sync strategies (y_base = 204, max 240 ms -> 104 px)
    yb, h_max = 204.0, 102.0
    sc.line('b-base', 34, yb, 376, yb, color=GREY, sw=1.5, o=0)
    y_floor = yb - (t_bwd / t_scale) * h_max
    sc.line('b-floor', 34, y_floor, 376, y_floor, color=DIM, sw=1.3, dash='4 3', o=0)

    bars = [
        ('no', bi('end', '末尾发'), t_no, RED),
        ('c0', '0 MB', t_c0, RED),
        ('c5', '5 MB', t_c5, BLUE),
        ('c25', '25 MB', t_c25, TEAL),
        ('c100', '100 MB', t_c100, PURPLE),
    ]
    bw, gap = 40.0, 26.0
    for i, (key, lbl, val, col) in enumerate(bars):
        bx = 46.0 + i * (bw + gap)
        bh = (val / t_scale) * h_max
        sc.rect(f'br-{key}', bx, yb - bh, bw, bh, fill=col, rx=4, o=0)
        sc.text(f'bl-{key}', bx + bw / 2, 222, lbl, size=13, color=GREY, o=0)
        sc.text(f'bv-{key}', bx + bw / 2, yb - bh - 7, f'{val:.0f}', size=13, color=col, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 252, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 252 + 17 + 5,
            bi('Average shard gradients; overlap medium buckets',
               '平均各卡梯度保持等价；用适中分桶与反向计算重叠'),
            size=13, color=YELLOW, weight=700, o=0)

    def move_comm(cap, tot_t, col):
        st, en = comm_span(cap)
        return {
            'tl-com': {'x': TX(st), 'width': TX(en) - TX(st), 'fill': col},
            'tl-end': {'x1': TX(tot_t), 'x2': TX(tot_t), 'stroke': col},
        }

    # Step 1: Wait until backward finishes -> 189.9 ms
    s1 = {
        'tl-bwd-l': {'o': 1}, 'tl-com-l': {'o': 1, 'fill': YELLOW},
        'tl-bwd': {'o': 1}, 'tl-com': {'o': 1, 'fill': YELLOW}, 'tl-end': {'o': 1, 'stroke': YELLOW},
        'b-base': {'o': 1}, 'b-floor': {'o': 1},
        'br-no': {'o': 1, 'fill': YELLOW}, 'bl-no': {'o': 1}, 'bv-no': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'In this toy model, workers average gradients; syncing all {tot_mb:.1f} MB after the {t_bwd:.1f} ms backward pass takes {t_no:.1f} ms.',
                 f'各卡平分样本并平均梯度；若等 {t_bwd:.1f} 毫秒后向算完再一次性同步 {tot_mb:.1f} MB，共需 {t_no:.1f} 毫秒。'), s1)

    # Step 2: 0 MB cap (48 tiny messages) -> 226.5 ms
    s2 = move_comm(0.0, t_c0, YELLOW)
    s2.update({
        'br-no': {'fill': RED}, 'bv-no': {'fill': RED},
        'br-c0': {'o': 1, 'fill': YELLOW}, 'bl-c0': {'o': 1}, 'bv-c0': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Sending all {n_tens} gradient tensors one by one starts early, yet {alpha_ms:.0f} ms startup per message stretches total time to {t_c0:.1f} ms.',
                 f'把 {n_tens} 个梯度张量逐个发出虽能早启动，但每次 {alpha_ms:.0f} 毫秒固定延迟反将总耗时拖到 {t_c0:.1f} 毫秒。'), s2)

    # Step 3: 100 MB cap -> waits too long (155.1 ms)
    s3 = move_comm(100.0, t_c100, YELLOW)
    s3.update({
        'br-c0': {'fill': RED}, 'bv-c0': {'fill': RED},
        'br-c100': {'o': 1, 'fill': YELLOW}, 'bl-c100': {'o': 1}, 'bv-c100': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'A huge 100 MB bucket pays almost no startup overhead, yet waits until late in backward compute ({t_c100:.1f} ms total).',
                 f'改用 100 MB 大桶几乎没有多次启动开销，但要等后向快算完才能发（总耗时 {t_c100:.1f} 毫秒）。'), s3)

    # Step 4: Mid-sized 25 MB (and 5 MB) buckets overlap cleanly -> 126.9 ms!
    s4 = move_comm(25.0, t_c25, YELLOW)
    s4.update({
        'br-c100': {'fill': PURPLE}, 'bv-c100': {'fill': PURPLE},
        'br-c5': {'o': 1, 'fill': BLUE}, 'bl-c5': {'o': 1}, 'bv-c5': {'o': 1, 'fill': BLUE},
        'br-c25': {'o': 1, 'fill': YELLOW}, 'bl-c25': {'o': 1},
        'bv-c25': {'o': 1, 'fill': YELLOW, 'text': f'{t_c25:.0f} ✓'},
    })
    sc.change(bi(f'Mid-sized 25 MB buckets start syncing while earlier layers still compute, cutting total time down to {t_c25:.1f} ms.',
                 f'适中的 25 MB 分桶能在前层仍在计算时并行同步，把总耗时压低到 {t_c25:.1f} 毫秒。'), s4)

    # Step 5: Takeaway
    s5 = {
        'tl-com-l': {'fill': TEAL},
        'tl-com': {'fill': TEAL},
        'tl-end': {'stroke': TEAL},
        'br-c25': {'fill': TEAL},
        'bv-c25': {'fill': TEAL},
        'bar': {'o': 1},
        'bt': {'o': 1},
    }
    sc.change(bi('Medium buckets overlap most communication with backward compute without paying startup for every tensor.',
                 '适中分桶让大部分通信与后向计算重叠，又不必为每个张量都付一次启动延迟。'), s5)

    return sc


dims['bucketing-and-overlap'] = scene_bucketing_and_overlap().write(OUT, 'bucketing-and-overlap')
print(json.dumps(dims))
