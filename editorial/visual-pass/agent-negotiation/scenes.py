import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('agent-negotiation')
allocations = ns['allocations']
pareto = ns['pareto']
negotiate = ns['negotiate']

space = list(allocations())
all_pts = sorted({u for _, u in space})
frontier = pareto(space)

r_known = negotiate(3, 3, knows_other=True)          # round 3, (8, 6)
r_priv_cc = negotiate(3, 3, knows_other=False)       # round 5, (5, 5)
r_priv_bc = negotiate(0.3, 3, knows_other=False)     # no deal, (0, 0)

u_kn = tuple(r_known['utilities'])                   # (8, 6)
u_in = tuple(r_priv_cc['utilities'])                 # (5, 5)
u_nd = tuple(r_priv_bc['utilities'])                 # (0, 0)
n_splits = len(space)                                # 24

OUT = R / 'public' / 'anim' / 'agent-negotiation'
dims = {}


def scene_pareto_and_private_bargaining():
    sc = Scene(bi('Hidden values risk weak deals or no deal',
                  '私有估值易致低效协议或谈判破裂'), h=268)

    # Equal-scale 2D utility plot (0..10.5 on both axes) on left, legend/readouts on right
    ax = Axes(sc, 'ax', x=46, y=21, w=186, h=186,
              xlim=(0, 10.5), ylim=(0, 10.5),
              xticks=[0, 5, 10], yticks=[0, 5, 10],
              xlabel=bi('Agent A score', 'A 得分'),
              ylabel=bi('B score', 'B 得分'),
              shown=False, equal=True)

    # Interior feasible utility points (excluding our 3 spotlight outcomes & frontier)
    spot = {u_kn, u_in, u_nd}
    fset = set(frontier)
    interior = [p for p in all_pts if p not in fset and p not in spot]
    for idx, (ua, ub) in enumerate(interior):
        sc.circle(f'pt-{idx}', ax.X(ua), ax.Y(ub), 3.2, fill=DIM, o=0)

    # Pareto frontier polyline + non-spotlight frontier dots
    sc.polyline('front-ln', ax.pts([p[0] for p in frontier], [p[1] for p in frontier]),
                color=YELLOW, sw=2.2, o=0)
    f_others = [p for p in frontier if p != u_kn]
    for idx, (ua, ub) in enumerate(f_others):
        sc.circle(f'fp-{idx}', ax.X(ua), ax.Y(ub), 4.0, fill=BLUE, o=0)

    # Three spotlight negotiation outcomes: (8,6), (5,5), (0,0)
    sc.circle('p-kn', ax.X(u_kn[0]), ax.Y(u_kn[1]), 6.0, fill=YELLOW, o=0)
    sc.circle('p-in', ax.X(u_in[0]), ax.Y(u_in[1]), 6.0, fill=YELLOW, o=0)
    sc.circle('p-nd', ax.X(u_nd[0]), ax.Y(u_nd[1]), 6.0, fill=YELLOW, o=0)

    # Right-side cards (x=242..386, w=144) — keeps all labels off the plot lines!
    rx, rw = 242, 144
    cards = [
        ('c1', 't1', 26, bi(f'Known: ({u_kn[0]}, {u_kn[1]}) ✓', f'公开估值：({u_kn[0]}, {u_kn[1]}) ✓')),
        ('c2', 't2', 88, bi(f'Private soft: ({u_in[0]}, {u_in[1]})', f'私有让步：({u_in[0]}, {u_in[1]})')),
        ('c3', 't3', 150, bi(f'Private firm: ({u_nd[0]}, {u_nd[1]}) ✗', f'私有强硬：({u_nd[0]}, {u_nd[1]}) ✗')),
    ]
    for cid, tid, yy, label in cards:
        sc.rect(cid, rx, yy, rw, 44, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
        sc.text(tid, rx + rw / 2, yy + 27, label, size=13, color=WHITE, weight=600, o=0)

    # Step 1: 24 item splits and the 7-point Pareto frontier
    s1 = ax.show(1)
    for idx in range(len(interior)):
        s1[f'pt-{idx}'] = {'o': 0.7}
    for idx in range(len(f_others)):
        s1[f'fp-{idx}'] = {'o': 1, 'fill': YELLOW}
    s1['p-kn'] = {'o': 1, 'fill': YELLOW, 'r': 4.0}
    s1['front-ln'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'In this invented example, 6 items give {n_splits} possible deals. The outer curve marks splits where neither side can gain for free.',
                 f'在这个虚构的小例子里，分配 6 件物品共有 {n_splits} 种方案；外侧折线是无法再让双方白白共赢的帕累托前沿。'), s1)

    # Step 2: Known values -> trade books for balls to reach (8, 6) on the frontier
    s2 = {'front-ln': {'stroke': BLUE},
          'p-kn': {'fill': YELLOW, 'r': 6.5},
          'c1': {'o': 1, 'stroke': YELLOW}, 't1': {'o': 1, 'fill': YELLOW}}
    for idx in range(len(f_others)):
        s2[f'fp-{idx}'] = {'fill': BLUE}
    sc.change(bi(f'In this small run, when each side knows what the other values, trading books for balls reaches ({u_kn[0]}, {u_kn[1]}) on the outer curve.',
                 f'在这个小例子里，若双方清楚彼此喜好，用书换球可在第 {r_known["round"]} 轮达成前沿上的高效协议 ({u_kn[0]}, {u_kn[1]})。'), s2)

    # Step 3: Private values, two early conceders -> settle inside at (5, 5), dominated by (6, 7)
    sc.change(bi(f'When values are hidden, two quick-conceding agents settle at ({u_in[0]}, {u_in[1]}), missing a (6, 7) trade better for both.',
                 f'估值私有时，两个早早让步的智能体停在内部 ({u_in[0]}, {u_in[1]})，看不见对双方都更好的 (6, 7)。'), {
        'p-kn': {'fill': TEAL, 'r': 5.5}, 'c1': {'stroke': TEAL}, 't1': {'fill': TEAL},
        'p-in': {'o': 1, 'fill': YELLOW, 'r': 6.5},
        'c2': {'o': 1, 'stroke': YELLOW}, 't2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Private values, A holds firm -> clock runs out, breakdown at (0, 0)
    sc.change(bi(f'In this small run, if agent A holds out firmly under hidden values, the deadline expires with no deal—leaving both at ({u_nd[0]}, {u_nd[1]}).',
                 f'在这个小例子里，若估值私有且 A 强硬坚持到截止轮次，谈判直接破裂，双方都只得 ({u_nd[0]}, {u_nd[1]})。'), {
        'p-in': {'fill': PURPLE, 'r': 5.5}, 'c2': {'stroke': PURPLE}, 't2': {'fill': PURPLE},
        'p-nd': {'o': 1, 'fill': YELLOW, 'r': 6.5},
        'c3': {'o': 1, 'stroke': YELLOW}, 't3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Good negotiation cannot be judged by one score alone: measure deal rate, individual gain and whether value was wasted.',
                 '评估协商不能只看单一均分，必须同时看成交率、个体得分以及是否落在了高效前沿上。'), {
        'p-nd': {'fill': RED, 'r': 5.5}, 'c3': {'stroke': RED}, 't3': {'fill': RED},
    })

    return sc


dims['pareto-and-private-bargaining'] = scene_pareto_and_private_bargaining().write(OUT, 'pareto-and-private-bargaining')
print(json.dumps(dims))
