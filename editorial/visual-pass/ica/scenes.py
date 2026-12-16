import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ica')
whiten = ns['whiten']
fit_ica = ns['fit_ica']
transform = ns['transform']

# Scene 1: 8-point exact finite mixture
sources = tuple((a, b) for a in (-1, 1) for b in (-2, -1, 1, 2))
data = tuple((7 + 2 * a + b, -4 + a + 3 * b) for a, b in sources)
_, _, z_pts = whiten(data)
model = fit_ica(data)
values = transform(model, data)
n_iter = model['iterations']
k1, k2 = model['cumulants']
w1, w2 = model['axes']
corrs = tuple(tuple(abs(math.fsum(row[j] * src[k] for row, src in zip(values, sources))
                        / len(data) / math.sqrt((1, 2.5)[k]))
                    for k in range(2)) for j in range(2))
max_corr = max(corrs[0][0], corrs[0][1])

# Scene 2: symmetric (+/-1, +/-1) diagonal counterexample
sym = tuple((a, b) for a in (-1, 1) for b in (-1, 1))
bad = fit_ica(sym, initial=(1, 1))
rot = transform(bad, sym)
bad_it = bad['iterations']
bk1, bk2 = bad['cumulants']
cross = math.fsum(u * u * v * v for u, v in rot) / len(sym)
prod = (math.fsum(u * u for u, v in rot) / len(sym)) * (math.fsum(v * v for u, v in rot) / len(sym))
true_m = fit_ica(sym, initial=(1, 0))
tk1 = true_m['cumulants'][0]

OUT = R / 'public' / 'anim' / 'ica'
dims = {}


