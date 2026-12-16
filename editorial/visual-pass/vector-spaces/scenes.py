import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('vector-spaces')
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
    sc = Scene(bi('When adding valid lists breaks the rule',
                  '把合法数组相加，结果还会合法吗？'), h=305)

    def mx(val):
        return 230 + (val + 1) / 3 * 130

    # Top panel: Zero-sum set (sum = 0)
    sc.rect('top-bg', 24, 48, 352, 102, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('top-hdr', 38, 66, bi('Balanced lists: sum = 0', '平衡账目：总和 = 0'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.text('top-uv', 38, 88, f'u = {u},  v = {v}', size=13, color=BLUE, anchor='start', o=0)
    sc.text('top-res', 38, 110, f'2u − 3v = {comb_uv}', size=13, color=TEAL, weight=600, anchor='start', o=0)

    sc.line('t-bar', mx(-1), 132, mx(2), 132, color=DIM, sw=3, o=0)
    sc.circle('t-tgt', mx(0), 132, 7, fill='none', stroke=TEAL, sw=2, o=0)
    sc.text('t-t0', mx(0), 118, '0', size=13, color=TEAL, o=0)
    sc.circle('t-dot', mx(sum(u)), 132, 5, fill=TEAL, o=0)
    sc.text('t-ok', 356, 66, bi('Stays inside ✓', '留在集内 ✓'), size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Bottom panel: Probability vectors (v >= 0, sum = 1)
    sc.rect('bot-bg', 24, 166, 352, 112, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('bot-hdr', 38, 184, bi('Probabilities: sum = 1', '概率列表：总和 = 1'),
            size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('bot-pq', 38, 206, f'p = {p},  q = {q}', size=13, color=BLUE, anchor='start', o=0)
    sc.text('bot-add', 38, 228,
            bi(f'p + q = {sum_pq} (sum = {sum(sum_pq)})',
               f'p + q = {sum_pq}（总和 = {sum(sum_pq)}）'),
            size=13, color=RED, weight=600, anchor='start', o=0)
    sc.text('bot-avg', 38, 228,
            bi(f'½p + ½q = (½, ½, 0) (sum = {int(sum(avg_pq))})',
               f'½p + ½q = (½, ½, 0)（总和 = {int(sum(avg_pq))}）'),
            size=13, color=TEAL, weight=600, anchor='start', o=0)

    sc.line('b-bar', mx(-1), 256, mx(2), 256, color=DIM, sw=3, o=0)
    sc.circle('b-tgt', mx(1), 256, 7, fill='none', stroke=TEAL, sw=2, o=0)
    sc.text('b-t1', mx(1), 242, '1', size=13, color=TEAL, o=0)
    sc.text('b-t2', mx(2), 242, '2', size=13, color=RED, o=0)
    sc.circle('b-dot', mx(sum(p)), 256, 5, fill=TEAL, o=0)
    sc.text('b-no', 356, 184, bi('Jumps out ✗', '加出界外 ✗'), size=13, color=RED, weight=700, anchor='end', o=0)
    sc.text('b-avg-ok', 356, 184, bi('Blend works ✓ (not +)', '平均合法 ✓（加法越界）'),
            size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Step 1: zero-sum inputs
    sc.change(bi(f'In this made-up check, start with two balanced three-number lists u and v whose entries each add up to {sum(u)}.',
                 f'在这个虚构检验里，先看两组平衡账目列表 u 和 v：它们各自的三个数加起来都等于 {sum(u)}。'), {
        'top-bg': {'o': 1, 'stroke': YELLOW}, 'top-hdr': {'o': 1},
        'top-uv': {'o': 1, 'fill': YELLOW},
        't-bar': {'o': 1}, 't-tgt': {'o': 1}, 't-t0': {'o': 1},
        't-dot': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: 2u - 3v stays at sum = 0
    sc.change(bi(f'Scale and combine them into 2u − 3v: the resulting list on screen still adds up to {sum(comb_uv)}, staying inside the balanced set.',
                 f'任意缩放并组合成 2u − 3v：算出来的新列表三个数相加依然等于 {sum(comb_uv)}，稳稳留在集合内。'), {
        'top-uv': {'fill': BLUE},
        'top-res': {'o': 1, 'fill': YELLOW},
        't-dot': {'cx': mx(sum(comb_uv)), 'fill': YELLOW},
        't-ok': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: probability inputs
    sc.change(bi(f'Now take two valid probability lists p and q: their entries are nonnegative and each list adds up to {sum(p)}.',
                 f'再看两组概率列表 p 和 q：每个数都不小于零，且每组总和都等于 {sum(p)}。'), {
        'top-bg': {'stroke': TEAL}, 'top-res': {'fill': TEAL}, 't-dot': {'fill': TEAL}, 't-ok': {'fill': TEAL},
        'bot-bg': {'o': 1, 'stroke': YELLOW}, 'bot-hdr': {'o': 1},
        'bot-pq': {'o': 1, 'fill': YELLOW},
        'b-bar': {'o': 1}, 'b-tgt': {'o': 1}, 'b-t1': {'o': 1},
        'b-dot': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: p + q jumps to sum = 2
    sc.change(bi(f'Add them directly to get p + q: the total jumps to {sum(sum_pq)}, breaking the sum-to-1 probability rule.',
                 f'把它们直接相加得到 p + q：总和一下子跳到 {sum(sum_pq)}，打破了概率总和必须为 1 的规定。'), {
        'bot-pq': {'fill': BLUE},
        'bot-add': {'o': 1, 'fill': YELLOW}, 'b-t2': {'o': 1},
        'b-dot': {'cx': mx(sum(sum_pq)), 'fill': YELLOW},
        'bot-bg': {'stroke': RED},
        'b-no': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: convex average stays valid
    sc.change(bi(f'Averaging half of p with half of q brings the total back to {int(sum(avg_pq))}, keeping a valid probability list.',
                 f'若改取各占一半的平均 ½p + ½q，总和又回到 {int(sum(avg_pq))}，结果仍是合法的概率列表。'), {
        'bot-add': {'o': 0}, 'bot-avg': {'o': 1, 'fill': YELLOW},
        'b-no': {'o': 0}, 'b-avg-ok': {'o': 1, 'fill': YELLOW},
        'b-dot': {'cx': mx(float(sum(avg_pq))), 'fill': YELLOW},
        'bot-bg': {'stroke': YELLOW},
    })

    # Step 6: takeaway
    sc.change(bi('A vector space must allow every add-and-scale mix: balanced lists qualify, while probability lists only allow weighted averages.',
                 '向量空间要求任意加减缩放都不出界：平衡账目满足要求，而概率列表只允许做加权平均。'), {
        'bot-avg': {'fill': TEAL}, 'b-avg-ok': {'fill': TEAL},
        'b-dot': {'fill': TEAL}, 'bot-bg': {'stroke': BLUE},
    })

    return sc


def scene_subspace_vs_simplex():
    sc = Scene(bi('Line through zero vs shifted probability bar',
                  '过原点的直线 vs 平移后的概率线段'), h=310)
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
            color=TEAL, sw=2.6, o=0)
    sc.text('lbl-sub', ax.X(0.2), ax.Y(-1.75), 'x₁+x₂=0',
            size=13, color=TEAL, weight=600, anchor='start', o=0)
    sc.circle('dot-o', ox, oy, 4.5, fill=TEAL, o=0)
    sc.circle('dot-u', pu[0], pu[1], 5, fill=TEAL, o=0)
    sc.text('lbl-u', pu[0] + 10, pu[1] - 6, f'u=({u[0]},{u[1]})', size=13, color=TEAL, anchor='start', o=0)

    # Affine line: x1 + x2 = 1
    sc.line('aff-line', ax.X(-0.7), ax.Y(1.7), ax.X(2.4), ax.Y(-1.4),
            color=GREY, sw=2.2, dash='5 4', o=0)
    sc.text('lbl-aff', ax.X(0.25), ax.Y(1.62), 'x₁+x₂=1',
            size=13, color=GREY, weight=600, anchor='start', o=0)

    # Probability simplex segment: from (0, 1) to (1, 0)
    sc.line('simp-seg', pq[0], pq[1], pp[0], pp[1], color=BLUE, sw=4.0, o=0)
    sc.circle('dot-p', pp[0], pp[1], 4.5, fill=BLUE, o=0)
    sc.circle('dot-q', pq[0], pq[1], 4.5, fill=BLUE, o=0)
    sc.text('lbl-p', ax.X(1.38), ax.Y(0.18), f'p=({p[0]},{p[1]})', size=13, color=BLUE, anchor='start', o=0)
    sc.text('lbl-q', ax.X(0.16), ax.Y(1.22), f'q=({q[0]},{q[1]})', size=13, color=BLUE, anchor='start', o=0)

    # Test points: p+q and 1/2p+1/2q
    sc.circle('dot-test', ppq[0], ppq[1], 5.5, fill=RED, o=0)
    sc.text('lbl-pq', ppq[0] + 10, ppq[1] - 4, f'p+q=({sum_pq[0]},{sum_pq[1]}) ✗',
            size=13, color=RED, weight=600, anchor='start', o=0)
    sc.circle('dot-avg', pavg[0], pavg[1], 5.5, fill=TEAL, o=0)
    sc.text('lbl-avg', ax.X(float(avg_pq[0])) + 8, ax.Y(float(avg_pq[1])) - 8, '½p+½q ✓',
            size=13, color=TEAL, weight=600, anchor='start', o=0)

    # Step 1: zero-sum subspace passes through origin and contains u
    s1 = ax.show(1)
    s1.update({'axis-x0': {'o': 1}, 'axis-y0': {'o': 1},
               'sub-line': {'o': 1, 'stroke': YELLOW}, 'lbl-sub': {'o': 1, 'fill': YELLOW},
               'dot-o': {'o': 1, 'fill': YELLOW},
               'dot-u': {'o': 1, 'fill': YELLOW}, 'lbl-u': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('On the flat slice where the third slot is 0, balanced rule x₁ + x₂ = 0 forms a line through (0, 0)—a true subspace.',
                 '在第三个数固定为 0 的平面切片上，x₁ + x₂ = 0 是一条穿过原点 (0, 0) 的直线（子空间）。'), s1)

    # Step 2: scaling u stays on the subspace
    sc.change(bi(f'Stretching u = ({u[0]}, {u[1]}) by a factor of two slides it to ({2*u[0]}, {2*u[1]}), staying right on that line.',
                 f'把点 u = ({u[0]}, {u[1]}) 拉长两倍滑到 ({2*u[0]}, {2*u[1]})，它依然留在这条直线上。'), {
        'sub-line': {'stroke': TEAL}, 'lbl-sub': {'fill': TEAL}, 'dot-o': {'fill': TEAL},
        'dot-u': {'cx': p2u[0], 'cy': p2u[1], 'fill': YELLOW},
        'lbl-u': {'o': 0},
    })

    # Step 3: affine line x1 + x2 = 1 misses origin
    sc.change(bi('Changing the rule to x₁ + x₂ = 1 shifts the line sideways so it misses (0, 0) (an affine line, not a subspace).',
                 '把条件改成 x₁ + x₂ = 1 后，直线平移离开了原点 (0, 0)（称为仿射直线，不再是子空间）。'), {
        'sub-line': {'o': 0.35}, 'lbl-sub': {'o': 0.35}, 'dot-u': {'o': 0},
        'aff-line': {'o': 1, 'stroke': YELLOW}, 'lbl-aff': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: probability segment
    sc.change(bi(f'Requiring nonnegative slots trims that shifted line down to the short probability segment between p = ({p[0]}, {p[1]}) and q = ({q[0]}, {q[1]}).',
                 f'再要求坐标非负，整条斜线就被裁成连接 p = ({p[0]}, {p[1]}) 与 q = ({q[0]}, {q[1]}) 的概率线段。'), {
        'aff-line': {'stroke': GREY, 'o': 0.55}, 'lbl-aff': {'fill': GREY, 'o': 0.7},
        'simp-seg': {'o': 1, 'stroke': YELLOW},
        'dot-p': {'o': 1, 'fill': YELLOW}, 'dot-q': {'o': 1, 'fill': YELLOW},
        'lbl-p': {'o': 1}, 'lbl-q': {'o': 1},
    })

    # Step 5: p+q leaves the segment
    sc.change(bi(f'Adding p + q jumps out to ({sum_pq[0]}, {sum_pq[1]}), completely off the probability segment.',
                 f'把两端直接相加得到 p + q = ({sum_pq[0]}, {sum_pq[1]})，一下子跳出了概率线段。'), {
        'simp-seg': {'stroke': BLUE}, 'dot-p': {'fill': BLUE}, 'dot-q': {'fill': BLUE},
        'dot-test': {'o': 1, 'fill': YELLOW}, 'lbl-pq': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: convex average stays on the segment
    sc.change(bi('Averaging half of each lands at (½, ½), right in the middle of the segment.',
                 '改取各一半的平均则落在 (½, ½)，不偏不倚停在线段正中间。'), {
        'dot-test': {'fill': RED}, 'lbl-pq': {'fill': RED},
        'dot-avg': {'o': 1, 'fill': YELLOW}, 'lbl-avg': {'o': 1, 'fill': YELLOW},
    })

    # Step 7: takeaway
    sc.change(bi('Only a line or plane through 0 allows every add-and-scale mix; shifted lines and probability segments restrict which mixes stay valid.',
                 '只有过原点 0 的直线或平面才允许任意加减缩放；平移线和概率线段都只接受受限的组合。'), {
        'dot-avg': {'fill': TEAL}, 'lbl-avg': {'fill': TEAL},
        'sub-line': {'o': 1, 'stroke': TEAL}, 'lbl-sub': {'o': 1, 'fill': TEAL},
        'aff-line': {'o': 0.8, 'stroke': GREY}, 'lbl-aff': {'o': 0.9, 'fill': GREY},
        'simp-seg': {'stroke': BLUE},
    })

    return sc


for name, fn in [('closure-test', scene_closure_test), ('subspace-vs-simplex', scene_subspace_vs_simplex)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
