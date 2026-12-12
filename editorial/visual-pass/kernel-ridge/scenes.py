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

OUT = R / 'public' / 'anim' / 'kernel-ridge'
dims = {}


def scene_summed_vs_averaged_and_duplicate():
    sc = Scene(bi('Loss scaling (ρ = λ vs nλ) & singular Gram',
                  '损失缩放（ρ = λ 对 nλ）与奇异 Gram'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=186, h=136,
              xlim=(-0.55, 2.55), ylim=(-1.2, 1.2),
              xticks=[], yticks=[-1.0, -0.5, 0.0, 0.5, 1.0],
              ylabel=bi('coeff α_i', '系数 α_i'), shown=False)

    # Legend above plot/card (clear of ax-yl)
    lg = [
        ('lg0', 132, BLUE, bi('sum λ=1', '求和 λ=1')),
        ('lg1', 216, TEAL, bi('avg λ=1', '平均 λ=1')),
        ('lg2', 300, PURPLE, bi('dup K_c=0', '重复点 K_c=0')),
    ]
    for k, lx, col, txt in lg:
        sc.rect(f'{k}-b', lx, 34, 9, 9, fill=col, stroke=col, sw=1.0, rx=2, o=0)
        sc.text(f'{k}-t', lx + 13, 44, txt, size=13, color=col, weight=700, anchor='start', o=0)

    sc.line('zero', ax.X(-0.5), ax.Y(0.0), ax.X(2.5), ax.Y(0.0),
            color=GREY, sw=1.2, dash='4 3', o=0)

    y_zero = ax.Y(0.0)
    bw = 11
    groups = [
        (0, bi('ρ=1', 'ρ=1'), BLUE, model['alpha']),
        (1, bi('ρ=3', 'ρ=3'), TEAL, averaged['alpha']),
        (2, bi('dup', '重复'), PURPLE, dup['alpha']),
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
    sc.rect('card', 244, 62, 144, 136, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 80, bi('Effective ridge ρ', '有效岭平移 ρ'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 105, bi(f'sum: ρ={model["effective_ridge"]}, α₀={model["alpha"][0]}', f'求和: ρ={model["effective_ridge"]}, α₀={model["alpha"][0]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 316, 130, bi(f'avg: ρ={averaged["effective_ridge"]}, α₀={averaged["alpha"][0]}', f'平均: ρ={averaged["effective_ridge"]}, α₀={averaged["alpha"][0]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 316, 155, bi('same as sum λ=3', '同求和 λ=3 解'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 316, 180, bi(f'dup: α=({dup["alpha"][0]},{dup["alpha"][1]})', f'重复: α=({dup["alpha"][0]},{dup["alpha"][1]})'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('ρ enters (K_c+ρI)α=y_c; positive ρ ensures invertibility',
               'ρ 进入 (K_c+ρI)α=y_c；正 ρ 保证系统正定可逆'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Summed loss penalty=1 -> rho=1
    s1 = ax.show(1)
    s1.update({
        'zero': {'o': 1}, 'lg0-b': {'o': 1}, 'lg0-t': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1}, 'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-0-0': {'o': 1, 'stroke': YELLOW}, 'b-0-1': {'o': 1, 'stroke': YELLOW}, 'b-0-2': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Under summed loss with penalty λ = 1, effective_ridge ρ = {model["effective_ridge"]} and α = ({model["alpha"][0]}, {model["alpha"][1]}, {model["alpha"][2]}).',
                 f'求和损失下 penalty λ = 1 时，effective_ridge ρ = {model["effective_ridge"]}，系数 α = ({model["alpha"][0]}, {model["alpha"][1]}, {model["alpha"][2]})。'), s1)

    # Step 2: Averaged loss penalty=1 -> rho=3 (matches summed penalty=3)
    sc.change(bi(f'With average=True (n=3), ρ = nλ = {averaged["effective_ridge"]}: coefficients shrink to ({averaged["alpha"][0]}, {averaged["alpha"][1]}, {averaged["alpha"][2]}), identical to summed penalty = 3.',
                 f'取 average=True（n=3）时 ρ = nλ = {averaged["effective_ridge"]}，系数缩至 ({averaged["alpha"][0]}, {averaged["alpha"][1]}, {averaged["alpha"][2]})，同求和 λ=3。'), {
        'b-0-0': {'stroke': BLUE}, 'b-0-1': {'stroke': BLUE}, 'b-0-2': {'stroke': BLUE}, 'r1': {'fill': BLUE},
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'b-1-0': {'o': 1, 'stroke': YELLOW}, 'b-1-1': {'o': 1, 'stroke': YELLOW}, 'b-1-2': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Duplicate inputs ((0,0),(0,0)) with targets (0,2) -> K_c = 0, shifted K_c + I invertible
    a_dup = ', '.join(str(v).replace('-', '−') for v in dup["alpha"])
    sc.change(bi(f'Duplicate (0,0), targets (0,2): centered K = 0 is singular, but centered K + I gives α = ({a_dup}), cancelling in feature space; predictions ({dup["predictions"][0]}, {dup["predictions"][1]}).',
                 f'重复输入 (0,0)、目标 (0,2)：中心化 K = 0 奇异，但中心化 K + I 仍得 α = ({a_dup})（在特征空间中抵消），预测 ({dup["predictions"][0]}, {dup["predictions"][1]})。'), {
        'b-1-0': {'stroke': TEAL}, 'b-1-1': {'stroke': TEAL}, 'b-1-2': {'stroke': TEAL}, 'r2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'b-2-0': {'o': 1, 'stroke': YELLOW}, 'b-2-1': {'o': 1, 'stroke': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Always state whether loss is summed or averaged (ρ = λ vs nλ); positive ρ makes the shifted system invertible without proving kernel suitability.',
                 '必须说明损失是求和还是取平均（ρ = λ 对 nλ）；正 ρ 保证平移系统可逆，但不证明核适合任务。'), {
        'b-2-0': {'stroke': PURPLE}, 'b-2-1': {'stroke': PURPLE}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_centered_krr_fit_and_residuals():
    sc = Scene(bi('Centered KRR fit, residuals & new queries',
                  '中心化 KRR 拟合、残差与新查询'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=186, h=136,
              xlim=(-0.5, 4.5), ylim=(0.0, 5.0),
              xticks=[], yticks=[0, 1, 2, 3, 4, 5],
              ylabel=bi('value', '数值'), shown=False)

    # Legend above plot/card (clear of ax-yl)
    lg = [
        ('lg0', 132, RED, bi('target y', '目标 y')),
        ('lg1', 216, BLUE, bi('train fit', '训练拟合')),
        ('lg2', 302, TEAL, bi('new q', '新查询')),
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
        sc.circle(f'ty-{i}', cx, yy, 4.6, fill=RED, o=0)
        sc.circle(f'tp-{i}', cx, yp, 4.6, fill=BLUE, o=0)

    # New query predictions at 3, 4
    for j, pv in enumerate(new_preds):
        cx = ax.X(3 + j)
        yp = ax.Y(float(pv))
        sc.circle(f'nq-{j}', cx, yp, 5.0, fill=TEAL, o=0)

    # Right summary card
    sc.rect('card', 244, 58, 144, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 76, bi('λ=1, intercept', 'λ=1，含截距'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 98, f'p: {model["predictions"][0]}, {model["predictions"][1]}, {model["predictions"][2]}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 316, 120, f'r: {resids[0]}, {resids[1]}, {resids[2]}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 316, 142, f'SSE={model["sse"]}, ‖w‖²={model["norm_squared"]}', size=13, color=GREY, weight=700, o=0)
    sc.text('r3b', 316, 164, f'J = {model["objective"]}', size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 316, 186, bi(f'new: {new_preds[0]}, {new_preds[1]}', f'新: {new_preds[0]}, {new_preds[1]}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('r = ρα certifies optimality; new queries reuse train mean',
               '残差 r = ρα 验证最优性；新查询沿用已存训练均值'),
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
    sc.change(bi(f'With penalty 1 and unpenalized intercept, targets (1, 3, 3) fit to ({model["predictions"][0]}, {model["predictions"][1]}, {model["predictions"][2]}), stopping short of interpolation.',
                 f'惩罚为 1 且含无惩罚截距时，目标 (1, 3, 3) 拟合为 ({model["predictions"][0]}, {model["predictions"][1]}, {model["predictions"][2]})，有意不完全插值。'), s1)

    # Step 2: Residuals y - p = rho * alpha and objective 4/3
    sc.change(bi(f'Every residual equals ρα_i = ({resids[0]}, {resids[1]}, {resids[2]}), giving SSE = {model["sse"]}, ‖w‖² = {model["norm_squared"]}, and summed objective = {model["objective"]}.',
                 f'每条残差都满足 y_i − p_i = ρα_i = ({resids[0]}, {resids[1]}, {resids[2]})，SSE = {model["sse"]}、‖w‖² = {model["norm_squared"]}、求和目标 = {model["objective"]}。'), {
        'tp-0': {'fill': BLUE}, 'tp-1': {'fill': BLUE}, 'tp-2': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'res-0': {'o': 1, 'stroke': YELLOW}, 'res-1': {'o': 1, 'stroke': YELLOW}, 'res-2': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Unseen queries (1,1) and (2,0) -> (11/3, 13/3)
    sc.change(bi(f'New queries (1,1) and (2,0) reuse the saved training feature mean and target offset, predicting {new_preds[0]} and {new_preds[1]}.',
                 f'新查询 (1,1) 与 (2,0) 沿用已保存的训练特征均值和目标偏移，分别预测 {new_preds[0]} 与 {new_preds[1]}。'), {
        'res-0': {'stroke': PURPLE}, 'res-1': {'stroke': PURPLE}, 'res-2': {'stroke': PURPLE},
        'r2': {'fill': PURPLE}, 'r3': {'fill': GREY}, 'r3b': {'fill': GREY},
        'lg2-d': {'o': 1}, 'lg2-t': {'o': 1},
        'nq-0': {'o': 1, 'fill': YELLOW}, 'nq-1': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('The residual identity r = ρα certifies optimality of the training solve; new points must always center with the saved training mean.',
                 '残差恒等式 r = ρα 验证了训练解的最优性；新查询必须始终使用已保存的训练均值中心化。'), {
        'nq-0': {'fill': TEAL}, 'nq-1': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('summed-vs-averaged-and-duplicate', scene_summed_vs_averaged_and_duplicate),
                 ('centered-krr-fit-and-residuals', scene_centered_krr_fit_and_residuals)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
