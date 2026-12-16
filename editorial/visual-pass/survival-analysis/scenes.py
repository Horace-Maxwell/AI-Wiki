import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('survival-analysis')
kaplan_meier = ns['kaplan_meier']
restricted_mean = ns['restricted_mean']

# Main dataset from article
times = [2, 2, 3, 4, 4, 5]
events = [1, 0, 1, 1, 0, 0]
rows, med = kaplan_meier(times, events)
rmst = restricted_mean(times, events, 5)

# Wrong dataset: treating all censoring as failures
wrong_events = [1] * len(times)
w_rows, w_med = kaplan_meier(times, wrong_events)
w_rmst = restricted_mean(times, wrong_events, 5)


def step_pts(km_rows):
    pts = [(0.0, 1.0)]
    cur = 1.0
    for t, _, _, _, s in km_rows:
        tf, sf = float(t), float(s)
        pts.append((tf, cur))
        pts.append((tf, sf))
        cur = sf
    return pts


OUT = R / 'public' / 'anim' / 'survival-analysis'
dims = {}


def scene_kaplan_meier_steps_and_risk_sets():
    sc = Scene(bi('Drop the curve only when a machine breaks',
                  '只在真正故障时才让存活曲线往下降'), h=308)

    ax = Axes(sc, 'ax', x=46, y=52, w=182, h=136,
              xlim=(0, 5.4), ylim=(0, 1.12),
              xticks=[0, 1, 2, 3, 4, 5], yticks=[0, 0.5, 1],
              xlabel=bi('hour t', '时间 t（小时）'), ylabel=bi('still working', '仍在运转比例'), shown=False)

    # Shaded area under step curve (as stacked rectangles)
    prev_t, prev_s = 0.0, 1.0
    for i, (t, _, _, _, s) in enumerate(rows):
        tf, sf = float(t), float(s)
        x0, x1 = ax.X(prev_t), ax.X(tf)
        y_top, y_bot = ax.Y(prev_s), ax.Y(0)
        sc.rect(f'area-{i}', x0, y_top, x1 - x0, y_bot - y_top,
                fill=TEAL, fill_opacity=0.22, stroke='none', o=0)
        prev_t, prev_s = tf, sf

    # Step curve polyline
    pts = step_pts(rows)
    sc.polyline('km', [(ax.X(x), ax.Y(y)) for x, y in pts], color=BLUE, sw=2.3, o=0)

    # Censor tick marks at t = 2, 4, 5 (where censored > 0)
    c_idx = 0
    for t, _, _, cens, s in rows:
        if cens > 0:
            cx, cy = ax.X(float(t)), ax.Y(float(s))
            sc.line(f'ct-{c_idx}', cx, cy - 5, cx, cy + 5, color=PURPLE, sw=2.2, o=0)
            c_idx += 1

    # Median reference at S = 1/2 hitting t = med (4)
    sc.line('med-h', ax.X(0), ax.Y(0.5), ax.X(float(med)), ax.Y(0.5),
            color=RED, sw=1.5, dash='4 3', o=0)
    sc.line('med-v', ax.X(float(med)), ax.Y(0.5), ax.X(float(med)), ax.Y(0),
            color=RED, sw=1.5, dash='4 3', o=0)
    sc.circle('med-pt', ax.X(float(med)), ax.Y(float(rows[2][4])),
              r=4.6, fill=RED, stroke=WHITE, sw=1.1, o=0)

    # Right summary card
    sc.rect('card', 234, 48, 154, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 68, bi('Watched → survival', '在看台数 → 存活率'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 93, bi(f't=2 ({rows[0][1]} left): {rows[0][4]}', f't=2（{rows[0][1]} 台在看）：{rows[0][4]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 311, 114, bi(f't=3 ({rows[1][1]} left): {rows[1][4]}', f't=3（{rows[1][1]} 台在看）：{rows[1][4]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 311, 135, bi(f't=4 ({rows[2][1]} left): {rows[2][4]}', f't=4（{rows[2][1]} 台在看）：{rows[2][4]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 311, 158, bi(f't=5 stop: {rows[3][4]}', f't=5 停看：{rows[3][4]}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 311, 184, bi(f'halfway {med}, area {rmst}', f'半数点 {med}，面积 {rmst}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Stopped watching trims later counts, not survival',
               '停止观察只减少后续在看台数，不压低当前存活率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Event drops at t=2, 3, 4
    s1 = ax.show(1)
    s1.update({'km': {'o': 1, 'stroke': YELLOW}, 'card': {'o': 1}, 'ch': {'o': 1},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this made-up six-machine test, one failure among those still watched at each break steps survival down to {rows[0][4]}, {rows[1][4]}, and {rows[2][4]}.',
                 f'在这个六台机器虚构测试里，每次故障按当时仍在观察的台数扣减，存活率依次降到 {rows[0][4]}、{rows[1][4]} 和 {rows[2][4]}。'), s1)

    # Step 2: Censor ticks at t=2, 4, 5; t=5 stays flat
    s2 = {'km': {'stroke': BLUE}, 'r1': {'fill': BLUE}, 'r2': {'fill': BLUE}, 'r3': {'fill': BLUE},
          'r4': {'o': 1, 'fill': YELLOW}}
    for j in range(c_idx):
        s2[f'ct-{j}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Purple ticks mark machines still working when watching stops (censored); at hour 5 with no failure, survival stays flat at {rows[3][4]}.',
                 f'紫竖线标出停止观察时仍正常运转的机器（删失）；第 5 小时没有故障，存活率保持 {rows[3][4]} 不变。'), s2)

    # Step 3: Median = 4 and area through 5 = 31/8
    s3 = {'r4': {'fill': PURPLE},
          'med-h': {'o': 1, 'stroke': YELLOW}, 'med-v': {'o': 1, 'stroke': YELLOW},
          'med-pt': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}}
    for j in range(c_idx):
        s3[f'ct-{j}'] = {'stroke': PURPLE}
    for i in range(len(rows)):
        s3[f'area-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Survival first hits 1/2 at median hour {med}, and the shaded area up to hour 5 gives average watched uptime {rmst}.',
                 f'曲线在第 {med} 小时首次降到 1/2（中位时间），截至第 5 小时的阴影面积给出受限平均运转时长 {rmst}。'), s3)

    # Step 4: Takeaway
    s4 = {
        'med-h': {'stroke': RED}, 'med-v': {'stroke': RED}, 'med-pt': {'fill': RED},
        'r5': {'fill': TEAL}, 'bar': {'o': 1}, 'bt': {'o': 1},
    }
    for i in range(len(rows)):
        s4[f'area-{i}'] = {'fill': TEAL}
    sc.change(bi('In this small example, keeping stopped-watch machines in earlier counts avoids mistaking “still running” for a breakdown.',
                 '在这个小例子里，让停止观察的机器在离开前继续计入分母，才不会把“还在转”误当成故障。'), s4)

    return sc


def scene_censoring_as_failure_bias():
    sc = Scene(bi('Mistaking “still running” for a failure',
                  '把“仍在运转”误当成故障会压低曲线'), h=308)

    ax = Axes(sc, 'ax', x=46, y=52, w=182, h=136,
              xlim=(0, 5.4), ylim=(0, 1.12),
              xticks=[0, 1, 2, 3, 4, 5], yticks=[0, 0.5, 1],
              xlabel=bi('hour t', '时间 t（小时）'), ylabel=bi('still working', '仍在运转比例'), shown=False)

    # Reference line S = 1/2
    sc.line('half', ax.X(0), ax.Y(0.5), ax.X(5.2), ax.Y(0.5), color=DIM, sw=1.2, dash='4 3', o=0)

    # True curve
    t_pts = step_pts(rows)
    sc.polyline('km-true', [(ax.X(x), ax.Y(y)) for x, y in t_pts], color=TEAL, sw=2.3, o=0)
    sc.text('lbl-t', ax.X(4.3), ax.Y(0.72), bi('proper', '正确曲线'),
            size=13, color=TEAL, weight=700, o=0)

    # Wrong curve (censoring treated as failures)
    w_pts = step_pts(w_rows)
    sc.polyline('km-wrong', [(ax.X(x), ax.Y(y)) for x, y in w_pts], color=RED, sw=2.3, dash='5 3', o=0)
    sc.text('lbl-w', ax.X(3.35), ax.Y(float(w_rows[2][4])) + 14, bi('as fail', '当故障'),
            size=13, color=RED, weight=700, o=0)

    # Right summary card
    sc.rect('card', 234, 48, 154, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 68, bi('Proper vs biased', '正确处理 vs 误当故障'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 94, bi(f'Proper end: {rows[-1][4]}', f'正确末端：{rows[-1][4]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 311, 114, bi(f'halfway {med}, area {rmst}', f'半数点 {med}，面积 {rmst}'), size=13, color=TEAL, o=0)
    sc.text('r3', 311, 142, bi(f'As-fail end: {w_rows[-1][4]}', f'误算末端：{w_rows[-1][4]}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 311, 162, bi(f'halfway {w_med}, area {w_rmst}', f'半数点 {w_med}，面积 {w_rmst}'), size=13, color=RED, o=0)
    sc.text('r5', 311, 188, bi('Flat end ≠ lasts forever', '末端平直 ≠ 永远不坏'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Counting censoring as failure drops survival to 0',
               '把停止观察当成故障，会让第 5 小时存活率跌到 0'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: True curve ends at 5/12, median 4, area 31/8
    s1 = ax.show(1)
    s1.update({'half': {'o': 1}, 'km-true': {'o': 1, 'stroke': YELLOW}, 'lbl-t': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this six-machine example, handling stopped-watch records properly ends at {rows[3][4]} survival, with halfway time {med} and 5-hour area {rmst}.',
                 f'在这个六台机器例子里，正确处理停止观察记录时末端存活率为 {rows[3][4]}，半数时间 {med}，5 小时内面积 {rmst}。'), s1)

    # Step 2: Treating all censoring as failures collapses curve to 0
    sc.change(bi(f'Counting every stopped-watch machine as broken drags survival down to {w_rows[3][4]} by hour 5, cutting halfway time to {w_med} and area to {w_rmst}.',
                 f'若把停止观察全都算作故障，第 5 小时存活率会跌到 {w_rows[3][4]}，半数时间缩到 {w_med}，面积也降为 {w_rmst}。'), {
        'km-true': {'stroke': TEAL}, 'lbl-t': {'fill': TEAL}, 'r1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'km-wrong': {'o': 1, 'stroke': YELLOW}, 'lbl-w': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Caveat on right-edge plateau
    sc.change(bi(f'Still, ending flat at {rows[3][4]} does not prove machines last forever—and if a curve never drops to 1/2, no halfway time is observed yet.',
                 f'反过来，末端停在 {rows[3][4]} 也不代表机器永远不坏；若曲线没降到 1/2，说明观察期内还没测到半数时间。'), {
        'km-wrong': {'stroke': RED}, 'lbl-w': {'fill': RED}, 'r3': {'fill': RED}, 'r4': {'fill': RED},
        'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, always show how many items remain watched and keep incomplete follow-up separate from real failures.',
                 '在这个小例子里，画存活曲线时要标出仍在观察的台数，把未看完的记录与真实故障严格分开。'), {
        'r5': {'fill': GREY}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('kaplan-meier-steps-and-risk-sets', scene_kaplan_meier_steps_and_risk_sets),
                 ('censoring-as-failure-bias', scene_censoring_as_failure_bias)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
