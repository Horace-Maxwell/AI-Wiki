import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('hill-climbing')
hill_climb = ns['hill_climb']
conflicts = ns['conflicts']
outcomes = ns['outcomes']

b0 = (0, 0, 0, 0)
_, b1, _ = hill_climb(b0, max_steps=1)
_, b2, _ = hill_climb(b0, max_steps=2)
st_ok, b3, trace_ok = hill_climb(b0)
assert st_ok == 'solved' and trace_ok == [6, 3, 1, 0]

b_stuck = (0, 1, 3, 2)
st_stuck, _, trace_stuck = hill_climb(b_stuck)
c0, c1, c2, c3 = trace_ok
c_stuck = trace_stuck[0]
n_solved = outcomes['solved']     # 101
n_local = outcomes['local']       # 155
n_total = n_solved + n_local      # 256

# Find which column moved at each step
m1 = next(i for i in range(4) if b1[i] != b0[i])
m2 = next(i for i in range(4) if b2[i] != b1[i])
m3 = next(i for i in range(4) if b3[i] != b2[i])

OUT = R / 'public' / 'anim' / 'hill-climbing'
dims = {}


def _draw_board(sc, prefix, x0, y0, cell=34):
    ids = []
    for r in range(4):
        for c in range(4):
            shade = '#1c2942' if (r + c) % 2 == 0 else '#131d31'
            ids.append(sc.rect(f'{prefix}-sq-{r}-{c}',
                               x0 + c * cell, y0 + r * cell, cell, cell,
                               fill=shade, stroke=DIM, sw=0.8, rx=0, o=0))
    return ids


def scene_steepest_descent_and_local_trap():
    sc = Scene(bi('Climbing out of conflicts—or getting stuck',
                  '逐步减少冲突，或卡在局部陷阱'), h=304)

    cell = 34
    lx, rx, by = 32, 232, 46

    l_grid = _draw_board(sc, 'lb', lx, by, cell)
    r_grid = _draw_board(sc, 'rb', rx, by, cell)

    sc.text('l-hdr', lx + 2 * cell, 30,
            bi('start: all top row', '起点：全在顶行'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r-hdr', rx + 2 * cell, 30,
            bi('another start', '另一个起点'),
            size=13, color=GREY, weight=700, o=0)

    # Queens on left board (one per column)
    for c in range(4):
        sc.circle(f'lq-{c}',
                  lx + (c + 0.5) * cell,
                  by + (b0[c] + 0.5) * cell,
                  9.5, fill=BLUE, o=0)

    # Queens on right stuck board
    for c in range(4):
        sc.circle(f'rq-{c}',
                  rx + (c + 0.5) * cell,
                  by + (b_stuck[c] + 0.5) * cell,
                  9.5, fill=RED, o=0)

    sc.text('l-stat', lx + 2 * cell, by + 4 * cell + 24,
            bi(f'conflicts: {c0}', f'冲突对数：{c0}'),
            size=13, color=RED, weight=700, o=0)

    sc.text('r-stat', rx + 2 * cell, by + 4 * cell + 24,
            bi(f'✕ stuck at {c_stuck}', f'✕ 卡在 {c_stuck} 对冲突'),
            size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 248, 372, 36, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bar-txt', 200, 248 + 18 + 5,
            bi(f'{n_solved} of {n_total} starts solve; {n_local} stop in a local trap',
               f'{n_total} 个起点中 {n_solved} 个解出，{n_local} 个停在局部极小'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Left board all queens in row 0 -> 6 attacking pairs
    s1 = {gid: {'o': 1} for gid in l_grid}
    s1['l-hdr'] = {'o': 1}
    s1['l-stat'] = {'o': 1, 'fill': YELLOW}
    for c in range(4):
        s1[f'lq-{c}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Four queens on the top row attack each other in {c0} pairs. Each step moves one queen in its column.',
                 f'顶行的 4 枚皇后两两互相攻击，共有 {c0} 对冲突；每步在列内移动一枚皇后。'), s1)

    # Step 2: Best single move cuts conflicts 6 -> 3
    s2 = {f'lq-{c}': {'fill': BLUE} for c in range(4)}
    s2[f'lq-{m1}'] = {'cy': by + (b1[m1] + 0.5) * cell, 'fill': YELLOW}
    s2['l-stat'] = {'text': bi(f'conflicts: {c1}', f'冲突对数：{c1}'), 'fill': YELLOW}
    sc.change(bi(f'Inspect all single-queen moves and pick the steepest drop: sliding one queen cuts conflicts from {c0} to {c1}.',
                 f'检查所有单步移动并选降幅最大的一步，冲突数从 {c0} 降到 {c1}。'), s2)

    # Step 3: Second move cuts conflicts 3 -> 1
    sc.change(bi(f'The next best-improvement move drops conflicts from {c1} down to {c2}.',
                 f'下一步最佳改进把冲突数从 {c1} 进一步降到 {c2}。'), {
        f'lq-{m1}': {'fill': BLUE},
        f'lq-{m2}': {'cy': by + (b2[m2] + 0.5) * cell, 'fill': YELLOW},
        'l-stat': {'text': bi(f'conflicts: {c2}', f'冲突对数：{c2}'), 'fill': YELLOW},
    })

    # Step 4: Third move reaches 0 conflicts -> solved!
    sc.change(bi(f'One final move lowers conflicts from {c2} to {c3}, reaching a valid solution with no attacks.',
                 f'最后一步移动把冲突从 {c2} 降为 {c3}，得到互不攻击的合法解。'), {
        f'lq-{m2}': {'fill': BLUE},
        f'lq-{m3}': {'cy': by + (b3[m3] + 0.5) * cell, 'fill': YELLOW},
        'l-stat': {'text': bi(f'✓ solved: {c3}', f'✓ 已解出：{c3}'), 'fill': YELLOW},
    })

    # Step 5: Right board stuck at 2 conflicts (local minimum)
    s5 = {gid: {'o': 1} for gid in r_grid}
    for c in range(4):
        s5[f'lq-{c}'] = {'fill': TEAL}
        s5[f'rq-{c}'] = {'o': 1, 'fill': YELLOW}
    s5['l-stat'] = {'fill': TEAL}
    s5['r-hdr'] = {'o': 1}
    s5['r-stat'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'From another start with {c_stuck} conflicts, every single-queen move still leaves at least {c_stuck}, so strict descent stops.',
                 f'换一个有 {c_stuck} 对冲突的起点，任何单步移动都至少剩 {c_stuck} 对，算法直接停住。'), s5)

    # Step 6: Takeaway
    s6 = {f'rq-{c}': {'fill': RED} for c in range(4)}
    s6['r-stat'] = {'fill': RED}
    s6['bar'] = {'o': 1}
    s6['bar-txt'] = {'o': 1}
    sc.change(bi(f'Moving only to strictly better boards is simple, but in this small puzzle {n_local} of {n_total} starts get stuck.',
                 f'只接受严格更好的走法很简单，但在这个小谜题里，{n_total} 个起点中有 {n_local} 个会卡住。'), s6)

    return sc


dims['steepest-descent-and-local-trap'] = scene_steepest_descent_and_local_trap().write(
    OUT, 'steepest-descent-and-local-trap')
print(json.dumps(dims))
