import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('doubly-robust-estimation')
np = ns['np']
data = ns['data']
estimates = ns['estimates']
true_v = round(float(ns['TRUE_ATE']), 2)


def means_for(ps_rich, or_rich):
    arr = np.array([estimates(*d, ps_rich, or_rich) for d in data])
    return [round(float(arr[:, j].mean()), 2) for j in range(3)]


m_both_ok = means_for(True, True)
m_or_bad = means_for(True, False)
m_ps_bad = means_for(False, True)
m_both_bad = means_for(False, False)

OUT = R / 'public' / 'anim' / 'doubly-robust-estimation'


def scene_doubly_robust_four_cases():
    sc = Scene(bi('Two models, one safety net—unless both fail',
                  '两个模型互作保险，除非两个都错'), h=266)

    # Top status pills for the two working models
    sc.rect('p-or-b', 34, 10, 152, 24, fill='#172136', stroke=TEAL, sw=1.5, rx=6, o=0)
    sc.text('p-or-t', 110, 27, bi('Outcome: ✓ right', '结果模型：✓ 对'), size=13, color=TEAL, weight=700, o=0)

    sc.rect('p-ps-b', 214, 10, 152, 24, fill='#172136', stroke=TEAL, sw=1.5, rx=6, o=0)
    sc.text('p-ps-t', 290, 27, bi('Weights: ✓ right', '权重模型：✓ 对'), size=13, color=TEAL, weight=700, o=0)

    ax = Axes(sc, 'ax', x=116, y=50, w=190, h=154,
              xlim=(1.6, 3.5), ylim=(0, 3),
              xticks=[2.0, 2.5, 3.0, 3.5], yticks=[],
              xlabel=bi(f'Average estimate (true {true_v:.2f})', f'平均估计值（真值 {true_v:.2f}）'),
              shown=False)

    sc.line('tline', ax.X(true_v), 46, ax.X(true_v), 204, color=TEAL, sw=1.8, dash='3 3', o=0)

    ys = [78, 127, 176]
    names = [
        bi('Outcome only', '仅结果模型'),
        bi('Weights only', '仅逆概率加权'),
        bi('Doubly robust', '双重稳健'),
    ]
    cols = [BLUE, BLUE, TEAL]
    for i, (y, nm, c) in enumerate(zip(ys, names, cols)):
        sc.text(f'rl-{i}', 108, y + 5, nm, size=13, color=WHITE, anchor='end', weight=600, o=0)
        sc.line(f'gl-{i}', 116, y, 306, y, color=DIM, sw=1.0, o=0)
        sc.circle(f'dt-{i}', ax.X(m_both_ok[i]), y, 5.2, fill=c, o=0)
        sc.text(f'vl-{i}', 316, y + 5, f'✓ {m_both_ok[i]:.2f}',
                size=13, color=c, anchor='start', weight=700, o=0)

    # Step 1: Both models right
    s1 = ax.show(1)
    s1.update({
        'p-or-b': {'o': 1}, 'p-or-t': {'o': 1},
        'p-ps-b': {'o': 1}, 'p-ps-t': {'o': 1},
        'tline': {'o': 1},
    })
    for i in range(3):
        s1[f'rl-{i}'] = {'o': 1}
        s1[f'gl-{i}'] = {'o': 1}
        s1[f'dt-{i}'] = {'o': 1}
        s1[f'vl-{i}'] = {'o': 1}
    s1['dt-2'] = {'o': 1, 'fill': YELLOW}
    s1['vl-2'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this synthetic study, with both models right, all three methods land near the true {true_v:.2f} effect.',
                 f'在这个合成数据的例子里，两个模型都对时，三种估计都接近真值 {true_v:.2f}。'), s1)

    # Step 2: Outcome model wrong, weights right -> OR flies to 3.13, AIPW stays at 2.05
    sc.change(bi(f'Break the outcome model: outcome regression jumps to {m_or_bad[0]:.2f}, while weighted residuals pull doubly robust back to {m_or_bad[2]:.2f}.',
                 f'若结果模型出错：仅结果模型偏到 {m_or_bad[0]:.2f}，而双重稳健靠正确权重修正回 {m_or_bad[2]:.2f}。'), {
        'p-or-b': {'stroke': YELLOW}, 'p-or-t': {'text': bi('Outcome: ✗ wrong', '结果模型：✗ 错'), 'fill': YELLOW},
        'dt-0': {'cx': ax.X(m_or_bad[0]), 'fill': YELLOW}, 'vl-0': {'text': f'✗ {m_or_bad[0]:.2f}', 'fill': YELLOW},
        'dt-1': {'cx': ax.X(m_or_bad[1]), 'fill': BLUE}, 'vl-1': {'text': f'✓ {m_or_bad[1]:.2f}', 'fill': BLUE},
        'dt-2': {'cx': ax.X(m_or_bad[2]), 'fill': YELLOW}, 'vl-2': {'text': f'✓ {m_or_bad[2]:.2f}', 'fill': YELLOW},
    })

    # Step 3: Weights model wrong, outcome right -> IPW flies to 3.15, AIPW stays at 2.00
    sc.change(bi(f'Break the weight model instead: weighting jumps to {m_ps_bad[1]:.2f}, while accurate predictions keep doubly robust at {m_ps_bad[2]:.2f}.',
                 f'反过来让权重模型出错：仅加权偏到 {m_ps_bad[1]:.2f}，双重稳健靠准确预测保持在 {m_ps_bad[2]:.2f}。'), {
        'p-or-b': {'stroke': TEAL}, 'p-or-t': {'text': bi('Outcome: ✓ right', '结果模型：✓ 对'), 'fill': TEAL},
        'p-ps-b': {'stroke': YELLOW}, 'p-ps-t': {'text': bi('Weights: ✗ wrong', '权重模型：✗ 错'), 'fill': YELLOW},
        'dt-0': {'cx': ax.X(m_ps_bad[0]), 'fill': BLUE}, 'vl-0': {'text': f'✓ {m_ps_bad[0]:.2f}', 'fill': BLUE},
        'dt-1': {'cx': ax.X(m_ps_bad[1]), 'fill': YELLOW}, 'vl-1': {'text': f'✗ {m_ps_bad[1]:.2f}', 'fill': YELLOW},
        'dt-2': {'cx': ax.X(m_ps_bad[2]), 'fill': YELLOW}, 'vl-2': {'text': f'✓ {m_ps_bad[2]:.2f}', 'fill': YELLOW},
    })

    # Step 4: Both models wrong -> all three fail (3.13, 3.15, 3.23)
    sc.change(bi(f'When both models are wrong, neither error is zero: doubly robust also fails, landing at {m_both_bad[2]:.2f}.',
                 f'当两个模型都错时，两边的误差都不为零，双重稳健同样失效，偏到 {m_both_bad[2]:.2f}。'), {
        'p-or-b': {'stroke': RED}, 'p-or-t': {'text': bi('Outcome: ✗ wrong', '结果模型：✗ 错'), 'fill': RED},
        'p-ps-b': {'stroke': RED}, 'p-ps-t': {'text': bi('Weights: ✗ wrong', '权重模型：✗ 错'), 'fill': RED},
        'dt-0': {'cx': ax.X(m_both_bad[0]), 'fill': RED}, 'vl-0': {'text': f'✗ {m_both_bad[0]:.2f}', 'fill': RED},
        'dt-1': {'cx': ax.X(m_both_bad[1]), 'fill': RED}, 'vl-1': {'text': f'✗ {m_both_bad[1]:.2f}', 'fill': RED},
        'dt-2': {'cx': ax.X(m_both_bad[2]), 'fill': YELLOW}, 'vl-2': {'text': f'✗ {m_both_bad[2]:.2f}', 'fill': YELLOW},
    })

    # Step 5: Takeaway — show one wrong (Outcome wrong, Weights right) where doubly robust rescues the estimate
    sc.change(bi('In this simulation, combining both gives two chances to get it right: one correct model was enough.',
                 '在这个模拟里，两者结合就有两次做对的机会：只要一个模型正确就够了。'), {
        'p-or-b': {'stroke': RED}, 'p-or-t': {'text': bi('Outcome: ✗ wrong', '结果模型：✗ 错'), 'fill': RED},
        'p-ps-b': {'stroke': TEAL}, 'p-ps-t': {'text': bi('Weights: ✓ right', '权重模型：✓ 对'), 'fill': TEAL},
        'dt-0': {'cx': ax.X(m_or_bad[0]), 'fill': RED}, 'vl-0': {'text': f'✗ {m_or_bad[0]:.2f}', 'fill': RED},
        'dt-1': {'cx': ax.X(m_or_bad[1]), 'fill': BLUE}, 'vl-1': {'text': f'✓ {m_or_bad[1]:.2f}', 'fill': BLUE},
        'dt-2': {'cx': ax.X(m_or_bad[2]), 'fill': TEAL}, 'vl-2': {'text': f'✓ {m_or_bad[2]:.2f}', 'fill': TEAL},
    })

    return sc


dims = {'doubly-robust-four-cases': scene_doubly_robust_four_cases().write(OUT, 'doubly-robust-four-cases')}
print(json.dumps(dims))
