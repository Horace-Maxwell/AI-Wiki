import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('open-ended-learning')
make_maze = ns['make_maze']
run_all = ns['run_all']
RUNS = int(ns['RUNS'])               # 20
START = ns['START']                  # (7, 4)
WALL_COL = int(ns['WALL_COL'])       # 10
TOP, BOTTOM = int(ns['TOP']), int(ns['BOTTOM'])     # 2, 12
CUP_FROM = int(ns['CUP_FROM'])       # 3

wall_enc, start_enc, goal_enc = make_maze(0)
wall_open, start_open, goal_open = make_maze(30)
free_enc = int((~wall_enc).sum())    # 200
free_open = int((~wall_open).sum())  # 650

d_fn = ns['d']
d_start = float(d_fn(*START))        # 9.0
d_dead = float(d_fn(7, WALL_COL - 1))# 4.0
d_mouth = float(d_fn(1, 2))          # 12.5

hit_obj_enc, _, _ = run_all('objective', wall_enc, start_enc, goal_enc, seed=100)
hit_nov_enc, _, _ = run_all('novelty', wall_enc, start_enc, goal_enc, seed=101)
hit_nov_open, _, _ = run_all('novelty', wall_open, start_open, goal_open, seed=101)

n_obj_enc = int((hit_obj_enc > 0).sum())    # 4
n_nov_enc = int((hit_nov_enc > 0).sum())    # 13
n_nov_open = int((hit_nov_open > 0).sum())  # 3

assert (d_start, d_dead, d_mouth, n_obj_enc, n_nov_enc, n_nov_open) == (9.0, 4.0, 12.5, 4, 13, 3)

OUT = R / 'public' / 'anim' / 'open-ended-learning'
dims = {}


