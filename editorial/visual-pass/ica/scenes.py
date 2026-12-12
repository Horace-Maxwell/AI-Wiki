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
    sc = Scene(bi('Whitening vs FastICA source recovery',
                  '白化消除协方差，FastICA 寻找剩余旋转'), h=308)

    ax = Axes(sc, 'ax', x=64, y=50, w=144, h=144,
              xlim=(-2.3, 2.3), ylim=(-2.3, 2.3),
              xticks=[-2, -1, 0, 1, 2], yticks=[-2, -1, 0, 1, 2],
              xlabel='z₁', ylabel='z₂', shown=False)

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
    sc.rect('card', 238, 48, 148, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('Eight-point mixture', '八点混合分布'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, 'Cov(z) = I', size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 312, 118, bi(f'{model["status"]} ({n_iter} steps)', f'收敛（{n_iter} 步）'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 312, 142, f'κ = ({k1:.0f}, {k2:.2f})'.replace('-', '−'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 312, 166, bi(f'|corr| = {max_corr:.0f} (known)', f'已知源相关 = {max_corr:.0f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 312, 188, bi('Sign & order free', '符号与顺序不唯一'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Whitening leaves rotation; 4th cumulant separates',
               '白化留下正交旋转；四阶累积量进一步找回源轴'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Whitened points have Cov(z) = I, still tilted relative to coordinate axes
    s1 = ax.show(1)
    s1.update({'init-x': {'o': 1, 'stroke': YELLOW}, 'init-y': {'o': 1, 'stroke': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    for i in range(8):
        s1[f'pt-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Cholesky whitening maps the 8 mixed sensor readings to Cov(z) = I, yet the two source rows remain tilted relative to the whitened axes.',
                 'Cholesky 白化把 8 条传感器读数映到 Cov(z) = I，但两条源信号的行仍相对白化坐标轴倾斜。'), s1)

    # Step 2: Cubic FastICA converges in 5 steps to orthogonal source axes
    s2 = {'init-x': {'stroke': DIM}, 'init-y': {'stroke': DIM}, 'r1': {'fill': WHITE},
          'ax-1': {'o': 1, 'stroke': YELLOW}, 'ax-2': {'o': 1, 'stroke': YELLOW},
          'lbl-w1': {'o': 1, 'fill': YELLOW}, 'lbl-w2': {'o': 1, 'fill': YELLOW},
          'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for i, (s1_v, _) in enumerate(sources):
        col = BLUE if s1_v < 0 else RED
        s2[f'pt-{i}'] = {'stroke': col}
    sc.change(bi(f'Cubic FastICA updates using 4th moments and stops as {model["status"]} in {n_iter} steps, aligning w₁, w₂ with cumulants ({k1:.0f}, {k2:.2f}).'.replace('-', '−'),
                 f'立方 FastICA 利用四阶矩迭代，经 {n_iter} 步达到收敛，找到累积量为 ({k1:.0f}, {k2:.2f}) 的正交轴 w₁、w₂。'.replace('-', '−')), s2)

    # Step 3: Verification against known sources (not available in blind use)
    sc.change(bi(f'Checking against the known sources confirms |corr| = {max_corr:.0f} (up to sign and order); a truly blind run lacks those known sources.',
                 f'与已知源核对确认绝对相关为 {max_corr:.0f}（允许符号与顺序自由）；真正的盲分离应用无法取得这份验证。'), {
        'ax-1': {'stroke': TEAL}, 'ax-2': {'stroke': PURPLE},
        'lbl-w1': {'fill': TEAL}, 'lbl-w2': {'fill': PURPLE},
        'r2': {'fill': TEAL}, 'r3': {'fill': PURPLE},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Whitening removes covariance without identifying the rotation; ICA uses higher-order contrast and distributional assumptions to recover axes up to sign and order.',
                 '白化只消除协方差而不确定旋转；ICA 借助高阶对比函数与分布假设，在符号与顺序自由下恢复源轴。'), {
        'r4': {'fill': TEAL}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_diagonal_fixed_point_counterexample():
    sc = Scene(bi('Diagonal fixed point: stopped ≠ independent',
                  '(±1, ±1) 对角不动点：收敛不等于独立'), h=308)
    tk1_s = f'{tk1:.0f}'.replace('-', '−')

    ax = Axes(sc, 'ax', x=64, y=50, w=144, h=144,
              xlim=(-1.8, 1.8), ylim=(-1.8, 1.8),
              xticks=[-1, 0, 1], yticks=[-1, 0, 1],
              xlabel='s₁', ylabel='s₂', shown=False)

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
    sc.rect('card', 238, 48, 148, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('Init (1, 1) on (±1,±1)', '初值 (1, 1) 于 (±1,±1)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi(f'{bad["status"]} ({bad_it} step)', f'收敛（仅 {bad_it} 步）'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 312, 116, f'κ = ({bk1:.0f}, {bk2:.0f})'.replace('-', '−'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 312, 142, f'E[u²v²] = {cross:.0f}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 312, 164, f'E[u²]E[v²] = {prod:.0f}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 312, 188, bi(f'Source axes: κ = {tk1_s}', f'源轴累积量 κ = {tk1_s}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Stopping flag ≠ independence; fixed point can mix',
               '收敛标记不等于独立；不动点仍可能混合源信号'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Four symmetric points (+/-1, +/-1) and diagonal start (1, 1)
    s1 = ax.show(1)
    for i in range(4):
        s1[f'pt-{i}'] = {'o': 1, 'stroke': YELLOW}
    s1.update({'diag-u': {'o': 1, 'stroke': YELLOW}, 'diag-v': {'o': 1, 'stroke': YELLOW},
               'lbl-u': {'o': 1, 'fill': YELLOW}, 'lbl-v': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Starting on the diagonal (1, 1) of (±1, ±1), the cubic step reverses the direction exactly and stops as {bad["status"]} in {bad_it} step with κ = ({bk1:.0f}, {bk2:.0f}).'.replace('-', '−'),
                 f'在 (±1, ±1) 上从对角线 (1, 1) 出发，立方更新恰好反向，仅 {bad_it} 步即报收敛，累积量为 ({bk1:.0f}, {bk2:.0f})。'.replace('-', '−')), s1)

    # Step 2: Zero covariance yet dependent: E[u²v²]=0 vs E[u²]E[v²]=1
    s2 = {'diag-u': {'stroke': RED}, 'diag-v': {'stroke': RED},
          'lbl-u': {'fill': RED}, 'lbl-v': {'fill': RED},
          'r1': {'fill': RED}, 'r2': {'fill': RED},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f'pt-{i}'] = {'stroke': BLUE}
    sc.change(bi(f'Every point lies on one diagonal, so u ≠ 0 forces v = 0: Cov(u,v) = 0, yet E[u²v²] = {cross:.0f} ≠ E[u²]E[v²] = {prod:.0f}, proving dependence.',
                 f'每个点都落在两条对角线之一，u ≠ 0 必有 v = 0：虽零协方差，但 E[u²v²] = {cross:.0f} ≠ E[u²]E[v²] = {prod:.0f}，依然相互依赖。'), s2)

    # Step 3: True source axes achieve cumulant -2
    sc.change(bi(f'The true source axes s₁, s₂ give cumulant {tk1:.0f} (stronger than {bk1:.0f}), but a direction change test never checks whether a better contrast exists.'.replace('-', '−'),
                 f'真正源轴 s₁、s₂ 的累积量为 {tk1:.0f}（强于 {bk1:.0f}），但方向变化检查不会询问是否存在更好的对比值。'.replace('-', '−')), {
        'r3': {'fill': WHITE}, 'r4': {'fill': WHITE},
        'src-x': {'o': 1, 'stroke': YELLOW}, 'src-y': {'o': 1, 'stroke': YELLOW},
        'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('A converged flag only means the direction stopped moving; it does not certify statistical independence.',
                 '收敛标记只表示方向停止变化，不能证明输出统计独立。'), {
        'src-x': {'stroke': TEAL}, 'src-y': {'stroke': TEAL}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('whitening-vs-source-recovery', scene_whitening_vs_source_recovery),
                 ('diagonal-fixed-point-counterexample', scene_diagonal_fixed_point_counterexample)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
