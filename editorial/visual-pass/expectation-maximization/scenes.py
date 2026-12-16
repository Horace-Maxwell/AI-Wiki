import json, math, sys
from fractions import Fraction
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('expectation-maximization')
LOW = ns['LOW']
HIGH = ns['HIGH']
em_mixture_weight = ns['em_mixture_weight']

data = [0, 0, 1, 1, 2, 2, 2]
history = em_mixture_weight(data, initial=0.5, steps=100)
pi0, ll0 = history[0]
pi1, ll1 = history[1]
pi2, ll2 = history[2]
pi10, ll10 = history[10]
pi100, ll100 = history[100]

# Compute exact pi1_frac from rational responsibilities and pi_star from exact derivative root
LOW_F = [Fraction(x).limit_denominator(1000) for x in LOW]
HIGH_F = [Fraction(x).limit_denominator(1000) for x in HIGH]
pi0_f = Fraction(pi0).limit_denominator(1000)
resp0_f = [pi0_f * HIGH_F[k] / ((1 - pi0_f) * LOW_F[k] + pi0_f * HIGH_F[k]) for k in data]
pi1_frac = sum(resp0_f, Fraction(0)) / len(data)

# Derivative d/dw log((1-w)LOW[k] + w HIGH[k]) = 0; k=1 has HIGH[1]==LOW[1] (zero term)
n0 = data.count(0)
n2 = data.count(2)
pi_star = (n2 * LOW_F[0] - n0 * LOW_F[2]) / ((n0 + n2) * (HIGH_F[2] - LOW_F[2]))


def obs_ll(w):
    return math.fsum(math.log((1 - w) * LOW[k] + w * HIGH[k]) for k in data)


resp0 = [pi0 * HIGH[k] / ((1 - pi0) * LOW[k] + pi0 * HIGH[k]) for k in data]


def elbo_q0(w):
    total = 0.0
    for k, r in zip(data, resp0):
        total += r * math.log((w * HIGH[k]) / r) + (1 - r) * math.log(((1 - w) * LOW[k]) / (1 - r))
    return total


ll_star = obs_ll(float(pi_star))
f0_at_pi1 = elbo_q0(pi1)
gap_pi1 = ll1 - f0_at_pi1

OUT = R / 'public' / 'anim' / 'expectation-maximization'
dims = {}


