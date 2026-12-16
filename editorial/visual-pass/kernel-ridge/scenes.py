import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('kernel-ridge')
fit = ns['fit']
predict = ns['predict']
F = ns['F']

x = [(0, 0), (1, 0), (0, 1)]
y = [1, 3, 3]
model = fit(x, y)
new_preds = predict(model, [(1, 1), (2, 0)])                    # (11/3, 13/3)
resids = tuple(yi - pi for yi, pi in zip(y, model['predictions']))  # (-2/3, 1/3, 1/3)

averaged = fit(x, y, average=True)                              # effective_ridge = 3
equiv = fit(x, y, penalty=3)                                    # same alpha
dup = fit([(0, 0), (0, 0)], [0, 2])                             # alpha = (-1, 1), preds = (1, 1)

ORANGE = '#ffa657'
OUT = R / 'public' / 'anim' / 'kernel-ridge'
dims = {}


def scene_summed_vs_averaged_and_duplicate():
    sc = Scene(bi('How error scaling shifts ridge weights',
                  '误差求和或取平均如何改变岭惩罚强度'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=182, h=136,
              xlim=(-0.55, 2.55), ylim=(-1.2, 1.2),
              xticks=[], yticks=[-1.0, -0.5, 0.0, 0.5, 1.0],
              ylabel=bi('weight α', '样本权重 α'), shown=False)

    # Legend above plot/card
    lg = [
        ('lg0', 124, BLUE, bi('summed', '误差求和')),
        ('lg1', 210, TEAL, bi('averaged', '误差平均')),
        ('lg2', 302, PURPLE, bi('duplicates', '重复输入')),
    ]
    for k, lx, col, txt in lg:
        sc.rect(f'{k}-b', lx, 34, 9, 9, fill=col, stroke=col, sw=1.0, rx=2, o=0)
        sc.text(f'{k}-t', lx + 13, 44, txt, size=13, color=col, weight=700, anchor='start', o=0)

    sc.line('zero', ax.X(-0.5), ax.Y(0.0), ax.X(2.5), ax.Y(0.0),
            color=GREY, sw=1.2, dash='4 3', o=0)

    y_zero = ax.Y(0.0)
    bw = 11
    groups = [
        (0, bi('ρ = 1', 'ρ = 1'), BLUE, model['alpha']),
        (1, bi('ρ = 3', 'ρ = 3'), TEAL, averaged['alpha']),
        (2, bi('dup', '重复点'), PURPLE, dup['alpha']),
    ]
    for g, glbl, col, alphas in groups:
        cx = ax.X(g)
        sc.line(f'xtk-{g}', cx, ax.Y(-1.2), cx, ax.Y(-1.2) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{g}', cx, ax.Y(-1.2) + 18, glbl, size=13, color=GREY, weight=700, o=0)
        m = len(alphas)
        for j, a in enumerate(alphas):
            off = j - (m - 1) / 2.0
            bx = cx + off * (bw + 2)
            yv = ax.Y(float(a))
            top = min(y_zero, yv)
            bh = max(3.0, abs(y_zero - yv))
            sc.rect(f'b-{g}-{j}', bx - bw / 2, top, bw, bh,
                    fill=col, fill_opacity=0.78, stroke=col, sw=1.3, rx=2, o=0)

    # Right summary card
    sc.rect('card', 240, 62, 148, 136, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 314, 80, bi('Effective shift ρ', '实际惩罚强度 ρ'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 314, 105, bi(f'sum: ρ={model["effective_ridge"]}, α₁={model["alpha"][0]}', f'求和: ρ={model["effective_ridge"]}, α₁={model["alpha"][0]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 314, 130, bi(f'avg: ρ={averaged["effective_ridge"]}, α₁={averaged["alpha"][0]}', f'平均: ρ={averaged["effective_ridge"]}, α₁={averaged["alpha"][0]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 314, 155, bi('matches sum λ = 3', '等同求和 λ = 3'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 314, 180, bi(f'dup: ({dup["alpha"][0]}, {dup["alpha"][1]})', f'重复: ({dup["alpha"][0]}, {dup["alpha"][1]})'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Averaging error multiplies ρ by n; ρ > 0 stays solvable',
               '误差取平均会把惩罚放大 n 倍；正惩罚使重复点也可解'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Summed loss penalty=1 -> rho=1
    s1 = ax.show(1)
    s1.update({
        'zero': {'o': 1}, 'lg0-b': {'o': 1}, 'lg0-t': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1}, 'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-0-0': {'o': 1, 'stroke': YELLOW}, 'b-0-1': {'o': 1, 'stroke': YELLOW}, 'b-0-2': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up three-point fit, summing squared errors with penalty 1 sets shift ρ = {model["effective_ridge"]} and first weight {model["alpha"][0]}.',
                 f'在这个三点虚构拟合里，对平方误差求和并取惩罚 1 时，实际强度 ρ = {model["effective_ridge"]}，首个权重为 {model["alpha"][0]}。'), s1)

    # Step 2: Averaged loss penalty=1 -> rho=3 (matches summed penalty=3)
    sc.change(bi(f'Averaging error over the 3 points multiplies the effective shift to ρ = {averaged["effective_ridge"]}, shrinking the first weight to {averaged["alpha"][0]} (same as sum penalty 3).',
                 f'若对 3 个点的误差取平均，实际惩罚会放大到 ρ = {averaged["effective_ridge"]}，首个权重缩至 {averaged["alpha"][0]}（等同求和下惩罚取 3）。'), {
        'b-0-0': {'stroke': BLUE}, 'b-0-1': {'stroke': BLUE}, 'b-0-2': {'stroke': BLUE}, 'r1': {'fill': BLUE},
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'b-1-0': {'o': 1, 'stroke': YELLOW}, 'b-1-1': {'o': 1, 'stroke': YELLOW}, 'b-1-2': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Duplicate inputs ((0,0),(0,0)) with targets (0,2)
    sc.change(bi('With two identical inputs and targets 0 and 2, the positive shift still solves cleanly: weights (−1, 1) cancel so both predict one.',
                 '面对两个完全相同的输入与目标 0、2，正惩罚仍能唯一求解：权重 (−1, 1) 抵消，两点都预测为一。'), {
        'b-1-0': {'stroke': TEAL}, 'b-1-1': {'stroke': TEAL}, 'b-1-2': {'stroke': TEAL}, 'r2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'b-2-0': {'o': 1, 'stroke': YELLOW}, 'b-2-1': {'o': 1, 'stroke': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, always state whether error is summed or averaged; a positive shift ensures a solve, not a good kernel choice.',
                 '在这个小例子里，必须说明误差是求和还是取平均；正惩罚只保证方程可解，并不保证所选核适合任务。'), {
        'b-2-0': {'stroke': PURPLE}, 'b-2-1': {'stroke': PURPLE}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_centered_krr_fit_and_residuals():
    sc = Scene(bi('Smooth ridge fit and new predictions',
                  '平滑的核岭拟合、残差检验与新点预测'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=182, h=136,
              xlim=(-0.5, 4.5), ylim=(0.0, 5.0),
              xticks=[], yticks=[0, 1, 2, 3, 4, 5],
              ylabel=bi('value', '数值'), shown=False)

    # Legend above plot/card
    lg = [
        ('lg0', 122, ORANGE, bi('target', '目标值')),
        ('lg1', 206, BLUE, bi('fitted', '拟合值')),
        ('lg2', 292, TEAL, bi('new query', '新查询')),
    ]
    for k, lx, col, txt in lg:
        sc.circle(f'{k}-d', lx + 4, 39, 4.0, fill=col, o=0)
        sc.text(f'{k}-t', lx + 13, 44, txt, size=13, color=col, weight=700, anchor='start', o=0)

    xlbls = ['x₀', 'x₁', 'x₂', 'q₀', 'q₁']
    for i, xl in enumerate(xlbls):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0.0), cx, ax.Y(0.0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0.0) + 18, xl, size=13, color=GREY, weight=700, o=0)

    # Residual segments and points for training 0..2
    for i in range(3):
        cx = ax.X(i)
        yy = ax.Y(float(y[i]))
        yp = ax.Y(float(model['predictions'][i]))
        sc.line(f'res-{i}', cx, yy, cx, yp, color=PURPLE, sw=2.4, o=0)
        sc.circle(f'ty-{i}', cx, yy, 4.6, fill=ORANGE, o=0)
        sc.circle(f'tp-{i}', cx, yp, 4.6, fill=BLUE, o=0)

    # New query predictions at 3, 4
    for j, pv in enumerate(new_preds):
        cx = ax.X(3 + j)
        yp = ax.Y(float(pv))
        sc.circle(f'nq-{j}', cx, yp, 5.0, fill=TEAL, o=0)

    # Right summary card
    sc.rect('card', 240, 58, 148, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 314, 76, bi('Penalty 1, centered', '惩罚 1，含截距'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 314, 98, bi(f'fit: {model["predictions"][0]}, {model["predictions"][1]}, {model["predictions"][2]}', f'预测: {model["predictions"][0]}, {model["predictions"][1]}, {model["predictions"][2]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 314, 120, bi(f'gap: {resids[0]}, {resids[1]}, {resids[2]}', f'残差: {resids[0]}, {resids[1]}, {resids[2]}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 314, 142, bi(f'err² {model["sse"]}, size² {model["norm_squared"]}', f'误差 {model["sse"]}，范数 {model["norm_squared"]}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r3b', 314, 164, bi(f'total cost = {model["objective"]}', f'总代价 = {model["objective"]}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 314, 186, bi(f'new: {new_preds[0]}, {new_preds[1]}', f'新点: {new_preds[0]}, {new_preds[1]}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Gaps equal ρ × weight; new points reuse train mean',
               '每条残差都等于 ρ 乘权重；新点预测沿用已存训练均值'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Training targets (1, 3, 3) and fitted predictions (5/3, 8/3, 8/3)
    s1 = ax.show(1)
    for i in range(5):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({
        'lg0-d': {'o': 1}, 'lg0-t': {'o': 1}, 'lg1-d': {'o': 1}, 'lg1-t': {'o': 1},
        'ty-0': {'o': 1}, 'ty-1': {'o': 1}, 'ty-2': {'o': 1},
        'tp-0': {'o': 1, 'fill': YELLOW}, 'tp-1': {'o': 1, 'fill': YELLOW}, 'tp-2': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In our made-up three-point table, a ridge penalty pulls predictions to ({model["predictions"][0]}, {model["predictions"][1]}, {model["predictions"][2]}) instead of chasing every target dot.',
                 f'在这个三点虚构表上，加入岭惩罚会把训练预测拉到 ({model["predictions"][0]}, {model["predictions"][1]}, {model["predictions"][2]})，而不是死追每个目标点。'), s1)

    # Step 2: Residuals y - p = rho * alpha and objective 4/3
    sc.change(bi(f'At the best fit, each leftover gap ({resids[0]}, {resids[1]}, {resids[2]}) matches ρ times its weight, giving total cost {model["objective"]}.',
                 f'在最优解处，每条残差 ({resids[0]}, {resids[1]}, {resids[2]}) 都恰好等于 ρ 乘对应权重，总代价为 {model["objective"]}。'), {
        'tp-0': {'fill': BLUE}, 'tp-1': {'fill': BLUE}, 'tp-2': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'res-0': {'o': 1, 'stroke': YELLOW}, 'res-1': {'o': 1, 'stroke': YELLOW}, 'res-2': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Unseen queries (1,1) and (2,0) -> (11/3, 13/3)
    sc.change(bi(f'Two unseen query points q₀ and q₁ reuse the saved training feature average and baseline, predicting {new_preds[0]} and {new_preds[1]}.',
                 f'两个新查询点 q₀ 与 q₁ 沿用已保存的训练特征均值与基准偏移，分别预测出 {new_preds[0]} 与 {new_preds[1]}。'), {
        'res-0': {'stroke': PURPLE}, 'res-1': {'stroke': PURPLE}, 'res-2': {'stroke': PURPLE},
        'r2': {'fill': PURPLE}, 'r3': {'fill': GREY}, 'r3b': {'fill': GREY},
        'lg2-d': {'o': 1}, 'lg2-t': {'o': 1},
        'nq-0': {'o': 1, 'fill': YELLOW}, 'nq-1': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, each gap equals ρ times its weight, which checks the fit; new queries reuse the training average.',
                 '在这个小例子里，残差与权重的比例关系可核验训练最优解，而预测新点时必须始终沿用训练均值。'), {
        'nq-0': {'fill': TEAL}, 'nq-1': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('summed-vs-averaged-and-duplicate', scene_summed_vs_averaged_and_duplicate),
                 ('centered-krr-fit-and-residuals', scene_centered_krr_fit_and_residuals)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
