import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('particle-swarm')
D = int(ns['D'])
N = int(ns['N'])
XMAX = float(ns['XMAX'])
SEEDS = list(ns['SEEDS'])
CHI = float(ns['CHI'])
rastrigin = ns['rastrigin']
run_pso = ns['run']

n_seeds = len(SEEDS)
iters = 300
thr = 10.0
marks = tuple(range(10, iters + 1, 10))


def trace_variant(variant):
    finals, curves = [], []
    for s in SEEDS:
        rng = np.random.default_rng(s)
        x0 = rng.uniform(-XMAX, XMAX, (N, D))
        f0 = float(rastrigin(x0).min())
        best_f, log = run_pso(rastrigin, variant, 'gbest', s, iters, marks)
        finals.append(float(best_f))
        curves.append([f0] + [float(log[m][0]) for m in marks])
    arr = np.array(finals)
    return float(arr.mean()), int(np.sum(arr < thr)), np.mean(curves, axis=0)


m_orig, ok_orig, c_orig = trace_variant('original')
m_iner, ok_iner, c_iner = trace_variant('inertia 0.9->0.4')
m_cons, ok_cons, c_cons = trace_variant('constriction')

w_hi, w_lo = 0.9, 0.4
xs_plot = [0] + list(marks)

assert (round(m_orig, 1), ok_orig) == (67.6, 0)
assert (round(m_iner, 1), ok_iner) == (11.3, 3)
assert (round(m_cons, 2), ok_cons) == (8.82, 8)

OUT = R / 'public' / 'anim' / 'particle-swarm'


