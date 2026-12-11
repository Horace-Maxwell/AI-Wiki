import contextlib, io, json, re, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

mdx = (R / 'src' / 'content' / 'articles' / 'en' / 'vector-spaces.mdx').read_text()
code = re.search(r'```python\n(.*?)```', mdx, re.S).group(1)
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(code, ns)

combine = ns['combine']
zero_sum = ns['zero_sum']
probability_vector = ns['probability_vector']
F = ns['F']
u = ns['u']  # (1, -1, 0)
v = ns['v']  # (0, 2, -2)
p = ns['p']  # (1, 0, 0)
q = ns['q']  # (0, 1, 0)

comb_uv = combine(2, u, -3, v)            # (2, -8, 6)
sum_pq = combine(1, p, 1, q)              # (1, 1, 0)
avg_pq = combine(F(1, 2), p, F(1, 2), q)  # (1/2, 1/2, 0)

OUT = R / 'public' / 'anim' / 'vector-spaces'
dims = {}


def scene_closure_test():
    sc = Scene(bi('Closure test: zero-sum vs. probabilities', '封闭性检验：零和账目 vs. 概率分布'), h=305)

    def mx(val):
        return 230 + (val + 1) / 3 * 130

    # Top panel: Zero-sum set (sum = 0)
    sc.rect('top-bg', 24, 48, 352, 102, fill='#172136', stroke=YELLOW, sw=1.4, rx=8, o=0)
    sc.text('top-hdr', 38, 66, bi('Zero-sum: sum = 0', '零和约束：总和 = 0'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.text('top-uv', 38, 88, f'u = {u},  v = {v}', size=13, color=YELLOW, anchor='start', o=0)
    sc.text('top-res', 38, 110, f'2u − 3v = {comb_uv}', size=13, color=YELLOW, weight=600, anchor='start', o=0)

    sc.line('t-bar', mx(-1), 132, mx(2), 132, color=DIM, sw=3, o=0)
    sc.circle('t-tgt', mx(0), 132, 7, fill='none', stroke=TEAL, sw=2, o=0)
    sc.text('t-t0', mx(0), 118, '0', size=13, color=TEAL, o=0)
    sc.circle('t-dot', mx(sum(u)), 132, 5, fill=YELLOW, o=0)
    sc.text('t-ok', 356, 66, bi('Closed ✓', '封闭 ✓'), size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Bottom panel: Probability vectors (v >= 0, sum = 1)
    sc.rect('bot-bg', 24, 166, 352, 112, fill='#172136', stroke=YELLOW, sw=1.4, rx=8, o=0)
    sc.text('bot-hdr', 38, 184, bi('Probabilities: sum = 1', '概率分布：总和 = 1'),
            size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('bot-pq', 38, 206, f'p = {p},  q = {q}', size=13, color=YELLOW, anchor='start', o=0)
    sc.text('bot-add', 38, 228,
            bi(f'p + q = {sum_pq} (sum = {sum(sum_pq)})',
               f'p + q = {sum_pq}（总和 = {sum(sum_pq)}）'),
            size=13, color=YELLOW, weight=600, anchor='start', o=0)
    sc.text('bot-avg', 38, 228,
            bi(f'½p + ½q = (½, ½, 0) (sum = {int(sum(avg_pq))})',
               f'½p + ½q = (½, ½, 0)（总和 = {int(sum(avg_pq))}）'),
            size=13, color=YELLOW, weight=600, anchor='start', o=0)

    sc.line('b-bar', mx(-1), 256, mx(2), 256, color=DIM, sw=3, o=0)
    sc.circle('b-tgt', mx(1), 256, 7, fill='none', stroke=TEAL, sw=2, o=0)
    sc.text('b-t1', mx(1), 242, '1', size=13, color=TEAL, o=0)
    sc.text('b-t2', mx(2), 242, '2', size=13, color=RED, o=0)
    sc.circle('b-dot', mx(sum(p)), 256, 5, fill=YELLOW, o=0)
    sc.text('b-no', 356, 184, bi('Not closed ✗', '不封闭 ✗'), size=13, color=RED, weight=700, anchor='end', o=0)
    sc.text('b-avg-ok', 356, 184, bi('Valid average ✓', '平均仍合法 ✓'), size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Step 1: zero-sum inputs
    sc.change(bi(f'Start with two zero-sum vectors u = {u} and v = {v}; both sum to {sum(u)}.',
                 f'先看两个零和向量 u = {u} 与 v = {v}，它们的坐标和都是 {sum(u)}。'), {
        'top-bg': {'o': 1}, 'top-hdr': {'o': 1}, 'top-uv': {'o': 1},
        't-bar': {'o': 1}, 't-tgt': {'o': 1}, 't-t0': {'o': 1}, 't-dot': {'o': 1},
    })

    # Step 2: 2u - 3v stays at sum = 0
    sc.change(bi(f'Any linear combination like 2u − 3v = {comb_uv} still sums to {sum(comb_uv)}—the set is closed.',
                 f'任意线性组合如 2u − 3v = {comb_uv} 总和仍为 {sum(comb_uv)}，集合保持封闭。'), {
        'top-uv': {'color': BLUE},
        'top-res': {'o': 1},
        't-dot': {'cx': mx(sum(comb_uv)), 'fill': YELLOW},
        'top-bg': {'stroke': YELLOW},
        't-ok': {'o': 1},
    })

    # Step 3: probability inputs
    sc.change(bi(f'Now take two probability vectors p = {p} and q = {q}; each sums to {sum(p)}.',
                 f'再看两个概率向量 p = {p} 与 q = {q}，各自总和都为 {sum(p)}。'), {
        'top-bg': {'stroke': TEAL}, 'top-res': {'color': TEAL}, 't-dot': {'fill': TEAL},
        'bot-bg': {'o': 1}, 'bot-hdr': {'o': 1}, 'bot-pq': {'o': 1},
        'b-bar': {'o': 1}, 'b-tgt': {'o': 1}, 'b-t1': {'o': 1}, 'b-dot': {'o': 1},
    })

    # Step 4: p + q jumps to sum = 2
    sc.change(bi(f'Adding them gives p + q = {sum_pq} with sum {sum(sum_pq)}, jumping outside the valid set.',
                 f'直接相加得到 p + q = {sum_pq}，总和跳到 {sum(sum_pq)}，离开了合法概率集合。'), {
        'bot-pq': {'color': BLUE},
        'bot-add': {'o': 1}, 'b-t2': {'o': 1},
        'b-dot': {'cx': mx(sum(sum_pq)), 'fill': YELLOW},
        'bot-bg': {'stroke': RED},
        'b-no': {'o': 1},
    })

    # Step 5: convex average stays valid (sum 1 and nonnegative)
    sc.change(bi(f'Convex averages like ½p + ½q = (½, ½, 0) stay valid (sum {int(sum(avg_pq))} and nonnegative), yet ordinary addition fails.',
                 f'像 ½p + ½q = (½, ½, 0) 这样的凸平均仍合法（总和为 {int(sum(avg_pq))} 且非负），但普通加法会越界。'), {
        'bot-add': {'o': 0}, 'bot-avg': {'o': 1},
        'b-no': {'o': 0}, 'b-avg-ok': {'o': 1},
        'b-dot': {'cx': mx(float(sum(avg_pq))), 'fill': YELLOW},
        'bot-bg': {'stroke': TEAL},
    })

    return sc


def scene_subspace_vs_simplex():
    sc = Scene(bi('Subspace, affine line, and simplex (x₃ = 0)', '子空间、仿射集与概率单纯形 (x₃ = 0)'), h=310)
    # Equal x and y scales: xlim span = 4.0, ylim span = 4.0, w = 184, h = 184
    ax = Axes(sc, 'ax', x=108, y=54, w=184, h=184,
              xlim=(-1.5, 2.5), ylim=(-2.2, 1.8),
              xticks=[-1, 0, 1, 2], yticks=[-2, -1, 0, 1],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    pu = (ax.X(u[0]), ax.Y(u[1]))
    p2u = (ax.X(2 * u[0]), ax.Y(2 * u[1]))
    pp = (ax.X(p[0]), ax.Y(p[1]))
    pq = (ax.X(q[0]), ax.Y(q[1]))
    ppq = (ax.X(sum_pq[0]), ax.Y(sum_pq[1]))
    pavg = (ax.X(float(avg_pq[0])), ax.Y(float(avg_pq[1])))

    # Axes through the origin
    sc.line('axis-x0', ax.X(-1.5), oy, ax.X(2.5), oy, color=GREY, sw=1.2, o=0)
    sc.line('axis-y0', ox, ax.Y(-2.2), ox, ax.Y(1.8), color=GREY, sw=1.2, o=0)

    # Zero-sum subspace line: x1 + x2 = 0
    sc.line('sub-line', ax.X(-1.4), ax.Y(1.4), ax.X(2.1), ax.Y(-2.1),
            color=YELLOW, sw=2.6, o=0)
    sc.text('lbl-sub', ax.X(0.2), ax.Y(-1.75), bi('x₁+x₂=0', 'x₁+x₂=0'),
            size=13, color=YELLOW, weight=600, anchor='start', o=0)
    sc.circle('dot-o', ox, oy, 4.5, fill=YELLOW, o=0)
    sc.circle('dot-u', pu[0], pu[1], 5, fill=YELLOW, o=0)
    sc.text('lbl-u', pu[0] + 10, pu[1] - 6, f'u=({u[0]},{u[1]})', size=13, color=TEAL, anchor='start', o=0)

    # Affine line: x1 + x2 = 1
    sc.line('aff-line', ax.X(-0.7), ax.Y(1.7), ax.X(2.4), ax.Y(-1.4),
            color=YELLOW, sw=2.2, dash='5 4', o=0)
    sc.text('lbl-aff', ax.X(0.25), ax.Y(1.62), bi('x₁+x₂=1', 'x₁+x₂=1'),
            size=13, color=YELLOW, weight=600, anchor='start', o=0)

    # Probability simplex segment: from (0, 1) to (1, 0)
    sc.line('simp-seg', pq[0], pq[1], pp[0], pp[1], color=YELLOW, sw=4.0, o=0)
    sc.circle('dot-p', pp[0], pp[1], 4.5, fill=BLUE, o=0)
    sc.circle('dot-q', pq[0], pq[1], 4.5, fill=BLUE, o=0)
    sc.text('lbl-p', ax.X(1.38), ax.Y(0.18), f'p=({p[0]},{p[1]})', size=13, color=BLUE, anchor='start', o=0)
    sc.text('lbl-q', ax.X(0.16), ax.Y(1.22), f'q=({q[0]},{q[1]})', size=13, color=BLUE, anchor='start', o=0)

    # Test points: p+q and 1/2p+1/2q
    sc.circle('dot-test', ppq[0], ppq[1], 5.5, fill=YELLOW, o=0)
    sc.text('lbl-pq', ppq[0] + 10, ppq[1] - 4, f'p+q=({sum_pq[0]},{sum_pq[1]}) ✗',
            size=13, color=YELLOW, weight=600, anchor='start', o=0)
    sc.circle('dot-avg', pavg[0], pavg[1], 5.5, fill=YELLOW, o=0)
    sc.text('lbl-avg', ax.X(float(avg_pq[0])) + 8, ax.Y(float(avg_pq[1])) - 8, '½p+½q ✓',
            size=13, color=YELLOW, weight=600, anchor='start', o=0)

    # Step 1: zero-sum subspace passes through origin and contains u
    s1 = ax.show(1)
    s1.update({'axis-x0': {'o': 1}, 'axis-y0': {'o': 1},
               'sub-line': {'o': 1}, 'lbl-sub': {'o': 1}, 'dot-o': {'o': 1},
               'dot-u': {'o': 1}, 'lbl-u': {'o': 1}})
    sc.change(bi(f'In the x₃ = 0 slice, x₁ + x₂ = 0 passes through (0, 0) and u = ({u[0]}, {u[1]}), forming a subspace.',
                 f'在 x₃ = 0 切片上，x₁ + x₂ = 0 经过原点 (0, 0) 与 u = ({u[0]}, {u[1]})，是一个线性子空间。'), s1)

    # Step 2: scaling u stays on the subspace
    sc.change(bi(f'Scaling u = ({u[0]}, {u[1]}) by 2 slides it to ({2*u[0]}, {2*u[1]}), staying on the line.',
                 f'把 u = ({u[0]}, {u[1]}) 放大 2 倍滑到 ({2*u[0]}, {2*u[1]})，依然留在这条直线上。'), {
        'sub-line': {'color': TEAL}, 'lbl-sub': {'color': TEAL},
        'dot-u': {'cx': p2u[0], 'cy': p2u[1], 'fill': YELLOW},
        'lbl-u': {'o': 0},
    })

    # Step 3: affine line x1 + x2 = 1 misses origin
    sc.change(bi('Shifting the sum to x₁ + x₂ = 1 gives a parallel affine line that misses (0, 0).',
                 '把总和改成 x₁ + x₂ = 1，得到一条不经过原点的平行仿射直线。'), {
        'sub-line': {'o': 0.35}, 'lbl-sub': {'o': 0.35}, 'dot-u': {'o': 0},
        'aff-line': {'o': 1}, 'lbl-aff': {'o': 1},
    })

    # Step 4: probability simplex segment
    sc.change(bi(f'Requiring x₁, x₂ ≥ 0 trims it to the probability simplex segment between p and q.',
                 f'再要求坐标非负，就缩成 p 与 q 之间的概率单纯形线段。'), {
        'aff-line': {'color': GREY, 'o': 0.55}, 'lbl-aff': {'color': GREY, 'o': 0.7},
        'simp-seg': {'o': 1}, 'dot-p': {'o': 1}, 'dot-q': {'o': 1},
        'lbl-p': {'o': 1}, 'lbl-q': {'o': 1},
    })

    # Step 5: p+q leaves the simplex
    sc.change(bi(f'Adding p + q = ({sum_pq[0]}, {sum_pq[1]}) jumps off the segment—ordinary addition leaves the set.',
                 f'相加 p + q = ({sum_pq[0]}, {sum_pq[1]}) 会跳出线段，普通加法不封闭。'), {
        'simp-seg': {'color': BLUE},
        'dot-test': {'o': 1}, 'lbl-pq': {'o': 1},
    })

    # Step 6: convex average stays on the simplex
    sc.change(bi('The convex average ½p + ½q = (½, ½) lands right on the segment.',
                 '凸平均 ½p + ½q = (½, ½) 恰好落回线段上。'), {
        'dot-test': {'fill': RED}, 'lbl-pq': {'color': RED},
        'dot-avg': {'o': 1}, 'lbl-avg': {'o': 1},
    })

    # Step 7: takeaway — highlight subspace, affine line, and simplex
    sc.change(bi('Subspaces pass through 0 and allow all combinations; affine sets and simplices restrict them.',
                 '子空间过原点且允许任意组合；仿射集与单纯形限制了允许的组合。'), {
        'dot-avg': {'fill': TEAL}, 'lbl-avg': {'color': TEAL},
        'sub-line': {'o': 1, 'color': YELLOW}, 'lbl-sub': {'o': 1, 'color': YELLOW},
        'aff-line': {'o': 0.85, 'color': YELLOW}, 'lbl-aff': {'o': 0.9, 'color': YELLOW},
        'simp-seg': {'color': YELLOW},
    })

    return sc


for name, fn in [('closure-test', scene_closure_test), ('subspace-vs-simplex', scene_subspace_vs_simplex)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
