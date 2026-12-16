import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('fsdp')
W_ranks = int(ns['W'])
L_layers = int(ns['L'])
SIZES = list(ns['SIZES'])
flat_layout = ns['flat_layout']
ddp_bytes = int(ns['ddp_bytes'])


def trace_step_kb(units, reshard=True, prefetch='pre'):
    lay = [flat_layout([SIZES[i] for i in u], W_ranks) for u in units]
    sharded_numel = sum(c for _, _, c in lay)
    base = 4 * sharded_numel
    live = set()
    cur = base
    pts = []

    def gather(k):
        nonlocal cur
        if k not in live:
            live.add(k)
            cur += lay[k][0] + lay[k][1]

    def release(k):
        nonlocal cur
        if k in live:
            live.remove(k)
            cur -= lay[k][0] + lay[k][1]

    for k in range(len(units)):
        gather(k)
        step_pk = cur * 8 / 1e3
        if reshard:
            release(k)
        for _ in units[k]:
            pts.append(step_pk)

    for k in reversed(range(len(units))):
        gather(k)
        if prefetch == 'pre' and k > 0:
            gather(k - 1)
        ulen = lay[k][0] + lay[k][1]
        cur += ulen  # local gradient buffer
        step_pk = cur * 8 / 1e3
        cur -= ulen
        release(k)
        for _ in units[k]:
            pts.append(step_pk)
    return base * 8 / 1e3, pts


per_layer = [[i] for i in range(L_layers)]
one_unit = [list(range(L_layers))]

xs = list(range(1, 2 * L_layers + 1))
ddp_kb = ddp_bytes / 1e3
ddp_trace = [ddp_kb] * (2 * L_layers)
base_kb, one_trace = trace_step_kb(one_unit, reshard=True, prefetch='pre')
_, keep_trace = trace_step_kb(per_layer, reshard=False, prefetch='pre')
_, full_trace = trace_step_kb(per_layer, reshard=True, prefetch='pre')

one_kb = max(one_trace)
keep_kb = max(keep_trace)
full_fwd_kb = max(full_trace[:L_layers])
full_kb = max(full_trace)
full_pct = full_kb / ddp_kb * 100.0

OUT = R / 'public' / 'anim' / 'fsdp'
dims = {}


