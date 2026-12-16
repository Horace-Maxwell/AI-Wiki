import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('confounding')
L, A, Y = ns['L'], ns['A'], ns['Y']

y_a0 = round(float(Y[A == 0].mean()), 2)
y_a1 = round(float(Y[A == 1].mean()), 2)
naive_v = round(float(ns['naive']), 2)

hr_a0 = round(100 * float(L[A == 0].mean()))
hr_a1 = round(100 * float(L[A == 1].mean()))

y_l0_a0 = round(float(Y[(L == 0) & (A == 0)].mean()), 2)
y_l0_a1 = round(float(Y[(L == 0) & (A == 1)].mean()), 2)
y_l1_a0 = round(float(Y[(L == 1) & (A == 0)].mean()), 2)
y_l1_a1 = round(float(Y[(L == 1) & (A == 1)].mean()), 2)

d_l0 = round(float(ns['strata'][0]), 2)
d_l1 = round(float(ns['strata'][1]), 2)
adj_v = round(float(ns['adjusted']), 2)
bias_v = round(naive_v - adj_v, 2)

OUT = R / 'public' / 'anim' / 'confounding'


def scene_confounding_stratification():
    sc = Scene(bi('How a shared cause inflates a comparison',
                  '共同原因如何夸大两组差距'), h=264)

    # Top-right compact legend
    sc.rect('leg0-b', 206, 8, 12, 12, fill='#273a5e', stroke=BLUE, sw=1.4, rx=2, o=0)
    sc.text('leg0-t', 223, 19, bi('Untreated', '未用药'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('leg1-b', 298, 8, 12, 12, fill=TEAL, rx=2, o=0)
    sc.text('leg1-t', 315, 19, bi('Treated', '用药'), size=13, color=TEAL, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=52, y=30, w=322, h=170,
              xlim=(0, 3), ylim=(0, 0.8),
              xticks=[], yticks=[0, 0.2, 0.4, 0.6, 0.8],
              ylabel=bi('Outcome rate', '结果发生率'), shown=False)

    y0 = ax.Y(0)

    # Pair 1: Mixed
    sc.rect('m-b0', 70, ax.Y(y_a0), 30, y0 - ax.Y(y_a0), fill='#273a5e', stroke=BLUE, sw=1.4, rx=3, o=0)
    sc.rect('m-b1', 106, ax.Y(y_a1), 30, y0 - ax.Y(y_a1), fill=RED, rx=3, o=0)
    sc.text('m-gap', 103, 38, f'✗ +{naive_v:.2f}', size=13, color=RED, weight=700, o=0)
    sc.text('m-s0', 85, ax.Y(y_a0) - 8, f'{hr_a0}%', size=13, color=GREY, weight=600, o=0)
    sc.text('m-s1', 121, ax.Y(y_a1) - 8, f'{hr_a1}%', size=13, color=GREY, weight=600, o=0)
    sc.text('m-lbl', 103, 222, bi('Mixed', '合并比较'), size=13, color=WHITE, weight=600, o=0)

    # Pair 2: Low risk (L = 0)
    sc.rect('l-b0', 180, ax.Y(y_l0_a0), 30, y0 - ax.Y(y_l0_a0), fill='#273a5e', stroke=BLUE, sw=1.4, rx=3, o=0)
    sc.rect('l-b1', 216, ax.Y(y_l0_a1), 30, y0 - ax.Y(y_l0_a1), fill=TEAL, rx=3, o=0)
    sc.text('l-gap', 213, ax.Y(y_l0_a1) - 10, f'✓ +{d_l0:.2f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('l-lbl', 213, 222, bi('Low risk', '低风险组'), size=13, color=WHITE, weight=600, o=0)

    # Pair 3: High risk (L = 1)
    sc.rect('h-b0', 290, ax.Y(y_l1_a0), 30, y0 - ax.Y(y_l1_a0), fill='#273a5e', stroke=BLUE, sw=1.4, rx=3, o=0)
    sc.rect('h-b1', 326, ax.Y(y_l1_a1), 30, y0 - ax.Y(y_l1_a1), fill=TEAL, rx=3, o=0)
    sc.text('h-gap', 323, ax.Y(y_l1_a1) - 10, f'✓ +{d_l1:.2f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('h-lbl', 323, 222, bi('High risk', '高风险组'), size=13, color=WHITE, weight=600, o=0)

    # Bottom adjusted summary
    sc.text('adj-lbl', 268, 248,
            bi(f'Adjusted average: ✓ +{adj_v:.2f}', f'分组加权平均：✓ +{adj_v:.2f}'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Naive mixed comparison
    s1 = ax.show(1)
    s1.update({
        'leg0-b': {'o': 1}, 'leg0-t': {'o': 1},
        'leg1-b': {'o': 1}, 'leg1-t': {'o': 1},
        'm-b0': {'o': 1}, 'm-b1': {'o': 1, 'fill': YELLOW},
        'm-gap': {'o': 1, 'fill': YELLOW}, 'm-lbl': {'o': 1},
    })
    sc.change(bi(f'In this synthetic study, comparing all treated ({y_a1:.2f}) with all untreated ({y_a0:.2f}) gives a +{naive_v:.2f} gap.',
                 f'在这项合成研究中，直接比较全部用药组（{y_a1:.2f}）与未用药组（{y_a0:.2f}），差距达 +{naive_v:.2f}。'), s1)

    # Step 2: Reveal high-risk share imbalance (80% vs 20%)
    sc.change(bi(f'A risk factor drives both: {hr_a1}% of treated people carry it versus {hr_a0}% of untreated people, inflating the gap.',
                 f'风险因素同时影响两者：用药组中占 {hr_a1}%，未用药组仅占 {hr_a0}%，夸大了差距。'), {
        'm-b1': {'fill': RED}, 'm-gap': {'fill': RED},
        'm-s0': {'o': 1, 'fill': YELLOW}, 'm-s1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Split into Low-risk and High-risk groups
    sc.change(bi(f'Split by that risk factor to compare like with like: inside both groups, treatment adds only +{d_l0:.2f}.',
                 f'按风险因素分组做同类比较：在两组内部，用药带来的真实提升都只有 +{d_l0:.2f}。'), {
        'm-s0': {'fill': GREY}, 'm-s1': {'fill': GREY},
        'l-b0': {'o': 1}, 'l-b1': {'o': 1, 'fill': YELLOW},
        'l-gap': {'o': 1, 'fill': YELLOW}, 'l-lbl': {'o': 1},
        'h-b0': {'o': 1}, 'h-b1': {'o': 1, 'fill': YELLOW},
        'h-gap': {'o': 1, 'fill': YELLOW}, 'h-lbl': {'o': 1},
    })

    # Step 4: Population-weighted average
    sc.change(bi(f'Averaging the two group differences by population share gives +{adj_v:.2f}, removing +{bias_v:.2f} of bias.',
                 f'按总体比例对两组差值求平均得到 +{adj_v:.2f}，消除了 +{bias_v:.2f} 的混杂偏差。'), {
        'l-b1': {'fill': TEAL}, 'l-gap': {'fill': TEAL},
        'h-b1': {'fill': TEAL}, 'h-gap': {'fill': TEAL},
        'adj-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('When a shared cause mixes into who gets treated, compare within groups—more raw data will not fix the bias.',
                 '当共同原因混入分组时，要在相同背景的组内比较；只靠扩大样本消除不了这种偏差。'), {
        'adj-lbl': {'fill': TEAL},
    })

    return sc


dims = {'confounding-stratification': scene_confounding_stratification().write(OUT, 'confounding-stratification')}
print(json.dumps(dims))
