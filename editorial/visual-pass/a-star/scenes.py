import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('a-star')
reopen = ns['reopen']
h = ns['h']
astar = ns['astar']
trace = ns['trace']

best_cost, best_path = astar(reopen, 'S', 'G', h.get)
c_sa = dict(reopen['S'])['A']
c_sb = dict(reopen['S'])['B']
c_ba = dict(reopen['B'])['A']
c_ag = dict(reopen['A'])['G']

f_a1 = c_sa + h['A']
f_b = c_sb + h['B']
f_g1 = c_sa + c_ag + h['G']
g_a2 = c_sb + c_ba
f_a2 = g_a2 + h['A']
f_g2 = g_a2 + c_ag + h['G']

assert (best_cost, best_path) == (5, ['S', 'B', 'A', 'G'])
assert trace == ['S', 'A', 'B', 'A']
assert (f_a1, f_b, f_g1, g_a2, f_a2, f_g2) == (3, 5, 6, 2, 2, 5)

OUT = R / 'public' / 'anim' / 'a-star'
dims = {}


def scene_astar_f_order_and_reopening():
    sc = Scene(bi('How A* balances cost paid and cost left',
                  'A* 搜索：兼顾已付花费与剩余估计'), h=276)

    # Graph edges: S -> A (3), A -> G (3), S -> B (1), B -> A (1)
    sc.arrow('e-SA', 102, 41, 158, 41, color=DIM, width=2.2, o=0)
    sc.arrow('e-AG', 242, 41, 298, 41, color=DIM, width=2.2, o=0)
    sc.arrow('e-SB', 68, 58, 108, 96, color=DIM, width=2.2, o=0)
    sc.arrow('e-BA', 152, 96, 192, 58, color=DIM, width=2.2, o=0)

    sc.text('w-SA', 130, 31, f'{c_sa}', size=13, color=GREY, weight=700, o=0)
    sc.text('w-AG', 270, 31, f'{c_ag}', size=13, color=GREY, weight=700, o=0)
    sc.text('w-SB', 74, 86, f'{c_sb}', size=13, color=GREY, weight=700, o=0)
    sc.text('w-BA', 186, 86, f'{c_ba}', size=13, color=GREY, weight=700, o=0)

    # Vertex pills
    sc.rect('n-S', 18, 24, 84, 34, fill='#172136', stroke=BLUE, sw=2, rx=17, o=0)
    sc.rect('n-A', 158, 24, 84, 34, fill='#172136', stroke=DIM, sw=1.8, rx=17, o=0)
    sc.rect('n-G', 298, 24, 84, 34, fill='#172136', stroke=DIM, sw=1.8, rx=17, o=0)
    sc.rect('n-B', 82, 96, 96, 34, fill='#172136', stroke=DIM, sw=1.8, rx=17, o=0)

    sc.text('t-S', 60, 46, 'S: f=0', size=13, color=BLUE, weight=700, o=0)
    sc.text('t-A', 200, 46, f'A: h={h["A"]}', size=13, color=GREY, weight=700, o=0)
    sc.text('t-G', 340, 46, f'G: h={h["G"]}', size=13, color=GREY, weight=700, o=0)
    sc.text('t-B', 130, 118, f'B: h={h["B"]}', size=13, color=GREY, weight=700, o=0)

    # Expansion order badge on lower right
    sc.rect('tr-box', 196, 96, 188, 34, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('t-tr', 290, 118, bi('Checked: S', '已查：S'),
            size=13, color=BLUE, weight=700, o=0)

    # Min-heap priority queue ordered by f = g + h
    sc.rect('pq-box', 16, 144, 368, 42, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('pq-lbl', 66, 170, bi('Next by f:', '按 f 排队：'),
            size=13, color=GREY, weight=700, o=0)

    sc.rect('q-A3', 118, 152, 74, 26, fill='#223252', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.rect('q-B5', 202, 152, 74, 26, fill='#223252', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.rect('q-A2', 118, 152, 74, 26, fill='#223252', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.rect('q-G5', 118, 152, 84, 26, fill='#223252', stroke=TEAL, sw=1.6, rx=6, o=0)
    sc.rect('q-G6', 202, 152, 84, 26, fill='#223252', stroke=BLUE, sw=1.6, rx=6, o=0)

    sc.text('qt-A3', 155, 170, f'A (f={f_a1})', size=13, color=WHITE, weight=700, o=0)
    sc.text('qt-B5', 239, 170, f'B (f={f_b})', size=13, color=WHITE, weight=700, o=0)
    sc.text('qt-A2', 155, 170, f'A (f={f_a2})', size=13, color=WHITE, weight=700, o=0)
    sc.text('qt-G5', 160, 170, f'G (f={f_g2}) ✓', size=13, color=TEAL, weight=700, o=0)
    sc.text('qt-G6', 244, 170, f'G (f={f_g1})', size=13, color=WHITE, weight=700, o=0)

    # Status line
    sc.text('t-st', 200, 206,
            bi(f'f = paid + left: A scores {f_a1}, B scores {f_b}',
               f'总分 f = 已花 + 剩余：A 得 {f_a1}，B 得 {f_b}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 222, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246,
            bi('Rank by paid + left; recheck shortcuts before stopping',
               '按“已花 + 剩余”排队；有捷径就重查，到队首再停'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Expand S -> push A (f = 3 + 0 = 3) and B (f = 1 + 4 = 5)
    sc.change(bi(f'A* scores each stop by f = cost paid + safe guess of cost left. From S, A scores {f_a1} and B scores {c_sb} + {h["B"]} = {f_b}, so A goes first.',
                 f'A* 用 f = 已花代价 + 不高估的剩余路程给候选打分。A 得 {f_a1} 分，B 得 {c_sb} + {h["B"]} = {f_b} 分，先查 A。'), {
        'e-SA': {'o': 1, 'stroke': YELLOW}, 'e-SB': {'o': 1, 'stroke': BLUE},
        'e-AG': {'o': 0.45}, 'e-BA': {'o': 0.45},
        'w-SA': {'o': 1}, 'w-AG': {'o': 0.55}, 'w-SB': {'o': 1}, 'w-BA': {'o': 0.55},
        'n-S': {'o': 1}, 't-S': {'o': 1},
        'n-A': {'o': 1, 'stroke': YELLOW}, 't-A': {'o': 1, 'text': f'A: f={f_a1}', 'fill': YELLOW},
        'n-B': {'o': 1, 'stroke': BLUE}, 't-B': {'o': 1, 'text': f'B: {c_sb}+{h["B"]}={f_b}', 'fill': BLUE},
        'n-G': {'o': 1}, 't-G': {'o': 1},
        'tr-box': {'o': 1}, 't-tr': {'o': 1},
        'pq-box': {'o': 1}, 'pq-lbl': {'o': 1},
        'q-A3': {'o': 1, 'stroke': YELLOW}, 'qt-A3': {'o': 1, 'fill': YELLOW},
        'q-B5': {'o': 1}, 'qt-B5': {'o': 1},
        't-st': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Pop A (f=3) -> tentative G (f=6) sits behind B (f=5)
    sc.change(bi(f'Checking A spots the goal G with total score {f_g1}. A* does not stop on sight—B has a lower score ({f_b}), so G waits behind B.',
                 f'查 A 时虽看到了终点 G（总分 {f_g1}），但 A* 不会一见终点就停；B 的分数 {f_b} 更低，G 排在后面等。'), {
        'e-SA': {'stroke': BLUE}, 'n-A': {'stroke': BLUE}, 't-A': {'fill': BLUE},
        'q-A3': {'o': 0}, 'qt-A3': {'o': 0},
        'q-B5': {'x': 118, 'stroke': YELLOW}, 'qt-B5': {'x': 155, 'fill': YELLOW},
        'e-AG': {'o': 1, 'stroke': YELLOW}, 'w-AG': {'o': 1},
        'n-G': {'stroke': YELLOW}, 't-G': {'text': f'G: f={f_g1}', 'fill': YELLOW},
        'q-G6': {'o': 1}, 'qt-G6': {'o': 1},
        't-tr': {'text': bi('Checked: S, A', '已查：S, A'), 'fill': YELLOW},
        't-st': {'text': bi(f'G scores {f_g1}, so it waits behind B ({f_b})',
                            f'暂定 G 为 {f_g1}，排在更小的 B ({f_b}) 后面等待'), 'fill': YELLOW},
    })

    # Step 3: Pop B (f=5, g=1) -> B -> A lowers g(A) from 3 to 2, reopening A at f=2!
    sc.change(bi(f'Checking B reveals a shortcut: S → B → A costs only {g_a2} instead of {c_sa}! We put A back in line with its new score f = {f_a2}.',
                 f'查 B 时发现捷径：走 S → B → A 只需花 {g_a2}（原来是 {c_sa}）！于是让 A 带着新分数 f = {f_a2} 重新排队。'), {
        'e-AG': {'stroke': GREY}, 'n-G': {'stroke': BLUE}, 't-G': {'fill': BLUE},
        'q-B5': {'o': 0}, 'qt-B5': {'o': 0},
        'e-SB': {'stroke': YELLOW}, 'e-BA': {'o': 1, 'stroke': YELLOW}, 'w-BA': {'o': 1},
        'n-B': {'stroke': YELLOW}, 't-B': {'fill': YELLOW},
        'n-A': {'stroke': YELLOW}, 't-A': {'text': f'A: f={f_a2}', 'fill': YELLOW},
        'q-A2': {'o': 1, 'stroke': YELLOW}, 'qt-A2': {'o': 1, 'fill': YELLOW},
        't-tr': {'text': bi('Checked: S, A, B', '已查：S, A, B'), 'fill': YELLOW},
        't-st': {'text': bi(f'Shortcut via B cuts A from {c_sa} to {g_a2} — recheck A',
                            f'经 B 绕行把 A 的花费从 {c_sa} 降到 {g_a2}，重查 A'), 'fill': YELLOW},
    })

    # Step 4: Re-expand A (f=2) -> improve G to f=5, pop G (f=5) ahead of stale G (f=6)
    sc.change(bi(f'Rechecking A lowers G’s cost to {f_g2}. Now G reaches the front of the line at cost {best_cost} along S → B → A → G, beating the old {f_g1}.',
                 f'重查 A 把到 G 的总价降为 {f_g2}。现在 G 以总价 {best_cost} 排到队首（S → B → A → G），淘汰旧的 {f_g1}。'), {
        'q-A2': {'o': 0}, 'qt-A2': {'o': 0},
        'n-S': {'stroke': YELLOW}, 't-S': {'fill': YELLOW},
        'e-AG': {'stroke': YELLOW},
        'n-G': {'stroke': YELLOW}, 't-G': {'text': f'G: f={f_g2} ✓', 'fill': YELLOW},
        'q-G5': {'o': 1, 'stroke': YELLOW}, 'qt-G5': {'o': 1, 'fill': YELLOW},
        'q-G6': {'x': 212, 'stroke': DIM, 'o': 0.6},
        'qt-G6': {'x': 254, 'text': f'G (f={f_g1}) ✗', 'fill': GREY, 'o': 0.7},
        't-tr': {'text': bi('Checked: S, A, B, A', '已查：S, A, B, A'), 'fill': YELLOW},
        't-st': {'text': bi(f'G reaches the front at cost {best_cost}: S → B → A → G ✓',
                            f'G 以最小总价 {best_cost} 排到队首：S → B → A → G ✓'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('When guesses never overestimate and edge costs stay nonnegative, ranking by paid + left and rechecking shortcuts finds a cheapest path.',
                 '只要边代价非负且剩余估计从不高估，按“已花 + 剩余”排队、允许捷径重查并等终点排到队首，就能找到最便宜路线。'), {
        'n-S': {'stroke': TEAL}, 't-S': {'fill': TEAL},
        'e-SB': {'stroke': TEAL}, 'n-B': {'stroke': TEAL}, 't-B': {'fill': TEAL},
        'e-BA': {'stroke': TEAL}, 'n-A': {'stroke': TEAL}, 't-A': {'fill': TEAL},
        'e-AG': {'stroke': TEAL}, 'n-G': {'stroke': TEAL}, 't-G': {'fill': TEAL},
        'q-G5': {'stroke': TEAL}, 'qt-G5': {'fill': TEAL},
        't-tr': {'fill': TEAL}, 't-st': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['astar-f-order-and-reopening'] = scene_astar_f_order_and_reopening().write(
    OUT, 'astar-f-order-and-reopening'
)
print(json.dumps(dims))
