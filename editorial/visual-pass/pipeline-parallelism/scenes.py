import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('pipeline-parallelism')
run_fn = ns['run']

p_stages, m_micro = 4, 8
span_gp, bub_gp, peak_gp, tl_gp = run_fn('gpipe', p_stages, m_micro)
span_fb, bub_fb, peak_fb, tl_fb = run_fn('1f1b', p_stages, m_micro)
_, bub_32, peak_gp32, _ = run_fn('gpipe', p_stages, 32)
_, _, peak_fb32, _ = run_fn('1f1b', p_stages, 32)

span_n = int(span_gp)
bub_pct = float(bub_gp) * 100.0
gp_pk = int(peak_gp[0])
fb_pk = int(peak_fb[0])
bub32_pct = float(bub_32) * 100.0
gp32 = int(peak_gp32[0])
fb32 = int(peak_fb32[0])

OUT = R / 'public' / 'anim' / 'pipeline-parallelism'
dims = {}


def scene_schedules_and_bubbles():
    sc = Scene(bi('Pipeline bubbles and 1F1B memory',
                  '流水线空闲气泡与一前一后省内存'), h=296)

    x0 = 48.0
    uw = 7.4
    rh = 11.0
    tot_w = span_n * uw

    # Top schedule: GPipe
    sc.text('hd-gp', x0 + tot_w / 2, 16,
            bi('all forwards first (GPipe)', '先跑全部前向 (GPipe)'),
            size=13, fill=GREY, weight=700, o=0)

    gp_fwd_ids, gp_bwd_ids = [], []
    for d in range(p_stages):
        yr = 24.0 + d * 18.0
        sc.text(f'sl-gp-{d}', 24, yr + 10, bi(f'S{d + 1}', f'阶{d + 1}'),
                size=13, fill=GREY, weight=700, o=0)
        sc.rect(f'tr-gp-{d}', x0, yr, tot_w, rh,
                fill='#131c30', stroke=DIM, sw=0.9, rx=2, o=0)
        for k, (st, e, kind, i, _) in enumerate(tl_gp[d]):
            bx = x0 + float(st) * uw + 0.4
            bw = float(e - st) * uw - 0.8
            col = BLUE if kind == 'F' else TEAL
            eid = f'gp-{d}-{k}'
            sc.rect(eid, bx, yr + 1.0, bw, rh - 2.0,
                    fill=col, stroke=col, sw=0.5, rx=1.5, o=0)
            if kind == 'F':
                gp_fwd_ids.append(eid)
            else:
                gp_bwd_ids.append(eid)

    rx = 348
    sc.text('gp-bub', rx, 46, bi(f'idle: {bub_pct:.1f}%', f'空闲: {bub_pct:.1f}%'),
            size=13, fill=GREY, weight=700, o=0)
    sc.text('gp-pk', rx, 72, bi(f'peak: {gp_pk} ✗', f'存 {gp_pk} 份 ✗'),
            size=13, fill=RED, weight=700, o=0)

    # Bottom schedule: 1F1B
    sc.text('hd-fb', x0 + tot_w / 2, 112,
            bi('one forward, one backward (1F1B)', '一前一后交替 (1F1B)'),
            size=13, fill=GREY, weight=700, o=0)

    fb_fwd_ids, fb_bwd_ids = [], []
    for d in range(p_stages):
        yr = 120.0 + d * 18.0
        sc.text(f'sl-fb-{d}', 24, yr + 10, bi(f'S{d + 1}', f'阶{d + 1}'),
                size=13, fill=GREY, weight=700, o=0)
        sc.rect(f'tr-fb-{d}', x0, yr, tot_w, rh,
                fill='#131c30', stroke=DIM, sw=0.9, rx=2, o=0)
        for k, (st, e, kind, i, _) in enumerate(tl_fb[d]):
            bx = x0 + float(st) * uw + 0.4
            bw = float(e - st) * uw - 0.8
            col = BLUE if kind == 'F' else TEAL
            eid = f'fb-{d}-{k}'
            sc.rect(eid, bx, yr + 1.0, bw, rh - 2.0,
                    fill=col, stroke=col, sw=0.5, rx=1.5, o=0)
            if kind == 'F':
                fb_fwd_ids.append(eid)
            else:
                fb_bwd_ids.append(eid)

    sc.text('fb-bub', rx, 142, bi(f'idle: {bub_pct:.1f}%', f'空闲: {bub_pct:.1f}%'),
            size=13, fill=GREY, weight=700, o=0)
    sc.text('fb-pk', rx, 168, bi(f'peak: {fb_pk} ✓', f'存 {fb_pk} 份 ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Legend and m=32 scaling readout
    sc.text('leg', 200, 208,
            bi(f'blue = forward (1) · teal = backward (2) · span = {span_n}',
               f'蓝 = 前向(1) · 青 = 反向(2) · 总时长 = {span_n}'),
            size=13, fill=GREY, o=0)
    sc.text('m32', 200, 232,
            bi(f'at 32 slices: idle {bub32_pct:.1f}%, peak {gp32} vs {fb32}',
               f'切 32 份时: 空闲降至 {bub32_pct:.1f}%，峰值 {gp32} 对 {fb32}'),
            size=13, fill=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 22,
            bi('More slices shrink bubbles; 1F1B caps memory',
               '多切微批缩减空闲气泡；一前一后锁住内存峰值'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: GPipe forward wave & startup bubble
    s1 = {'hd-gp': {'o': 1}, 'leg': {'o': 1}}
    for d in range(p_stages):
        s1[f'sl-gp-{d}'] = {'o': 1}
        s1[f'tr-gp-{d}'] = {'o': 1}
    for eid in gp_fwd_ids:
        s1[eid] = {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'Splitting a batch into {m_micro} small slices lets {p_stages} layer stages overlap, though later cards wait idle until slice 1 arrives.',
                 f'把一批数据切成 {m_micro} 份微批可让 {p_stages} 个阶段接力重叠，但后段卡起初仍需空等第 1 份到达。'), s1)

    # Step 2: GPipe backward wave -> span 33, 27.3% bubble, peak 8 stored slices
    s2 = {eid: {'fill': BLUE, 'stroke': BLUE} for eid in gp_fwd_ids}
    for eid in gp_bwd_ids:
        s2[eid] = {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}
    s2['gp-bub'] = {'o': 1, 'fill': YELLOW}
    s2['gp-pk'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Running all forwards before any backward finishes in {span_n} units ({bub_pct:.1f}% idle), forcing every card to hold all {gp_pk} slices at once.',
                 f'先跑完全部前向再反向共耗时 {span_n} 单位（空闲 {bub_pct:.1f}%），迫使每张卡同时存满 {gp_pk} 份激活。'), s2)

    # Step 3: 1F1B alternates early -> same 33 units, peak drops 8 -> 4
    s3 = {eid: {'fill': TEAL, 'stroke': TEAL} for eid in gp_bwd_ids}
    s3['gp-bub'] = {'fill': GREY}
    s3['gp-pk'] = {'fill': RED}
    s3['hd-fb'] = {'o': 1}
    for d in range(p_stages):
        s3[f'sl-fb-{d}'] = {'o': 1}
        s3[f'tr-fb-{d}'] = {'o': 1}
    for eid in fb_fwd_ids + fb_bwd_ids:
        s3[eid] = {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}
    s3['fb-bub'] = {'o': 1}
    s3['fb-pk'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Alternating one forward and one backward finishes in the same {span_n} units, yet frees slices early so peak storage drops from {gp_pk} to {fb_pk}.',
                 f'一前一后交替调度同样在 {span_n} 单位内跑完，却能及早释放旧批次，把峰值缓存从 {gp_pk} 份压到 {fb_pk} 份。'), s3)

    # Step 4: Scaling to 32 slices shrinks bubble to 8.6% while 1F1B stays capped at 4
    s4 = {eid: {'fill': BLUE, 'stroke': BLUE} for eid in fb_fwd_ids}
    s4.update({eid: {'fill': TEAL, 'stroke': TEAL} for eid in fb_bwd_ids})
    s4['fb-pk'] = {'fill': TEAL}
    s4['m32'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Cutting the batch into 32 slices shrinks idle bubble time to {bub32_pct:.1f}%, while alternating still caps stored slices at {fb32} instead of {gp32}.',
                 f'切细到 32 份微批可把空闲气泡缩至 {bub32_pct:.1f}%，而交替调度仍把缓存上限锁在 {fb32} 份而非 {gp32} 份。'), s4)

    # Step 5: Takeaway
    sc.change(bi('More micro-batches shrink assembly-line idle gaps, and alternating forward with backward bounds activation memory to the stage count.',
                 '增加微批份数能缩减装配线的首尾空闲气泡，一前一后交替调度则把激活内存锁在阶段数以内。'),
              {'m32': {'fill': TEAL}, 'bar': {'o': 1}, 'bt': {'o': 1}})

    return sc


dims['schedules-and-bubbles'] = scene_schedules_and_bubbles().write(OUT, 'schedules-and-bubbles')
print(json.dumps(dims))
