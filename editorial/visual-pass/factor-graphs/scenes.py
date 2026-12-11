import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('factor-graphs')
F = ns['F']
tree_marginals = ns['tree_marginals']

factors = [((0,), [1, 2]), ((0, 1), [3, 1, 1, 3]), ((1, 2), [2, 1, 1, 2])]
m_prior, z_prior = tree_marginals(3, factors)
m_obs, z_obs = tree_marginals(3, factors + [((1,), [0, 1])])
p_ev = z_obs / z_prior
parity = [((0, 1, 2), [1, 0, 0, 1, 0, 1, 1, 0])]
_, z_parity = tree_marginals(3, parity)

OUT = R / 'public' / 'anim' / 'factor-graphs'
dims = {}


def scene_bipartite_tree_messages():
    sc = Scene(bi('Tree u—A—f—B—g—C and disjoint split',
                  '二分树 u—A—f—B—g—C 与删边分裂'), h=308)

    nodes = [
        ('u', 42, 'factor', 'u'),
        ('A', 104, 'var', 'A'),
        ('f', 166, 'factor', 'f'),
        ('B', 234, 'var', 'B'),
        ('g', 296, 'factor', 'g'),
        ('C', 358, 'var', 'C'),
    ]
    cy = 108
    edges = [('u', 'A', 42 + 12, 104 - 15),
             ('A', 'f', 104 + 15, 166 - 12),
             ('f', 'B', 166 + 12, 234 - 15),
             ('B', 'g', 234 + 15, 296 - 12),
             ('g', 'C', 296 + 12, 358 - 15)]

    sc.rect('sub-l', 18, 76, 170, 64, fill='#172136', fill_opacity=0.65, stroke=BLUE, sw=1.4, rx=8, dash='5 3', o=0)
    sc.rect('sub-r', 212, 76, 170, 64, fill='#172136', fill_opacity=0.65, stroke=TEAL, sw=1.4, rx=8, dash='5 3', o=0)
    sc.text('sub-lt', 103, 158, bi('left (u, A, f)', '左侧 (u, A, f)'), size=13, color=BLUE, weight=700, o=0)
    sc.text('sub-rt', 324, 158, bi('right (B, g, C)', '右侧 (B, g, C)'), size=13, color=TEAL, weight=700, o=0)

    for u, v, x1, x2 in edges:
        sc.line(f'e-{u}{v}', x1, cy, x2, cy, color=GREY, sw=2.0, o=0)

    for tag, cx, kind, lbl in nodes:
        if kind == 'factor':
            sc.rect(f'n-{tag}', cx - 12, cy - 12, 24, 24, fill='#1d2942', stroke=PURPLE, sw=1.6, rx=3, o=0)
            sc.text(f'nl-{tag}', cx, cy + 5, lbl, size=13, color=PURPLE, weight=700, o=0)
        else:
            sc.rect(f'n-{tag}', cx - 15, cy - 15, 30, 30, fill='#101828', stroke=BLUE, sw=1.6, rx=15, o=0)
            sc.text(f'nl-{tag}', cx, cy + 5, lbl, size=13, color=WHITE, weight=700, o=0)

    sc.arrow('m-fb', 176, 68, 224, 68, color=YELLOW, sw=1.8, o=0)
    sc.text('m-fbt', 200, 58, 'm_{f→B}', size=13, color=YELLOW, weight=700, o=0)
    sc.arrow('m-gb', 286, 142, 246, 142, color=TEAL, sw=1.8, o=0)
    sc.text('m-gbt', 236, 168, 'm_{g→B}', size=13, color=TEAL, weight=700, o=0)

    sc.line('cut', 200, 94, 200, 122, color=RED, sw=2.0, dash='3 2', o=0)

    sc.rect('lg-v', 30, 188, 14, 14, fill='#101828', stroke=BLUE, sw=1.4, rx=7, o=0)
    sc.text('lg-vt', 94, 200, bi('variable node', '变量节点'), size=13, color=GREY, o=0)
    sc.rect('lg-f', 190, 188, 14, 14, fill='#1d2942', stroke=PURPLE, sw=1.4, rx=2, o=0)
    sc.text('lg-ft', 252, 200, bi('factor node', '因子节点'), size=13, color=GREY, o=0)

    sc.rect('bar', 16, 222, 368, 58, fill='#172136', stroke=YELLOW, sw=1.3, rx=8, o=0)
    sc.text('bt1', 200, 245,
            bi(f'Tree → exact marginals & Z = {z_prior} at every variable',
               f'树 → 每个变量处均得精确边缘与 Z = {z_prior}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 268,
            bi('With a cycle, exactness is no longer guaranteed',
               '一旦有环，便不再保证精确'),
            size=13, color=GREY, o=0)

    s1 = {'lg-v': {'o': 1}, 'lg-vt': {'o': 1}, 'lg-f': {'o': 1}, 'lg-ft': {'o': 1}}
    for u, v, *_ in edges:
        s1[f'e-{u}{v}'] = {'o': 1}
    for tag, *_ in nodes:
        s1[f'n-{tag}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'nl-{tag}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Variables (circles) connect only to factors (squares): u(A)f(A,B)g(B,C) forms the bipartite chain tree u—A—f—B—g—C.',
                 '变量（圆）只与因子（方）相连：u(A)f(A,B)g(B,C) 构成二分链树 u—A—f—B—g—C。'), s1)

    s2 = {
        'cut': {'o': 1}, 'e-fB': {'stroke': RED, 'o': 0.35},
        'sub-l': {'o': 1, 'stroke': YELLOW}, 'sub-r': {'o': 1, 'stroke': YELLOW},
        'sub-lt': {'o': 1, 'fill': YELLOW}, 'sub-rt': {'o': 1, 'fill': YELLOW},
    }
    for tag, _, kind, _ in nodes:
        s2[f'n-{tag}'] = {'stroke': PURPLE if kind == 'factor' else BLUE}
        s2[f'nl-{tag}'] = {'fill': PURPLE if kind == 'factor' else WHITE}
    sc.change(bi('Deleting any edge such as f—B splits the tree into two disjoint subtrees, so factors on each side never overlap.',
                 '删除任意一条边（如 f—B）会把树切成两个不相交子树，两侧因子互不重叠。'), s2)

    sc.change(bi('Each message excludes its destination edge: m_{f→B} summarizes (u, A, f) and m_{g→B} summarizes (g, C), multiplying at B without double counting.',
                 '消息排除目标边：m_{f→B} 汇总 (u, A, f)，m_{g→B} 汇总 (g, C)，在 B 处相乘而不重复计数。'), {
        'cut': {'o': 0}, 'e-fB': {'stroke': GREY, 'o': 1},
        'sub-l': {'stroke': BLUE}, 'sub-r': {'stroke': TEAL},
        'sub-lt': {'fill': BLUE}, 'sub-rt': {'fill': TEAL},
        'm-fb': {'o': 1, 'stroke': YELLOW}, 'm-fbt': {'o': 1, 'fill': YELLOW},
        'm-gb': {'o': 1, 'stroke': YELLOW}, 'm-gbt': {'o': 1, 'fill': YELLOW},
        'n-B': {'stroke': YELLOW},
    })

    sc.change(bi(f'Unnormalized messages give Z = {z_prior} at every variable; with a cycle, exactness is no longer guaranteed.',
                 f'未缩放消息在每个变量处都给出 Z = {z_prior}；一旦有环便不再保证精确。'), {
        'n-B': {'stroke': BLUE},
        'm-fb': {'stroke': BLUE}, 'm-fbt': {'fill': BLUE},
        'm-gb': {'stroke': TEAL}, 'm-gbt': {'fill': TEAL},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_chain_marginals_and_evidence():
    sc = Scene(bi('Exact tree marginals: prior vs B = 1 evidence',
                  '精确树边缘：先验与观察 B = 1 后验'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=136,
              xlim=(-0.6, 2.6), ylim=(0, 1.18),
              xticks=[], yticks=[0, 0.25, 0.5, 0.75, 1.0],
              xlabel=bi('variable', '变量'), ylabel='P(X = 1)', shown=False)

    names = ['A', 'B', 'C']
    for i, nm in enumerate(names):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, nm, size=13, color=GREY, o=0)

        p0 = m_prior[i][1]
        y0 = ax.Y(float(p0))
        sc.rect(f'bp-{i}', cx - 28, y0, 24, ax.Y(0) - y0,
                fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.3, rx=3, o=0)
        sc.text(f'lp-{i}', cx - 16, y0 - 6, f'{p0}', size=13, color=BLUE, weight=700, o=0)

        p1 = m_obs[i][1]
        y1 = ax.Y(float(p1))
        sc.rect(f'bo-{i}', cx + 4, y1, 24, ax.Y(0) - y1,
                fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.3, rx=3, o=0)
        sc.text(f'lo-{i}', cx + 16, y1 - 6, f'{p1}', size=13, color=TEAL, weight=700, o=0)

    # Legend placed cleanly to the right of ylabel
    sc.rect('lg1', 120, 41, 10, 10, fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 180, 50, bi(f'prior (Z={z_prior})', f'先验 (Z={z_prior})'), size=13, color=BLUE, o=0)
    sc.rect('lg2', 240, 41, 10, 10, fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 316, 50, bi(f'given B=1 (Z={z_obs})', f'给定 B=1 (Z={z_obs})'), size=13, color=TEAL, o=0)

    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'Evidence prob P(B=1) = {z_obs}/{z_prior} = {p_ev}',
               f'证据概率 P(B=1) = {z_obs}/{z_prior} = {p_ev}'),
            size=13, color=YELLOW, weight=700, o=0)

    s1 = ax.show(1)
    s1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bp-{i}'] = {'o': 1}
        s1[f'lp-{i}'] = {'o': 1}
    sc.change(bi(f'On the chain tree, exact sum-product gives Z = {z_prior} and P(1) = ({m_prior[0][1]}, {m_prior[1][1]}, {m_prior[2][1]}), matching full enumeration.',
                 f'在链树上，精确 sum-product 给出 Z = {z_prior} 及 P(1) = ({m_prior[0][1]}, {m_prior[1][1]}, {m_prior[2][1]})，与全枚举一致。'), s1)

    sc.change(bi(f'Attaching unary indicator [0, 1] at B fixes P(B=1|B=1) = {m_obs[1][1]} and lowers the unnormalized total to Z = {z_obs}.',
                 f'在 B 处加一元指示因子 [0, 1] 使 P(B=1|B=1) = {m_obs[1][1]}，未归一化总量降为 Z = {z_obs}。'), {
        'lg2': {'o': 1}, 'lg2t': {'o': 1, 'fill': YELLOW},
        'bo-1': {'o': 1, 'stroke': YELLOW}, 'lo-1': {'o': 1, 'fill': YELLOW},
    })

    sc.change(bi(f'Messages propagate outward from B = 1, raising endpoint probabilities to P(A=1|B=1) = {m_obs[0][1]} and P(C=1|B=1) = {m_obs[2][1]}.',
                 f'消息从 B = 1 向两端传播，端点概率升至 P(A=1|B=1) = {m_obs[0][1]} 与 P(C=1|B=1) = {m_obs[2][1]}。'), {
        'bo-1': {'stroke': TEAL}, 'lo-1': {'fill': TEAL}, 'lg2t': {'fill': TEAL},
        'bo-0': {'o': 1, 'stroke': YELLOW}, 'lo-0': {'o': 1, 'fill': YELLOW},
        'bo-2': {'o': 1, 'stroke': YELLOW}, 'lo-2': {'o': 1, 'fill': YELLOW},
    })

    sc.change(bi(f'Because unnormalized messages keep global scales, the ratio {z_obs}/{z_prior} = {p_ev} recovers P(B=1) directly.',
                 f'未缩放消息保留了全局尺度，新旧归一化量之比 {z_obs}/{z_prior} = {p_ev} 直接给出证据概率 P(B=1)。'), {
        'bo-0': {'stroke': TEAL}, 'lo-0': {'fill': TEAL},
        'bo-2': {'stroke': TEAL}, 'lo-2': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('bipartite-tree-messages', scene_bipartite_tree_messages),
                 ('chain-marginals-and-evidence', scene_chain_marginals_and_evidence)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
