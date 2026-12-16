import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('recursion-dynamic-programming')
rows, cols = 5, 6
blocked = ((1, 2), (3, 3))
blocked_set = set(blocked)

rec = ns['count_recursive'](rows, cols, blocked)
mem = ns['count_memoized'](rows, cols, blocked)
tab = ns['count_table'](rows, cols, blocked)
rol = ns['count_rolling'](rows, cols, blocked)

ans = tab['count']
grid_t = tab['table']
rec_calls = rec['calls']
mem_states = mem['states']
mem_hits = mem['hits']
mem_total = mem_states + mem_hits
rol_upd = rol['updates']
row1_vals = ','.join(str(v) for v in grid_t[1])

OUT = R / 'public' / 'anim' / 'recursion-dynamic-programming'
dims = {}


def scene_grid_dp_vs_recursion():
    sc = Scene(bi('Solve each square once, not every path',
                  '每格只算一次，不必重算重复路线'), h=288)

    gx, gy, step, cs = 22, 46, 28, 25

    # Background card & takeaway bar first
    sc.rect('card', 198, 46, 186, 137, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.rect('bar', 18, 234, 366, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)

    # 5x6 grid cells
    for r in range(rows):
        for c in range(cols):
            x, y = gx + c * step, gy + r * step
            if (r, c) in blocked_set:
                sc.rect(f'c-{r}-{c}', x, y, cs, cs,
                        fill='#2a1622', stroke=RED, sw=1.5, rx=4, o=0)
                sc.line(f'x1-{r}-{c}', x + 6, y + 6, x + cs - 6, y + cs - 6,
                        color=RED, width=2.0, o=0)
                sc.line(f'x2-{r}-{c}', x + cs - 6, y + 6, x + 6, y + cs - 6,
                        color=RED, width=2.0, o=0)
            else:
                sc.rect(f'c-{r}-{c}', x, y, cs, cs,
                        fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)

    # Two prefixes meeting at (1, 1) (starting outside (0, 0) so they never cross '1')
    c00x, c00y = gx + cs / 2, gy + cs / 2
    c01x, c01y = gx + step + cs / 2, gy + cs / 2
    c10x, c10y = gx + cs / 2, gy + step + cs / 2
    c11x, c11y = gx + step + cs / 2, gy + step + cs / 2
    sc.polyline('p-top', [(gx + cs + 1, c00y), (c01x, c01y), (c11x, c11y - 4)],
                color=YELLOW, sw=2.2, o=0)
    sc.polyline('p-left', [(c00x, gy + cs + 1), (c10x, c10y), (c11x - 4, c11y)],
                color=YELLOW, sw=2.2, o=0)
    sc.circle('junc', c11x, c11y, 4.5, fill=YELLOW, o=0)

    # Rolling-row highlight frame (fill='none' so text inside cells is never covered)
    sc.rect('roll-box', gx - 2, gy + step - 2, cols * step - 3 + 4, cs + 4,
            fill='none', stroke=YELLOW, sw=2.2, rx=5, o=0)

    # Comparison bars inside right card
    max_w = 156.0
    w_rec = max_w
    w_st = max_w * (mem_states / rec_calls)
    w_hit = max_w * (mem_hits / rec_calls)
    w_rol = max_w * (rol_upd / rec_calls)

    sc.rect('bar-rec', 208, 75, 0.1, 10, fill=RED, rx=2, o=0)
    sc.rect('bar-mem', 208, 117, 0.1, 10, fill=TEAL, rx=2, o=0)
    sc.rect('bar-hit', 208 + w_st + 1.5, 117, 0.1, 10, fill=PURPLE, rx=2, o=0)
    sc.rect('bar-rol', 208, 159, 0.1, 10, fill=TEAL, rx=2, o=0)

    # Labels (7 short labels max, including '1' and '33' cell counts)
    sc.text('g-lbl', gx + (cols * step - 3) / 2, 31,
            bi('2 paths meet here', '两条路线在此汇合'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('t-start', c00x, c00y + 5,
            str(grid_t[0][0]), size=13, color=WHITE, weight=700, o=0)
    sc.text('t-end', gx + (cols - 1) * step + cs / 2, gy + (rows - 1) * step + cs / 2 + 5,
            str(ans), size=13, color=YELLOW, weight=700, o=0)

    sc.text('lbl-rec', 208, 68,
            bi(f'✗ redo paths: {rec_calls} calls', f'✗ 反复重算: {rec_calls} 次调用'),
            size=13, anchor='start', color=RED, weight=700, o=0)
    sc.text('lbl-mem', 208, 110,
            bi(f'✓ save answers: {mem_states}+{mem_hits}', f'✓ 记住答案: {mem_states}+{mem_hits} 复用'),
            size=13, anchor='start', color=TEAL, weight=700, o=0)
    sc.text('lbl-rol', 208, 152,
            bi(f'✓ 1 row ({cols} slots): {rol_upd} steps', f'✓ 单行（{cols} 格）: {rol_upd} 步'),
            size=13, anchor='start', color=TEAL, weight=700, o=0)

    sc.text('bt', 201, 234 + 18 + 5,
            bi(f'Solve each square once: {rol_upd} steps instead of {rec_calls} calls',
               f'每个格子只算一次：{rol_upd} 步代替 {rec_calls} 次重复调用'),
            size=13, color=YELLOW, weight=700, o=0)

    def cell_heat(val):
        if val <= 0:
            return {'fill': '#172136', 'stroke': DIM}
        t = math.log1p(val) / math.log1p(ans)
        op = round(0.22 + 0.65 * t, 2)
        return {'fill': BLUE, 'fill_opacity': op, 'stroke': BLUE}

    # Step 1: 5x6 obstacle grid and two paths converging on the same square
    st1 = {
        'g-lbl': {'o': 1, 'fill': YELLOW},
        't-start': {'o': 1},
        'p-top': {'o': 1, 'stroke': YELLOW},
        'p-left': {'o': 1, 'stroke': YELLOW},
        'junc': {'o': 1, 'fill': YELLOW},
        'c-1-1': {'o': 1, 'stroke': YELLOW},
    }
    for r in range(rows):
        for c in range(cols):
            st1.setdefault(f'c-{r}-{c}', {'o': 1})
            if (r, c) in blocked_set:
                st1[f'x1-{r}-{c}'] = {'o': 1}
                st1[f'x2-{r}-{c}'] = {'o': 1}
    sc.change(bi(f'Moving only right or down on this {rows}×{cols} grid, going right-then-down and down-then-right already meet at the exact same square.',
                 f'在这张 {rows}×{cols} 网格上只能向右或向下走，“先右后下”与“先下后右”很快就在同一格汇合。'), st1)

    # Step 2: Direct recursion (169 calls) vs saving answers (30 squares + 16 reuses)
    st2 = {
        'g-lbl': {'fill': GREY},
        'p-top': {'stroke': BLUE},
        'p-left': {'stroke': BLUE},
        'junc': {'fill': BLUE},
        'c-1-1': {'stroke': DIM},
        'card': {'o': 1},
        'lbl-rec': {'o': 1, 'fill': YELLOW},
        'bar-rec': {'o': 1, 'width': w_rec, 'fill': YELLOW},
        'lbl-mem': {'o': 1, 'fill': YELLOW},
        'bar-mem': {'o': 1, 'width': w_st, 'fill': YELLOW},
        'bar-hit': {'o': 1, 'width': w_hit, 'fill': PURPLE},
    }
    sc.change(bi(f'Without memory, branching re-solves shared squares across {rec_calls} calls. Saving each square solves {mem_states} squares once and reuses {mem_hits}.',
                 f'不记答案会反复重算同一格，共调用 {rec_calls} 次；记住每格答案只需算 {mem_states} 格，直接复用 {mem_hits} 次。'), st2)

    # Step 3: Rolling row sweeps left-to-right, resetting blocked square to 0
    st3 = {
        'p-top': {'o': 0}, 'p-left': {'o': 0}, 'junc': {'o': 0},
        'lbl-rec': {'fill': RED}, 'bar-rec': {'fill': RED},
        'lbl-mem': {'fill': TEAL}, 'bar-mem': {'fill': TEAL},
        'roll-box': {'o': 1, 'y': gy + step - 2, 'stroke': YELLOW},
        'g-lbl': {'text': bi(f'row: {row1_vals}', f'当前行: {row1_vals}'), 'fill': YELLOW},
    }
    for r in range(2):
        for c in range(cols):
            if (r, c) not in blocked_set:
                st3[f'c-{r}-{c}'] = cell_heat(grid_t[r][c])
    sc.change(bi('Fill one row left to right by adding paths from above and the left. Hitting the red blocked square resets that slot to 0.',
                 '用一行数字从左往右推进，把上方和左方的路线数相加；碰到红色障碍格就把那一格归 0。'), st3)

    # Step 4: Sweep rolling row down to bottom corner -> 33 routes in 30 updates and 6 slots
    st4 = {
        'roll-box': {'y': gy + (rows - 1) * step - 2, 'stroke': YELLOW},
        'g-lbl': {'text': bi(f'{ans} routes to goal', f'到终点共 {ans} 条路线'), 'fill': YELLOW},
        't-end': {'o': 1, 'fill': YELLOW},
        'lbl-rol': {'o': 1, 'fill': YELLOW},
        'bar-rol': {'o': 1, 'width': w_rol, 'fill': YELLOW},
    }
    for r in range(2, rows):
        for c in range(cols):
            if (r, c) not in blocked_set:
                st4[f'c-{r}-{c}'] = cell_heat(grid_t[r][c])
    st4[f'c-{rows - 1}-{cols - 1}'] = {'fill': TEAL, 'fill_opacity': 0.35, 'stroke': YELLOW}
    sc.change(bi(f'Sweeping down to the bottom corner finds all {ans} legal routes in {rol_upd} square updates while keeping only {cols} numbers at a time.',
                 f'一路扫到右下角，只保留 {cols} 个数字、更新 {rol_upd} 格，就算出全部 {ans} 条合法路线。'), st4)

    # Step 5: Takeaway
    st5 = {
        'roll-box': {'stroke': TEAL},
        'g-lbl': {'fill': TEAL},
        't-end': {'fill': WHITE},
        f'c-{rows - 1}-{cols - 1}': {'stroke': TEAL},
        'lbl-rol': {'fill': TEAL},
        'bar-rol': {'fill': TEAL},
        'bar': {'o': 1},
        'bt': {'o': 1},
    }
    sc.change(bi('When different paths lead to the same rest of the problem, solve each square once and fill them in order to save memory.',
                 '当不同走法会汇合到同一个剩余问题时，每格只算一次，按顺序推进还能省下整张表的空间。'), st5)

    return sc


dims['grid-dp-vs-recursion'] = scene_grid_dp_vs_recursion().write(OUT, 'grid-dp-vs-recursion')
print(json.dumps(dims))