def scene_borrow_and_free():
    sc = Scene(bi('Gather one layer, compute, let it go',
                  '用到哪层拼哪层，算完即刻释放'), h=296)

    ax = Axes(sc, 'ax', x=48, y=26, w=188, h=168,
              xlim=(0.5, 16.5), ylim=(0, 900),
              xticks=[], yticks=[0, 300, 600, 900],
              xlabel=bi('16 layer steps (fwd → bwd)', '一步内的前向与反向逐层推进'),
              ylabel=bi('KB / card', '每卡内存 KB'))

    x_mid = ax.X(8.5)
    sc.line('mid-ln', x_mid, 26, x_mid, 26 + 168, stroke=DIM, width=1.3, dash='4 3', o=0)
    sc.text('xt-f', ax.X(4.5), 26 + 168 + 17, bi('Fwd 1–8', '前向 1–8'), size=13, fill=GREY, o=0)
    sc.text('xt-b', ax.X(12.5), 26 + 168 + 17, bi('Bwd 8–1', '反向 8–1'), size=13, fill=GREY, o=0)

    sc.polyline('cv-ddp', ax.pts(xs, ddp_trace), stroke=RED, width=2.2, dash='5 3', o=0)
    sc.polyline('cv-one', ax.pts(xs, one_trace), stroke=PURPLE, width=2.3, o=0)
    sc.polyline('cv-keep', ax.pts(xs, keep_trace), stroke=BLUE, width=2.3, o=0)
    sc.polyline('cv-full', ax.pts(xs, full_trace), stroke=TEAL, width=2.5, o=0)

    rx = 320
    sc.text('rh', rx, 36, bi('peak / card:', '单卡峰值对比:'), size=13, fill=GREY, weight=700, o=0)
    sc.text('r-ddp', rx, 66, bi(f'DDP: {ddp_kb:.0f} KB', f'全量复制: {ddp_kb:.0f} KB'),
            size=13, fill=RED, weight=700, o=0)
    sc.text('r-one', rx, 96, bi(f'1-unit: {one_kb:.0f} KB', f'整包单元: {one_kb:.0f} KB'),
            size=13, fill=PURPLE, weight=700, o=0)
    sc.text('r-keep', rx, 126, bi(f'keep-fwd: {keep_kb:.0f} KB', f'留到反向: {keep_kb:.0f} KB'),
            size=13, fill=BLUE, weight=700, o=0)
    sc.text('r-full', rx, 156, bi(f'per-layer: {full_kb:.0f} KB ✓', f'逐层借还: {full_kb:.0f} KB ✓'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('r-pct', rx, 184, bi(f'{full_pct:.1f}% of DDP', f'仅占复制 {full_pct:.1f}%'),
            size=13, fill=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 22,
            bi('Gather one layer at a time, then free it',
               '用到哪层才拼哪层权重，算完立刻释放'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: DDP holds 827 KB all step
    s1 = ax.show()
    s1.update({
        'mid-ln': {'o': 1}, 'xt-f': {'o': 1}, 'xt-b': {'o': 1},
        'rh': {'o': 1},
        'cv-ddp': {'o': 1, 'stroke': YELLOW},
        'r-ddp': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Ordinary data parallelism keeps full weights, gradients and optimizer state on all {W_ranks} cards, holding {ddp_kb:.0f} KB per card all step.',
                 f'普通数据并行在全部 {W_ranks} 张卡上始终保留完整权重、梯度与优化器状态，单卡全程占 {ddp_kb:.0f} KB。'), s1)

    # Step 2: 1-unit wrap spikes to 517 KB
    sc.change(bi(f'Sharding states cuts base memory to {base_kb:.0f} KB, yet wrapping the whole model as 1 unit rebuilds everything at once ({one_kb:.0f} KB peak).',
                 f'分片把底数压到 {base_kb:.0f} KB，但若把整网包成 1 个大单元，凑齐时峰值仍冲到 {one_kb:.0f} KB。'),
              {'cv-ddp': {'stroke': RED}, 'r-ddp': {'fill': RED},
               'cv-one': {'o': 1, 'stroke': YELLOW},
               'r-one': {'o': 1, 'fill': YELLOW}})

    # Step 3: Keeping weights after forward climbs staircase to 342 KB
    sc.change(bi(f'Gathering layer by layer but holding weights until backward climbs a staircase to {keep_kb:.0f} KB while keeping 1.0× traffic.',
                 f'按层收集但把权重留到反向结束再放手，内存会沿阶梯爬升到 {keep_kb:.0f} KB，换来 1.0 倍通信。'),
              {'cv-one': {'stroke': PURPLE}, 'r-one': {'fill': PURPLE},
               'cv-keep': {'o': 1, 'stroke': YELLOW},
               'r-keep': {'o': 1, 'fill': YELLOW}})

    # Step 4: Per-layer FULL_SHARD frees right after each layer -> 203 KB (24.6% of DDP)
    sc.change(bi(f'Freeing borrowed weights right after each layer keeps forward at {full_fwd_kb:.0f} KB and caps prefetched backward at {full_kb:.0f} KB ({full_pct:.1f}% of DDP).',
                 f'每算完一层立刻释放借来的权重，前向仅占 {full_fwd_kb:.0f} KB，带预取反向峰值也仅 {full_kb:.0f} KB（{full_pct:.1f}%）。'),
              {'cv-keep': {'stroke': BLUE}, 'r-keep': {'fill': BLUE},
               'cv-full': {'o': 1, 'stroke': YELLOW},
               'r-full': {'o': 1, 'fill': YELLOW},
               'r-pct': {'o': 1, 'fill': YELLOW}})

    # Step 5: Takeaway
    sc.change(bi('Borrowing one layer at a time and discarding borrowed slices right after gives identical updates in a fraction of the memory.',
                 '临用时凑齐单层权重、算完当即丢弃，能以几分之一的峰值显存算出完全一致的参数更新。'),
              {'cv-full': {'stroke': TEAL}, 'r-full': {'fill': TEAL}, 'r-pct': {'fill': TEAL},
               'bar': {'o': 1}, 'bt': {'o': 1}})

    return sc


dims['borrow-and-free'] = scene_borrow_and_free().write(OUT, 'borrow-and-free')
print(json.dumps(dims))
