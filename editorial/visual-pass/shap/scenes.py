import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('shap')
np = ns['np']
OUT = R / 'public' / 'anim' / 'shap'


def scene_shap_credit_split():
    f_fn = ns['f']
    x = ns['x']
    M = int(ns['M'])
    v_int = ns['v_int']
    v_con = ns['v_con']
    shapley_exact = ns['shapley_exact']

    phi_int = shapley_exact(v_int, M)
    phi_con = shapley_exact(v_con, M)

    base_v = round(float(v_int(())), 2) + 0.0
    fx_v = round(float(f_fn(x)), 2) + 0.0
    rho_14 = round(float(ns['Sigma'][0, 3]), 2) + 0.0

    pi = [round(float(v), 2) + 0.0 for v in phi_int]
    pc = [round(float(v), 2) + 0.0 for v in phi_con]
    pi0, pi1, pi2, pi3 = pi
    pc0, pc1, pc2, pc3 = pc

    sc = Scene(
        bi(f'How SHAP shares out a prediction', f'SHAP 如何把预测分给各个特征'),
        h=300,
    )

    ax = Axes(
        sc, 'ax', x=86, y=44, w=222, h=188,
        xlim=(-0.3, 3.85), ylim=(0.0, 4.4),
        xticks=[0, 1, 2, 3], yticks=[],
        xlabel=bi('Prediction built up from the average', '从平均值一步步加到预测'),
    )
    x_base = ax.X(base_v)
    x_fx = ax.X(fx_v)

    sc.line('bline', x_base, 44, x_base, 232, stroke=GREY, sw=1.4, dash='4 3', o=0)
    sc.line('fline', x_fx, 44, x_fx, 232, stroke=TEAL, sw=1.6, dash='4 3', o=0)
    sc.text('blbl', x_base, 30, bi(f'Average {base_v:.2f}', f'平均 {base_v:.2f}'), size=13, fill=GREY, o=0)
    sc.text('flbl', x_fx, 30, bi(f'Prediction {fx_v:.2f}', f'预测 {fx_v:.2f}'), size=13, fill=TEAL, weight='bold', o=0)

    ys = [ax.Y(3.7), ax.Y(2.7), ax.Y(1.7), ax.Y(0.7)]
    row_names = [
        bi('x₁', 'x₁'),
        bi('x₂', 'x₂'),
        bi('x₃', 'x₃'),
        bi('x₄ (unused)', 'x₄（未用）'),
    ]

    # Compute waterfall intervals [start, end] for interventional & conditional
    def intervals(vec):
        out, cur = [], float(base_v)
        for v in vec:
            nxt = cur + float(v)
            out.append((cur, nxt))
            cur = nxt
        return out

    iv_int = intervals(phi_int)
    iv_con = intervals(phi_con)

    # Paired waterfall sub-bars per feature: top = interventional, bottom = conditional
    for j in range(4):
        sc.text(f'rl{j}', 78, ys[j] + 4, row_names[j], size=13, fill=WHITE, anchor='end', o=0)

        a0, b0 = iv_int[j]
        xa = ax.X(min(a0, b0))
        wi = max(2.5, abs(ax.X(b0) - ax.X(a0)))
        sc.rect(f'bi{j}', xa, ys[j] - 12, wi, 10,
                fill=TEAL if phi_int[j] >= 0 else RED, rx=2, o=0)

        ac, bc = iv_con[j]
        xc = ax.X(min(ac, bc))
        wc = max(2.5, abs(ax.X(bc) - ax.X(ac)))
        sc.rect(f'bc{j}', xc, ys[j] + 2, wc, 10,
                fill=PURPLE, rx=2, o=0)

        sc.text(f'vi{j}', 316, ys[j] + 4, f'{pi[j]:+.2f}',
                size=13, fill=TEAL if pi[j] >= 0 else RED, weight='bold', anchor='start', o=0)

    sc.text('leg', 200, 286,
            bi(f'To split: {fx_v:.2f} − {base_v:.2f} = {fx_v:.2f}',
               f'要分配的差：{fx_v:.2f} − {base_v:.2f}'),
            size=13, fill=YELLOW, weight='bold', o=0)

    # Step 1: Base 0.00 to prediction 3.50
    s1 = {
        **ax.show(),
        'bline': {'o': 1}, 'fline': {'o': 1, 'stroke': YELLOW},
        'blbl': {'o': 1}, 'flbl': {'o': 1, 'fill': YELLOW},
        'leg': {'o': 1, 'fill': YELLOW},
    }
    for j in range(4):
        s1[f'rl{j}'] = {'o': 1}
    sc.change(
        bi(f"This synthetic model predicts {fx_v:.2f}, while the average prediction is {base_v:.2f}. It never reads feature x₄.",
           f"这个合成模型预测 {fx_v:.2f}，而平均预测是 {base_v:.2f}。它从不使用特征 x₄。"),
        s1,
    )

    # Step 2: Interventional SHAP shares out active features (+3.00, -0.50, +1.00)
    sc.change(
        bi(f"One way of splitting (interventional) shares the {fx_v:.2f} like this: x₁ adds {pi0:+.2f}, x₂ {pi1:+.2f}, x₃ {pi2:+.2f}.",
           f"一种分法（干预式）这样分配 {fx_v:.2f}：x₁ 加 {pi0:+.2f}，x₂ 是 {pi1:+.2f}，x₃ 加 {pi2:+.2f}。"),
        {
            'fline': {'stroke': TEAL}, 'flbl': {'fill': TEAL},
            'bi0': {'o': 1, 'fill': YELLOW}, 'vi0': {'o': 1, 'fill': YELLOW},
            'bi1': {'o': 1, 'fill': RED}, 'vi1': {'o': 1, 'fill': RED},
            'bi2': {'o': 1, 'fill': YELLOW}, 'vi2': {'o': 1, 'fill': YELLOW},
            'leg': {
                'text': bi(f'So far: {pi0:+.2f} {pi1:+.2f} {pi2:+.2f} = {fx_v:.2f}',
                           f'前三项：{pi0:+.2f} {pi1:+.2f} {pi2:+.2f} = {fx_v:.2f}'),
                'fill': YELLOW,
            },
        },
    )

    # Step 3: Unused x4 gets 0.00 under interventional SHAP
    sc.change(
        bi(f"The unused x₄ gets {pi3:+.2f}, and all four shares add up to {fx_v:.2f}.",
           f"没用到的 x₄ 得 {pi3:+.2f}，四份加起来正好是 {fx_v:.2f}。"),
        {
            'bi0': {'fill': TEAL}, 'vi0': {'fill': TEAL},
            'bi2': {'fill': TEAL}, 'vi2': {'fill': TEAL},
            'rl3': {'fill': YELLOW},
            'bi3': {'o': 1, 'fill': YELLOW},
            'vi3': {'o': 1, 'fill': YELLOW},
            'leg': {
                'text': bi(f'Unused x₄ gets {pi3:+.2f} ✓ (sum {fx_v:.2f})',
                           f'没用的 x₄ 得 {pi3:+.2f} ✓（总和 {fx_v:.2f}）'),
                'fill': YELLOW,
            },
        },
    )

    # Step 4: Conditional SHAP shifts +1.68 credit onto unused x4 (via rho = 0.90 with x1)
    s4 = {
        'rl3': {'fill': YELLOW},
        'bi3': {'fill': GREY},
        'bc0': {'o': 1}, 'bc1': {'o': 1}, 'bc2': {'o': 1},
        'bc3': {'o': 1, 'fill': YELLOW},
        'leg': {
            'text': bi(f'Second way (purple): x₄ gets +{pc3:.2f}',
                       f'第二种（紫）：x₄ 得 +{pc3:.2f}'),
            'fill': YELLOW,
        },
    }
    for j in range(4):
        s4[f'vi{j}'] = {
            'text': bi(f'{pc[j]:+.2f}', f'{pc[j]:+.2f}'),
            'fill': YELLOW if j == 3 else PURPLE,
        }
    sc.change(
        bi(f"A second way (conditional) fills in missing inputs using x₁, which moves with x₄. Now unused x₄ gets {pc3:+.2f}.",
           f"第二种分法（条件式）用和 x₄ 一起变化的 x₁ 来补缺失的输入。这时没用到的 x₄ 得到 {pc3:+.2f}。"),
        s4,
    )

    # Step 5: Takeaway
    sc.change(
        bi(f"In this synthetic example, both splits add up to {fx_v:.2f}, but they credit the unused x₄ very differently.",
           f"在这个合成例子里，两种分法加起来都是 {fx_v:.2f}，但给没用到的 x₄ 的功劳差别很大。"),
        {
            'rl3': {'fill': WHITE},
            'bc3': {'fill': PURPLE},
            'vi3': {'fill': PURPLE},
            'leg': {
                'text': bi(f'Top: first way. Bottom: second way (purple)',
                           f'上：第一种。下：第二种（紫）'),
                'fill': TEAL,
            },
        },
    )

    return sc


dims = {'shap-credit-split': scene_shap_credit_split().write(OUT, 'shap-credit-split')}
print(json.dumps(dims))
