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

# Step coordinates helper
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
    sc = Scene(bi('Kaplan–Meier curve, risk sets & RMST',
                  'Kaplan–Meier 阶梯曲线、风险集与限制平均'), h=308)

    ax = Axes(sc, 'ax', x=46, y=52, w=184, h=136,
              xlim=(0, 5.4), ylim=(0, 1.12),
              xticks=[0, 1, 2, 3, 4, 5], yticks=[0, 0.5, 1],
              xlabel=bi('time t', '时间 t'), ylabel='S(t)', shown=False)

    # Shaded RMST area under step curve (as stacked rectangles)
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
    sc.rect('card', 236, 48, 152, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('Exact risk-set table', '精确风险集表'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 93, f't=2 (n={rows[0][1]}): {rows[0][4]}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 312, 114, f't=3 (n={rows[1][1]}): {rows[1][4]}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 312, 135, f't=4 (n={rows[2][1]}): {rows[2][4]}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 312, 158, bi(f't=5 cens: {rows[3][4]}', f't=5 删失: {rows[3][4]}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 312, 184, bi(f'Med {med}, RMST {rmst}', f'中位 {med}, 均值 {rmst}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Censoring shrinks later risk sets, not S(t) itself',
               '删失减少后续风险集人数，不让曲线当刻下降'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Event drops at t=2, 3, 4
    s1 = ax.show(1)
    s1.update({'km': {'o': 1, 'stroke': YELLOW}, 'card': {'o': 1}, 'ch': {'o': 1},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'At t = 2, 3, 4, risk sets ({rows[0][1]}, {rows[1][1]}, {rows[2][1]}) each see 1 failure, stepping survival S(t) to {rows[0][4]}, {rows[1][4]}, and {rows[2][4]}.',
                 f'在 t = 2、3、4，风险集人数依次为 {rows[0][1]}、{rows[1][1]}、{rows[2][1]}，各发生 1 次故障，存活率依次降至 {rows[0][4]}、{rows[1][4]}、{rows[2][4]}。'), s1)

    # Step 2: Censor ticks at t=2, 4, 5; t=5 stays flat
    s2 = {'km': {'stroke': BLUE}, 'r1': {'fill': BLUE}, 'r2': {'fill': BLUE}, 'r3': {'fill': BLUE},
          'r4': {'o': 1, 'fill': YELLOW}}
    for j in range(c_idx):
        s2[f'ct-{j}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Censored machines leave after t = 2, 4, and 5 (purple ticks); at censor-only t = 5 (n = {rows[3][1]}), S(t) stays flat at {rows[3][4]}.',
                 f'删失机器在 t = 2、4、5 离开风险集（紫竖线）；仅删失的 t = 5（n = {rows[3][1]}）存活率保持 {rows[3][4]} 不降。'), s2)

    # Step 3: Median = 4 and RMST through 5 = 31/8 (area yellow for this step only)
    s3 = {'r4': {'fill': PURPLE},
          'med-h': {'o': 1, 'stroke': YELLOW}, 'med-v': {'o': 1, 'stroke': YELLOW},
          'med-pt': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}}
    for j in range(c_idx):
        s3[f'ct-{j}'] = {'stroke': PURPLE}
    for i in range(len(rows)):
        s3[f'area-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'The curve first reaches S(t) ≤ 1/2 at median t = {med}, and the shaded area through τ = 5 gives restricted mean {rmst} (no tail extrapolation).',
                 f'曲线在 t = {med} 首次不高于 1/2（估计中位数），截至 τ = 5 的阴影面积给出限制平均 {rmst}（不外推尾部）。'), s3)

    # Step 4: Takeaway (reset area to TEAL and med-pt to RED)
    s4 = {
        'med-h': {'stroke': RED}, 'med-v': {'stroke': RED}, 'med-pt': {'fill': RED},
        'r5': {'fill': TEAL}, 'bar': {'o': 1}, 'bt': {'o': 1},
    }
    for i in range(len(rows)):
        s4[f'area-{i}'] = {'fill': TEAL}
    sc.change(bi('Under independent censoring, Kaplan–Meier keeps censored observations in every risk set up to their follow-up time without turning “still running” into a failure.',
                 '在独立删失假设下，Kaplan–Meier 让删失记录在随访前留在风险集，不把“仍在运转”当成故障。'), s4)

    return sc


