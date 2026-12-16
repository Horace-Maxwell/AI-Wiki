import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('dynamic-batching')
b_mid = ns['policies'][2][1]['max_bs']          # 32
tau = ns['policies'][4][1]['slo_ms']            # 20.0
b_opt = ns['largest']                           # 48
rng_one = ns['np'].random.default_rng(0)
# Exact noise-free parameters from batch_time_ms: 8.0 + 0.25 * b
t0 = 8.0
c = (tau - t0) / b_opt                          # 0.25
rem_ms = int(round(tau - t0))                   # 12
t_mid = int(round(t0 + c * b_mid))              # 16
thr_1 = int(round(1000.0 / (t0 + c * 1)))       # 121
thr_mid = int(round(1000.0 * b_mid / (t0 + c * b_mid)))  # 2000
thr_opt = int(round(1000.0 * b_opt / (t0 + c * b_opt)))  # 2400

OUT = R / 'public' / 'anim' / 'dynamic-batching'
dims = {}


def scene_sharing_setup_within_budget():
    sc = Scene(bi('Sharing setup time within a latency budget',
                  '在延迟上限内分摊固定开销'), h=212)

    x0 = 92
    px_per_ms = 9.5
    w_setup = t0 * px_per_ms
    x_work = x0 + w_setup
    x_tau = x0 + tau * px_per_ms
    bh = 26
    ys = [50, 102, 154]

    # Column headers above bars
    sc.text('setup-hdr', x0 + w_setup / 2, 26,
            bi(f'{int(t0)} ms setup', f'{int(t0)} 毫秒固定'),
            size=13, color=RED, weight=600, o=0)
    sc.text('tau-hdr', x_tau, 26,
            bi(f'{int(tau)} ms limit', f'{int(tau)} 毫秒上限'),
            size=13, color=GREY, weight=600, o=0)
    sc.line('tau-line', x_tau, 36, x_tau, 192, color=GREY, sw=1.6, dash='4 3', o=0)

    rows = [
        ('1', 1, thr_1, BLUE, f'{thr_1} / s', f'{thr_1} 条/秒'),
        ('32', b_mid, thr_mid, BLUE, f'{thr_mid:,} / s', f'{thr_mid:,} 条/秒'),
        ('48', b_opt, thr_opt, TEAL, f'✓ {thr_opt:,} / s', f'✓ {thr_opt:,} 条/秒'),
    ]
    for (tag, b, _, col, sp_en, sp_zh), y in zip(rows, ys):
        ym = y + bh / 2 + 5
        sc.text(f'lbl-{tag}', x0 - 8, ym,
                bi(f'batch {b}', f'每批 {b} 条'),
                size=13, color=WHITE, anchor='end', weight=600, o=0)
        sc.rect(f'fix-{tag}', x0, y, w_setup, bh, fill=RED, rx=3, o=0)
        w_req = (c * b) * px_per_ms
        init_w = w_req if b == 1 else 0
        sc.rect(f'req-{tag}', x_work, y, init_w, bh, fill=col, rx=3, o=0)
        sc.text(f'spd-{tag}', 386, ym,
                bi(sp_en, sp_zh),
                size=13, color=col, anchor='end', weight=700, o=0)

    # Bracket showing 12 ms remaining budget in step 2
    sc.line('rem-line', x_work + 2, 86, x_tau - 2, 86, color=YELLOW, sw=1.8, o=0)

    # Step 1: Single request (batch 1) dominated by 8 ms setup
    sc.change(bi(f'In this made-up model, every batch pays an {int(t0)} ms setup cost plus {c} ms per request. At batch 1, setup dominates: {thr_1} per second.',
                 f'在这个虚构模型里，每批有 {int(t0)} 毫秒固定开销加每条 {c} 毫秒。每批 1 条时开销全在固定部分，每秒仅 {thr_1} 条。'), {
        'setup-hdr': {'o': 1, 'fill': YELLOW},
        'lbl-1': {'o': 1},
        'fix-1': {'o': 1, 'fill': YELLOW},
        'req-1': {'o': 1, 'fill': BLUE},
        'spd-1': {'o': 1, 'fill': WHITE},
    })

    # Step 2: 20 ms budget leaves 12 ms for requests
    sc.change(bi(f'Set a {int(tau)} ms time budget per batch. After paying the {int(t0)} ms setup once, up to {rem_ms} ms remain for requests.',
                 f'给每批设 {int(tau)} 毫秒的时间上限。付完一次 {int(t0)} 毫秒固定开销后，还剩 {rem_ms} 毫秒可用来处理请求。'), {
        'setup-hdr': {'fill': RED},
        'fix-1': {'fill': RED},
        'tau-hdr': {'o': 1, 'fill': YELLOW},
        'tau-line': {'o': 1, 'stroke': YELLOW},
        'rem-line': {'o': 1},
    })

    # Step 3: Batch 32 shares setup -> 16 ms, 2,000 req/s
    sc.change(bi(f'Grouping {b_mid} arriving requests shares that one setup cost: the batch finishes in {t_mid} ms and reaches {thr_mid:,} requests per second.',
                 f'把到达的 {b_mid} 条请求拼成一批，共享同一次固定开销：耗时 {t_mid} 毫秒，吞吐量升至每秒 {thr_mid:,} 条。'), {
        'tau-hdr': {'fill': GREY},
        'tau-line': {'stroke': GREY},
        'rem-line': {'o': 0},
        'lbl-32': {'o': 1},
        'fix-32': {'o': 1},
        'req-32': {'o': 1, 'width': (c * b_mid) * px_per_ms, 'fill': YELLOW},
        'spd-32': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Batch 48 fills the 20 ms budget -> 2,400 req/s
    sc.change(bi(f'At {b_opt} requests, the batch reaches the {int(tau)} ms limit and {thr_opt:,} per second—the largest noise-free batch within budget.',
                 f'拼到 {b_opt} 条请求时刚好用满 {int(tau)} 毫秒上限，达每秒 {thr_opt:,} 条，是无噪声下不超时的最大批。'), {
        'req-32': {'fill': BLUE},
        'spd-32': {'fill': BLUE},
        'lbl-48': {'o': 1},
        'fix-48': {'o': 1},
        'req-48': {'o': 1, 'width': (c * b_opt) * px_per_ms, 'fill': YELLOW},
        'spd-48': {'o': 1, 'fill': YELLOW},
        'tau-line': {'stroke': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Here, grouping arriving requests shares the fixed setup cost and raises throughput nearly twentyfold within the time budget.',
                 '在这个例子里，把陆续到达的请求拼成一批来分摊固定开销，时间上限内吞吐量提高近二十倍。'), {
        'req-48': {'fill': TEAL},
        'spd-48': {'fill': TEAL},
        'tau-line': {'stroke': GREY},
    })

    return sc


dims['sharing-setup-within-budget'] = scene_sharing_setup_within_budget().write(OUT, 'sharing-setup-within-budget')
print(json.dumps(dims))
