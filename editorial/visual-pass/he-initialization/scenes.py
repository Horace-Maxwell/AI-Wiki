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
    sc = Scene(bi('ReLU second moment vs variance (fan 2)',
                  'ReLU 的二阶矩与方差对比（fan 2）'), h=328)

    # Legend at top (one colour per meaning, revealed when named):
    # BLUE = E[H²], TEAL = Var(H), PURPLE = E[H]
    sc.rect('leg-m2', 24, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-m2t', 38, 29, bi('E[H²]', '二阶矩 E[H²]'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-v', 138, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-vt', 152, 29, bi('Var(H)', '方差 Var(H)'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-m1', 262, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-m1t', 276, 29, bi('E[H]', '均值 E[H]'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=54, w=170, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 1.32),
              xticks=[], yticks=[0, 0.5, 1.0],
              xlabel='', ylabel=bi('moment value', '矩数值'), shown=False)
    sc.text('xl-t', 131, ax.Y(0) + 36, bi('ReLU output H', 'ReLU 输出 H'), size=13, color=GREY, o=0)

    bars = [
        (0, 'E[H²]', float(m_relu['h_second']), f"{m_relu['h_second']}", BLUE),
        (1, bi('Var', '方差'), float(m_relu['h_variance']), f"{m_relu['h_variance']}", TEAL),
        (2, 'E[H]', float(m_relu['h_mean']), f"{m_relu['h_mean']}", PURPLE),
    ]
    for i, (xp, lbl, val, txt, col) in enumerate(bars):
        cx = ax.X(xp)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        sc.rect(f'b-{i}', cx - 18, yv, 36, ax.Y(0) - yv,
                fill=col, fill_opacity=0.82, stroke=col, sw=1.2, rx=2, o=0)
        sc.text(f'l-{i}', cx, yv - 7, txt, size=13, color=col, weight=700, o=0)

    # Right summary card (neutral WHITE for weight variance rows v so TEAL=Var(H), PURPLE=E[H] only)
    sc.rect('card', 224, 48, 168, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 68, bi('fan 2, Z ∈ {−2, 0, 2}', 'fan 2，Z ∈ {−2, 0, 2}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 96, f"E[Z²]={m_relu['z_second']} → E[H²]={m_relu['h_second']}", size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 308, 122, f"E[H]={m_relu['h_mean']}, Var={m_relu['h_variance']}", size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 308, 150, bi(f'a = 0 → v = {v_relu}', f'a = 0 → 权重方差 {v_relu}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 308, 176, bi(f'a = 1/4 → v = {v_leaky}', f'a = 1/4 → 权重方差 {v_leaky}'), size=13, color=WHITE, weight=700, o=0)

    # Bottom takeaway bar (2 lines for generous margin)
    sc.rect('bar', 16, 250, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 270,
            bi('He sets weight variance v = 2/(n(1+a²));',
               '何恺明初始化设权重方差 v = 2/(n(1+a²))；'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 290,
            bi('ReLU output is not zero-mean',
               'ReLU 输出均值不为零'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: E[H²] = 1 (reveal E[H²] legend only)
    s1 = ax.show(1)
    s1.update({
        'leg-m2': {'o': 1}, 'leg-m2t': {'o': 1},
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f"At fan 2 and weight scale 1, E[Z²] = {m_relu['z_second']} and ReLU retains half: E[H²] = {m_relu['h_second']}, preserving the input second moment.",
                 f"fan 2、权重尺度 1 时，E[Z²] = {m_relu['z_second']}，ReLU 保留一半得 E[H²] = {m_relu['h_second']}，保持输入二阶矩。"), s1)

    # Step 2: E[H] = 1/2 and Var(H) = 3/4 (reveal Var(H) and E[H] legends here)
    sc.change(bi(f"Because ReLU drops negatives, E[H] = {m_relu['h_mean']} > 0, so Var(H) = {m_relu['h_variance']} is strictly smaller than E[H²] = {m_relu['h_second']}.",
                 f"因 ReLU 丢弃负侧，均值 E[H] = {m_relu['h_mean']} > 0，故方差 Var(H) = {m_relu['h_variance']} 严格小于二阶矩 {m_relu['h_second']}。"), {
        'b-0': {'stroke': BLUE}, 'l-0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'leg-v': {'o': 1}, 'leg-vt': {'o': 1}, 'leg-m1': {'o': 1}, 'leg-m1t': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1}, 'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Negative slope multiplier v = 2 / (n(1+a²))
    sc.change(bi(f"With v = 2/(n(1+a²)) at fan 2, ReLU (a = 0) gives v = {v_relu}, while negative slope a = 1/4 lowers the target variance to {v_leaky}.",
                 f"按 v = 2/(n(1+a²))，fan 2 下 ReLU（a = 0）取方差 {v_relu}，负斜率 a = 1/4 则降至 {v_leaky}。"), {
        'b-1': {'stroke': TEAL}, 'l-1': {'fill': TEAL},
        'b-2': {'stroke': PURPLE}, 'l-2': {'fill': PURPLE}, 'r2': {'fill': WHITE},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('The formula uses the initial slope for E[H²] (ReLU output is not zero-mean); if PReLU learns a new slope later, the starting rule does not rescale weights automatically.',
                 '该公式按初始斜率控制 E[H²]（ReLU 输出均值不为零）；若 PReLU 后续学到新斜率，起始规则不会自动重缩放权重。'), {
        'r3': {'fill': WHITE}, 'r4': {'fill': WHITE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_discrete_zero_atom_audit():
    sc = Scene(bi('Discrete sign audit & zero-atom caveat',
                  '离散符号枚举与零点概率原子例外'), h=318)

    # Legend at top (distinct non-red colours from fig 1: ORANGE = Z=0 atom, CYAN = Z>0 active; revealed in S3)
    sc.rect('leg-z0', 22, 20, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-z0t', 36, 29, bi('Z = 0 atom (1/2)', '零点原子 Z=0 (1/2)'), size=13, color=ORANGE, weight=700, anchor='start', o=0)
    sc.rect('leg-zp', 194, 20, 10, 10, fill=CYAN, rx=2, o=0)
    sc.text('leg-zpt', 208, 29, bi('Z > 0 active (1/4)', '活跃侧 Z>0 (1/4)'), size=13, color=CYAN, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=168, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 0.68),
              xticks=[], yticks=[0, 0.25, 0.5],
              xlabel='', ylabel=bi('probability', '概率'), shown=False)
    sc.text('xl-t', 132, ax.Y(0) + 36, bi('preactivation Z', '预激活 Z'), size=13, color=GREY, o=0)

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

    # Right summary card (BLUE = E[H²] consistent with fig 1, WHITE for s=1/2 & a=1/4, RED for Z>0 active)
    sc.rect('card', 224, 48, 168, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 66, bi('16 sign configs (fan 2)', 'fan 2 全部 16 种配置'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 90, f"s=1, a=0: E[H²]={m_relu['h_second']}", size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 308, 114, f"s=1/2: E[H²]={m_half['h_second']}", size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 308, 138, f"a=1/4: E[H²]={m_leaky['h_second']}", size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 308, 164, f"P(Z>0)={m_relu['active_probability']} ≠ 1/2", size=13, color=CYAN, weight=700, o=0)
    sc.text('r5', 308, 188, f"E[ReLU′(Z)²]={m_relu['active_probability']}", size=13, color=CYAN, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Forward half-moment holds; backward gate ≠ 1/2 here',
               '前向一半二阶矩仍成立；反向门概率此处不为 1/2'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 16 sign configurations give Z in {-2, 0, 2} with probs 1/4, 1/2, 1/4 (highlight all 3 bars)
    s1 = ax.show(1)
    s1.update({
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1}, 'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1}, 'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f"All 16 sign pairs at fan 2 and s = 1 give Z = −2, 0, 2 with probabilities {p_neg}, {p_zero}, {p_pos} and exact E[H²] = {m_relu['h_second']}.",
                 f"fan 2、s = 1 的全部 16 种符号组合给出 Z = −2、0、2 的概率 {p_neg}、{p_zero}、{p_pos}，精确得 E[H²] = {m_relu['h_second']}。"), s1)

    # Step 2: Scale 1/2 and negative slope 1/4 (keep b-1 and b-2 grey until step 3)
    sc.change(bi(f"Reducing scale to s = 1/2 drops E[H²] to {m_half['h_second']}; keeping s = 1 with negative slope a = 1/4 raises E[H²] to {m_leaky['h_second']}.",
                 f"权重尺度减半至 s = 1/2 时 E[H²] 降至 {m_half['h_second']}；保持 s = 1 并加负斜率 a = 1/4 时升至 {m_leaky['h_second']}。"), {
        'b-0': {'stroke': GREY}, 'l-0': {'fill': GREY},
        'b-1': {'stroke': GREY}, 'l-1': {'fill': GREY},
        'b-2': {'stroke': GREY}, 'l-2': {'fill': GREY},
        'r1': {'fill': BLUE},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Zero atom makes P(Z > 0) = 1/4, not 1/2 (reveal legend and colour b-1/b-2 here)
    sc.change(bi(f"Because P(Z = 0) = {p_zero}, only P(Z > 0) = {m_relu['active_probability']} is active. With ReLU′(0) = 0, E[ReLU′(Z)²] = {m_relu['active_probability']}, not 1/2.",
                 f"因 P(Z=0) = {p_zero}，仅 P(Z>0) = {m_relu['active_probability']} 活跃；取 ReLU′(0)=0 得 E[ReLU′(Z)²] = {m_relu['active_probability']}，非 1/2。"), {
        'r2': {'fill': WHITE}, 'r3': {'fill': WHITE},
        'leg-z0': {'o': 1}, 'leg-z0t': {'o': 1}, 'leg-zp': {'o': 1}, 'leg-zpt': {'o': 1},
        'b-1': {'fill': ORANGE, 'stroke': YELLOW}, 'l-1': {'fill': YELLOW},
        'b-2': {'fill': CYAN, 'stroke': YELLOW}, 'l-2': {'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Forward symmetry E[H²] = E[Z²]/2 remains exact even with a zero atom, but backward gate-probability shortcuts must be checked separately.',
                 '即便零点有概率质量，前向 E[H²] = E[Z²]/2 仍精确成立，但反向门概率近似必须另行验证。'), {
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