def scene_deceptive_cup_maze():
    sc = Scene(bi('Escaping a dead-end goal trap via novelty',
                  '新颖性搜索如何绕出目标死胡同'), h=292)

    # Left: 15x15 enclosed maze drawn to true cell coordinates (cell = 11 px -> 165x165)
    mx, my, cs = 22.0, 26.0, 11.0

    def CX(col):
        return mx + (col + 0.5) * cs

    def CY(row):
        return my + (row + 0.5) * cs

    sc.rect('mz-bg', mx, my, 15 * cs, 15 * cs, fill='#172136', stroke=GREY, sw=1.5, rx=4, o=0)

    # Cup wall: top arm (row 2, col 3..10), right spine (col 10, row 2..12), bottom arm (row 12, col 3..10)
    sc.rect('w-top', mx + CUP_FROM * cs, my + TOP * cs, (WALL_COL - CUP_FROM + 1) * cs, cs,
            fill=GREY, rx=2, o=0)
    sc.rect('w-rt', mx + WALL_COL * cs, my + TOP * cs, cs, (BOTTOM - TOP + 1) * cs,
            fill=GREY, rx=2, o=0)
    sc.rect('w-bot', mx + CUP_FROM * cs, my + BOTTOM * cs, (WALL_COL - CUP_FROM + 1) * cs, cs,
            fill=GREY, rx=2, o=0)

    # Objective trap path: straight right from Start (7,4) into dead end (7,9)
    sc.arrow('p-obj', CX(4) + 7, CY(7), CX(9) - 4, CY(7), color=RED, width=2.4, o=0)

    # Novelty path: back out left (7,4)->(7,1)->(1,1)->(1,13)->(7,13)
    nov_pts = [(CX(4), CY(7) - 5), (CX(1), CY(7) - 5), (CX(1), CY(1)),
               (CX(13), CY(1)), (CX(13), CY(7) - 8)]
    sc.polyline('p-nov', nov_pts, color=TEAL, sw=2.4, o=0)

    # Open-field wander arrows out the left border (Step 4)
    sc.arrow('w-ar1', mx + 12, CY(4), mx - 12, CY(4), color=PURPLE, width=2.0, o=0)
    sc.arrow('w-ar2', mx + 12, CY(10), mx - 12, CY(10), color=PURPLE, width=2.0, o=0)

    # Start S (7,4) and Goal G (7,13)
    sc.circle('d-st', CX(4), CY(7), 6.0, fill=BLUE, o=0)
    sc.circle('d-gl', CX(13), CY(7), 6.0, fill=TEAL, o=0)
    sc.text('t-st', CX(4), CY(9) + 4, bi(f'S ({d_start:.0f} away)', f'S（距 G {d_start:.0f}）'), size=13, color=BLUE, weight=700, o=0)
    sc.text('t-gl', CX(13), CY(9) + 4, 'G', size=13, color=TEAL, weight=700, o=0)

    # Right summary cards (x=200..384)
    sc.rect('c-enc', 202, 26, 182, 98, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('h-enc', 293, 46, bi(f'Enclosed ({free_enc} cells)', f'封闭迷宫（{free_enc} 格）'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('r-obj', 214, 74, bi(f'Distance reward: {n_obj_enc}/{RUNS} ✗', f'奖励接近：{n_obj_enc}/{RUNS} ✗'),
            size=13, color=RED, anchor='start', weight=700, o=0)
    sc.text('r-nov', 214, 102, bi(f'Novelty reward: {n_nov_enc}/{RUNS} ✓', f'奖励新颖：{n_nov_enc}/{RUNS} ✓'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    sc.rect('c-opn', 202, 136, 182, 56, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('h-opn', 293, 156, bi(f'+ Open area ({free_open})', f'加后方空地（{free_open} 格）'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r-opn', 293, 180, bi(f'Novelty reward: {n_nov_open}/{RUNS}', f'奖励新颖：{n_nov_open}/{RUNS}'),
            size=13, color=PURPLE, weight=700, o=0)

    # Takeaway bar
    sc.rect('tbar', 12, 236, 376, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 259,
            bi('Novelty helped here, until space opened up',
               '这里求新有用，直到空间变得开阔'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Redesigned cup maze -> Start at distance 9 inside U-wall, Goal G on right
    sc.change(bi(f'A toy maze. The walker starts at S, {d_start:.1f} cells from the goal G, inside a cup-shaped wall that is open only on the left.',
                 f'一个玩具迷宫。行走者从 S 出发，离终点 G 有 {d_start:.1f} 格，周围是只在左边开口的杯形墙。'), {
        'mz-bg': {'o': 1}, 'w-top': {'o': 1}, 'w-rt': {'o': 1}, 'w-bot': {'o': 1},
        'd-st': {'o': 1, 'fill': YELLOW}, 't-st': {'o': 1, 'fill': YELLOW},
        'd-gl': {'o': 1}, 't-gl': {'o': 1},
    })

    # Step 2: Distance objective walks straight into dead end (4.0 from G) -> 4/20 runs
    sc.change(bi(f'Reward ending closer to G, and the search is pulled into the dead end ({d_dead:.1f} from G). Only {n_obj_enc} of {RUNS} runs reach G.',
                 f'奖励“离 G 更近”，搜索就被拉进离 G 只有 {d_dead:.1f} 格的死胡同。{RUNS} 次运行里只有 {n_obj_enc} 次到达 G。'), {
        'd-st': {'fill': BLUE}, 't-st': {'fill': BLUE},
        'p-obj': {'o': 1, 'stroke': YELLOW},
        'c-enc': {'o': 1, 'stroke': YELLOW}, 'h-enc': {'o': 1},
        'r-obj': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Novelty search backs out past cup mouth (12.5 from G) and around wall -> 13/20 runs!
    sc.change(bi(f'The only way to G leads away from it, past the cup mouth ({d_mouth:.1f} away). Rewarding new ending places reached G in {n_nov_enc} of {RUNS} runs.',
                 f'通往 G 的唯一路线要先绕远，经过离 G {d_mouth:.1f} 格的杯口。奖励“落在新地方”，{RUNS} 次里有 {n_nov_enc} 次到达 G。'), {
        'p-obj': {'stroke': RED}, 'r-obj': {'fill': RED},
        'p-nov': {'o': 1, 'stroke': YELLOW},
        'r-nov': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Add wide 650-cell open field behind start -> novelty wanders empty space -> drops to 3/20!
    sc.change(bi(f'Add a big open area behind the start ({free_open} cells in all). Novelty search spends its tries covering empty space: {n_nov_open} of {RUNS} runs reach G.',
                 f'在起点后面加一大片空地（一共 {free_open} 格）。求新的搜索把尝试花在铺满空地上，{RUNS} 次里只有 {n_nov_open} 次到达 G。'), {
        'p-nov': {'stroke': TEAL}, 'c-enc': {'stroke': DIM}, 'r-nov': {'fill': TEAL},
        'w-ar1': {'o': 1, 'stroke': YELLOW}, 'w-ar2': {'o': 1, 'stroke': YELLOW},
        'c-opn': {'o': 1, 'stroke': YELLOW},
        'h-opn': {'o': 1, 'fill': YELLOW},
        'r-opn': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy, rewarding novelty got out of the trap while the walls kept the space small, but did much worse once open space was added.',
                 '在这个玩具里，墙把空间限制得小时，奖励新颖能走出陷阱；加上大片空地后，效果差了很多。'), {
        'w-ar1': {'stroke': PURPLE}, 'w-ar2': {'stroke': PURPLE},
        'c-opn': {'stroke': DIM}, 'h-opn': {'fill': GREY}, 'r-opn': {'fill': PURPLE},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['deceptive-cup-maze'] = scene_deceptive_cup_maze().write(OUT, 'deceptive-cup-maze')
print(json.dumps(dims))
