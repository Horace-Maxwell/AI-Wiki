import json, sys
from fractions import Fraction as F
from itertools import product
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('he-initialization')
moment_audit = ns['moment_audit']
weight_variance = ns['weight_variance']

m_relu = moment_audit(2, F(1), F(0))
m_half = moment_audit(2, F(1, 2), F(0))
m_leaky = moment_audit(2, F(1), F(1, 4))
v_relu = weight_variance(2, F(0))
v_leaky = weight_variance(2, F(1, 4))

# Exact discrete Z probabilities for fan 2, weight scale 1
z_vals = [sum(a * b for a, b in zip(x, s))
          for x in product((-1, 1), repeat=2)
          for s in product((-1, 1), repeat=2)]
p_neg = F(sum(1 for z in z_vals if z == -2), len(z_vals))
p_zero = F(sum(1 for z in z_vals if z == 0), len(z_vals))
p_pos = F(sum(1 for z in z_vals if z == 2), len(z_vals))

ORANGE = '#ffa657'
CYAN = '#39c5cf'
OUT = R / 'public' / 'anim' / 'he-initialization'
dims = {}


def scene_second_moment_vs_variance():
    sc = Scene(bi('ReLU halves mean square, not variance',
                  'ReLU 减半的是平方均值，而非方差'), h=328)

    # Legend at top
    sc.rect('leg-m2', 20, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-m2t', 34, 29, bi('mean square', '平方均值'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-v', 146, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-vt', 160, 29, bi('variance', '方差'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-m1', 254, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-m1t', 268, 29, bi('average', '平均值'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=54, w=170, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 1.32),
              xticks=[], yticks=[0, 0.5, 1.0],
              xlabel='', ylabel=bi('output stat', '输出统计值'), shown=False)
    sc.text('xl-t', 131, ax.Y(0) + 36, bi('ReLU output (2 inputs)', '双输入 ReLU 输出'), size=13, color=GREY, o=0)

    bars = [
        (0, bi('mean sq', '平方均值'), float(m_relu['h_second']), f"{m_relu['h_second']}", BLUE),
        (1, bi('var', '方差'), float(m_relu['h_variance']), f"{m_relu['h_variance']}", TEAL),
        (2, bi('mean', '均值'), float(m_relu['h_mean']), f"{m_relu['h_mean']}", PURPLE),
    ]
    for i, (xp, lbl, val, txt, col) in enumerate(bars):
        cx = ax.X(xp)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        sc.rect(f'b-{i}', cx - 18, yv, 36, ax.Y(0) - yv,
                fill=col, fill_opacity=0.82, stroke=col, sw=1.2, rx=2, o=0)
        sc.text(f'l-{i}', cx, yv - 7, txt, size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 222, 48, 170, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 68, bi('2 inputs, sum −2, 0, 2', '2 个输入，加权和 −2, 0, 2'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 96, bi(f"mean sq {m_relu['z_second']} → {m_relu['h_second']}", f"平方均值 {m_relu['z_second']} → {m_relu['h_second']}"),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 122, bi(f"mean {m_relu['h_mean']}, var {m_relu['h_variance']}", f"均值 {m_relu['h_mean']}，方差 {m_relu['h_variance']}"),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 307, 150, bi(f'slope 0 → weight var {v_relu}', f'负斜率 0 → 权重方差 {v_relu}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 307, 176, bi(f'slope 1/4 → var {v_leaky}', f'负斜率 1/4 → 方差 {v_leaky}'), size=13, color=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 270,
            bi('He scaling targets mean squared output;',
               '何恺明初始化保持输出的平方均值；'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 290,
            bi('ReLU outputs still have a positive average',
               '经过 ReLU 后输出平均值大于零'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: mean square = 1
    s1 = ax.show(1)
    s1.update({
        'leg-m2': {'o': 1}, 'leg-m2t': {'o': 1},
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f"Made-up example: with two ±1 inputs and ±1 weights, pre-ReLU mean square is {m_relu['z_second']} and ReLU keeps half ({m_relu['h_second']}).",
                 f"虚构例子：两个 ±1 输入配 ±1 权重时，激活前平方均值为 {m_relu['z_second']}，ReLU 保留一半得 {m_relu['h_second']}。"), s1)

    # Step 2: mean = 1/2 and variance = 3/4
    sc.change(bi(f"Dropping negative values leaves positive average {m_relu['h_mean']}, so output variance (spread) is {m_relu['h_variance']}, smaller than mean square {m_relu['h_second']}.",
                 f"去掉负值后输出均值变为正数 {m_relu['h_mean']}，因此方差（离散度）只有 {m_relu['h_variance']}，小于平方均值 {m_relu['h_second']}。"), {
        'b-0': {'stroke': BLUE}, 'l-0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'leg-v': {'o': 1}, 'leg-vt': {'o': 1}, 'leg-m1': {'o': 1}, 'leg-m1t': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1}, 'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Negative slope multiplier
    sc.change(bi(f"With two inputs, left-side slope 0 needs weight variance {v_relu}, whereas leaky slope 1/4 lowers that target to {v_leaky}.",
                 f"双输入下，负侧斜率为 0 时目标权重方差为 {v_relu}；若负侧保留斜率 1/4，目标方差则降为 {v_leaky}。"), {
        'b-1': {'stroke': TEAL}, 'l-1': {'fill': TEAL},
        'b-2': {'stroke': PURPLE}, 'l-2': {'fill': PURPLE}, 'r2': {'fill': WHITE},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('This rule matches initial mean squared signal (ReLU output is not zero-mean), and does not auto-rescale if a slope is learned later.',
                 '该规则按初始斜率对齐输出平方均值（ReLU 输出非零均值）；若后续学出新斜率，起始规则不会自动重调权重。'), {
        'r3': {'fill': WHITE}, 'r4': {'fill': WHITE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_discrete_zero_atom_audit():
    sc = Scene(bi('When exact zero hits half the cases',
                  '一半结果恰为零时的反向门控例外'), h=318)

    # Legend at top
    sc.rect('leg-z0', 18, 20, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-z0t', 32, 29, bi('exact 0 (chance 1/2)', '恰为 0（占 1/2）'), size=13, color=ORANGE, weight=700, anchor='start', o=0)
    sc.rect('leg-zp', 202, 20, 10, 10, fill=CYAN, rx=2, o=0)
    sc.text('leg-zpt', 216, 29, bi('positive >0 (1/4)', '大于 0 活跃（占 1/4）'), size=13, color=CYAN, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=166, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 0.68),
              xticks=[], yticks=[0, 0.25, 0.5],
              xlabel='', ylabel=bi('chance', '出现概率'), shown=False)
    sc.text('xl-t', 131, ax.Y(0) + 36, bi('sum before ReLU', '进入 ReLU 前的加权和'), size=13, color=GREY, o=0)

    zbars = [
        (0, '−2', float(p_neg), f'{p_neg}', GREY),
        (1, '0', float(p_zero), f'{p_zero}', GREY),
        (2, '2', float(p_pos), f'{p_pos}', GREY),
    ]
    for i, (xp, lbl, val, txt, col) in enumerate(zbars):
        cx = ax.X(xp)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        sc.rect(f'b-{i}', cx - 18, yv, 36, ax.Y(0) - yv,
                fill=col, fill_opacity=0.82, stroke=col, sw=1.2, rx=2, o=0)
        sc.text(f'l-{i}', cx, yv - 7, txt, size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 222, 48, 170, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, bi('All 16 sign pairs', '全部 16 种符号组合'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 90, bi(f"scale 1: mean sq {m_relu['h_second']}", f"尺度 1：均方 {m_relu['h_second']}"), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 114, bi(f"scale 1/2: mean sq {m_half['h_second']}", f"尺度 1/2：均方 {m_half['h_second']}"), size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 307, 138, bi(f"leak 1/4: mean sq {m_leaky['h_second']}", f"斜率 1/4：均方 {m_leaky['h_second']}"), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 307, 164, bi(f"chance >0 is {m_relu['active_probability']} ≠ 1/2", f"大于 0 概率为 {m_relu['active_probability']} ≠ 1/2"), size=13, color=CYAN, weight=700, o=0)
    sc.text('r5', 307, 188, bi(f"mean sq slope: {m_relu['active_probability']}", f"激活导数平方均值：{m_relu['active_probability']}"), size=13, color=CYAN, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Forward half-rule holds; active gate is 1/4 here',
               '前向减半仍成立；本例反向活跃比例仅为 1/4'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 16 sign configurations
    s1 = ax.show(1)
    s1.update({
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1}, 'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1}, 'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f"Across every sign pair, the sum is 0 half the time and ±2 with chance {p_pos} each; after ReLU the mean square is {m_relu['h_second']}.",
                 f"遍历全部 16 种符号组合，加权和一半概率恰为零，±2 各占 {p_pos}；经 ReLU 后平方均值恰为 {m_relu['h_second']}。"), s1)

    # Step 2: Scale 1/2 and negative slope 1/4
    sc.change(bi(f"Halving the weight scale drops output mean square to {m_half['h_second']}, while unit scale with left slope 1/4 raises it to {m_leaky['h_second']}.",
                 f"把权重尺度减半会使输出平方均值降到 {m_half['h_second']}；保持单位尺度并加上 1/4 负斜率则会升到 {m_leaky['h_second']}。"), {
        'b-0': {'stroke': GREY}, 'l-0': {'fill': GREY},
        'b-1': {'stroke': GREY}, 'l-1': {'fill': GREY},
        'b-2': {'stroke': GREY}, 'l-2': {'fill': GREY},
        'r1': {'fill': BLUE},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Zero atom makes P(Z > 0) = 1/4, not 1/2
    sc.change(bi(f"Half the outcomes sit on 0, so only {m_relu['active_probability']} are positive; taking slope 0 there, mean squared slope is {m_relu['active_probability']}, not one-half.",
                 f"由于一半概率恰落在 0 上，严格大于零仅占 {m_relu['active_probability']}；约定零点斜率为 0 时，导数平方均值为 {m_relu['active_probability']} 而非一半。"), {
        'r2': {'fill': WHITE}, 'r3': {'fill': WHITE},
        'leg-z0': {'o': 1}, 'leg-z0t': {'o': 1}, 'leg-zp': {'o': 1}, 'leg-zpt': {'o': 1},
        'b-1': {'fill': ORANGE, 'stroke': YELLOW}, 'l-1': {'fill': YELLOW},
        'b-2': {'fill': CYAN, 'stroke': YELLOW}, 'l-2': {'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Forward symmetry still halves the mean square even with a spike at zero, whereas backward half-gate shortcuts need separate checks.',
                 '即使零点带有正概率，前向平方均值减半仍精确成立；但反向把活跃门直接当成一半概率的捷径则须另行核验。'), {
        'b-1': {'stroke': ORANGE}, 'l-1': {'fill': ORANGE},
        'b-2': {'stroke': CYAN}, 'l-2': {'fill': CYAN},
        'r4': {'fill': CYAN}, 'r5': {'fill': CYAN},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('second-moment-vs-variance', scene_second_moment_vs_variance),
                 ('discrete-zero-atom-audit', scene_discrete_zero_atom_audit)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
