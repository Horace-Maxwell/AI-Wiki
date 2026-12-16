import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('one-class-svm')
fit = ns['fit']
predict = ns['predict']
F = ns['F']
ORANGE = '#ffa657'

nu_main, nu_tied, nu_zero = F(3, 8), F(1, 3), F(1, 2)
model = fit((1, 2, 3, 6), nu_main)                              # alpha=(2/3,1/3,0,0), w=4/3, rho=8/3, P=D=-8/9
q100 = predict(model, (100,))[0]                                # (392/3, 'inside')
tied = fit((2, 2, 2), nu_tied)                                  # alpha=(1,0,0), w=2, rho=4, margins=(0,0,0)
zero = fit((-1, 1), nu_zero)                                    # alpha=(1/2,1/2), w=0, rho=0
out_frac = F(sum(m < 0 for m in model['margins']), len(model['margins']))
n_sup = sum(a > 0 for a in model['alpha'])
sup_frac = F(n_sup, len(model['alpha']))

OUT = R / 'public' / 'anim' / 'one-class-svm'
dims = {}


def scene_boundary_ties_and_zero_degeneracy():
    sc = Scene(bi('Point weights: ties and zero-slope case',
                  '单类支持权重：主例、并列与全零退化'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=186, h=136,
              xlim=(-0.55, 2.55), ylim=(0.0, 1.15),
              xticks=[], yticks=[0.0, 0.5, 1.0],
              ylabel=bi('weight αᵢ', '样本权重 αᵢ'), shown=False)

    lg = [
        ('lg0', 132, BLUE, '(1,2,3,6)'),
        ('lg1', 218, TEAL, '(2,2,2)'),
        ('lg2', 292, ORANGE, '(−1,1)'),
    ]
    for k, lx, col, txt in lg:
        sc.rect(f'{k}-b', lx, 34, 9, 9, fill=col, stroke=col, sw=1.0, rx=2, o=0)
        sc.text(f'{k}-t', lx + 13, 44, txt, size=13, color=col, weight=700, anchor='start', o=0)

    y0 = ax.Y(0.0)
    bw = 10
    groups = [
        (0, f'ν = {nu_main}', BLUE, model['alpha']),
        (1, f'ν = {nu_tied}', TEAL, tied['alpha']),
        (2, f'ν = {nu_zero}', ORANGE, zero['alpha']),
    ]
    for g, glbl, col, alphas in groups:
        cx = ax.X(g)
        sc.line(f'xtk-{g}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{g}', cx, y0 + 18, glbl, size=13, color=GREY, weight=700, o=0)
        m = len(alphas)
        for j, a in enumerate(alphas):
            off = j - (m - 1) / 2.0
            bx = cx + off * (bw + 2)
            av = float(a)
            if av == 0.0:
                sc.circle(f'b-{g}-{j}', bx, y0 - 2, 3.6, fill=col, stroke=col, sw=1.1, o=0)
            else:
                yt = ax.Y(av)
                bh = max(4.0, y0 - yt)
                sc.rect(f'b-{g}-{j}', bx - bw / 2, y0 - bh, bw, bh,
                        fill=col, fill_opacity=0.78, stroke=col, sw=1.3, rx=2, o=0)

    # Right summary card
    sc.rect('card', 244, 62, 144, 136, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 80, bi('Weights sum to 1', '权重总和 = 1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 105, bi(f'main: ({model["alpha"][0]}, {model["alpha"][1]}, 0, 0)',
                               f'主例: ({model["alpha"][0]}, {model["alpha"][1]}, 0, 0)'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 316, 130, bi(f'ties: ({tied["alpha"][0]}, {tied["alpha"][1]}, {tied["alpha"][2]})',
                               f'并列: ({tied["alpha"][0]}, {tied["alpha"][1]}, {tied["alpha"][2]})'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 316, 155, bi('all 3 on border', '三点全在边界'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 316, 180, f'(−1, 1): w = {zero["w"]}, ρ = {zero["rho"]}', size=13, color=ORANGE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Border point ⇏ α > 0; w = 0 has no distance',
               '落在边界未必有正权重；w = 0 时几何距离无定义'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Main case (1,2,3,6), nu=3/8
    s1 = ax.show(1)
    s1.update({
        'lg0-b': {'o': 1}, 'lg0-t': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1}, 'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-0-0': {'o': 1, 'stroke': YELLOW}, 'b-0-1': {'o': 1, 'stroke': YELLOW},
        'b-0-2': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'b-0-3': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On the four made-up readings at ν = {nu_main}, weights summing to one put {model["alpha"][0]} and {model["alpha"][1]} on the two smallest points, fixing cutoff ρ = {model["rho"]}.',
                 f'在四点虚构读数上取 ν = {nu_main}，总和为一的权重把 {model["alpha"][0]} 与 {model["alpha"][1]} 分给最小两点，并定出截距 ρ = {model["rho"]}。'), s1)

    # Step 2: Tied case (2,2,2), nu=1/3
    sc.change(bi(f'Three identical readings (ν = {nu_tied}) all sit on the border, yet only the first gets positive weight ({tied["alpha"][0]}, {tied["alpha"][1]}, {tied["alpha"][2]}) under our first-row rule.',
                 f'三个相同读数（ν = {nu_tied}）全都落在边界上，但按我们“先取第一行”的规则，只有第一点拿到正权重 ({tied["alpha"][0]}, {tied["alpha"][1]}, {tied["alpha"][2]})。'), {
        'b-0-0': {'stroke': BLUE}, 'b-0-1': {'stroke': BLUE},
        'b-0-2': {'fill': BLUE, 'stroke': BLUE}, 'b-0-3': {'fill': BLUE, 'stroke': BLUE},
        'r1': {'fill': BLUE},
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'b-1-0': {'o': 1, 'stroke': YELLOW},
        'b-1-1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'b-1-2': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Zero degeneracy (-1,1), nu=1/2
    sc.change(bi(f'On symmetric pair (−1, 1) at ν = {nu_zero}, equal half-weights cancel out to zero slope and cutoff {zero["rho"]}, leaving every query on the border.',
                 f'在对称读数 (−1, 1) 上取 ν = {nu_zero}，对半权重正负抵消，使斜率与截距都变成 {zero["rho"]}，任何查询都落在边界上。'), {
        'b-1-0': {'stroke': TEAL}, 'b-1-1': {'fill': TEAL, 'stroke': TEAL}, 'b-1-2': {'fill': TEAL, 'stroke': TEAL},
        'r2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'b-2-0': {'o': 1, 'stroke': YELLOW}, 'b-2-1': {'o': 1, 'stroke': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway & scope
    sc.change(bi('In these exact 1D cases, sitting on the border does not force positive weight, and zero slope leaves geometric distance undefined.',
                 '在这组一维精确算例里，落在边界的点未必都有正权重；一旦斜率退化为零，几何距离也就失去定义。'), {
        'b-2-0': {'stroke': ORANGE}, 'b-2-1': {'stroke': ORANGE}, 'r4': {'fill': ORANGE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_nu_bounds_and_halfline_region():
    sc = Scene(bi('Half-line score, ν bounds, and query 100',
                  '半直线得分、ν 比例夹逼与远点 100'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=186, h=136,
              xlim=(0.0, 6.8), ylim=(-2.6, 6.2),
              xticks=[0, 1, 2, 3, 4, 5, 6], yticks=[-2, 0, 2, 4, 6],
              xlabel='x', ylabel=bi('score d(x)', '得分 d(x)'), shown=False)

    lg = [
        ('lg0', 124, ORANGE, bi('outside', '区域外')),
        ('lg1', 214, PURPLE, bi('border', '边界')),
        ('lg2', 296, TEAL, bi('inside', '内部')),
    ]
    for k, lx, col, txt in lg:
        sc.circle(f'{k}-d', lx + 4, 39, 4.0, fill=col, o=0)
        sc.text(f'{k}-t', lx + 12, 44, txt, size=13, color=col, weight=700, anchor='start', o=0)

    sc.line('zero', ax.X(0.0), ax.Y(0.0), ax.X(6.6), ax.Y(0.0),
            color=GREY, sw=1.3, dash='4 3', o=0)

    wf, rf = float(model['w']), float(model['rho'])
    sc.polyline('line', ax.pts([0.2, 6.5], [wf * 0.2 - rf, wf * 6.5 - rf]),
                color=BLUE, sw=2.2, o=0)

    pts = [
        ('p0', 1, float(model['margins'][0]), ORANGE),
        ('p1', 2, float(model['margins'][1]), PURPLE),
        ('p2', 3, float(model['margins'][2]), TEAL),
        ('p3', 6, float(model['margins'][3]), TEAL),
    ]
    for k, px, py, col in pts:
        sc.circle(k, ax.X(px), ax.Y(py), 5.0, fill=col, stroke=BG, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 244, 62, 148, 136, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 318, 80, f'w = {model["w"]}, ρ = {model["rho"]}', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 318, 105, bi(f'outside {out_frac} ≤ ν = {nu_main}', f'界外 {out_frac} ≤ ν = {nu_main}'),
            size=13, color=ORANGE, weight=700, o=0)
    sc.text('r2', 318, 130, bi(f'ν = {nu_main} ≤ SV {sup_frac}', f'ν = {nu_main} ≤ 支持 {sup_frac}'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 318, 155, bi(f'obj = {model["primal"]}', f'目标值 = {model["primal"]}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 318, 180, f'x = 100 → +{q100[0]}', size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Half-line x ≥ 2 accepts 100; region ≠ diagnosis',
               '半直线 x ≥ 2 连 100 也放行；接受区 ≠ 故障诊断'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Decision line and dashed zero boundary
    s1 = ax.show(1)
    s1.update({
        'zero': {'o': 1, 'stroke': YELLOW}, 'line': {'o': 1, 'stroke': YELLOW},
        'lg0-d': {'o': 1}, 'lg0-t': {'o': 1}, 'lg1-d': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-d': {'o': 1}, 'lg2-t': {'o': 1},
        'p0': {'o': 1}, 'p1': {'o': 1}, 'p2': {'o': 1}, 'p3': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r3': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up four-reading fit, the score line ({model["w"]})x − {model["rho"]} crosses zero at x = 2. Both optimization views give {model["primal"]}.',
                 f'在这个四读数虚构拟合里，得分线 ({model["w"]})x − {model["rho"]} 在 x = 2 处穿过零。原问题与对偶问题给出同一个最优值 {model["primal"]}。'), s1)

    # Step 2: Outside fraction 1/4 <= nu = 3/8 <= support fraction 1/2
    sc.change(bi(f'One reading sits outside, one on the border, and two inside, sandwiching ν between outside share {out_frac} ≤ {nu_main} ≤ support share {sup_frac}.',
                 f'四个读数一外、一界、两内，把参数 ν 夹在界外占比与支持向量占比之间：{out_frac} ≤ {nu_main} ≤ {sup_frac}。'), {
        'zero': {'stroke': GREY}, 'line': {'stroke': BLUE}, 'r3': {'fill': BLUE},
        'p0': {'stroke': YELLOW, 'sw': 2.2}, 'p1': {'stroke': YELLOW, 'sw': 2.2},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Query 100 accepted (392/3, inside)
    sc.change(bi(f'Because a 1D linear rule accepts the whole half-line x ≥ 2, far-off reading 100 scores +{q100[0]} and is still marked inside.',
                 f'由于一维线性规则放行整条半直线 x ≥ 2，极端远点 100 反而拿到 +{q100[0]} 的高分并被判入内部。'), {
        'p0': {'stroke': BG, 'sw': 1.0}, 'p1': {'stroke': BG, 'sw': 1.0},
        'r1': {'fill': ORANGE}, 'r2': {'fill': PURPLE},
        'p2': {'stroke': YELLOW, 'sw': 2.2}, 'p3': {'stroke': YELLOW, 'sw': 2.2},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway & scope
    sc.change(bi('In practice, this score is not a fault probability, ν bounds training counts rather than future alerts, and a region is not a diagnosis.',
                 '实际应用里，该得分并非故障概率，ν 只约束训练计数而非未来告警率，接受区域也不等于原因诊断。'), {
        'p2': {'stroke': BG, 'sw': 1.0}, 'p3': {'stroke': BG, 'sw': 1.0},
        'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('boundary-ties-and-zero-degeneracy', scene_boundary_ties_and_zero_degeneracy),
                 ('nu-bounds-and-halfline-region', scene_nu_bounds_and_halfline_region)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
