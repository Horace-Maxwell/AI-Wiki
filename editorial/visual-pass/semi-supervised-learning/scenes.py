import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('semi-supervised-learning')
propagate = ns['propagate']
chain = ns['chain']

labels = {0: 0, 4: 1}
hidden = [0, 0, 1]

f_unit, done_unit, steps_unit, res_unit = propagate(chain(), labels)
pred_unit = [int(v > 0.5) for v in f_unit[1:4]]
err_unit = sum(a != b for a, b in zip(pred_unit, hidden))

f_short, done_short, steps_short, res_short = propagate(chain(10), labels)
pred_short = [int(v > 0.5) for v in f_short[1:4]]
err_short = sum(a != b for a, b in zip(pred_short, hidden))

baseline = [labels[min(labels, key=lambda j: (abs(i - j), j))] for i in (1, 2, 3)]
err_base = sum(a != b for a, b in zip(baseline, hidden))

unit_exact = [F(v).limit_denominator(100) for v in f_unit]
short_exact = [F(v).limit_denominator(100) for v in f_short]
assert all(abs(float(ex) - v) < 1e-9 for ex, v in zip(unit_exact, f_unit))
assert all(abs(float(ex) - v) < 1e-9 for ex, v in zip(short_exact, f_short))

OUT = R / 'public' / 'anim' / 'semi-supervised-learning'
dims = {}


