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
    sc = Scene(bi('Why starting centers matter in mixtures',
                  '初始中心不同，混合拟合结果截然不同'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=186, h=136,
              xlim=(-0.3, 5.3), ylim=(-18.2, -5.8),
              xticks=[0, 1, 2, 3, 4, 5], yticks=[-18, -15, -12, -9, -6],
              xlabel=bi('update round', '更新轮数'),
              ylabel=bi('fit score', '拟合得分'), shown=False)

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
    sc.text('ch', 317, 80, bi(f'var {int(model["variance"])}, {model["rounds_completed"]} rounds',
                               f'方差 {int(model["variance"])}，共 {model["rounds_completed"]} 轮'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 105, bi(f'round 0: {ll_sep[0]:.2f}', f'第 0 轮：{ll_sep[0]:.2f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 317, 130, bi(f'round 5: {ll_sep[-1]:.2f}', f'第 5 轮：{ll_sep[-1]:.2f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 317, 155, bi(f'centers ±{model["means"][1]:.6f}', f'中心 ±{model["means"][1]:.6f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 317, 180, bi(f'stuck: {ll_stk[-1]:.2f}', f'卡在 {ll_stk[-1]:.2f}'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Rising score ≠ best fit; duplicate starts do not split',
               '得分不降不代表找到最优；重合的起点不会自动分开'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial separated start (-1, 1) at round 0
    s1 = ax.show(1)
    s1.update({
        'lg0-l': {'o': 1}, 'lg0-t': {'o': 1},
        'sep-0': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Made-up four-point example: with variance fixed at 1, starting two bell centers apart at −1 and 1 begins at fit score {ll_sep[0]:.2f}.',
                 f'四点虚构例子：把方差固定为 1，让两个钟形中心从分开的 −1 和 1 起步，初始拟合得分为 {ll_sep[0]:.2f}。'), s1)

    # Step 2: 5 EM rounds raise log likelihood
    sc.change(bi(f'After {model["rounds_completed"]} update rounds, the fit score climbs to {ll_sep[-1]:.2f} as the two centers settle near ±{model["means"][1]:.6f} with equal 0.5 weights.',
                 f'经过 {model["rounds_completed"]} 轮更新，拟合得分升至 {ll_sep[-1]:.2f}，两个中心移到 ±{model["means"][1]:.6f} 附近，权重各占 0.5。'), {
        'sep-0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'sep-l': {'o': 1, 'stroke': YELLOW},
        'sep-1': {'o': 1}, 'sep-2': {'o': 1}, 'sep-3': {'o': 1}, 'sep-4': {'o': 1}, 'sep-5': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Identical initialization (0, 0) stays flat
    sc.change(bi(f'Start both centers together at (0, 0) instead: symmetry keeps them stuck at 0 with a flat fit score of {ll_stk[-1]:.2f}.',
                 f'若把两个初始中心都放在 (0, 0)，对称性会让它们一直卡在 0，得分横在 {ll_stk[-1]:.2f} 不动。'), {
        'sep-l': {'stroke': BLUE}, 'sep-5': {'fill': BLUE}, 'r2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1},
        'stk-l': {'o': 1, 'stroke': YELLOW},
        **{f'stk-{r}': {'o': 1, 'fill': YELLOW} for r in rds},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'Finishing {model["rounds_completed"]} rounds does not prove convergence or a global peak: in this small example, duplicate starting centers never separate.',
                 f'跑完 {model["rounds_completed"]} 轮并不证明已收敛或全局最优：在这个小例子里，重合的起点永远不会自己分开。'), {
        'stk-l': {'stroke': RED},
        **{f'stk-{r}': {'fill': RED} for r in rds},
        'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_soft_responsibilities_and_empty_stop():
    sc = Scene(bi('Soft shares vs an empty far component',
                  '软归属比例与过远成分的下溢停止'), h=340)

    ax = Axes(sc, 'ax', x=48, y=48, w=186, h=126,
              xlim=(-0.6, 4.6), ylim=(0.0, 1.15),
              xticks=[], yticks=[0.0, 0.5, 1.0],
              xlabel=bi('test point', '测试位置'), ylabel=bi('right-bell share', '右侧成分占比'), shown=False)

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
    sc.rect('strip', 16, 218, 370, 44, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    fx0, fx1, fy = 52, 152, 246
    sc.line('far-l', fx0 + 6, fy, fx1 - 6, fy, color=RED, sw=1.8, dash='3 3', o=0)
    sc.circle('far-p0', fx0, fy, 4.5, fill=RED, stroke=BG, sw=1.0, o=0)
    sc.circle('far-p1', fx1, fy, 4.5, fill=BG, stroke=RED, sw=1.8, o=0)
    sc.text('far-t0', fx0, fy - 11, bi(f'point {far_x[0]}', f'观测 {far_x[0]}'), size=13, color=RED, weight=700, o=0)
    sc.text('far-t1', fx1, fy - 11, bi(f'center {far_means[1]}', f'中心 {far_means[1]}'), size=13, color=RED, weight=700, o=0)
    sc.text('far-n', 286, 244, bi('count → 0, halts', '有效计数归 0 → 停止'), size=13, color=RED, weight=700, o=0)

    # Right summary card
    sc.rect('card', 242, 48, 148, 126, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 65, bi('Right-bell share', '右侧成分归属度'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 89, bi(f'at {p1_s}: ≈ {probe_r[1][1]:.4f}', f'在 {p1_s}：≈ {probe_r[1][1]:.4f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 316, 113, bi(f'at {mid_x}: {mid_resp[0]:.1f} / {mid_resp[1]:.1f}', f'在 {mid_x}：{mid_resp[0]:.1f} 对 {mid_resp[1]:.1f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 316, 137, bi(f'at {p3_s}: ≈ {probe_r[3][1]:.4f}', f'在 {p3_s}：≈ {probe_r[3][1]:.4f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 316, 161, bi(f'far {far_means[1]}: {empty["rounds_completed"]} rounds', f'远 {far_means[1]}：{empty["rounds_completed"]} 轮即停'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 272, 370, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 201, 272 + 19 + 5,
            bi('Soft shares keep uncertainty; 0 count halts',
               '软归属保留不确定性；计数下溢为 0 时显式停止'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Highlight ONLY -2 (b-1) and 2 (b-3)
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
    sc.change(bi(f'Under our two fitted bells, each point gets a soft share (responsibility): {p1_s} gives the right bell {probe_r[1][1]:.4f}, while {p3_s} gives it {probe_r[3][1]:.4f}.',
                 f'在拟合好的两个钟形分布下，每个点都按比例软归属：{p1_s} 归右侧成分约 {probe_r[1][1]:.4f}，{p3_s} 则约 {probe_r[3][1]:.4f}。'), s1)

    # Step 2: Midpoint x=0 splits 0.5 / 0.5
    sc.change(bi(f'Dead center at {mid_x}, both symmetric bells match equally, splitting membership {mid_resp[0]:.1f} and {mid_resp[1]:.1f} instead of forcing a hard choice.',
                 f'在正中间的 {mid_x} 处，两侧对称成分旗鼓相当，归属度恰好 {mid_resp[0]:.1f} 对 {mid_resp[1]:.1f}，保留了不确定性。'), {
        'b-1': {'stroke': BLUE}, 'b-3': {'stroke': TEAL},
        'r1': {'fill': BLUE}, 'r3': {'fill': TEAL},
        'half': {'stroke': YELLOW},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Numerical empty component stop on ([0], [0, 1000])
    sc.change(bi(f'In a separate boundary test with point {far_x[0]} and a center way out at {far_means[1]}, its effective count rounds to 0 and it halts after {empty["rounds_completed"]} rounds.',
                 f'在另一个边界例子里，观测在 {far_x[0]} 而某中心远在 {far_means[1]}，其有效计数下溢为 0，在 {empty["rounds_completed"]} 轮就显式停止。'), {
        'half': {'stroke': GREY}, 'b-2': {'stroke': PURPLE}, 'r2': {'fill': PURPLE},
        'strip': {'o': 1},
        'far-l': {'o': 1, 'stroke': YELLOW}, 'far-p0': {'o': 1, 'fill': YELLOW},
        'far-p1': {'o': 1, 'stroke': YELLOW}, 'far-t0': {'o': 1, 'fill': YELLOW},
        'far-t1': {'o': 1, 'fill': YELLOW}, 'far-n': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Soft shares reflect uncertainty under this model, not proven real categories; halting on a 0 count avoids silent divide-by-zero.',
                 '软归属度只反映当前模型下的不确定性，不等于真实类别；计数下溢为 0 时直接停止，可避免静默除零。'), {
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
