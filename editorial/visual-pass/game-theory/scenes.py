import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('game-theory')
pd = ns['pd']
pure_nash = ns['pure_nash']
pareto_optimal = ns['pareto_optimal']

ne = pure_nash(pd)
po = set(pareto_optimal(pd))
assert ne == [('D', 'D')] and ('D', 'D') not in po

u00 = tuple(int(x) for x in pd['u'][0][0])  # (3, 3)
u01 = tuple(int(x) for x in pd['u'][0][1])  # (0, 5)
u10 = tuple(int(x) for x in pd['u'][1][0])  # (5, 0)
u11 = tuple(int(x) for x in pd['u'][1][1])  # (1, 1)

OUT = R / 'public' / 'anim' / 'game-theory'
dims = {}


def scene_dominance_nash_pareto():
    sc = Scene(bi('Why individually best moves hurt everyone',
                  '各自最划算的选择为何反而双输'), h=264)

    # 2x2 payoff table on left (x=56..236, y=48..208; each cell 86x74)
    cx0, cy0, cw, ch, gap = 58, 52, 86, 74, 8
    cx1, cy1 = cx0 + cw + gap, cy0 + ch + gap

    sc.text('col-hdr', cx0 + cw + gap / 2, 20, bi('Column player', '列玩家'), size=13, color=GREY, weight=600, o=0)
    sc.text('col-c', cx0 + cw / 2, 42, bi('Cooperate', '合作'), size=13, color=BLUE, weight=600, o=0)
    sc.text('col-d', cx1 + cw / 2, 42, bi('Defect', '背叛'), size=13, color=BLUE, weight=600, o=0)

    sc.text('row-c', cx0 - 8, cy0 + ch / 2 + 5, bi('Coop', '合作'), size=13, color=BLUE, anchor='end', weight=600, o=0)
    sc.text('row-d', cx0 - 8, cy1 + ch / 2 + 5, bi('Defect', '背叛'), size=13, color=BLUE, anchor='end', weight=600, o=0)

    cells = [
        ('00', cx0, cy0, u00),
        ('01', cx1, cy0, u01),
        ('10', cx0, cy1, u10),
        ('11', cx1, cy1, u11),
    ]
    for key, x, y, (ra, ca) in cells:
        sc.rect(f'b-{key}', x, y, cw, ch, fill='#172136', stroke=DIM, sw=1.8, rx=6, o=0)
        sc.text(f'v-{key}', x + cw / 2, y + ch / 2 + 5, f'{ra}, {ca}', size=15, color=WHITE, weight=700, o=0)

    # Right-hand concept badges (x=246..386, w=140)
    rx, rw = 248, 138
    sc.rect('c-dom', rx, 52, rw, 44, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
    sc.text('t-dom', rx + rw / 2, 79, bi('Dominant: Defect', '严格占优：背叛'), size=13, color=WHITE, weight=600, o=0)

    sc.rect('c-ne', rx, 108, rw, 44, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
    sc.text('t-ne', rx + rw / 2, 135, bi(f'Nash: ({u11[0]}, {u11[1]})', f'纳什均衡：({u11[0]}, {u11[1]})'),
            size=13, color=WHITE, weight=600, o=0)

    sc.rect('c-po', rx, 164, rw, 44, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
    sc.text('t-po', rx + rw / 2, 191, bi(f'Better: ({u00[0]}, {u00[1]}) ✓', f'共同更优：({u00[0]}, {u00[1]}) ✓'),
            size=13, color=WHITE, weight=600, o=0)

    # Step 1: Payoff table + Row player's strict dominance (5 > 3 and 1 > 0 -> Defect beats Cooperate)
    s1 = {'col-hdr': {'o': 1}, 'col-c': {'o': 1}, 'col-d': {'o': 1},
          'row-c': {'o': 1, 'fill': GREY}, 'row-d': {'o': 1, 'fill': YELLOW},
          'b-00': {'o': 1}, 'v-00': {'o': 0.55},
          'b-01': {'o': 1}, 'v-01': {'o': 0.55},
          'b-10': {'o': 1, 'stroke': YELLOW}, 'v-10': {'o': 1, 'fill': YELLOW},
          'b-11': {'o': 1, 'stroke': YELLOW}, 'v-11': {'o': 1, 'fill': YELLOW},
          'c-dom': {'o': 1, 'stroke': YELLOW}, 't-dom': {'o': 1, 'fill': YELLOW}}
    sc.change(bi(f'Made-up payoffs (row, column): whatever the column player does, Defect pays the row player more ({u10[0]}>{u00[0]} and {u11[0]}>{u01[0]}).',
                 f'虚构收益（行，列）：无论对方怎么选，行玩家选“背叛”都更高（{u10[0]}>{u00[0]} 且 {u11[0]}>{u01[0]}）。'), s1)

    # Step 2: Column player faces symmetric dominance -> unique Nash equilibrium at (1, 1)
    sc.change(bi(f'The column player faces the same incentives, locking both into ({u11[0]}, {u11[1]})—a Nash equilibrium where neither gains alone.',
                 f'列玩家面对完全对称的激励，双方锁死在 ({u11[0]}, {u11[1]})：谁单方面改选都会吃亏的纳什均衡。'), {
        'row-d': {'fill': BLUE}, 'b-10': {'stroke': DIM}, 'v-10': {'fill': WHITE, 'o': 0.55},
        'c-dom': {'stroke': BLUE}, 't-dom': {'fill': BLUE},
        'col-c': {'fill': GREY}, 'col-d': {'fill': YELLOW},
        'b-11': {'stroke': YELLOW}, 'v-11': {'fill': YELLOW},
        'c-ne': {'o': 1, 'stroke': YELLOW}, 't-ne': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Pareto comparison — (3, 3) makes BOTH strictly better off than (1, 1), and 3 cells are Pareto optimal
    sc.change(bi(f'Yet ({u11[0]}, {u11[1]}) is the only inefficient cell: moving together to ({u00[0]}, {u00[1]}) raises both payoffs at once.',
                 f'但 ({u11[0]}, {u11[1]}) 恰是全表唯一无效率的格子：若双方同去 ({u00[0]}, {u00[1]})，两人收益都会提高。'), {
        'col-d': {'fill': BLUE},
        'b-11': {'stroke': RED}, 'v-11': {'fill': RED},
        'c-ne': {'stroke': RED}, 't-ne': {'fill': RED},
        'b-00': {'stroke': YELLOW}, 'v-00': {'o': 1, 'fill': YELLOW},
        'b-01': {'stroke': TEAL}, 'v-01': {'o': 0.85},
        'b-10': {'stroke': TEAL}, 'v-10': {'o': 0.85},
        'c-po': {'o': 1, 'stroke': YELLOW}, 't-po': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Game theory separates stability from efficiency: an outcome nobody can improve alone can still be worse for everyone.',
                 '博弈论把“稳定”与“高效”分开：没人愿单方面改变的均衡，对所有人来说未必是好结果。'), {
        'b-00': {'stroke': TEAL}, 'v-00': {'fill': TEAL},
        'c-po': {'stroke': TEAL}, 't-po': {'fill': TEAL},
    })

    return sc


dims['dominance-nash-pareto'] = scene_dominance_nash_pareto().write(OUT, 'dominance-nash-pareto')
print(json.dumps(dims))