def scene_chain_vs_misleading_shortcut():
    sc = Scene(bi('Five-node chain vs a misleading shortcut',
                  '五节点链条与误导性捷径的得分对比'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=132,
              xlim=(-0.35, 4.35), ylim=(-0.05, 1.15),
              xticks=[0, 1, 2, 3, 4], yticks=[0.0, 0.5, 1.0],
              xlabel=bi('node i', '节点 i'),
              ylabel=bi('score fᵢ', '得分 fᵢ'), shown=False)

    # Legend above plot
    sc.line('lgU', 60, 24, 80, 24, color=TEAL, sw=2.2, o=0)
    sc.text('lgUt', 86, 28, bi('even chain', '等权链条'), size=13, color=TEAL, anchor='start', o=0)
    sc.line('lgS', 186, 24, 206, 24, color=RED, sw=2.2, o=0)
    sc.text('lgSt', 212, 28, bi('0–3 shortcut (w=10)', '0–3 捷径 (w=10)'), size=13, color=RED, anchor='start', o=0)

    # Threshold line at 1/2
    y_thr = ax.Y(0.5)
    sc.line('thr', ax.X(-0.2), y_thr, ax.X(4.2), y_thr, color=YELLOW, sw=1.4, dash='4 3', o=0)
    sc.text('thr-l', ax.X(0.05), y_thr - 7, bi('cutoff 1/2', '分界线 1/2'),
            size=13, color=YELLOW, anchor='start', o=0)

    # Clamped endpoints
    sc.circle('ep-0', ax.X(0), ax.Y(0.0), r=5.0, fill=BLUE, stroke=BLUE, o=0)
    sc.circle('ep-4', ax.X(4), ax.Y(1.0), r=5.0, fill=BLUE, stroke=BLUE, o=0)

    # Unit chain polyline & interior points
    pts_u = [(ax.X(i), ax.Y(f_unit[i])) for i in range(5)]
    sc.polyline('poly-u', pts_u, color=TEAL, sw=2.2, o=0)
    for i in (1, 2, 3):
        sc.circle(f'pu-{i}', ax.X(i), ax.Y(f_unit[i]), r=4.4, fill=TEAL, stroke=TEAL, o=0)

    # Label node 3 on unit chain cleanly above-left of point (3, 3/4)
    sc.text('lu-3', ax.X(2.55), ax.Y(0.95), f'{unit_exact[3]}', size=13, color=TEAL, weight=700, o=0)
    sc.line('lu-3-ln', ax.X(2.68), ax.Y(0.89), ax.X(2.94), ax.Y(0.78), color=TEAL, sw=1.0, o=0)

    # Shortcut polyline & interior points
    pts_s = [(ax.X(i), ax.Y(f_short[i])) for i in range(5)]
    sc.polyline('poly-s', pts_s, color=RED, sw=2.2, o=0)
    for i in (1, 2, 3):
        sc.circle(f'ps-{i}', ax.X(i), ax.Y(f_short[i]), r=4.4, fill=RED, stroke=RED, o=0)

    # Label node 3 on shortcut cleanly above the low curve at x=2.65, y=0.30 with leader line
    sc.text('ls-3', ax.X(2.35), ax.Y(0.30), f'{short_exact[3]}', size=13, color=RED, weight=700, o=0)
    sc.line('ls-3-ln', ax.X(2.56), ax.Y(0.25), ax.X(2.94), ax.Y(f_short[3] + 0.03), color=RED, sw=1.0, o=0)

    # Vertical drop arrow at node 3
    sc.line('drop-3', ax.X(3), ax.Y(f_unit[3]) + 6, ax.X(3), ax.Y(f_short[3]) - 6,
            color=YELLOW, sw=1.6, dash='3 2', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'Shortcut pulls node 3: {unit_exact[3]} → {short_exact[3]} ({err_short} error)',
               f'捷径把节点 3 从 {unit_exact[3]} 拉低到 {short_exact[3]}（错 {err_short} 个）'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi(f'Nearest labeled end makes {err_base} errors here',
               f'直接按最近已知端点判别在此例犯 {err_base} 次错'),
            size=13, color=GREY, o=0)

    # Step 1: Clamped endpoints + threshold
    s1 = ax.show(1)
    s1.update({'ep-0': {'o': 1, 'stroke': YELLOW}, 'ep-4': {'o': 1, 'stroke': YELLOW},
               'thr': {'o': 1}, 'thr-l': {'o': 1}})
    sc.change(bi('In our chain of five nodes, only the two ends are labeled: left end 0, right end 1; scores above 1/2 predict class 1.',
                 '在我们的五节点链条上，只有两端已知类别：左端为 0、右端为 1；得分超过 1/2 判为类别 1。'), s1)

    # Step 2: Unit chain
    s2 = {'ep-0': {'stroke': BLUE}, 'ep-4': {'stroke': BLUE},
          'lgU': {'o': 1}, 'lgUt': {'o': 1},
          'poly-u': {'o': 1}, 'lu-3': {'o': 1}, 'lu-3-ln': {'o': 1}}
    for i in (1, 2, 3):
        s2[f'pu-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Averaging neighbors along the even chain gives middle scores 1/4, 1/2, and 3/4, matching every hidden true label ({err_unit} errors).',
                 f'沿等权链条反复取邻居平均后，中间三点得分为 1/4、1/2、3/4，隐藏真标签全部猜对（{err_unit} 错）。'), s2)

    # Step 3: Add weight-10 shortcut
    s3 = {'lgS': {'o': 1}, 'lgSt': {'o': 1}, 'poly-s': {'o': 1},
          'ls-3': {'o': 1}, 'ls-3-ln': {'o': 1}}
    for i in (1, 2, 3):
        s3[f'pu-{i}'] = {'stroke': TEAL}
        s3[f'ps-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Adding a strong weight-10 shortcut from node 0 to node 3 drags all three middle scores below the 1/2 cutoff.',
                 '在节点 0 与节点 3 之间加上权重 10 的强捷径后，中间三点的得分全被拉到 1/2 分界线以下。'), s3)

    # Step 4: Highlight node 3 drop
    sc.change(bi(f'Node 3 drops from {unit_exact[3]} down to {short_exact[3]}, flipping its prediction to the wrong class ({err_short} error).',
                 f'节点 3 的得分从 {unit_exact[3]} 跌到 {short_exact[3]}，预测结果翻到错误类别（犯 {err_short} 次错）。'), {
        'ps-1': {'stroke': RED}, 'ps-2': {'stroke': RED},
        'ps-3': {'stroke': YELLOW}, 'pu-3': {'stroke': YELLOW},
        'drop-3': {'o': 1},
    })

    # Step 5: Takeaway
    sc.change(bi(f'Extra graph links hurt when they connect unlike items; picking the nearest labeled end makes {err_base} errors in this example.',
                 f'把不同类别连在一起的边反而帮倒忙；本例直接按最近已知端点判别犯 {err_base} 次错。'), {
        'ps-3': {'stroke': RED}, 'pu-3': {'stroke': TEAL},
        'drop-3': {'o': 0.55},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_convergence_vs_classification_quality():
    sc = Scene(bi('Settling smoothly does not mean right labels',
                  '迭代平稳收敛，不代表分类结果正确'), h=308)

    # Three structured horizontal comparison cards
    rows = [
        ('r0', 48, TEAL,
         bi('Even chain', '等权链条'),
         bi(f'{steps_unit} rounds · gap {res_unit:g}', f'{steps_unit} 轮收敛 · 步差 {res_unit:g}'),
         bi(f'{err_unit} errors  {pred_unit}', f'{err_unit} 错  {pred_unit}')),
        ('r1', 106, RED,
         bi('0–3 shortcut (w=10)', '误导捷径 (w=10)'),
         bi(f'{steps_short} rounds · gap {res_short:.3g}', f'{steps_short} 轮收敛 · 步差 {res_short:.3g}'),
         bi(f'{err_short} error  {pred_short}', f'{err_short} 错  {pred_short}')),
        ('r2', 164, BLUE,
         bi('Nearest labeled end', '最近已知端点'),
         bi('positions 0..4, tie → 0', '按位置 0..4，平局判 0'),
         bi(f'{err_base} errors  {baseline}', f'{err_base} 错  {baseline}')),
    ]

    for key, y0, col, title, sub, stat in rows:
        sc.rect(f'{key}-box', 18, y0, 364, 48, fill='#131c2e', stroke=col, sw=1.4, rx=7, o=0)
        sc.text(f'{key}-t', 32, y0 + 20, title, size=13, color=col, weight=700, anchor='start', o=0)
        sc.text(f'{key}-s', 32, y0 + 39, sub, size=13, color=GREY, anchor='start', o=0)
        sc.text(f'{key}-v', 368, y0 + 29, stat, size=13, color=col, weight=700, anchor='end', o=0)

    sc.rect('bar', 16, 228, 368, 60, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 250,
            bi('Graph scores are not calibrated probabilities',
               '图上平滑出的得分，不自动等于校准概率'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 273,
            bi('Fixed-graph only; every island needs a label',
               '只给已有图节点打分；每个连通块都须含已知标签'),
            size=13, color=GREY, o=0)

    # Step 1: Unit chain
    sc.change(bi(f'In our five-node test, the even chain settles in {steps_unit} averaging rounds (step gap {res_unit:g}) with {err_unit} errors.',
                 f'在这个五节点测试里，等权链条经 {steps_unit} 轮平均就收敛（步差 {res_unit:g}），犯 {err_unit} 次错。'), {
        'r0-box': {'o': 1, 'stroke': YELLOW}, 'r0-t': {'o': 1}, 'r0-s': {'o': 1}, 'r0-v': {'o': 1},
    })

    # Step 2: Misleading shortcut
    sc.change(bi(f'The shortcut graph also settles cleanly after {steps_short} rounds, yet still makes {err_short} classification error.',
                 f'带误导捷径的图在 {steps_short} 轮后同样平稳收敛，却依然犯下 {err_short} 次分类错误。'), {
        'r0-box': {'stroke': TEAL},
        'r1-box': {'o': 1, 'stroke': YELLOW}, 'r1-t': {'o': 1}, 'r1-s': {'o': 1}, 'r1-v': {'o': 1},
    })

    # Step 3: Nearest-endpoint baseline
    sc.change(bi(f'Meanwhile, a simple rule picking the nearest labeled end along positions 0 to 4 makes {err_base} errors without any graph.',
                 f'相比之下，只按位置 0 到 4 找最近已知端点的简单规则不用图也犯 {err_base} 次错。'), {
        'r1-box': {'stroke': RED},
        'r2-box': {'o': 1, 'stroke': YELLOW}, 'r2-t': {'o': 1}, 'r2-s': {'o': 1}, 'r2-v': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('Convergence only means averaging stopped changing; scores stay tied to this fixed graph and are not calibrated probabilities.',
                 '收敛只说明反复取平均不再变化；这些分数只针对当前固定图节点，并不自动代表真实概率。'), {
        'r2-box': {'stroke': BLUE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('chain-vs-misleading-shortcut', scene_chain_vs_misleading_shortcut),
                 ('convergence-vs-classification-quality', scene_convergence_vs_classification_quality)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
