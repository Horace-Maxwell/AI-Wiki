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
    sc = Scene(bi('Why tree messages never double-count',
                  '树上的消息传递为什么不重复计数'), h=308)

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
    sc.text('sub-lt', 103, 158, bi('left (u, A, f)', '左半侧 (u, A, f)'), size=13, color=BLUE, weight=700, o=0)
    sc.text('sub-rt', 334, 158, bi('right (B, g, C)', '右半侧 (B, g, C)'), size=13, color=TEAL, weight=700, o=0)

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
    sc.text('m-fbt', 200, 58, bi('from left', '来自左侧'), size=13, color=YELLOW, weight=700, o=0)
    sc.arrow('m-gb', 286, 142, 246, 142, color=TEAL, sw=1.8, o=0)
    sc.text('m-gbt', 238, 168, bi('from right', '来自右侧'), size=13, color=TEAL, weight=700, o=0)

    sc.line('cut', 200, 94, 200, 122, color=RED, sw=2.0, dash='3 2', o=0)

    sc.rect('lg-v', 30, 188, 14, 14, fill='#101828', stroke=BLUE, sw=1.4, rx=7, o=0)
    sc.text('lg-vt', 52, 200, bi('variable (circle)', '变量（圆）'), size=13, color=GREY, anchor='start', o=0)
    sc.rect('lg-f', 198, 188, 14, 14, fill='#1d2942', stroke=PURPLE, sw=1.4, rx=2, o=0)
    sc.text('lg-ft', 220, 200, bi('factor (square)', '函数因子（方）'), size=13, color=GREY, anchor='start', o=0)

    sc.rect('bar', 16, 222, 368, 58, fill='#172136', stroke=YELLOW, sw=1.3, rx=8, o=0)
    sc.text('bt1', 200, 245,
            bi(f'Tree gives exact answers and total weight {z_prior}',
               f'无环树给出精确概率与总权重 {z_prior}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 268,
            bi('Add a loop and exactness is no longer guaranteed',
               '一旦图里出现环路，就不再保证结果精确'),
            size=13, color=GREY, o=0)

    s1 = {'lg-v': {'o': 1}, 'lg-vt': {'o': 1}, 'lg-f': {'o': 1}, 'lg-ft': {'o': 1}}
    for u, v, *_ in edges:
        s1[f'e-{u}{v}'] = {'o': 1}
    for tag, *_ in nodes:
        s1[f'n-{tag}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'nl-{tag}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Made-up example: variables A, B, C (circles) connect only to score tables u, f, g (squares, called factors), forming a loop-free chain.',
                 '虚构例子：变量 A、B、C（圆圈）只与打分函数 u、f、g（方块，称作因子）相连，连成一棵无环链树。'), s1)

    s2 = {
        'cut': {'o': 1}, 'e-fB': {'stroke': RED, 'o': 0.35},
        'sub-l': {'o': 1, 'stroke': YELLOW}, 'sub-r': {'o': 1, 'stroke': YELLOW},
        'sub-lt': {'o': 1, 'fill': YELLOW}, 'sub-rt': {'o': 1, 'fill': YELLOW},
    }
    for tag, _, kind, _ in nodes:
        s2[f'n-{tag}'] = {'stroke': PURPLE if kind == 'factor' else BLUE}
        s2[f'nl-{tag}'] = {'fill': PURPLE if kind == 'factor' else WHITE}
    sc.change(bi('Cut any single link, such as between f and B: the tree splits cleanly into two separate halves with no shared factors.',
                 '剪断任意一条连线（如 f 与 B 之间），整棵树就会干净地分成互不重叠的左右两半。'), s2)

    sc.change(bi('Each incoming message sums up only its own side without echoing back, so multiplying both messages at B never counts a factor twice.',
                 '每条传入消息只汇总各自一侧而不会把信号弹回，因此在 B 处相乘时绝不会重复计算任何因子。'), {
        'cut': {'o': 0}, 'e-fB': {'stroke': GREY, 'o': 1},
        'sub-l': {'stroke': BLUE}, 'sub-r': {'stroke': TEAL},
        'sub-lt': {'fill': BLUE}, 'sub-rt': {'fill': TEAL},
        'm-fb': {'o': 1, 'stroke': YELLOW}, 'm-fbt': {'o': 1, 'fill': YELLOW},
        'm-gb': {'o': 1, 'stroke': YELLOW}, 'm-gbt': {'o': 1, 'fill': YELLOW},
        'n-B': {'stroke': YELLOW},
    })

    sc.change(bi(f'In this tree example, unscaled messages give the same total weight {z_prior} at every variable; if a loop exists, that exact guarantee breaks.',
                 f'在这个树形小例子里，不缩放的消息在每个变量处都给出总权重 {z_prior}；一旦图中有环，精确保证便不再成立。'), {
        'n-B': {'stroke': BLUE},
        'm-fb': {'stroke': BLUE}, 'm-fbt': {'fill': BLUE},
        'm-gb': {'stroke': TEAL}, 'm-gbt': {'fill': TEAL},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_chain_marginals_and_evidence():
    sc = Scene(bi('Pinning B to 1 updates its neighbors',
                  '观测到 B 为 1 后更新相邻变量'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=136,
              xlim=(-0.6, 2.6), ylim=(0, 1.18),
              xticks=[], yticks=[0, 0.25, 0.5, 0.75, 1.0],
              xlabel=bi('variable', '变量'),
              ylabel=bi('chance of 1', '取 1 的概率'), shown=False)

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
    sc.rect('lg1', 132, 41, 10, 10, fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 146, 50, bi(f'before (total {z_prior})', f'观测前（总重 {z_prior}）'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 260, 41, 10, 10, fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 274, 50, bi(f'given B is 1 ({z_obs})', f'已知 B 为 1（{z_obs}）'), size=13, color=TEAL, anchor='start', o=0)

    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'Chance B is 1 = {z_obs} / {z_prior} = {p_ev}',
               f'B 取 1 的概率 = 新旧总重之比 = {z_obs}/{z_prior} = {p_ev}'),
            size=13, color=YELLOW, weight=700, o=0)

    s1 = ax.show(1)
    s1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bp-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'lp-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this made-up chain example, message passing finds total weight {z_prior} and chances {m_prior[0][1]}, {m_prior[1][1]}, and {m_prior[2][1]} for state one.',
                 f'在这个链树虚构例子里，局部消息传递算出总权重 {z_prior}，以及三个变量取一的概率 {m_prior[0][1]}、{m_prior[1][1]}、{m_prior[2][1]}。'), s1)

    s2 = {'lg2': {'o': 1}, 'lg2t': {'o': 1, 'fill': YELLOW},
          'bo-1': {'o': 1, 'stroke': YELLOW}, 'lo-1': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s2[f'bp-{i}'] = {'stroke': BLUE}
        s2[f'lp-{i}'] = {'fill': BLUE}
    sc.change(bi(f'Now observe that B is 1 by attaching a filter factor at B: B’s chance locks at {m_obs[1][1]}, and the total weight drops to {z_obs}.',
                 f'现在观测到 B 为 1（在 B 处加筛选因子）：B 取 1 的概率锁定为 {m_obs[1][1]}，未归一化总权重降为 {z_obs}。'), s2)

    sc.change(bi(f'Messages carry that news outward from B to both ends, lifting A’s chance to {m_obs[0][1]} and C’s chance to {m_obs[2][1]}.',
                 f'消息从 B 向两端传开，把 A 取 1 的概率推高到 {m_obs[0][1]}，把 C 取 1 的概率推高到 {m_obs[2][1]}。'), {
        'bo-1': {'stroke': TEAL}, 'lo-1': {'fill': TEAL}, 'lg2t': {'fill': TEAL},
        'bo-0': {'o': 1, 'stroke': YELLOW}, 'lo-0': {'o': 1, 'fill': YELLOW},
        'bo-2': {'o': 1, 'stroke': YELLOW}, 'lo-2': {'o': 1, 'fill': YELLOW},
    })

    sc.change(bi(f'Because unscaled messages keep the overall totals, dividing new total {z_obs} by old total {z_prior} directly recovers B’s prior chance {p_ev}.',
                 f'因为未缩放的消息保留了全局总量，用新总重 {z_obs} 除以旧总重 {z_prior} 就能直接恢复 B 原先的概率 {p_ev}。'), {
        'bo-0': {'stroke': TEAL}, 'lo-0': {'fill': TEAL},
        'bo-2': {'stroke': TEAL}, 'lo-2': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('bipartite-tree-messages', scene_bipartite_tree_messages),
                 ('chain-marginals-and-evidence', scene_chain_marginals_and_evidence)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
