import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('imitation-learning')
res = ns['experiment'](0)

c_bc = res['bc']['cost']
c_exp = res['expert']['cost']
rounds_x = [0, 1, 2, 3, 4, 5, 6]
dag_y = [c_bc] + [r['dagger']['cost'] for r in res['curve']]
c_r1, c_r2, c_r4 = dag_y[1], dag_y[2], dag_y[4]

OUT = R / 'public' / 'anim' / 'imitation-learning'
dims = {}


def scene_dagger_recovery():
    sc = Scene(bi('How DAgger recovers from off-lane drift',
                  'DAgger 如何逐轮降低偏离车道的步数'), h=308)

    ax = Axes(sc, 'ax', x=52, y=46, w=318, h=144,
              xlim=(-0.3, 6.3), ylim=(0, 7.0),
              xticks=[0, 1, 2, 3, 4, 5, 6], yticks=[0, 2, 4, 6],
              xlabel=bi('DAgger round (0 = initial BC)', 'DAgger 轮次（0 = 初始 BC）'),
              ylabel=bi('off-lane steps', '偏离步数'), shown=False)

    # Expert baseline at 1.60
    sc.line('exp-ln', ax.X(-0.2), ax.Y(c_exp), ax.X(6.2), ax.Y(c_exp), color=TEAL, sw=1.8, dash='4 3', o=0)
    sc.text('exp-lbl', ax.X(6.1), ax.Y(c_exp) + 16, bi(f'Expert {c_exp:.2f}', f'专家 {c_exp:.2f}'),
            size=13, color=TEAL, anchor='end', weight=700, o=0)

    # Curve segments revealed progressively
    for i in range(6):
        sc.line(f'seg-{i}', ax.X(rounds_x[i]), ax.Y(dag_y[i]), ax.X(rounds_x[i + 1]), ax.Y(dag_y[i + 1]),
                color=BLUE, sw=2.6, o=0)

    # Points at each round
    for i, (rx, ry) in enumerate(zip(rounds_x, dag_y)):
        sc.circle(f'pt-{i}', ax.X(rx), ax.Y(ry), 4.8, fill=RED if i == 0 else BLUE, o=0)

    # Highlight value label
    sc.text('val-lbl', ax.X(0) + 12, ax.Y(c_bc) - 8, f'{c_bc:.2f}', size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 244, 364, 40, fill='#172136', stroke=YELLOW, sw=1.4, rx=8, o=0)
    sc.text('bt', 200, 244 + 20 + 5,
            bi('Labeling learner-visited states teaches recovery',
               '在学习者访问的状态上补标，才能学会纠偏'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial BC (32 labels, 0 training error, 6.06 off-lane steps vs expert 1.60)
    s1 = ax.show(1)
    s1.update({
        'exp-ln': {'o': 1}, 'exp-lbl': {'o': 1},
        'pt-0': {'o': 1, 'fill': YELLOW}, 'val-lbl': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this 16-step two-lane task (seed 0), initial BC has zero training error yet averages {c_bc:.2f} off-lane steps versus {c_exp:.2f} for the expert.',
                 f'在这个 16 步双车道任务（种子 0）里，初始 BC 训练零错误，却平均偏离 {c_bc:.2f} 步，远高于专家的 {c_exp:.2f} 步。'), s1)

    # Step 2: Rounds 1-2 add mixed trajectories with expert labels -> 4.14 then 3.06
    sc.change(bi(f'In rounds 1 and 2, querying expert labels on visited states drops off-lane steps to {c_r1:.2f}, then {c_r2:.2f}.',
                 f'第 1、2 轮在访问到的状态上向专家补标，偏离步数先降到 {c_r1:.2f}，再降到 {c_r2:.2f}。'), {
        'pt-0': {'fill': RED},
        'seg-0': {'o': 1, 'stroke': YELLOW}, 'seg-1': {'o': 1, 'stroke': YELLOW},
        'pt-1': {'o': 1, 'fill': YELLOW}, 'pt-2': {'o': 1, 'fill': YELLOW},
        'val-lbl': {'x': ax.X(2) + 10, 'y': ax.Y(c_r2) - 10, 'text': f'{c_r2:.2f}', 'fill': YELLOW},
    })

    # Step 3: Rounds 3-6 -> reaches 1.68 by round 4 (near expert 1.60)
    sc.change(bi(f'By round 4, learner trajectories expose recovery states and cut off-lane drift to {c_r4:.2f}, close to the expert’s {c_exp:.2f}.',
                 f'到第 4 轮，学习者轨迹覆盖了更多恢复状态，偏离步数降到 {c_r4:.2f}，已接近专家的 {c_exp:.2f}。'), {
        'seg-0': {'stroke': BLUE}, 'seg-1': {'stroke': BLUE},
        'pt-1': {'fill': BLUE}, 'pt-2': {'fill': BLUE},
        'seg-2': {'o': 1, 'stroke': YELLOW}, 'seg-3': {'o': 1, 'stroke': YELLOW},
        'seg-4': {'o': 1, 'stroke': YELLOW}, 'seg-5': {'o': 1, 'stroke': YELLOW},
        'pt-3': {'o': 1, 'fill': YELLOW}, 'pt-4': {'o': 1, 'fill': YELLOW},
        'pt-5': {'o': 1, 'fill': YELLOW}, 'pt-6': {'o': 1, 'fill': YELLOW},
        'val-lbl': {'x': ax.X(4), 'y': ax.Y(c_r4) - 14, 'anchor': 'middle', 'text': f'{c_r4:.2f}', 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small run, aggregating expert labels on learner-visited states shrinks drift, though every round still pays for expert queries.',
                 '在这个小实验里，把专家标签聚合到学习者访问的状态上可显著减少偏离，但每轮仍需持续查询专家。'), {
        'seg-2': {'stroke': BLUE}, 'seg-3': {'stroke': BLUE},
        'seg-4': {'stroke': BLUE}, 'seg-5': {'stroke': BLUE},
        'pt-3': {'fill': BLUE}, 'pt-4': {'fill': TEAL}, 'pt-5': {'fill': TEAL}, 'pt-6': {'fill': TEAL},
        'val-lbl': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


name = 'dagger-recovery-curve'
dims[name] = scene_dagger_recovery().write(OUT, name)
print(json.dumps(dims))
