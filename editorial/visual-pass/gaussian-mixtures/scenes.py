import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('gaussian-mixtures')
fit = ns['fit']
predict = ns['predict']

xs = (-3, -2, 2, 3)
sep_init = (-1, 1)
stk_init = (0, 0)
model = fit(xs, list(sep_init), rounds=5)
stuck = fit(xs, list(stk_init), rounds=5)
mid_x = 0
mid_resp = predict(model, [mid_x])['responsibilities'][0]
half_lvl = mid_resp[0]
far_x = (0,)
far_means = (0, 1000)
empty = fit(far_x, list(far_means), rounds=2)

ll_sep = [row[2] for row in model['trace']]
ll_stk = [row[2] for row in stuck['trace']]
probe_xs = (-3, -2, 0, 2, 3)
probe_r = predict(model, probe_xs)['responsibilities']

fmt_tup = lambda t: '(' + ', '.join(str(v).replace('-', '−') for v in t) + ')'
xs_s = fmt_tup(xs)
sep_s = fmt_tup(sep_init)
stk_s = fmt_tup(stk_init)
stk_f = f'({stuck["means"][0]:.1f}, {stuck["means"][1]:.1f})'
far_m_s = fmt_tup(far_means)
p1_s = str(probe_xs[1]).replace('-', '−')
p3_s = str(probe_xs[3]).replace('-', '−')

OUT = R / 'public' / 'anim' / 'gaussian-mixtures'
dims = {}


