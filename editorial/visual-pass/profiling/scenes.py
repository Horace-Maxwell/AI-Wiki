import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('profiling')
rep = ns['experiment'](ns['events'], ns['queries'])

n_rows = rep['rows']               # 1000
n_queries = rep['queries']         # 120
n_calls = rep['scan_one_calls']    # 120
ans_sum = rep['result_sum']        # 2000
assert rep['results_equal'] is True

scan_checks = n_calls * n_rows     # 120000
idx_steps = n_rows + n_queries     # 1120

OUT = R / 'public' / 'anim' / 'profiling'
dims = {}


def scene_workload_boundaries():
    sc = Scene(bi('Repeated scans and what the timer includes',
                  '重复扫描与计时的边界'), h=252)

    x0 = 96
    w_rows = 180.0
    w_ask = w_rows * (n_queries / n_rows)   # 21.6 px (true scale: 120 vs 1000)
    x_ask = x0 + w_rows + 3.0               # 279.0
    x_end = x_ask + w_ask                   # 300.6

    # Row 1: Repeated scan (grows from 1 pass of 1000 to 120 stacked passes = 120000)
    sc.text('r1-lbl', 86, 58, bi('repeated', '反复扫描'),
            size=13, color=GREY, anchor='end', weight=700, o=0)
    sc.rect('r1-box', x0, 48, w_rows, 14, fill=BLUE, rx=4, o=0)
    # Subtle pass stripes shown when stacked to 120 passes
    for k in range(1, 6):
        yk = 24 + k * (60.0 / 6.0)
        sc.line(f'r1-s{k}', x0 + 3, yk, x0 + w_rows - 3, yk, color=BG, sw=1.0, o=0)
    sc.text('r1-cnt', x0 + w_rows + 10, 59, f'{n_rows}',
            size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Row 2: Build frequency table once (1000) + 120 lookups = 1120, all inside timer
    sc.text('r2-lbl', 86, 142, bi('build+ask', '建表+查询'),
            size=13, color=GREY, anchor='end', weight=700, o=0)
    sc.line('t2-bar', x0, 118, x_end, 118, color=TEAL, sw=2.0, o=0)
    sc.text('t2-lbl', (x0 + x_end) / 2, 110,
            bi(f'timed: {n_rows} build + {n_queries} lookups', f'计时含：{n_rows} 建表 + {n_queries} 查找'),
            size=13, color=TEAL, o=0)
    sc.rect('r2-build', x0, 126, w_rows, 22, fill=PURPLE, rx=3, o=0)
    sc.rect('r2-ask', x_ask, 126, w_ask, 22, fill=TEAL, rx=3, o=0)
    sc.text('r2-cnt', x_end + 9, 142,
            bi(f'✓ {idx_steps}', f'✓ {idx_steps}'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Row 3: Query existing table (1000 build outside timer, only 120 lookups timed)
    sc.text('r3-lbl', 86, 218, bi('ask only', '仅测查询'),
            size=13, color=GREY, anchor='end', weight=700, o=0)
    sc.rect('r3-build', x0, 202, w_rows, 22, fill=DIM, fill_opacity=0.45, rx=3, o=0)
    sc.rect('r3-ask', x_ask, 202, w_ask, 22, fill=TEAL, rx=3, o=0)
    sc.line('t3-sep', x_ask - 1.5, 184, x_ask - 1.5, 232, color=YELLOW, sw=1.5, dash='3 3', o=0)
    sc.line('t3-bar', x0, 194, x_end, 194, color=YELLOW, sw=2.2, o=0)
    sc.text('r3-pre', x0 + w_rows / 2, 193,
            bi('built before timer', '计时前已建好'),
            size=13, color=GREY, o=0)
    sc.text('t3-lbl', x_ask + w_ask / 2, 175,
            bi('timed', '计时区'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('r3-cnt', x_end + 9, 218,
            bi(f'✓ {n_queries}', f'✓ {n_queries}'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Step 1: One query scans 1000 events
    sc.change(bi(
        f'One query scans all {n_rows} events in the archive. A single pass looks small and harmless.',
        f'查一个编号要扫一遍档案里的 {n_rows} 条事件。单看一次扫描，开销很小。'
    ), {
        'r1-lbl': {'o': 1},
        'r1-box': {'o': 1, 'fill': YELLOW},
        'r1-cnt': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Profiler reveals 120 calls -> 120 x 1000 = 120000 checks
    s2 = {
        'r1-box': {'y': 24, 'height': 60, 'fill': YELLOW},
        'r1-cnt': {'text': bi(f'✕ {n_calls}×{n_rows}', f'✕ {n_calls}×{n_rows}'), 'fill': YELLOW},
    }
    for k in range(1, 6):
        s2[f'r1-s{k}'] = {'o': 1}
    sc.change(bi(
        f'The profiler counts {n_calls} calls for {n_queries} queries: scanning repeats into {scan_checks} checks for count sum {ans_sum}.',
        f'剖析器发现 {n_queries} 次查询触发了 {n_calls} 次扫描，累计检查 {scan_checks} 次事件，计数总和为 {ans_sum}。'
    ), s2)

    # Step 3: Build frequency table once (1000) + 120 lookups = 1120 steps
    sc.change(bi(
        f'Building a count table reads the {n_rows} events once, then answers {n_queries} lookups: {idx_steps} steps of work (counted, not timed), same {ans_sum}.',
        f'改建频数表只需读一遍 {n_rows} 条事件，再做 {n_queries} 次查找，共 {idx_steps} 步工作量（数出来的，不是计时），结果同为 {ans_sum}。'
    ), {
        'r1-box': {'fill': RED}, 'r1-cnt': {'fill': RED},
        'r2-lbl': {'o': 1},
        't2-bar': {'o': 1, 'stroke': YELLOW},
        't2-lbl': {'o': 1, 'fill': YELLOW},
        'r2-build': {'o': 1, 'fill': YELLOW},
        'r2-ask': {'o': 1, 'fill': YELLOW},
        'r2-cnt': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Existing index moves the 1000-step setup outside the stopwatch
    sc.change(bi(
        f'If the table already exists before timing starts, the timer shrinks to just {n_queries} lookups and omits {n_rows} setup steps.',
        f'若频数表在计时前就已建好，计时范围会缩到仅剩 {n_queries} 次查找，不含前面建表的 {n_rows} 步。'
    ), {
        't2-bar': {'stroke': TEAL}, 't2-lbl': {'fill': TEAL},
        'r2-build': {'fill': PURPLE}, 'r2-ask': {'fill': TEAL}, 'r2-cnt': {'fill': TEAL},
        'r3-lbl': {'o': 1}, 'r3-build': {'o': 1},
        'r3-ask': {'o': 1, 'fill': YELLOW},
        't3-sep': {'o': 1, 'stroke': YELLOW},
        't3-bar': {'o': 1, 'x1': x_ask, 'x2': x_end, 'stroke': YELLOW},
        'r3-pre': {'o': 1},
        't3-lbl': {'o': 1, 'fill': YELLOW},
        'r3-cnt': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(
        'Check that every method gives the same answer first, then state clearly whether your timer includes or excludes setup work.',
        '优化前先核对答案一致，报告速度时也必须说清计时范围里是否包含准备成本。'
    ), {
        'r3-ask': {'fill': TEAL},
        't3-sep': {'stroke': TEAL},
        't3-bar': {'stroke': TEAL},
        't3-lbl': {'fill': TEAL},
        'r3-cnt': {'fill': TEAL},
    })

    return sc


dims['workload-boundaries'] = scene_workload_boundaries().write(OUT, 'workload-boundaries')
print(json.dumps(dims))
