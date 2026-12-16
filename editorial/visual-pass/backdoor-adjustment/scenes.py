import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('backdoor-adjustment')
obs = ns['obs']
adjusted_effect = ns['adjusted_effect']

true_v = round(float(ns['true_ace']), 2)
naive_v = round(float(ns['naive']), 2)
est_c = round(float(adjusted_effect(obs, ['C'])), 2)
est_ac = round(float(adjusted_effect(obs, ['A', 'C'])), 2)
est_acm = round(float(adjusted_effect(obs, ['A', 'C', 'M'])), 2)

OUT = R / 'public' / 'anim' / 'backdoor-adjustment'


def node_box(sc, nid, cx, cy, label, stroke=GREY, o=0):
    sc.rect(f'{nid}-ring', cx - 18, cy - 16, 36, 32, fill='none', stroke=YELLOW, sw=2.0, rx=8, o=0)
    sc.rect(f'{nid}-b', cx - 14, cy - 12, 28, 24, fill='#172136', stroke=stroke, sw=1.6, rx=6, o=o)
    sc.text(f'{nid}-t', cx, cy + 5, label, size=14, color=WHITE, weight=700, o=o)


def scene_backdoor_valid_and_invalid_sets():
    sc = Scene(bi('Which variables to adjust for—and which not',
                  '该调整哪些变量，不该调整哪些'), h=268)

    sc.text('set-lbl', 180, 22,
            bi('Adjusted: none', '调整变量：无'),
            size=13, color=GREY, weight=700, o=0)

    # Core 6-node graph from the article: A(68,34), B(292,34), C(180,74), X(68,122), Y(292,122), M(180,150)
    node_box(sc, 'na', 68, 34, 'A', stroke=PURPLE)
    node_box(sc, 'nb', 292, 34, 'B', stroke=PURPLE)
    node_box(sc, 'nc', 180, 74, 'C', stroke=PURPLE)
    node_box(sc, 'nx', 68, 122, 'X', stroke=BLUE)
    node_box(sc, 'ny', 292, 122, 'Y', stroke=TEAL)
    node_box(sc, 'nm', 180, 150, 'M', stroke=TEAL)

    sc.arrow('ea-x', 68, 48, 68, 107, color=PURPLE, sw=2.0, o=0)
    sc.arrow('eb-y', 292, 48, 292, 107, color=PURPLE, sw=2.0, o=0)
    sc.arrow('ea-c', 84, 40, 163, 68, color=PURPLE, sw=2.0, o=0)
    sc.arrow('eb-c', 276, 40, 197, 68, color=PURPLE, sw=2.0, o=0)
    sc.arrow('ec-x', 163, 81, 84, 114, color=PURPLE, sw=2.0, o=0)
    sc.arrow('ec-y', 197, 81, 276, 114, color=PURPLE, sw=2.0, o=0)

    # Causal forward paths: X -> Y direct and X -> M -> Y indirect
    sc.arrow('ex-y', 84, 122, 275, 122, color=TEAL, sw=2.2, o=0)
    sc.arrow('ex-m', 84, 128, 163, 146, color=TEAL, sw=2.2, o=0)
    sc.arrow('em-y', 197, 146, 276, 128, color=TEAL, sw=2.2, o=0)

    # Bottom estimated effect gauge
    ax = Axes(sc, 'ax', x=44, y=202, w=256, h=20,
              xlim=(0, 0.32), ylim=(0, 1),
              xticks=[0, 0.1, 0.2, 0.3], yticks=[],
              xlabel=bi('Estimated effect of X on Y', 'X 对 Y 的估计效应'), shown=False)

    x0 = ax.X(0)
    sc.rect('ebar', x0, 205, ax.X(naive_v) - x0, 14, fill=RED, rx=3, o=0)
    sc.line('tline', ax.X(true_v), 196, ax.X(true_v), 226, color=TEAL, sw=1.8, dash='3 3', o=0)
    sc.text('tlbl', ax.X(true_v), 189,
            bi(f'true +{true_v:.2f}', f'真值 +{true_v:.2f}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('eval', ax.X(naive_v) + 8, 217,
            f'✗ +{naive_v:.2f}', size=14, color=RED, anchor='start', weight=700, o=0)

    # Step 1: No adjustment -> back-door paths open -> +0.28
    s1 = ax.show(1)
    for n in ('na', 'nb', 'nc', 'nx', 'ny', 'nm'):
        s1[f'{n}-b'] = {'o': 1}
        s1[f'{n}-t'] = {'o': 1}
    for e in ('ea-x', 'eb-y', 'ea-c', 'eb-c', 'ec-x', 'ec-y'):
        s1[e] = {'o': 1, 'stroke': YELLOW}
    for e in ('ex-y', 'ex-m', 'em-y'):
        s1[e] = {'o': 1}
    s1.update({
        'set-lbl': {'o': 1},
        'tline': {'o': 1}, 'tlbl': {'o': 1},
        'ebar': {'o': 1, 'fill': YELLOW},
        'eval': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up graph, with no adjustment, back-door paths into X carry extra association, inflating the estimate to +{naive_v:.2f} (true +{true_v:.2f}).',
                 f'在这个虚构的图里，不做调整时，进入 X 的后门路径混入额外关联，把估计推高到 +{naive_v:.2f}（真值 +{true_v:.2f}）。'), s1)

    # Step 2: Adjust for C alone -> blocks C's fork, opens collider A -> C <- B (+0.21)
    sc.change(bi(f'Adjusting for C alone blocks C\'s fork, but C is a collider between A and B—opening a new path (+{est_c:.2f}).',
                 f'只调整 C 虽挡住 C 的分叉，但 C 是 A 与 B 的碰撞节点，反而打开新路径（+{est_c:.2f}）。'), {
        'set-lbl': {'text': bi('Adjusted: C', '调整变量：C'), 'fill': YELLOW},
        'nc-ring': {'o': 1, 'stroke': YELLOW},
        'ec-x': {'stroke': DIM, 'dash': '3 3'}, 'ec-y': {'stroke': DIM, 'dash': '3 3'},
        'ea-x': {'stroke': YELLOW, 'sw': 2.4}, 'ea-c': {'stroke': YELLOW, 'sw': 2.4},
        'eb-c': {'stroke': YELLOW, 'sw': 2.4}, 'eb-y': {'stroke': YELLOW, 'sw': 2.4},
        'ebar': {'width': ax.X(est_c) - x0, 'fill': YELLOW},
        'eval': {'x': ax.X(est_c) + 8, 'text': f'✗ +{est_c:.2f}', 'fill': YELLOW},
    })

    # Step 3: Adjust for A and C -> blocks all back-door paths -> exact +0.22
    sc.change(bi(f'Adjusting for both A and C blocks every back-door path into X, recovering the true +{est_ac:.2f} causal effect.',
                 f'同时调整 A 和 C 阻断了进入 X 的全部后门路径，准确还原 +{est_ac:.2f} 的因果效应。'), {
        'set-lbl': {'text': bi('Adjusted: A, C', '调整变量：A, C'), 'fill': YELLOW},
        'na-ring': {'o': 1, 'stroke': YELLOW}, 'nc-ring': {'stroke': TEAL},
        'ea-x': {'stroke': DIM, 'dash': '3 3', 'sw': 2.0},
        'ea-c': {'stroke': DIM, 'dash': '3 3', 'sw': 2.0},
        'eb-c': {'stroke': DIM, 'dash': '3 3', 'sw': 2.0},
        'eb-y': {'stroke': PURPLE, 'sw': 2.0},
        'ebar': {'width': ax.X(est_ac) - x0, 'fill': YELLOW},
        'eval': {'x': ax.X(est_ac) + 8, 'text': f'✓ +{est_ac:.2f}', 'fill': YELLOW},
    })

    # Step 4: Also adjust for mediator M -> blocks X -> M -> Y -> drops to +0.10
    sc.change(bi(f'Also adjusting for M—a middle step caused by X—blocks part of X\'s own effect, dropping it to +{est_acm:.2f}.',
                 f'若连 X 引起的中间步骤 M 也一起调整，会挡住部分真实效应，跌至 +{est_acm:.2f}。'), {
        'set-lbl': {'text': bi('Adjusted: A, C, M', '调整变量：A, C, M'), 'fill': YELLOW},
        'na-ring': {'stroke': TEAL},
        'nm-ring': {'o': 1, 'stroke': YELLOW},
        'ex-m': {'stroke': DIM, 'dash': '3 3'}, 'em-y': {'stroke': DIM, 'dash': '3 3'},
        'ebar': {'width': ax.X(est_acm) - x0, 'fill': YELLOW},
        'eval': {'x': ax.X(est_acm) + 8, 'text': f'✗ +{est_acm:.2f}', 'fill': YELLOW},
    })

    # Step 5: Takeaway — drop M, keep valid {A, C} (+0.22)
    sc.change(bi('Drop M and keep A and C: block every back-door path into treatment, and never adjust for what treatment causes.',
                 '去掉 M、保留 A 和 C：阻断所有进入处理的后门路径，且绝不调整处理所引起的变量。'), {
        'set-lbl': {'text': bi('Valid set: A, C', '有效集合：A, C'), 'fill': TEAL},
        'nm-ring': {'o': 0},
        'ex-m': {'stroke': TEAL, 'dash': ''}, 'em-y': {'stroke': TEAL, 'dash': ''},
        'ebar': {'width': ax.X(est_ac) - x0, 'fill': TEAL},
        'eval': {'x': ax.X(est_ac) + 8, 'text': f'✓ +{est_ac:.2f}', 'fill': TEAL},
    })

    return sc


dims = {'backdoor-valid-and-invalid-sets': scene_backdoor_valid_and_invalid_sets().write(OUT, 'backdoor-valid-and-invalid-sets')}
print(json.dumps(dims))
