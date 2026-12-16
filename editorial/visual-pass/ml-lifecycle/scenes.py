import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ml-lifecycle')
np = ns['np']
run_sim = ns['run']
n_weeks = int(ns['WEEKS'])

accs_nev, _, err_nev, _ = run_sim('never', 0, 0)
accs_13, ret_13, err_13, alarms_13 = run_sim('schedule', 13, 0)
accs_1, ret_1, err_1, _ = run_sim('schedule', 1, 0)
accs_al1, ret_al1, err_al1, alarms_al1 = run_sim('trigger', 0, 0.01)

a0_nev = float(accs_nev[0])
a51_nev = float(accs_nev[-1])
mean_13 = float(accs_13.mean())
mean_1 = float(accs_1.mean())

c_mid = 300
cost_13_300 = int(err_13 + c_mid * ret_13)
cost_1_300 = int(err_1 + c_mid * ret_1)
cost_al1_300 = int(err_al1 + c_mid * ret_al1)

OUT = R / 'public' / 'anim' / 'ml-lifecycle'
dims = {}


def scene_drift_retraining_tradeoff():
    sc = Scene(bi('Models decay; retraining trades off cost',
                  '上线模型会退化，重训需权衡成本'), h=296)

    ax = Axes(sc, 'ax', x=46, y=22, w=220, h=172,
              xlim=(0, 52), ylim=(0.60, 0.90),
              xticks=[0, 13, 26, 39, 52], yticks=[0.6, 0.7, 0.8, 0.9],
              xlabel=bi('week', '周'),
              ylabel=bi('accuracy', '准确率'),
              shown=False)

    wks = list(range(n_weeks))

    # Quarterly retrain vertical guides (after weeks 12, 25, 38 -> weeks 13, 26, 39)
    for j, wk in enumerate(alarms_13):
        sc.line(f'q-{j}', ax.X(wk + 1), ax.Y(0.61), ax.X(wk + 1), ax.Y(0.89),
                color=DIM, sw=1.2, dash='3 3', o=0)

    # Weekly accuracy curves
    sc.polyline('c-nev', ax.pts(wks, accs_nev), color=RED, sw=2.1, o=0)
    sc.polyline('c-1', ax.pts(wks, accs_1), color=BLUE, sw=1.5, o=0)
    sc.polyline('c-13', ax.pts(wks, accs_13), color=TEAL, sw=2.2, o=0)

    # 1-point alarm trigger dots (11 firings)
    for j, wk in enumerate(alarms_al1):
        sc.circle(f'al-{j}', ax.X(wk), ax.Y(float(accs_al1[wk])), 3.4, fill=PURPLE, o=0)

    # Dedicated right-margin readouts (x = 332, clear of the plot)
    sc.text('r-1', 332, 54,
            bi(f'never: {err_nev}', f'不重训: {err_nev}'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r-2', 332, 94,
            bi(f'13 wk: {cost_13_300} ✓', f'13周: {cost_13_300} ✓'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r-3', 332, 134,
            bi(f'1 wk: {cost_1_300}', f'每周: {cost_1_300}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r-4', 332, 174,
            bi(f'−1pt: {ret_al1}x ({cost_al1_300})', f'−1%报警: {ret_al1}次'),
            size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi('Watch live decay and balance errors vs retrains',
               '持续监控线上退化，在减少错误与重训成本间取平衡'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Never retrain -> decay from 0.851 to 0.637
    s1 = ax.show(1)
    s1.update({
        'c-nev': {'o': 1, 'stroke': YELLOW},
        'r-1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this simulated year, left alone after launch, accuracy slides from {a0_nev:.3f} down to {a51_nev:.3f} over {n_weeks} weeks ({err_nev} total errors).',
                 f'模拟的一年里，上线后放任不管，每周准确率在 {n_weeks} 周内从 {a0_nev:.3f} 滑落到 {a51_nev:.3f}（累计错 {err_nev} 次）。'), s1)

    # Step 2: Retrain every 13 weeks (3 retrains)
    s2 = {
        'c-nev': {'stroke': RED},
        'r-1': {'fill': RED},
        'c-13': {'o': 1, 'stroke': YELLOW},
        'r-2': {'o': 1, 'fill': YELLOW,
                'text': bi(f'13 wk: {err_13} err', f'13周: 错 {err_13}')},
    }
    for j in range(len(alarms_13)):
        s2[f'q-{j}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Retraining every 13 weeks ({ret_13} times) bounces accuracy back up, lifting the average to {mean_13:.3f} ({err_13} errors).',
                 f'每 13 周重训一次（共 {ret_13} 次）能把准确率拉回高位，均值升至 {mean_13:.3f}（错 {err_13} 次）。'), s2)

    # Step 3: Weekly retraining vs quarterly cost at C = 300
    s3 = {f'q-{j}': {'stroke': DIM} for j in range(len(alarms_13))}
    s3.update({
        'c-13': {'stroke': TEAL},
        'c-1': {'o': 1, 'stroke': YELLOW},
        'r-2': {'text': bi(f'13 wk: {cost_13_300} ✓', f'13周成本: {cost_13_300} ✓'), 'fill': TEAL},
        'r-3': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Retraining {ret_1} times barely lifts accuracy, so at cost {c_mid} per retrain it totals {cost_1_300} versus {cost_13_300} quarterly.',
                 f'重训 {ret_1} 次提升微弱；若每次重训折合 {c_mid} 个错，总代价达 {cost_1_300}（季度重训仅 {cost_13_300}）。'), s3)

    # Step 4: Tight -1pt alarm trips 11 times on noise
    s4 = {
        'c-1': {'stroke': BLUE, 'o': 0.55},
        'r-3': {'fill': BLUE},
        'r-4': {'o': 1, 'fill': YELLOW},
    }
    for j in range(len(alarms_al1)):
        s4[f'al-{j}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'A tight 1-point drop alarm gets tripped by weekly noise, firing {ret_al1} times without beating the 13-week schedule.',
                 f'跌 1 个百分点就报警的紧阈值易被每周随机波动触发，报警 {ret_al1} 次仍不如 13 周计划。'), s4)

    # Step 5: Takeaway
    s5 = {f'al-{j}': {'fill': PURPLE} for j in range(len(alarms_al1))}
    s5.update({
        'r-4': {'fill': PURPLE},
        'bar': {'o': 1},
        'bt': {'o': 1},
    })
    sc.change(bi('Deployment is not the finish line: watch for drift and retrain when prevented errors outweigh the update cost.',
                 '部署不是终点：要监控数据漂移，并在减少的错误足以抵消更新成本时重新训练。'), s5)

    return sc


dims['drift-retraining-tradeoff'] = scene_drift_retraining_tradeoff().write(OUT, 'drift-retraining-tradeoff')
print(json.dumps(dims))