def scene_em_log_likelihood_and_initialization():
    sc = Scene(bi(f'EM log likelihood: {sep_s} vs {stk_s} start',
                  f'EM 对数似然：{sep_s} 与 {stk_s} 起点对比'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=186, h=136,
              xlim=(-0.3, 5.3), ylim=(-18.2, -5.8),
              xticks=[0, 1, 2, 3, 4, 5], yticks=[-18, -15, -12, -9, -6],
              xlabel=bi('EM round', 'EM 轮数'),
              ylabel=bi('log-lik ℓ', '对数似然 ℓ'), shown=False)

    # Legend above plot/card (clear of ax-yl)
    sc.line('lg0-l', 152, 39, 170, 39, color=BLUE, sw=2.2, o=0)
    sc.text('lg0-t', 174, 44, bi(f'start ({sep_init[0]},{sep_init[1]})'.replace('-', '−'),
                                 f'起点 ({sep_init[0]},{sep_init[1]})'.replace('-', '−')),
            size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg1-l', 274, 39, 292, 39, color=RED, sw=2.2, o=0)
    sc.text('lg1-t', 296, 44, bi(f'start ({stk_init[0]},{stk_init[1]})',
                                 f'起点 ({stk_init[0]},{stk_init[1]})'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    rds = list(range(len(ll_sep)))
    sc.polyline('sep-l', ax.pts(rds, ll_sep), color=BLUE, sw=2.3, o=0)
    sc.polyline('stk-l', ax.pts(rds, ll_stk), color=RED, sw=2.3, dash='5 3', o=0)
    for r in rds:
        sc.circle(f'sep-{r}', ax.X(r), ax.Y(ll_sep[r]), 4.0, fill=BLUE, o=0)
        sc.circle(f'stk-{r}', ax.X(r), ax.Y(ll_stk[r]), 3.8, fill=RED, o=0)

    # Right summary card
    sc.rect('card', 244, 62, 146, 136, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 80, bi(f'var={int(model["variance"])}, {model["rounds_completed"]} rnds',
                               f'方差={int(model["variance"])}，{model["rounds_completed"]} 轮'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 105, f'ℓ₀ = {ll_sep[0]:.3f}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 317, 130, f'ℓ₅ = {ll_sep[-1]:.3f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 317, 155, f'μ = ±{model["means"][1]:.4f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 317, 180, bi(f'stuck: {ll_stk[-1]:.3f}', f'驻点: {ll_stk[-1]:.3f}'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Nondecreasing ℓ ≠ global optimum; initialization matters',
               '对数似然不降不证全局最优；初始化会产生影响'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial separated start (-1, 1) at round 0
    s1 = ax.show(1)
    s1.update({
        'lg0-l': {'o': 1}, 'lg0-t': {'o': 1},
        'sep-0': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On {xs_s} with fixed variance {int(model["variance"])}, separated means {sep_s} start at log likelihood {ll_sep[0]:.6f}.',
                 f'在 {xs_s} 与固定方差 {int(model["variance"])} 下，分开初始均值 {sep_s} 的起始对数似然为 {ll_sep[0]:.6f}。'), s1)

    # Step 2: 5 EM rounds raise log likelihood to -6.948251, means to +-2.499908
    sc.change(bi(f'Five EM rounds raise log likelihood to {ll_sep[-1]:.6f} and move means to ({model["means"][0]:.6f}, {model["means"][1]:.6f}) with equal weights ({model["weights"][0]:.1f}, {model["weights"][1]:.1f}).',
                 f'五轮 EM 将对数似然升至 {ll_sep[-1]:.6f}，均值移至 ({model["means"][0]:.6f}, {model["means"][1]:.6f})，权重各 {model["weights"][0]:.1f}。'), {
        'sep-0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'sep-l': {'o': 1, 'stroke': YELLOW},
        'sep-1': {'o': 1}, 'sep-2': {'o': 1}, 'sep-3': {'o': 1}, 'sep-4': {'o': 1}, 'sep-5': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Identical initialization (0, 0) stays flat at -16.675754
    sc.change(bi(f'Starting both means at {stk_s} keeps them stuck at {stk_f} across all {stuck["rounds_completed"]} rounds with flat log likelihood {ll_stk[-1]:.6f}.',
                 f'若两初始均值都设为 {stk_s}，{stuck["rounds_completed"]} 轮后仍停在 {stk_f}，似然恒为 {ll_stk[-1]:.6f}。'), {
        'sep-l': {'stroke': BLUE}, 'sep-5': {'fill': BLUE}, 'r2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1},
        'stk-l': {'o': 1, 'stroke': YELLOW},
        **{f'stk-{r}': {'o': 1, 'fill': YELLOW} for r in rds},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'Status "{model["status"]}" only records {model["rounds_completed"]} completed rounds, not convergence or global optimality; identical components need not separate.',
                 f'状态 "{model["status"]}" 只表示完成了 {model["rounds_completed"]} 轮，不是收敛或全局最优证明；重合成分不会自动分开。'), {
        'stk-l': {'stroke': RED},
        **{f'stk-{r}': {'fill': RED} for r in rds},
        'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_soft_responsibilities_and_empty_stop():
    sc = Scene(bi('Soft responsibilities & numerical empty stop',
                  '成分 1 软责任度与数值空成分停止'), h=340)

    ax = Axes(sc, 'ax', x=48, y=48, w=186, h=126,
              xlim=(-0.6, 4.6), ylim=(0.0, 1.15),
              xticks=[], yticks=[0.0, 0.5, 1.0],
              xlabel='x', ylabel=bi('resp r₁(x)', '责任度 r₁(x)'), shown=False)

    # Dashed 0.5 line
    sc.line('half', ax.X(-0.5), ax.Y(half_lvl), ax.X(4.5), ax.Y(half_lvl),
            color=GREY, sw=1.3, dash='4 3', o=0)

    y0 = ax.Y(0.0)
    bw = 22
    cols = [BLUE, BLUE, PURPLE, TEAL, TEAL]
    for i, (xv, rr, col) in enumerate(zip(probe_xs, probe_r, cols)):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y0 + 18, str(xv).replace('-', '−'), size=13, color=GREY, weight=700, o=0)
        r1 = rr[1]
        yt = ax.Y(r1)
        bh = max(4.0, y0 - yt)
        sc.rect(f'b-{i}', cx - bw / 2, y0 - bh, bw, bh,
                fill=col, fill_opacity=0.78, stroke=col, sw=1.3, rx=2, o=0)

    # Separate strip below axes for far-component empty-stop case
    sc.rect('strip', 20, 218, 366, 44, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    fx0, fx1, fy = 58, 174, 246
    sc.line('far-l', fx0 + 6, fy, fx1 - 6, fy, color=RED, sw=1.8, dash='3 3', o=0)
    sc.circle('far-p0', fx0, fy, 4.5, fill=RED, stroke=BG, sw=1.0, o=0)
    sc.circle('far-p1', fx1, fy, 4.5, fill=BG, stroke=RED, sw=1.8, o=0)
    sc.text('far-t0', fx0, fy - 11, f'x={far_x[0]}', size=13, color=RED, weight=700, o=0)
    sc.text('far-t1', fx1, fy - 11, f'μ={far_means[1]}', size=13, color=RED, weight=700, o=0)
    sc.text('far-n', 292, 244, bi('N₁ = 0', '计数 = 0'), size=13, color=RED, weight=700, o=0)

    # Right summary card
    sc.rect('card', 244, 48, 146, 126, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 65, bi('soft r = (r₀, r₁)', '软责任度 (r₀, r₁)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 89, f'x={p1_s}: r₁≈{probe_r[1][1]:.4f}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 317, 113, f'x={mid_x}: ({mid_resp[0]:.1f}, {mid_resp[1]:.1f})', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 317, 137, f'x={p3_s}: r₁≈{probe_r[3][1]:.4f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 317, 161, bi(f'far {far_means[1]}: {empty["rounds_completed"]} rnds', f'远 {far_means[1]}: {empty["rounds_completed"]} 轮停'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 272, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 272 + 19 + 5,
            bi('Soft posterior ≠ verified class; underflow stops cleanly',
               '软后验不等于核实类别；数值下溢时显式停止'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Highlight ONLY -2 (b-1) and 2 (b-3); show -3 (b-0) and 3 (b-4) in normal color
    s1 = ax.show(1)
    for i in range(len(probe_xs)):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({
        'half': {'o': 1},
        'b-0': {'o': 1}, 'b-1': {'o': 1, 'stroke': YELLOW},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'b-4': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Under the fitted symmetric means, observations {p1_s} and {p3_s} receive component-1 responsibilities ≈ {probe_r[1][1]:.4f} and {probe_r[3][1]:.4f}.',
                 f'在对称拟合均值下，观测 {p1_s} 与 {p3_s} 对成分 1 的责任度分别约为 {probe_r[1][1]:.4f} 和 {probe_r[3][1]:.4f}。'), s1)

    # Step 2: Midpoint x=0 splits 0.5 / 0.5
    sc.change(bi(f'At midpoint x = {mid_x}, equal weights and symmetric means give responsibility ({mid_resp[0]:.1f}, {mid_resp[1]:.1f}) on the dashed {half_lvl:.1f} line.',
                 f'中点 x = {mid_x} 处权重相等且均值对称，责任度恰好落在 {half_lvl:.1f} 虚线上，为 ({mid_resp[0]:.1f}, {mid_resp[1]:.1f})。'), {
        'b-1': {'stroke': BLUE}, 'b-3': {'stroke': TEAL},
        'r1': {'fill': BLUE}, 'r3': {'fill': TEAL},
        'half': {'stroke': YELLOW},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Numerical empty component stop on ([0], [0, 1000])
    sc.change(bi(f'For x = ({far_x[0]}) with means {far_m_s}, the far component underflows to effective count 0 and stops at {empty["rounds_completed"]} rounds ({empty["status"]}).',
                 f'观测 ({far_x[0]}) 配均值 {far_m_s} 时，远成分有效计数下溢为零，完成 {empty["rounds_completed"]} 轮即显式停止（{empty["status"]}）。'), {
        'half': {'stroke': GREY}, 'b-2': {'stroke': PURPLE}, 'r2': {'fill': PURPLE},
        'strip': {'o': 1},
        'far-l': {'o': 1, 'stroke': YELLOW}, 'far-p0': {'o': 1, 'fill': YELLOW},
        'far-p1': {'o': 1, 'stroke': YELLOW}, 'far-t0': {'o': 1, 'fill': YELLOW},
        'far-t1': {'o': 1, 'fill': YELLOW}, 'far-n': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Responsibilities reflect model uncertainty under fixed variance, not verified physical modes; an explicit stop records lost numerical resolution.',
                 '责任度反映固定方差下当前模型的不确定性，而非已核实的物理模式；显式停止记录了数值分辨率的丧失。'), {
        'far-l': {'stroke': RED}, 'far-p0': {'fill': RED}, 'far-p1': {'stroke': RED},
        'far-t0': {'fill': RED}, 'far-t1': {'fill': RED}, 'far-n': {'fill': RED},
        'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('em-log-likelihood-and-initialization', scene_em_log_likelihood_and_initialization),
                 ('soft-responsibilities-and-empty-stop', scene_soft_responsibilities_and_empty_stop)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
