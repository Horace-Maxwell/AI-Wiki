import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('causal-inference')
L = ns['L']
A_obs = ns['A_obs']
Y_obs = ns['Y_obs']
do0 = float(ns['do0'])
do1 = float(ns['do1'])

r_obs0 = round(float(Y_obs[A_obs == 0].mean()), 2)
r_obs1 = round(float(Y_obs[A_obs == 1].mean()), 2)
rd_obs_v = round(float(ns['rd_obs']), 2)

sev0_pct = round(100 * float(L[A_obs == 0].mean()))
sev1_pct = round(100 * float(L[A_obs == 1].mean()))
sev_all_pct = round(100 * float(L.mean()))

r_do0 = round(do0, 2)
r_do1 = round(do1, 2)
ace_v = round(do1 - do0, 2)

OUT = R / 'public' / 'anim' / 'causal-inference'


def scene_seeing_vs_doing():
    sc = Scene(bi('Seeing a drug vs giving it to everyone',
                  '观察谁吃药与给所有人用药'), h=256)

    sc.text('hdr', 200, 22,
            bi('Seeing: observed patient groups', '观察：实际吃药与未吃药的两组人'),
            size=14, color=WHITE, weight=700, o=0)

    ax = Axes(sc, 'ax', x=88, y=58, w=276, h=144,
              xlim=(0, 0.6), ylim=(0, 2),
              xticks=[0, 0.2, 0.4, 0.6], yticks=[],
              xlabel=bi('Death risk', '死亡风险'), shown=False)

    x0 = ax.X(0)

    # Row 1: No drug
    sc.text('lbl0', 80, 92, bi('No drug', '未用药'), size=14, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('bar0', x0, 74, ax.X(r_obs0) - x0, 26, fill=BLUE, rx=4, o=0)
    sc.text('val0', ax.X(r_obs0) + 8, 92, f'{r_obs0:.2f}', size=14, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('sev0', x0 + 8, 118,
            bi(f'{sev0_pct}% severe cases', f'重症占 {sev0_pct}%'),
            size=13, color=GREY, anchor='start', o=0)

    # Row 2: Drug
    sc.text('lbl1', 80, 158, bi('Drug', '用药'), size=14, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('bar1', x0, 140, ax.X(r_obs1) - x0, 26, fill=BLUE, rx=4, o=0)
    sc.text('val1', ax.X(r_obs1) + 8, 158, f'{r_obs1:.2f}', size=14, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('sev1', x0 + 8, 184,
            bi(f'{sev1_pct}% severe cases', f'重症占 {sev1_pct}%'),
            size=13, color=GREY, anchor='start', o=0)

    # Difference arrow above bars
    sc.arrow('diff-arr', ax.X(r_obs0), 56, ax.X(r_obs1), 56, color=RED, sw=2.2, o=0)
    sc.text('diff-lbl', (ax.X(r_obs0) + ax.X(r_obs1)) / 2, 46,
            bi(f'✗ +{rd_obs_v:.2f} higher', f'✗ 高出 +{rd_obs_v:.2f}'),
            size=13, color=RED, weight=700, o=0)

    # Step 1: Observational bars
    s1 = ax.show(1)
    s1.update({
        'hdr': {'o': 1},
        'lbl0': {'o': 1}, 'bar0': {'o': 1}, 'val0': {'o': 1},
        'lbl1': {'o': 1}, 'bar1': {'o': 1, 'fill': YELLOW}, 'val1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this synthetic population, death risk is {r_obs1:.2f} among treated patients versus {r_obs0:.2f} among untreated ones.',
                 f'在这个合成人群中，用药组的死亡风险为 {r_obs1:.2f}，反而高于未用药组的 {r_obs0:.2f}。'), s1)

    # Step 2: Confounding mix (severe cases)
    sc.change(bi(f'Doctors gave the drug mostly to severe cases ({sev1_pct}% vs {sev0_pct}%), creating a misleading +{rd_obs_v:.2f} gap.',
                 f'医生主要把药给了重症病人（占 {sev1_pct}% 对 {sev0_pct}%），造出 +{rd_obs_v:.2f} 的误导差距。'), {
        'bar1': {'fill': RED}, 'val1': {'fill': RED},
        'sev0': {'o': 1, 'fill': YELLOW}, 'sev1': {'o': 1, 'fill': YELLOW},
        'diff-arr': {'o': 1, 'stroke': YELLOW}, 'diff-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Intervene on whole population
    sc.change(bi(f'Now compare the whole population ({sev_all_pct}% severe) under no drug ({r_do0:.2f}) versus everyone getting it ({r_do1:.2f}).',
                 f'改对整个人群（重症占 {sev_all_pct}%）比较：都不用药为 {r_do0:.2f}，都用药降到 {r_do1:.2f}。'), {
        'diff-arr': {'o': 0}, 'diff-lbl': {'o': 0},
        'hdr': {'text': bi('Doing: whole population under each choice', '干预：整个人群在两种选择下的结果'), 'fill': YELLOW},
        'bar0': {'width': ax.X(r_do0) - x0, 'fill': YELLOW},
        'val0': {'x': ax.X(r_do0) + 8, 'text': f'{r_do0:.2f}', 'fill': YELLOW},
        'sev0': {'text': bi(f'{sev_all_pct}% severe cases', f'重症占 {sev_all_pct}%'), 'fill': GREY},
        'bar1': {'width': ax.X(r_do1) - x0, 'fill': YELLOW},
        'val1': {'x': ax.X(r_do1) + 8, 'text': f'{r_do1:.2f}', 'fill': YELLOW},
        'sev1': {'text': bi(f'{sev_all_pct}% severe cases', f'重症占 {sev_all_pct}%'), 'fill': GREY},
    })

    # Step 4: True causal effect arrow
    sc.change(bi(f'With both groups equally sick, the drug\'s true effect appears: death risk drops by {abs(ace_v):.2f}.',
                 f'两组病情构成相同后，药物的真实效应显现：死亡风险降低了 {abs(ace_v):.2f}。'), {
        'hdr': {'fill': WHITE},
        'bar0': {'fill': BLUE}, 'val0': {'fill': BLUE},
        'bar1': {'fill': TEAL}, 'val1': {'fill': TEAL},
        'diff-arr': {'o': 1, 'x1': ax.X(r_do0), 'x2': ax.X(r_do1), 'stroke': YELLOW},
        'diff-lbl': {'o': 1, 'x': (ax.X(r_do0) + ax.X(r_do1)) / 2,
                     'text': bi(f'✓ −{abs(ace_v):.2f} lower', f'✓ 降低 {abs(ace_v):.2f}'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Seeing compares different people who got different care; causal inference asks what changes when we act.',
                 '被动观察比较的是两群不同的人；因果推断问的是动手改变后会发生什么。'), {
        'diff-arr': {'stroke': TEAL},
        'diff-lbl': {'fill': TEAL},
    })

    return sc


dims = {'seeing-vs-doing': scene_seeing_vs_doing().write(OUT, 'seeing-vs-doing')}
print(json.dumps(dims))