def scene_damping_particle_speeds():
    sc = Scene(bi('Why particle swarms need speed damping',
                  '为什么粒子群搜索需要给速度加阻尼'), h=264)

    # Left panel: Best cost curves over 300 iterations on 10D Rastrigin (gbest, 10 seeds)
    ax = Axes(sc, 'ax', x=42, y=26, w=142, h=146,
              xlim=(0, 300), ylim=(0, 125),
              xticks=[0, 150, 300], yticks=[0, 50, 100],
              xlabel=bi('iteration', '迭代步数'),
              ylabel=bi('best cost', '最低代价'), shown=False)

    sc.line('thr-ln', ax.X(0), ax.Y(thr), ax.X(300), ax.Y(thr), stroke=DIM, width=1.4, dash='3 3', o=0)
    sc.polyline('cv-orig', ax.pts(xs_plot, c_orig), stroke=RED, width=2.2, o=0)
    sc.polyline('cv-iner', ax.pts(xs_plot, c_iner), stroke=BLUE, width=2.2, o=0)
    sc.polyline('cv-cons', ax.pts(xs_plot, c_cons), stroke=TEAL, width=2.5, o=0)

    sc.circle('pt-orig', ax.X(300), ax.Y(m_orig), 4.2, fill=RED, o=0)
    sc.circle('pt-iner', ax.X(300), ax.Y(m_iner), 4.2, fill=BLUE, o=0)
    sc.circle('pt-cons', ax.X(300), ax.Y(m_cons), 4.5, fill=TEAL, o=0)

    # Right top: One particle pulled toward own best & group best (no overlapping text)
    sc.rect('p-card', 198, 22, 188, 76, fill='#141e33', stroke=DIM, sw=1.2, rx=8, o=0)
    px0, py0 = 224, 80
    pbx, pby = 282, 38
    gbx, gby = 352, 58

    sc.circle('d-pb', pbx, pby, 4.2, fill=BLUE, o=0)
    sc.text('t-pb', pbx - 8, pby - 8, bi('own best', '自身最佳'), size=13, fill=BLUE, weight=600, o=0)
    sc.circle('d-gb', gbx, gby, 4.6, fill=TEAL, o=0)
    sc.text('t-gb', gbx - 16, gby + 24, bi('group best', '全群最佳'), size=13, fill=TEAL, weight=600, o=0)

    sc.arrow('ar-pb', px0, py0, pbx - 5, pby + 4, stroke=BLUE, width=1.7, dash='3 2', o=0)
    sc.arrow('ar-gb', px0, py0, gbx - 6, gby + 2, stroke=TEAL, width=1.7, dash='3 2', o=0)
    # Combined velocity arrow: starts wild/overshooting, shrinks when damped
    sc.arrow('ar-v', px0, py0, 368, 32, stroke=YELLOW, width=2.3, o=0)
    sc.circle('d-cur', px0, py0, 5.2, fill=YELLOW, o=0)

    # Right lower: 3 result badges (x = 198..386, width = 188)
    cards = [
        ('orig', 108, bi(f'clamped: {m_orig:.1f} ({ok_orig}/{n_seeds}) ✗',
                         f'仅限速：{m_orig:.1f}（{ok_orig}/{n_seeds}）✗'), RED),
        ('iner', 145, bi(f'inertia: {m_iner:.1f} ({ok_iner}/{n_seeds})',
                         f'惯性递减：{m_iner:.1f}（{ok_iner}/{n_seeds}）'), BLUE),
        ('cons', 182, bi(f'constrict: {m_cons:.2f} ({ok_cons}/{n_seeds}) ✓',
                         f'收缩系数：{m_cons:.2f}（{ok_cons}/{n_seeds}）✓'), TEAL),
    ]
    for key, yb, lbl, col in cards:
        sc.rect(f'bx-{key}', 198, yb, 188, 30, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
        sc.text(f'tx-{key}', 207, yb + 20, lbl, size=13, fill=col, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 224, 368, 30, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244,
            bi('Damping speed lets particles settle instead of bouncing',
               '速度阻尼让粒子群从广泛探索转入平稳收敛'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Particle update pulls toward own best & group best
    s1 = ax.show(1)
    s1.update({
        'thr-ln': {'o': 1},
        'p-card': {'o': 1},
        'd-pb': {'o': 1}, 't-pb': {'o': 1},
        'd-gb': {'o': 1}, 't-gb': {'o': 1},
        'ar-pb': {'o': 1}, 'ar-gb': {'o': 1},
        'ar-v': {'o': 1, 'stroke': YELLOW},
        'd-cur': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this synthetic {D}-number bumpy test with {N} particles, each keeps moving while pulled toward its own best and the group’s best.',
                 f'在这个 {N} 个粒子的合成 {D} 维多峰测试中，每个粒子保持原有速度，同时被拉向自身最佳与全群最佳位置。'), s1)

    # Step 2: Undamped rule bounces even when clamped at 5.12 -> 67.6 (0/10)
    sc.change(bi(f'Without damping, speeds explode; even capping speed at {XMAX} leaves particles bouncing at cost {m_orig:.1f} (zero of {n_seeds} runs succeed).',
                 f'不加阻尼时速度会失控；即便限速在 {XMAX}，粒子仍来回震荡，平均代价停在 {m_orig:.1f}（{n_seeds} 次运行零次达标）。'), {
        'ar-v': {'stroke': RED}, 'd-cur': {'fill': RED},
        'cv-orig': {'o': 1, 'stroke': YELLOW}, 'pt-orig': {'o': 1, 'fill': YELLOW},
        'bx-orig': {'o': 1, 'stroke': YELLOW}, 'tx-orig': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Inertia weight (0.9 -> 0.4) acts like friction -> 11.3
    sc.change(bi(f'Fading old speed from {w_hi} down to {w_lo} acts like friction, slowing steps so average cost drops to {m_iner:.1f}.',
                 f'把旧速度权重从 {w_hi} 逐步降到 {w_lo} 如同施加摩擦，粒子逐渐安定，平均代价降至 {m_iner:.1f}。'), {
        'cv-orig': {'stroke': RED}, 'pt-orig': {'fill': RED},
        'bx-orig': {'stroke': DIM}, 'tx-orig': {'fill': RED},
        'ar-v': {'x2': 322, 'y2': 54, 'stroke': YELLOW}, 'd-cur': {'fill': YELLOW},
        'cv-iner': {'o': 1, 'stroke': YELLOW}, 'pt-iner': {'o': 1, 'fill': YELLOW},
        'bx-iner': {'o': 1, 'stroke': YELLOW}, 'tx-iner': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Constriction (0.7298) needs no clamp -> 8.82 (8/10)
    sc.change(bi(f'Scaling each speed update by {CHI:.4f} (constriction) needs no cap and reaches {m_cons:.2f}, succeeding in {ok_cons} of {n_seeds} runs.',
                 f'每次把整步新速度乘以 {CHI:.4f}（收缩系数）无需限速，平均代价降至 {m_cons:.2f}，{n_seeds} 次运行达标 {ok_cons} 次。'), {
        'cv-iner': {'stroke': BLUE}, 'pt-iner': {'fill': BLUE},
        'bx-iner': {'stroke': DIM}, 'tx-iner': {'fill': BLUE},
        'ar-v': {'x1': 308, 'y1': 56, 'x2': 342, 'y2': 57, 'stroke': YELLOW},
        'ar-pb': {'o': 0}, 'ar-gb': {'o': 0},
        'd-cur': {'cx': 308, 'cy': 56, 'fill': YELLOW},
        'cv-cons': {'o': 1, 'stroke': YELLOW}, 'pt-cons': {'o': 1, 'fill': YELLOW},
        'bx-cons': {'o': 1, 'stroke': YELLOW}, 'tx-cons': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small test, damping particle speed turns wild overshoots into steady search—though settling does not guarantee a true minimum.',
                 '在这个小测试里，速度阻尼把剧烈过冲变成平稳搜索；但粒子安定下来本身并不保证停在真正的全局最低点。'), {
        'ar-v': {'stroke': TEAL}, 'd-cur': {'fill': TEAL},
        'cv-cons': {'stroke': TEAL}, 'pt-cons': {'fill': TEAL},
        'bx-cons': {'stroke': TEAL}, 'tx-cons': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims = {'damping-particle-speeds': scene_damping_particle_speeds().write(OUT, 'damping-particle-speeds')}
print(json.dumps(dims))