def scene_elbo_touch_and_ascent():
    sc = Scene(bi('Pushing up a floor under the fit score',
                  '先贴住再抬高拟合下界'), h=308)

    ax = Axes(sc, 'ax', x=56, y=50, w=322, h=144,
              xlim=(0.40, 0.72), ylim=(-7.88, -7.66),
              xticks=[0.4, 0.5, 0.6, 0.7], yticks=[-7.85, -7.80, -7.75, -7.70],
              xlabel=bi('high-coin chance', '高概率硬币占比'),
              ylabel=bi('log-likelihood', '对数似然'), shown=False)

    xs = [0.41 + i * (0.71 - 0.41) / 80 for i in range(81)]
    pts_ll = [(ax.X(w), ax.Y(obs_ll(w))) for w in xs if obs_ll(w) >= -7.88]
    pts_f0 = [(ax.X(w), ax.Y(elbo_q0(w))) for w in xs if elbo_q0(w) >= -7.88]

    sc.polyline('c-ll', pts_ll, color=BLUE, sw=2.2, o=0)
    sc.polyline('c-f0', pts_f0, color=TEAL, sw=2.1, dash='5 3', o=0)

    p0x, p0y = ax.X(pi0), ax.Y(ll0)
    sc.circle('d0', p0x, p0y, r=4.2, fill=YELLOW, stroke=YELLOW, o=0)

    p1x, p1y_f = ax.X(pi1), ax.Y(f0_at_pi1)
    p1y_l = ax.Y(ll1)
    sc.line('v-up', p1x, p1y_f, p1x, p1y_l, color=PURPLE, sw=2.2, o=0)
    sc.circle('d1f', p1x, p1y_f, r=3.8, fill=TEAL, stroke=TEAL, o=0)
    sc.circle('d1l', p1x, p1y_l, r=4.2, fill=PURPLE, stroke=PURPLE, o=0)

    # Clear-space labels with short leader lines
    sc.line('ld-ll', ax.X(0.615), ax.Y(obs_ll(0.615)) + 3, ax.X(0.615), ax.Y(-7.702), color=BLUE, sw=1.1, o=0)
    sc.text('l-ll', ax.X(0.615), ax.Y(-7.716), bi('true fit', '真实似然'), size=13, color=BLUE, weight=700, o=0)

    sc.line('ld-f0', ax.X(0.648), ax.Y(elbo_q0(0.648)) + 3, ax.X(0.636), ax.Y(-7.832), color=TEAL, sw=1.1, o=0)
    sc.text('l-f0', ax.X(0.632), ax.Y(-7.828), bi('lower bound', '紧下界'), size=13, color=TEAL, weight=700, anchor='end', o=0)

    sc.line('ld-d0', p0x - 3, p0y - 3, ax.X(0.46), ax.Y(-7.752), color=YELLOW, sw=1.1, o=0)
    sc.text('l-d0', ax.X(0.445), ax.Y(-7.745), bi(f'start {pi0:.1f}', f'起点 {pi0:.1f}'), size=13, color=YELLOW, weight=700, o=0)

    sc.line('ld-d1', p1x, p1y_f + 4, ax.X(0.545), ax.Y(-7.848), color=PURPLE, sw=1.1, o=0)
    sc.text('l-d1', ax.X(0.535), ax.Y(-7.865), bi(f'step 1: {pi1_frac}', f'第 1 步：{pi1_frac}'), size=13, color=PURPLE, weight=700, o=0)

    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('New fit ≥ new bound ≥ old bound = old fit',
               '新似然 ≥ 新下界 ≥ 旧下界 = 旧似然'),
            size=13, color=YELLOW, weight=700, o=0)

    s1 = ax.show(1)
    s1.update({'c-ll': {'o': 1, 'stroke': YELLOW},
               'ld-ll': {'o': 1, 'stroke': YELLOW},
               'l-ll': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Made-up example: seven two-toss batches, each from one of two known coins. The blue curve scores each high-coin chance, peaking at {pi_star}.',
                 f'虚构例子：七批各抛两次，每批来自两枚已知硬币之一，但看不出是哪枚。蓝线给不同高概率硬币占比打分（对数似然），峰值在 {pi_star}。'), s1)

    sc.change(bi(f'At starting guess {pi0:.1f}, the E-step estimates coin odds per batch, forming a dashed lower bound that touches the true score at {ll0:.4f}.',
                 f'在初始猜测 {pi0:.1f} 处，E 步按当前猜测估算每批用了哪枚硬币，造出一条在 {ll0:.4f} 处贴住蓝线的虚线下界。'), {
        'c-ll': {'stroke': BLUE}, 'ld-ll': {'stroke': BLUE}, 'l-ll': {'fill': BLUE},
        'c-f0': {'o': 1, 'stroke': YELLOW},
        'ld-f0': {'o': 1, 'stroke': YELLOW}, 'l-f0': {'o': 1, 'fill': YELLOW},
        'd0': {'o': 1}, 'ld-d0': {'o': 1}, 'l-d0': {'o': 1},
    })

    sc.change(bi(f'The M-step climbs to the peak of that dashed lower bound at {pi1_frac} (about {pi1:.4f}), lifting the bound to {f0_at_pi1:.4f}.',
                 f'M 步固定刚才的估算，爬到虚线下界的最高点 {pi1_frac}（约 {pi1:.4f}），把下界抬高到 {f0_at_pi1:.4f}。'), {
        'c-f0': {'stroke': TEAL}, 'ld-f0': {'stroke': TEAL}, 'l-f0': {'fill': TEAL},
        'd0': {'fill': BLUE, 'stroke': BLUE}, 'ld-d0': {'stroke': GREY}, 'l-d0': {'fill': GREY},
        'd1f': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'ld-d1': {'o': 1, 'stroke': YELLOW}, 'l-d1': {'o': 1, 'fill': YELLOW},
    })

    sc.change(bi(f'Because the true score curve sits above the bound (reaching {ll1:.4f}, {gap_pi1:.4f} higher), each exact two-step update cannot lower the fit.',
                 f'由于真实似然曲线始终不低于下界（此处升至 {ll1:.4f}，高出 {gap_pi1:.4f}），每轮精确更新都不会降低拟合得分。'), {
        'd1f': {'fill': TEAL, 'stroke': TEAL}, 'ld-d1': {'stroke': PURPLE}, 'l-d1': {'fill': PURPLE},
        'v-up': {'o': 1}, 'd1l': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_em_trajectory_and_caveats():
    sc = Scene(bi('Climbing to 5/8, with general limits',
                  '逐步逼近 5/8，以及一般情况的局限'), h=308)

    ax = Axes(sc, 'ax', x=50, y=50, w=330, h=134,
              xlim=(-0.55, 4.55), ylim=(0.44, 0.67),
              xticks=[], yticks=[0.45, 0.50, 0.55, 0.60, 0.65],
              xlabel=bi('update step', '更新步数'),
              ylabel=bi('high-coin chance', '高概率硬币占比'), shown=False)

    y_opt = ax.Y(float(pi_star))
    sc.line('opt', ax.X(-0.5), y_opt, ax.X(4.5), y_opt, color=TEAL, sw=1.4, dash='4 3', o=0)
    sc.text('opt-l', ax.X(1.05), y_opt - 7,
            bi(f'true peak: {pi_star} ({float(pi_star):.4f})', f'真实峰值：{pi_star}（{float(pi_star):.4f}）'),
            size=13, color=TEAL, weight=700, o=0)

    chosen = [(0, pi0, ll0), (1, pi1, ll1), (2, pi2, ll2), (10, pi10, ll10), (100, pi100, ll100)]
    pts = [(ax.X(i), ax.Y(w)) for i, (_, w, _) in enumerate(chosen)]
    sc.polyline('traj', pts[:4], color=BLUE, sw=2.0, o=0)
    sc.polyline('traj2', pts[3:], color=BLUE, sw=2.0, o=0)

    # Offsets keep every label completely clear of the polyline and opt line
    lbl_pos = [(0, 17), (-10, -11), (-6, -11), (0, 18), (0, 18)]
    for i, (st, w, ll) in enumerate(chosen):
        cx, cy = pts[i]
        sc.line(f'xtk-{i}', cx, ax.Y(0.44), cx, ax.Y(0.44) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0.44) + 17, f'{st}', size=13, color=GREY, o=0)
        col = PURPLE if st == 100 else BLUE
        sc.circle(f'd-{i}', cx, cy, r=4.4, fill=col, stroke=col, o=0)
        dx, dy = lbl_pos[i]
        sc.text(f'dl-{i}', cx + dx, cy + dy, f'{w:.4f}', size=13, color=col, weight=700, o=0)

    sc.text('ll-read', ax.X(4.45), ax.Y(0.485),
            bi(f'fit score: {ll0:.4f} → {ll10:.4f}', f'似然得分：{ll0:.4f} → {ll10:.4f}'),
            size=13, color=TEAL, weight=700, anchor='end', o=0)

    sc.rect('bar', 16, 230, 368, 54, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 252,
            bi(f'Single-peak curve here reaches unique best {pi_star}',
               f'本例单峰曲线能到达唯一最优值 {pi_star}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 274,
            bi('In general: may stop at local peak; 0 or 1 starts can stick',
               '一般情况：可能停在局部峰值；0 或 1 起步可能卡住'),
            size=13, color=GREY, o=0)

    s1 = ax.show(1)
    for i in range(5):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'d-0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'dl-0': {'o': 1, 'fill': YELLOW},
               'd-1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'dl-1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this made-up two-coin example, starting at {pi0:.4f}, the first update jumps to {pi1_frac} (about {pi1:.4f}).',
                 f'在这个两硬币虚构例子里，从 {pi0:.4f} 出发，第 1 步更新跳到 {pi1_frac}（约 {pi1:.4f}）。'), s1)

    sc.change(bi(f'Steps 2 and 10 climb further to {pi2:.4f} and {pi10:.4f}, and the fit score keeps rising.',
                 f'第 2 步和第 10 步继续升至 {pi2:.4f} 与 {pi10:.4f}，拟合得分持续上升。'), {
        'd-0': {'fill': BLUE, 'stroke': BLUE}, 'dl-0': {'fill': BLUE},
        'd-1': {'fill': BLUE, 'stroke': BLUE}, 'dl-1': {'fill': BLUE},
        'traj': {'o': 1},
        'd-2': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'dl-2': {'o': 1, 'fill': YELLOW},
        'd-3': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'dl-3': {'o': 1, 'fill': YELLOW},
        'll-read': {'o': 1, 'fill': YELLOW},
    })

    sc.change(bi(f'By step 100, the estimate reaches {pi100:.4f}, matching the exact best value {pi_star} ({float(pi_star):.4f}) for this fixed-coin model.',
                 f'到第 100 步时，估计值到达 {pi100:.4f}，与这个固定硬币模型的精确最优值 {pi_star}（{float(pi_star):.4f}）吻合。'), {
        'd-2': {'fill': BLUE, 'stroke': BLUE}, 'dl-2': {'fill': BLUE},
        'd-3': {'fill': BLUE, 'stroke': BLUE}, 'dl-3': {'fill': BLUE},
        'll-read': {'fill': TEAL, 'text': bi(f'fit score: {ll0:.4f} → {ll100:.4f}', f'似然得分：{ll0:.4f} → {ll100:.4f}')},
        'traj2': {'o': 1},
        'opt': {'o': 1, 'stroke': YELLOW}, 'opt-l': {'o': 1, 'fill': YELLOW},
        'd-4': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'dl-4': {'o': 1, 'fill': YELLOW},
    })

    sc.change(bi('Here the curve has one peak, so EM finds the best answer; in general it may stop at a local peak or can stick at 0 or 1.',
                 '在这个小例子里曲线只有一个峰，所以能找到全局最优；一般模型可能停在局部峰值，从 0 或 1 起步还可能卡住。'), {
        'opt': {'stroke': TEAL}, 'opt-l': {'fill': TEAL},
        'd-4': {'fill': PURPLE, 'stroke': PURPLE}, 'dl-4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('elbo-touch-and-ascent', scene_elbo_touch_and_ascent),
                 ('em-trajectory-and-caveats', scene_em_trajectory_and_caveats)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
