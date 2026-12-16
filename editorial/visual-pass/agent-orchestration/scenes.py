import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('agent-orchestration')
DURATION = ns['DURATION']
makespan = ns['makespan']
simulate = ns['simulate']

t_seq = sum(DURATION.values())
t_crit = makespan(DURATION)

r_no, c_no, _ = simulate(20000, 11, 0.8, 0, None)
r_chk, c_chk, _ = simulate(20000, 11, 0.8, 2, 1.0)
r_same, c_same, _ = simulate(20000, 12, 0.8, 2, 1.0, hard='search_c', fallback_p=None)
r_fb, c_fb, _ = simulate(20000, 12, 0.8, 2, 1.0, hard='search_c', fallback_p=0.7)

p_nocheck = round(100 * r_no, 1)
p_check = round(100 * r_chk, 1)
p_same = round(100 * r_same, 1)
p_fb = round(100 * r_fb, 1)
c_check = round(c_chk, 1)
c_same_r = round(c_same, 1)
c_no_i = round(c_no)

OUT = R / 'public' / 'anim' / 'agent-orchestration'
dims = {}


def scene_dag_checks_and_fallback():
    sc = Scene(bi('Parallel paths, retries and fallback workers',
                  '并行关键路径、重试与备用执行者'), h=256)

    # Top half: 6-node report DAG (Plan -> Search A/B/C -> Merge -> Check)
    nodes = [
        ('plan', 16, 62, 68, 32, bi(f'Plan ({DURATION["plan"]})', f'提纲({DURATION["plan"]})')),
        ('sa', 108, 16, 92, 28, bi(f'Search A ({DURATION["search_a"]})', f'搜索A({DURATION["search_a"]})')),
        ('sb', 108, 64, 92, 28, bi(f'Search B ({DURATION["search_b"]})', f'搜索B({DURATION["search_b"]})')),
        ('sc', 108, 112, 92, 28, bi(f'Search C ({DURATION["search_c"]})', f'搜索C({DURATION["search_c"]})')),
        ('mrg', 224, 62, 74, 32, bi(f'Merge ({DURATION["merge"]})', f'合并({DURATION["merge"]})')),
        ('chk', 320, 62, 64, 32, bi(f'Check ({DURATION["check"]})', f'检查({DURATION["check"]})')),
    ]
    for nid, x, y, w, h, label in nodes:
        sc.rect(f'b-{nid}', x, y, w, h, fill='#172136', stroke=DIM, sw=1.5, rx=5, o=0)
        sc.text(f't-{nid}', x + w / 2, y + h / 2 + 5, label, size=13, color=WHITE, weight=600, o=0)

    edges = [
        ('e-pa', 86, 72, 106, 30),
        ('e-pb', 86, 78, 106, 78),
        ('e-pc', 86, 84, 106, 126),
        ('e-am', 202, 30, 222, 72),
        ('e-bm', 202, 78, 222, 78),
        ('e-cm', 202, 126, 222, 84),
        ('e-mk', 300, 78, 318, 78),
    ]
    for eid, x1, y1, x2, y2 in edges:
        sc.arrow(eid, x1, y1, x2, y2, color=DIM, width=1.6, o=0)

    # Bottom half: Live Job Success bar + Calls used readout (transforms in place!)
    bx, bw = 116, 200
    s = bw / 100.0
    sc.text('j-lbl', bx - 8, 192, bi('Job success', '整单成功率'), size=13, color=WHITE, anchor='end', o=0)
    sc.rect('j-bg', bx, 176, bw, 22, fill='#1a2540', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.rect('j-bar', bx, 176, p_nocheck * s, 22, fill=YELLOW, rx=4, o=0)
    sc.text('j-pct', bx + bw + 10, 192, f'{p_nocheck:.1f}%', size=13, color=YELLOW, anchor='start', weight=700, o=0)

    sc.text('c-info', 216, 232,
            bi(f'Average calls per job: {c_no_i}', f'单任务平均调用：{c_no_i} 次'),
            size=13, color=GREY, weight=600, o=0)

    # Step 1: Parallel DAG critical path = 1 + 4 + 2 + 1 = 8 (vs 13 sequential)
    s1 = {}
    for nid, *_ in nodes:
        crit = nid in ('plan', 'sc', 'mrg', 'chk')
        s1[f'b-{nid}'] = {'o': 1, 'stroke': YELLOW if crit else BLUE}
        s1[f't-{nid}'] = {'o': 1, 'fill': YELLOW if crit else WHITE}
    for eid, *_ in edges:
        crit_e = eid in ('e-pc', 'e-cm', 'e-mk')
        s1[eid] = {'o': 1, 'stroke': YELLOW if crit_e else DIM}
    sc.change(bi(f'Running three searches in parallel cuts total time from {t_seq} units to {t_crit}, set by the slowest path through Search C.',
                 f'三项搜索并行运行把总耗时从 {t_seq} 缩至 {t_crit}，取决于经过搜索 C 的最长路径。'), s1)

    # Step 2: Without checks, 6 steps at 80% each compound to 26.6% simulated (26.2% analytic)
    s2 = {'j-lbl': {'o': 1, 'fill': YELLOW}, 'j-bg': {'o': 1},
          'j-bar': {'o': 1, 'width': p_nocheck * s, 'fill': YELLOW},
          'j-pct': {'o': 1, 'fill': YELLOW, 'text': f'{p_nocheck:.1f}%'},
          'c-info': {'o': 1, 'fill': GREY}}
    for nid in ('plan', 'sc', 'mrg', 'chk'):
        s2[f'b-{nid}'] = {'stroke': BLUE}
        s2[f't-{nid}'] = {'fill': WHITE}
    for eid in ('e-pc', 'e-cm', 'e-mk'):
        s2[eid] = {'stroke': DIM}
    sc.change(bi(f'If each of the 6 steps succeeds 80% of the time with no check, the whole job succeeds only {p_nocheck:.1f}% of the time.',
                 f'若 6 个步骤各有 80% 成功率且不加检查，整份任务全部做对的概率仅 {p_nocheck:.1f}%。'), s2)

    # Step 3: Perfect checker + 2 retries surges success bar to 95.3% at 14.9 calls
    sc.change(bi(f'Checking each step and allowing 2 retries lifts job success to {p_check:.1f}%, spending {c_check:.1f} calls instead of {c_no_i}.',
                 f'逐步检查并允许 2 次重试将成功率推高到 {p_check:.1f}%，平均调用从 {c_no_i} 次升至 {c_check:.1f} 次。'), {
        'b-chk': {'stroke': YELLOW}, 't-chk': {'fill': YELLOW},
        'j-bar': {'width': p_check * s, 'fill': YELLOW},
        'j-pct': {'text': f'{p_check:.1f}%', 'fill': YELLOW},
        'c-info': {'fill': YELLOW,
                   'text': bi(f'Average calls per job: {c_check:.1f}', f'单任务平均调用：{c_check:.1f} 次')},
    })

    # Step 4: Correlated failure — Search C always fails for its worker -> 0.0% at 18.4 calls
    sc.change(bi(f'When Search C always fails for its worker, retrying that same worker spends {c_same_r:.1f} calls for {p_same:.0f}% success.',
                 f'一旦搜索 C 的主执行者每次必败，让同一执行者反复重试会白花 {c_same_r:.1f} 次调用，成功率为 {p_same:.0f}%。'), {
        'b-chk': {'stroke': BLUE}, 't-chk': {'fill': WHITE},
        'b-sc': {'stroke': YELLOW},
        't-sc': {'fill': YELLOW, 'text': bi('Search C ✗', '搜索C ✗')},
        'j-bar': {'width': 3, 'fill': RED},
        'j-pct': {'text': f'{p_same:.0f}% ✗', 'fill': YELLOW},
        'c-info': {'fill': YELLOW,
                   'text': bi(f'Average calls per job: {c_same_r:.1f}', f'单任务平均调用：{c_same_r:.1f} 次')},
    })

    # Step 5: Switching final retry to a fallback worker rescues 67.2% without raising call count
    sc.change(bi(f'Routing the final retry to a different fallback worker rescues {p_fb:.1f}% of jobs within the same call budget.',
                 f'把最后一次重试改派给另一名备用执行者，不增加调用预算就能挽回 {p_fb:.1f}% 的任务。'), {
        'b-sc': {'stroke': YELLOW},
        't-sc': {'fill': YELLOW, 'text': bi('Fallback C ✓', '备用C ✓')},
        'j-bar': {'width': p_fb * s, 'fill': YELLOW},
        'j-pct': {'text': f'{p_fb:.1f}% ✓', 'fill': YELLOW},
        'c-info': {'fill': GREY},
    })

    # Step 6: Takeaway
    sc.change(bi('Orchestration controls parallelism, checks and stopping—and a useful retry changes who or how, not just trying again.',
                 '编排掌管并行、检查与停止规则；有效的重试必须换人或换方法，而不是原地重复。'), {
        'j-lbl': {'fill': WHITE},
        'b-sc': {'stroke': TEAL}, 't-sc': {'fill': TEAL},
        'j-bar': {'fill': TEAL}, 'j-pct': {'fill': TEAL},
    })

    return sc


dims['dag-checks-and-fallback'] = scene_dag_checks_and_fallback().write(OUT, 'dag-checks-and-fallback')
print(json.dumps(dims))