def scene_censoring_as_failure_bias():
    sc = Scene(bi('True KM vs treating censoring as failure',
                  '正确 KM 曲线 vs 把删失误作故障'), h=308)

    ax = Axes(sc, 'ax', x=46, y=52, w=184, h=136,
              xlim=(0, 5.4), ylim=(0, 1.12),
              xticks=[0, 1, 2, 3, 4, 5], yticks=[0, 0.5, 1],
              xlabel=bi('time t', '时间 t'), ylabel='S(t)', shown=False)

    # Reference line S = 1/2
    sc.line('half', ax.X(0), ax.Y(0.5), ax.X(5.2), ax.Y(0.5), color=DIM, sw=1.2, dash='4 3', o=0)

    # True KM curve
    t_pts = step_pts(rows)
    sc.polyline('km-true', [(ax.X(x), ax.Y(y)) for x, y in t_pts], color=TEAL, sw=2.3, o=0)
    sc.text('lbl-t', ax.X(4.4), ax.Y(0.72), bi('KM', '正确 KM'),
            size=13, color=TEAL, weight=700, o=0)

    # Wrong curve (censoring treated as failures)
    w_pts = step_pts(w_rows)
    sc.polyline('km-wrong', [(ax.X(x), ax.Y(y)) for x, y in w_pts], color=RED, sw=2.3, dash='5 3', o=0)
    sc.text('lbl-w', ax.X(3.55), ax.Y(float(w_rows[2][4])) + 14, bi('as fail', '当故障'),
            size=13, color=RED, weight=700, o=0)

    # Right summary card
    sc.rect('card', 236, 48, 152, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('True vs biased', '正确 vs 误作故障'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi(f'KM end: {rows[-1][4]}', f'KM 末端: {rows[-1][4]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 312, 114, bi(f'Med {med}, RMST {rmst}', f'中位 {med}, 均值 {rmst}'), size=13, color=TEAL, o=0)
    sc.text('r3', 312, 142, bi(f'Wrong end: {w_rows[-1][4]}', f'误算末端: {w_rows[-1][4]}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 312, 162, bi(f'Med {w_med}, RMST {w_rmst}', f'中位 {w_med}, 均值 {w_rmst}'), size=13, color=RED, o=0)
    sc.text('r5', 312, 188, bi('Plateau ≠ immortal', '平台高于零 ≠ 永不坏'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Censoring as failure drops this curve to 0 at t = 5',
               '把删失当故障，这条曲线在 t = 5 跌到 0'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: True KM curve ends at 5/12, median 4, RMST 31/8
    s1 = ax.show(1)
    s1.update({'half': {'o': 1}, 'km-true': {'o': 1, 'stroke': YELLOW}, 'lbl-t': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Proper Kaplan–Meier steps through {rows[0][4]}, {rows[1][4]}, {rows[2][4]}, ending at {rows[3][4]} (median {med}, RMST {rmst}).',
                 f'正确的 Kaplan–Meier 依次经过 {rows[0][4]}、{rows[1][4]}、{rows[2][4]}，末端停在 {rows[3][4]}（中位数 {med}，限制平均 {rmst}）。'), s1)

    # Step 2: Treating all censoring as failures collapses curve to 2/3, 1/2, 1/6, 0
    sc.change(bi(f'Treating all censored records as failures drops survival to {w_rows[0][4]}, {w_rows[1][4]}, {w_rows[2][4]}, {w_rows[3][4]}, shifting median to {w_med} and RMST to {w_rmst}.',
                 f'若把删失全部当成故障，存活率跌为 {w_rows[0][4]}、{w_rows[1][4]}、{w_rows[2][4]}、{w_rows[3][4]}，中位数移至 {w_med}，限制平均降至 {w_rmst}。'), {
        'km-true': {'stroke': TEAL}, 'lbl-t': {'fill': TEAL}, 'r1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'km-wrong': {'o': 1, 'stroke': YELLOW}, 'lbl-w': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Caveat on right-edge plateau
    sc.change(bi(f'Conversely, a positive plateau ({rows[3][4]}) does not mean machines last forever; if S(t) never reaches 1/2, the median is None.',
                 f'反过来，末端高于零的平台（{rows[3][4]}）也不证明机器永不故障；曲线未达 1/2 时，中位数返回 None。'), {
        'km-wrong': {'stroke': RED}, 'lbl-w': {'fill': RED}, 'r3': {'fill': RED}, 'r4': {'fill': RED},
        'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Always report at-risk counts beside survival curves and keep right-censored follow-up separate from observed events.',
                 '绘制存活曲线时应附带在险人数，并始终把右删失随访与真实故障区分开来。'), {
        'r5': {'fill': GREY}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('kaplan-meier-steps-and-risk-sets', scene_kaplan_meier_steps_and_risk_sets),
                 ('censoring-as-failure-bias', scene_censoring_as_failure_bias)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
