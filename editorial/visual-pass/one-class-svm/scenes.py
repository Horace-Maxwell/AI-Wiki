import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('one-class-svm')
fit = ns['fit']
predict = ns['predict']
F = ns['F']

nu_main, nu_tied, nu_zero = F(3, 8), F(1, 3), F(1, 2)
model = fit((1, 2, 3, 6), nu_main)                              # alpha=(2/3,1/3,0,0), w=4/3, rho=8/3, P=D=-8/9
q100 = predict(model, (100,))[0]                                # (392/3, 'inside')
q100_zh = '内部' if q100[1] == 'inside' else q100[1]
tied = fit((2, 2, 2), nu_tied)                                  # alpha=(1,0,0), w=2, rho=4, margins=(0,0,0)
zero = fit((-1, 1), nu_zero)                                    # alpha=(1/2,1/2), w=0, rho=0, predict(0)=(0,'boundary')
out_frac = F(sum(m < 0 for m in model['margins']), len(model['margins']))
n_sup = sum(a > 0 for a in model['alpha'])
sup_frac = F(n_sup, len(model['alpha']))

OUT = R / 'public' / 'anim' / 'one-class-svm'
dims = {}


def scene_boundary_ties_and_zero_degeneracy():
    sc = Scene(bi('Dual α: main case, boundary ties & w = ρ = 0',
                  '对偶 α：主例、边界并列与零退化'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=186, h=136,
              xlim=(-0.55, 2.55), ylim=(0.0, 1.15),
              xticks=[], yticks=[0.0, 0.5, 1.0],
              ylabel=bi('dual α_i', '对偶 α_i'), shown=False)

    # Legend above plot/card (clear of ax-yl)
    lg = [
        ('lg0', 132, BLUE, '(1,2,3,6)'),
        ('lg1', 218, TEAL, '(2,2,2)'),
        ('lg2', 292, RED, '(−1,1)'),
    ]
    for k, lx, col, txt in lg:
        sc.rect(f'{k}-b', lx, 34, 9, 9, fill=col, stroke=col, sw=1.0, rx=2, o=0)
        sc.text(f'{k}-t', lx + 13, 44, txt, size=13, color=col, weight=700, anchor='start', o=0)

    y0 = ax.Y(0.0)
    bw = 10
    groups = [
        (0, f'ν={nu_main}', BLUE, model['alpha']),
        (1, f'ν={nu_tied}', TEAL, tied['alpha']),
        (2, f'ν={nu_zero}', RED, zero['alpha']),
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
    sc.text('ch', 316, 80, 'Σα=1, 0≤α≤C', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 105, f'C={model["cap"]}: {model["alpha"][0]},{model["alpha"][1]},{model["alpha"][2]},{model["alpha"][3]}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 316, 130, bi(f'tied: α=({tied["alpha"][0]},{tied["alpha"][1]},{tied["alpha"][2]})', f'并列: α=({tied["alpha"][0]},{tied["alpha"][1]},{tied["alpha"][2]})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 316, 155, bi('all 3 on border', '三点全在边界'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 316, 180, f'(−1,1): w={zero["w"]}, ρ={zero["rho"]}', size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Boundary ⇏ SV; w = 0: distance undefined',
               '边界点未必是支持向量；w = 0 时几何距离无定义'),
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
    sc.change(bi(f'For (1,2,3,6) at ν = {nu_main}, cap C = {model["cap"]}: α = ({model["alpha"][0]}, {model["alpha"][1]}, {model["alpha"][2]}, {model["alpha"][3]}), so row 0 is capped, row 1 is free and fixes ρ = {model["rho"]}.',
                 f'(1,2,3,6) 取 ν = {nu_main} 时上限 C = {model["cap"]}：α = ({model["alpha"][0]}, {model["alpha"][1]}, {model["alpha"][2]}, {model["alpha"][3]})，行 0 达上限，行 1 自由并定 ρ = {model["rho"]}。'), s1)

    # Step 2: Tied case (2,2,2), nu=1/3 -> alpha=(1,0,0), all 3 margins=0, support=(0,)
    sc.change(bi(f'On tied (2,2,2) at ν = {nu_tied}, α = ({tied["alpha"][0]}, {tied["alpha"][1]}, {tied["alpha"][2]}) with w = {tied["w"]}, ρ = {tied["rho"]}: all three margins are 0, yet only row 0 is a support vector.',
                 f'并列数据 (2,2,2) 取 ν = {nu_tied} 时，α = ({tied["alpha"][0]}, {tied["alpha"][1]}, {tied["alpha"][2]})、w = {tied["w"]}、ρ = {tied["rho"]}：三点余量全为 0，却只有行 0 是支持向量。'), {
        'b-0-0': {'stroke': BLUE}, 'b-0-1': {'stroke': BLUE},
        'b-0-2': {'fill': BLUE, 'stroke': BLUE}, 'b-0-3': {'fill': BLUE, 'stroke': BLUE},
        'r1': {'fill': BLUE},
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'b-1-0': {'o': 1, 'stroke': YELLOW},
        'b-1-1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'b-1-2': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Zero degeneracy (-1,1), nu=1/2 -> alpha=(1/2,1/2), w=0, rho=0
    sc.change(bi(f'On (−1, 1) at ν = {nu_zero}, α = ({zero["alpha"][0]}, {zero["alpha"][1]}) cancels to w = {zero["w"]} and ρ = {zero["rho"]}: every scalar query scores 0 (boundary).',
                 f'(−1, 1) 取 ν = {nu_zero} 时，α = ({zero["alpha"][0]}, {zero["alpha"][1]}) 抵消为 w = {zero["w"]}、ρ = {zero["rho"]}：所有标量查询都得 0（边界）。'), {
        'b-1-0': {'stroke': TEAL}, 'b-1-1': {'fill': TEAL, 'stroke': TEAL}, 'b-1-2': {'fill': TEAL, 'stroke': TEAL},
        'r2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'b-2-0': {'o': 1, 'stroke': YELLOW}, 'b-2-1': {'o': 1, 'stroke': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Boundary points need not all be support vectors, a capped coefficient need not be strictly outside, and w = 0 leaves geometric distance undefined.',
                 '边界点不一定都是支持向量，达到上限的点也不一定严格在区域外；当 w = 0 时几何距离无定义。'), {
        'b-2-0': {'stroke': RED}, 'b-2-1': {'stroke': RED}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_nu_bounds_and_halfline_region():
    sc = Scene(bi(f'Score d(x) = ({model["w"]})x − {model["rho"]} & ν-bounds',
                  f'判别函数 d(x) = ({model["w"]})x − {model["rho"]} 与 ν 上下界'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=186, h=136,
              xlim=(0.0, 6.8), ylim=(-2.6, 6.2),
              xticks=[0, 1, 2, 3, 4, 5, 6], yticks=[-2, 0, 2, 4, 6],
              xlabel='x', ylabel='d(x)', shown=False)

    # Legend above plot/card (clear of ax-yl)
    lg = [
        ('lg0', 112, RED, bi('outside', '区域外')),
        ('lg1', 206, PURPLE, bi('border', '边界')),
        ('lg2', 290, TEAL, bi('inside', '内部')),
    ]
    for k, lx, col, txt in lg:
        sc.circle(f'{k}-d', lx + 4, 39, 4.0, fill=col, o=0)
        sc.text(f'{k}-t', lx + 12, 44, txt, size=13, color=col, weight=700, anchor='start', o=0)

    # Zero boundary line
    sc.line('zero', ax.X(0.0), ax.Y(0.0), ax.X(6.6), ax.Y(0.0),
            color=GREY, sw=1.3, dash='4 3', o=0)

    # Decision line d(x) = w*x - rho
    wf, rf = float(model['w']), float(model['rho'])
    sc.polyline('line', ax.pts([0.2, 6.5], [wf * 0.2 - rf, wf * 6.5 - rf]),
                color=BLUE, sw=2.2, o=0)

    # Training points
    pts = [
        ('p0', 1, float(model['margins'][0]), RED),
        ('p1', 2, float(model['margins'][1]), PURPLE),
        ('p2', 3, float(model['margins'][2]), TEAL),
        ('p3', 6, float(model['margins'][3]), TEAL),
    ]
    for k, px, py, col in pts:
        sc.circle(k, ax.X(px), ax.Y(py), 5.0, fill=col, stroke=BG, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 244, 62, 148, 136, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 318, 80, f'w={model["w"]}, ρ={model["rho"]}', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 318, 105, bi(f'outside {out_frac} ≤ ν={nu_main}', f'区域外 {out_frac} ≤ ν={nu_main}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 318, 130, bi(f'ν={nu_main} ≤ SV {sup_frac}', f'ν={nu_main} ≤ 支持 {sup_frac}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 318, 155, f'P = D = {model["primal"]}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 318, 180, bi(f'q=100 → {q100[0]}', f'q=100 → {q100[0]}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Half-line x ≥ 2 accepts 100; region ≠ diagnosis',
               '半直线 x ≥ 2 接受 100；接受区域不是故障诊断'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Decision line and dashed zero boundary
    s1 = ax.show(1)
    s1.update({
        'zero': {'o': 1, 'stroke': YELLOW}, 'line': {'o': 1, 'stroke': YELLOW},
        'lg0-d': {'o': 1}, 'lg0-t': {'o': 1}, 'lg1-d': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-d': {'o': 1}, 'lg2-t': {'o': 1},
        'p0': {'o': 1}, 'p1': {'o': 1}, 'p2': {'o': 1}, 'p3': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r3': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'For (1,2,3,6) at ν = {nu_main}, d(x) = ({model["w"]})x − {model["rho"]} crosses the dashed zero line at x = 2, with P = D = {model["primal"]} (negative from −ρ).',
                 f'(1,2,3,6) 取 ν={nu_main}，d(x)=({model["w"]})x−{model["rho"]} 在 x=2 跨零虚线，P=D={model["primal"]}（因含 −ρ）。'), s1)

    # Step 2: Outside fraction 1/4 <= nu = 3/8 <= support fraction 1/2
    sc.change(bi(f'Margins ({model["margins"][0]}, {model["margins"][1]}, {model["margins"][2]}, {model["margins"][3]}) put 1 outside ({out_frac}), 2 on boundary, and 3, 6 inside: {out_frac} ≤ ν = {nu_main} ≤ {sup_frac} ({n_sup} support vectors).',
                 f'余量 ({model["margins"][0]}, {model["margins"][1]}, {model["margins"][2]}, {model["margins"][3]})：1 在外({out_frac})、2 在界、3 与 6 在内，{out_frac} ≤ ν={nu_main} ≤ {sup_frac}（{n_sup} 个支持向量）。'), {
        'zero': {'stroke': GREY}, 'line': {'stroke': BLUE}, 'r3': {'fill': BLUE},
        'p0': {'stroke': YELLOW, 'sw': 2.2}, 'p1': {'stroke': YELLOW, 'sw': 2.2},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Query 100 accepted (392/3, inside)
    sc.change(bi(f'Because the linear region accepts every x ≥ 2, query 100 receives margin {q100[0]} ({q100[1]}): a half-line cannot bound both sides.',
                 f'因为线性区域接受所有 x ≥ 2，查询 100 得余量 {q100[0]}（{q100_zh}）：半直线无法同时在两侧设界。'), {
        'p0': {'stroke': BG, 'sw': 1.0}, 'p1': {'stroke': BG, 'sw': 1.0},
        'r1': {'fill': RED}, 'r2': {'fill': PURPLE},
        'p2': {'stroke': YELLOW, 'sw': 2.2}, 'p3': {'stroke': YELLOW, 'sw': 2.2},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('The decision score is an unnormalized margin, not an anomaly probability, and ν constrains training counts at an optimum, not future fault or alert rates.',
                 '判别值是未归一化余量而非异常概率，ν 约束的是最优解处的训练计数而非未来故障或告警的比例。'), {
        'p2': {'stroke': BG, 'sw': 1.0}, 'p3': {'stroke': BG, 'sw': 1.0},
        'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('boundary-ties-and-zero-degeneracy', scene_boundary_ties_and_zero_degeneracy),
                 ('nu-bounds-and-halfline-region', scene_nu_bounds_and_halfline_region)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
