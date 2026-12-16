import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('temporal-planning')
Task = ns['Task']
solve = ns['solve']
tasks = [Task('A', 3, 'machine'), Task('inspect-A', 2, 'bench', ('A',)), Task('B', 4, 'machine')]
caps = {'machine': 1, 'bench': 1}

opt_makespan, opt_starts = solve(tasks, 9, caps)
assert opt_makespan == 7
assert opt_starts == {'A': 0, 'inspect-A': 3, 'B': 3}
assert solve(tasks, 6, caps) is None

d_a = tasks[0].duration
d_ins = tasks[1].duration
d_b = tasks[2].duration
serial_total = d_a + d_ins + d_b
assert serial_total == 9
machine_lb = d_a + d_b
assert machine_lb == opt_makespan == 7

OUT = R / 'public' / 'anim' / 'temporal-planning'
dims = {}


def scene_overlapping_schedule():
    sc = Scene(bi('Overlapping tasks on separate resources',
                  '不同资源并行缩短总工期'), h=242)

    ax = Axes(sc, 'ax', x=92, y=46, w=288, h=136,
              xlim=(0, 9), ylim=(0, 2),
              xticks=[0, 3, 6, 9], yticks=[0, 1, 2],
              xlabel=bi('time', '时间'), shown=False)
    # Hide numeric y-ticks by keeping only x-axis & custom lane labels
    x_ids = ['ax-x', 'ax-xt0', 'ax-xt1', 'ax-xt2', 'ax-xt3', 'ax-xl']

    # Two horizontal lane tracks
    sc.rect('lane-m', 92, 60, 288, 44, fill='#141d30', stroke=DIM, sw=1.1, rx=5, o=0)
    sc.rect('lane-b', 92, 122, 288, 44, fill='#141d30', stroke=DIM, sw=1.1, rx=5, o=0)
    sc.text('lbl-m', 82, 60 + 22 + 5, bi('machine', '机器'), size=13, color=GREY, anchor='end', weight=600, o=0)
    sc.text('lbl-b', 82, 122 + 22 + 5, bi('bench', '工作台'), size=13, color=GREY, anchor='end', weight=600, o=0)

    # Task A: [0, 3) on machine
    xa0, xa1 = ax.X(0), ax.X(d_a)
    sc.rect('bar-a', xa0, 64, xa1 - xa0, 36, fill='#182b49', stroke=BLUE, sw=1.6, rx=5, o=0)
    sc.text('txt-a', (xa0 + xa1) / 2, 64 + 18 + 5, bi(f'A ({d_a})', f'加工 A ({d_a})'),
            size=13, color=BLUE, weight=700, o=0)

    # Inspect A: [3, 5) on bench
    xi0, xi1 = ax.X(d_a), ax.X(d_a + d_ins)
    sc.rect('bar-i', xi0, 126, xi1 - xi0, 36, fill='#182b49', stroke=PURPLE, sw=1.6, rx=5, o=0)
    sc.text('txt-i', (xi0 + xi1) / 2, 126 + 18 + 5, bi('check A', '检查 A'),
            size=13, color=PURPLE, weight=700, o=0)

    # Task B: starts serial [5, 9) on machine, then slides to [3, 7)
    xb_ser0, xb_ser1 = ax.X(d_a + d_ins), ax.X(serial_total)
    xb_opt0, xb_opt1 = ax.X(opt_starts['B']), ax.X(opt_starts['B'] + d_b)
    sc.rect('bar-b', xb_ser0, 64, xb_ser1 - xb_ser0, 36, fill='#182b49', stroke=TEAL, sw=1.6, rx=5, o=0)
    sc.text('txt-b', (xb_ser0 + xb_ser1) / 2, 64 + 18 + 5, bi(f'B ({d_b})', f'加工 B ({d_b})'),
            size=13, color=TEAL, weight=700, o=0)

    # Finish time vertical line & label above lanes
    sc.line('fin-line', ax.X(serial_total), 44, ax.X(serial_total), 182, stroke=RED, width=1.8, dash='4 3', o=0)
    sc.text('fin-txt', ax.X(serial_total) - 4, 34,
            bi(f'finish = {serial_total}', f'完工 = {serial_total}'),
            size=13, color=RED, anchor='end', weight=700, o=0)

    # Step 1: Task A on the machine for [0, 3)
    s1 = {k: {'o': 1} for k in x_ids}
    s1.update({
        'lane-m': {'o': 1}, 'lane-b': {'o': 1},
        'lbl-m': {'o': 1}, 'lbl-b': {'o': 1},
        'bar-a': {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'},
        'txt-a': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Workpiece A uses the single machine from time 0 to {d_a}.',
                 f'工件 A 从时刻 0 到 {d_a} 占用唯一的一台机器。'), s1)

    # Step 2: Inspection of A follows A on the separate bench [3, 5)
    sc.change(bi(f'Inspecting A takes {d_ins} units on a separate bench and must wait until A finishes at {d_a}.',
                 f'检查 A 在独立工作台上耗时 {d_ins}，必须等 A 在时刻 {d_a} 完工后开始。'), {
        'bar-a': {'stroke': BLUE, 'fill': '#182b49'}, 'txt-a': {'fill': BLUE},
        'bar-i': {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'},
        'txt-i': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Doing B strictly after inspection finishes at 9
    sc.change(bi(f'Running B ({d_b} units) after inspection finishes every task one by one at time {serial_total}.',
                 f'若等检查结束再加工 B（耗时 {d_b}），所有工序串行会在时刻 {serial_total} 完工。'), {
        'bar-i': {'stroke': PURPLE, 'fill': '#231b36'}, 'txt-i': {'fill': PURPLE},
        'bar-b': {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'},
        'txt-b': {'o': 1, 'fill': YELLOW},
        'fin-line': {'o': 1, 'stroke': YELLOW},
        'fin-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Slide B left to [3, 7) overlapping bench inspection!
    sc.change(bi(f'Because inspection uses the bench, B can take over the machine at {d_a}, cutting finish time to {opt_makespan}.',
                 f'检查占用的是工作台，因此 B 可在时刻 {d_a} 接手机器并行执行，把完工时间缩至 {opt_makespan}。'), {
        'bar-b': {'x': xb_opt0, 'stroke': YELLOW, 'fill': '#2b2818'},
        'txt-b': {'x': (xb_opt0 + xb_opt1) / 2, 'fill': YELLOW},
        'fin-line': {'x1': ax.X(opt_makespan), 'x2': ax.X(opt_makespan), 'stroke': YELLOW},
        'fin-txt': {'x': ax.X(opt_makespan), 'anchor': 'middle', 'fill': YELLOW,
                    'text': bi(f'finish = {opt_makespan}', f'完工 = {opt_makespan}')},
    })

    # Step 5: Takeaway — 3 + 4 = 7 proves optimality
    sc.change(bi(f'The single machine needs {d_a} + {d_b} = {machine_lb} units in total, so finishing at {opt_makespan} is provably optimal.',
                 f'单台机器总共必须工作 {d_a} + {d_b} = {machine_lb} 个单位，因此时刻 {opt_makespan} 已是理论最早完工时间。'), {
        'bar-b': {'stroke': TEAL, 'fill': '#142c2e'},
        'txt-b': {'fill': TEAL},
        'fin-line': {'stroke': TEAL},
        'fin-txt': {'fill': TEAL},
    })

    return sc


dims['overlapping-schedule'] = scene_overlapping_schedule().write(OUT, 'overlapping-schedule')
print(json.dumps(dims))