def scene_whitening_vs_source_recovery():
    sc = Scene(bi('Unmixing two signals needs the right rotation',
                  '分离两条混合信号还要找对旋转方向'), h=308)

    ax = Axes(sc, 'ax', x=58, y=50, w=144, h=144,
              xlim=(-2.3, 2.3), ylim=(-2.3, 2.3),
              xticks=[-2, -1, 0, 1, 2], yticks=[-2, -1, 0, 1, 2],
              xlabel='z₁', ylabel='z₂', shown=False, equal=True)

    # Initial whitened axes (1,0) and (0,1)
    sc.line('init-x', ax.X(-2.1), ax.Y(0), ax.X(2.1), ax.Y(0), color=DIM, sw=1.4, dash='4 3', o=0)
    sc.line('init-y', ax.X(0), ax.Y(-2.1), ax.X(0), ax.Y(2.1), color=DIM, sw=1.4, dash='4 3', o=0)

    # Recovered FastICA orthogonal axes w1, w2
    sc.line('ax-1', ax.X(-2.1 * w1[0]), ax.Y(-2.1 * w1[1]),
            ax.X(2.1 * w1[0]), ax.Y(2.1 * w1[1]), color=TEAL, sw=2.2, o=0)
    sc.line('ax-2', ax.X(-2.1 * w2[0]), ax.Y(-2.1 * w2[1]),
            ax.X(2.1 * w2[0]), ax.Y(2.1 * w2[1]), color=PURPLE, sw=2.0, o=0)
    sc.text('lbl-w1', ax.X(1.55 * w1[0] + 0.45 * w2[0]), ax.Y(1.55 * w1[1] + 0.45 * w2[1]),
            'w₁', size=13, color=TEAL, weight=700, o=0)
    sc.text('lbl-w2', ax.X(1.55 * w2[0] - 0.45 * w1[0]), ax.Y(1.55 * w2[1] - 0.45 * w1[1]),
            'w₂', size=13, color=PURPLE, weight=700, o=0)

    # Eight whitened points colored by s1 (-1 BLUE, +1 RED)
    for i, ((zx, zy), (s1_v, _)) in enumerate(zip(z_pts, sources)):
        col = BLUE if s1_v < 0 else RED
        sc.circle(f'pt-{i}', ax.X(zx), ax.Y(zy), r=4.3, fill=col, stroke=col, o=0)

    # Right summary card
    sc.rect('card', 232, 48, 154, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 309, 68, bi('8 mixed readings', '8 条混合读数'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 309, 94, bi('uncorrelated, tilted', '去相关后仍倾斜'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 309, 118, bi(f'found in {n_iter} steps', f'迭代 {n_iter} 步停下'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 309, 142, bi(f'shape: {k1:.0f}, {k2:.2f}'.replace('-', '−'),
                               f'累积量: {k1:.0f}, {k2:.2f}'.replace('-', '−')), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 309, 166, bi(f'source match: {max_corr:.0f}', f'已知源相关: {max_corr:.0f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 309, 188, bi('sign & order free', '正负与顺序不唯一'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Zero correlation leaves a rotation; shape picks the axes',
               '零相关仍留有未知旋转；需靠分布形状找回源轴'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Whitened points have zero correlation, still tilted relative to coordinate axes
    s1 = ax.show(1)
    s1.update({'init-x': {'o': 1, 'stroke': YELLOW}, 'init-y': {'o': 1, 'stroke': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    for i in range(8):
        s1[f'pt-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('In this made-up 8-point mixture of two hidden signals, rescaling removes correlation (z₁, z₂), yet the two rows stay tilted.',
                 '在这个双信号合成的 8 点虚构例子里，去相关并标准化（z₁, z₂）后，两排点依然是斜着的。'), s1)

    # Step 2: Cubic FastICA converges in 5 steps to orthogonal source axes
    s2 = {'init-x': {'stroke': DIM}, 'init-y': {'stroke': DIM}, 'r1': {'fill': WHITE},
          'ax-1': {'o': 1, 'stroke': YELLOW}, 'ax-2': {'o': 1, 'stroke': YELLOW},
          'lbl-w1': {'o': 1, 'fill': YELLOW}, 'lbl-w2': {'o': 1, 'fill': YELLOW},
          'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for i, (s1_v, _) in enumerate(sources):
        col = BLUE if s1_v < 0 else RED
        s2[f'pt-{i}'] = {'stroke': col}
    sc.change(bi(f'FastICA rotates the axes toward non-bell-curve shapes (shape scores {k1:.0f} and {k2:.2f}, called fourth cumulants), stopping in {n_iter} steps.'.replace('-1', '−1').replace('-2', '−2'),
                 f'FastICA 旋转坐标轴以寻找非钟形分布（形状得分，即四阶累积量，为 {k1:.0f} 与 {k2:.2f}），经 {n_iter} 步停在 w₁、w₂。'.replace('-1', '−1').replace('-2', '−2')), s2)

    # Step 3: Verification against known sources (not available in blind use)
    sc.change(bi(f'Comparing with our hidden signals shows a match (correlation {max_corr:.0f}, up to sign and order)—a check real blind separation lacks.',
                 f'与预先留存的真实源核对，相关系数达 {max_corr:.0f}（正负与顺序可互换）；真实盲分离无法做此验证。'), {
        'ax-1': {'stroke': TEAL}, 'ax-2': {'stroke': PURPLE},
        'lbl-w1': {'fill': TEAL}, 'lbl-w2': {'fill': PURPLE},
        'r2': {'fill': TEAL}, 'r3': {'fill': PURPLE},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, zero correlation still leaves an unknown rotation; ICA needs shape assumptions to recover the axes.',
                 '在这个小例子里，零相关仍留有未知旋转；ICA 必须借助分布形状假设才能找回源轴方向。'), {
        'r4': {'fill': TEAL}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_diagonal_fixed_point_counterexample():
    sc = Scene(bi('When the solver stops on mixed signals',
                  '求解器停下时，信号仍可能混在一起'), h=308)
    tk1_s = f'{tk1:.0f}'.replace('-', '−')
    bk1_s = f'{bk1:.0f}'.replace('-', '−')
    bk2_s = f'{bk2:.0f}'.replace('-', '−')

    ax = Axes(sc, 'ax', x=58, y=50, w=144, h=144,
              xlim=(-1.8, 1.8), ylim=(-1.8, 1.8),
              xticks=[-1, 0, 1], yticks=[-1, 0, 1],
              xlabel='s₁', ylabel='s₂', shown=False, equal=True)

    # True source axes (vertical/horizontal)
    sc.line('src-x', ax.X(-1.6), ax.Y(0), ax.X(1.6), ax.Y(0), color=TEAL, sw=1.8, dash='4 3', o=0)
    sc.line('src-y', ax.X(0), ax.Y(-1.6), ax.X(0), ax.Y(1.6), color=TEAL, sw=1.8, dash='4 3', o=0)

    # Diagonal fixed-point axes u=(s1+s2)/sqrt2, v=(-s1+s2)/sqrt2
    sc.line('diag-u', ax.X(-1.5), ax.Y(-1.5), ax.X(1.5), ax.Y(1.5), color=RED, sw=2.2, o=0)
    sc.line('diag-v', ax.X(-1.5), ax.Y(1.5), ax.X(1.5), ax.Y(-1.5), color=RED, sw=2.2, o=0)
    sc.text('lbl-u', ax.X(1.38), ax.Y(1.62), 'u', size=13, color=RED, weight=700, o=0)
    sc.text('lbl-v', ax.X(-1.38), ax.Y(1.62), 'v', size=13, color=RED, weight=700, o=0)

    # Four symmetric points (+/-1, +/-1)
    for i, (sx, sy) in enumerate(sym):
        sc.circle(f'pt-{i}', ax.X(sx), ax.Y(sy), r=4.8, fill=BLUE, stroke=BLUE, o=0)

    # Right summary card
    sc.rect('card', 232, 48, 154, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 309, 68, bi('Four corners (±1, ±1)', '四角点 (±1, ±1)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 309, 94, bi(f'stops in {bad_it} step', f'仅 {bad_it} 步就停下'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 309, 116, bi(f'shape: ({bk1_s}, {bk2_s})', f'累积量: ({bk1_s}, {bk2_s})'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 309, 142, f'E[u²v²] = {cross:.0f}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 309, 164, f'E[u²]E[v²] = {prod:.0f}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 309, 188, bi(f'true axes: {tk1_s}', f'真实源轴: {tk1_s}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Stopping means no move, not independent signals',
               '迭代停下只说明方向不再变，不保证输出独立'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Four symmetric points (+/-1, +/-1) and diagonal start (1, 1)
    s1 = ax.show(1)
    for i in range(4):
        s1[f'pt-{i}'] = {'o': 1, 'stroke': YELLOW}
    s1.update({'diag-u': {'o': 1, 'stroke': YELLOW}, 'diag-v': {'o': 1, 'stroke': YELLOW},
               'lbl-u': {'o': 1, 'fill': YELLOW}, 'lbl-v': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In a made-up four-corner case (±1, ±1), starting on the diagonal flips sign and stops in {bad_it} step along u and v.',
                 f'在四角点 (±1, ±1) 虚构例子里，从对角线出发仅 {bad_it} 步就因方向恰好反转而停在 u、v。'), s1)

    # Step 2: Zero covariance yet dependent: E[u²v²]=0 vs E[u²]E[v²]=1
    s2 = {'diag-u': {'stroke': RED}, 'diag-v': {'stroke': RED},
          'lbl-u': {'fill': RED}, 'lbl-v': {'fill': RED},
          'r1': {'fill': RED}, 'r2': {'fill': RED},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f'pt-{i}'] = {'stroke': BLUE}
    sc.change(bi(f'Every dot sits on one diagonal, so when u is nonzero, v must be 0 (E[u²v²] = {cross:.0f}, not {prod:.0f}): the outputs remain linked.',
                 f'每个点都在对角线上，u 非零时 v 必为 0（E[u²v²] = {cross:.0f} 而非 {prod:.0f}），两输出依然相互牵连。'), s2)

    # Step 3: True source axes achieve cumulant -2
    sc.change(bi(f'The true horizontal and vertical axes s₁, s₂ give a stronger shape score ({tk1_s} vs. {bk1_s}), which the stop check never tests.',
                 f'水平与竖直真实源轴 s₁、s₂ 的累积量更强（{tk1_s} 对比 {bk1_s}），但停止检查不会寻找更优角度。'), {
        'r3': {'fill': WHITE}, 'r4': {'fill': WHITE},
        'src-x': {'o': 1, 'stroke': YELLOW}, 'src-y': {'o': 1, 'stroke': YELLOW},
        'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, a converged result only means the axis stopped moving—it does not prove the signals are independent.',
                 '在这个小例子里，迭代停下只代表方向不再变化，并不能证明分离出的信号真正彼此独立。'), {
        'src-x': {'stroke': TEAL}, 'src-y': {'stroke': TEAL}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('whitening-vs-source-recovery', scene_whitening_vs_source_recovery),
                 ('diagonal-fixed-point-counterexample', scene_diagonal_fixed_point_counterexample)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
