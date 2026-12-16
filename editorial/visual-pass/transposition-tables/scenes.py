import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('transposition-tables')
graph = ns['graph']
TableSearch = ns['TableSearch']
plain = ns['plain']
cached = ns['cached']

eng = TableSearch(graph)
res = eng.search('R', 3)
assert res == cached

s1_val = graph['s1']
s2_val = graph['s2']
s_entry = eng.table[('S', 1, True)]
t_entry = eng.table[('T', 1, True)]
a_entry = eng.table[('A', 2, False)]
s_val = s_entry.value
t_val = t_entry.value
a_val = a_entry.value
root_val = cached['value']
plain_ev = plain['evaluations']
cached_ev = cached['evaluations']

OUT = R / 'public' / 'anim' / 'transposition-tables'


def scene_shared_position_reuse():
    sc = Scene(bi('Reusing a shared game position safely',
                  '安全复用两条路径共享的局面'), h=280)

    # Edges (drawn before boxes and text)
    sc.arrow('e-ra', 114, 42, 74, 72, stroke=GREY, width=2, o=0)
    sc.arrow('e-rb', 150, 42, 190, 72, stroke=GREY, width=2, o=0)
    sc.arrow('e-at', 56, 100, 48, 134, stroke=GREY, width=2, o=0)
    sc.arrow('e-as', 78, 100, 120, 134, stroke=GREY, width=2, o=0)
    sc.arrow('e-bs', 186, 100, 144, 134, stroke=GREY, width=2, o=0)
    sc.arrow('e-bu', 210, 100, 224, 134, stroke=GREY, width=2, o=0)
    sc.line('e-ss1', 120, 162, 108, 190, stroke=GREY, width=1.8, o=0)
    sc.line('e-ss2', 144, 162, 156, 190, stroke=GREY, width=1.8, o=0)

    # Cache write / read arrows in clear corridor between S and table
    sc.arrow('e-save', 166, 154, 212, 192, stroke=YELLOW, width=2.2, o=0)
    sc.arrow('e-load', 212, 184, 168, 148, stroke=YELLOW, width=2.2, dash='4 3', o=0)

    # Nodes
    sc.rect('r-box', 94, 14, 76, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=8, o=0)
    sc.text('r-txt', 132, 33, 'R', size=14, fill=WHITE, weight=700, o=0)

    sc.rect('a-box', 26, 72, 76, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=8, o=0)
    sc.text('a-txt', 64, 91, 'A', size=14, fill=WHITE, weight=700, o=0)

    sc.rect('b-box', 162, 72, 76, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=8, o=0)
    sc.text('b-txt', 200, 91, 'B', size=14, fill=WHITE, weight=700, o=0)

    sc.rect('t-box', 16, 134, 64, 28, fill='#172136', stroke=GREY, sw=1.6, rx=8, o=0)
    sc.text('t-txt', 48, 153, f'T: {t_val}', size=13, fill=WHITE, weight=700, o=0)

    sc.rect('s-box', 96, 134, 72, 28, fill='#172136', stroke=BLUE, sw=2.0, rx=8, o=0)
    sc.text('s-txt', 132, 153, 'S', size=14, fill=WHITE, weight=700, o=0)

    sc.rect('u-box', 182, 134, 88, 28, fill='#172136', stroke=GREY, sw=1.6, rx=8, o=0)
    sc.text('u-txt', 226, 153, 'U', size=13, fill=GREY, weight=700, o=0)

    # S leaves
    sc.rect('s1-box', 88, 190, 38, 26, fill='#172136', stroke=GREY, sw=1.5, rx=6, o=0)
    sc.text('s1-txt', 107, 208, f'{s1_val}', size=13, fill=WHITE, o=0)

    sc.rect('s2-box', 138, 190, 38, 26, fill='#172136', stroke=GREY, sw=1.5, rx=6, o=0)
    sc.text('s2-txt', 157, 208, f'{s2_val}', size=13, fill=WHITE, o=0)

    # Transposition table box (bottom-right)
    sc.rect('tt-box', 214, 174, 166, 52, fill='#172136', stroke=DIM, sw=1.6, rx=8, o=0)
    sc.text('tt-hdr', 297, 193, bi('Table: S, depth 1', '置换表：S，深度 1'),
            size=13, fill=GREY, weight=600, o=0)
    sc.text('tt-val', 297, 214, bi(f'exact {s_val} ✓', f'精确值 {s_val} ✓'),
            size=14, fill=TEAL, weight=700, o=0)

    # Bottom comparison bar
    sc.rect('bar', 20, 238, 360, 30, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)
    sc.text('bar-txt', 200, 258,
            bi(f'Leaf checks: {plain_ev} without table → {cached_ev} with table',
               f'叶子评分次数：无表 {plain_ev} 次 → 有表 {cached_ev} 次'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Two routes A and B share position S
    sc.change(bi('From root R, move A and move B can both reach the same position S by different paths.',
                 '从根节点 R 出发，走法 A 和 B 可以经不同路径到达同一个局面 S。'), {
        'r-box': {'o': 1}, 'r-txt': {'o': 1},
        'a-box': {'o': 1}, 'a-txt': {'o': 1},
        'b-box': {'o': 1}, 'b-txt': {'o': 1},
        'e-ra': {'o': 1}, 'e-rb': {'o': 1},
        'e-as': {'o': 1, 'stroke': YELLOW},
        'e-bs': {'o': 1, 'stroke': YELLOW},
        's-box': {'o': 1, 'stroke': YELLOW},
        's-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Route A evaluates S's leaves (2, 5) -> 5 and stores exact entry
    sc.change(bi(f'At S (our turn), leaves {s1_val} and {s2_val} give best score {s_val}, saved in the table as an exact depth-1 score.',
                 f'在轮到我方的 S，叶子 {s1_val} 和 {s2_val} 给出最高分 {s_val}，并作为深度 1 精确值存入表中。'), {
        'e-as': {'stroke': BLUE}, 'e-bs': {'stroke': GREY},
        'e-ss1': {'o': 1, 'stroke': YELLOW}, 'e-ss2': {'o': 1, 'stroke': YELLOW},
        's1-box': {'o': 1, 'stroke': YELLOW}, 's1-txt': {'o': 1, 'fill': YELLOW},
        's2-box': {'o': 1, 'stroke': YELLOW}, 's2-txt': {'o': 1, 'fill': YELLOW},
        's-txt': {'text': f'S: {s_val}', 'fill': YELLOW},
        'e-save': {'o': 1},
        'tt-box': {'o': 1, 'stroke': YELLOW},
        'tt-hdr': {'o': 1},
        'tt-val': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Route A finishes T = 8 and gets A = 5
    sc.change(bi(f"At A (opponent's turn), comparing S ({s_val}) and T ({t_val}) picks the lower score {a_val}, giving R at least {a_val}.",
                 f'在轮到对手的 A，比较 S（{s_val}）与 T（{t_val}）后取较小分 {a_val}，使 R 至少可得 {a_val}。'), {
        'e-ss1': {'stroke': DIM}, 'e-ss2': {'stroke': DIM},
        's1-box': {'stroke': DIM, 'o': 0.45}, 's1-txt': {'fill': GREY, 'o': 0.45},
        's2-box': {'stroke': DIM, 'o': 0.45}, 's2-txt': {'fill': GREY, 'o': 0.45},
        's-box': {'stroke': TEAL}, 's-txt': {'fill': TEAL},
        'e-save': {'o': 0},
        'tt-box': {'stroke': TEAL}, 'tt-val': {'fill': TEAL},
        'e-at': {'o': 1, 'stroke': YELLOW},
        't-box': {'o': 1, 'stroke': YELLOW}, 't-txt': {'o': 1, 'fill': YELLOW},
        'a-box': {'stroke': YELLOW}, 'a-txt': {'text': f'A: {a_val}', 'fill': YELLOW},
    })

    # Step 4: Route B visits S and reuses exact 5 from the table
    sc.change(bi(f'When route B reaches S, it reads exact {s_val} straight from the table instead of rechecking leaves.',
                 f'路径 B 到达 S 时，直接从表中读取精确值 {s_val}，不再重算叶子。'), {
        'e-at': {'stroke': GREY},
        't-box': {'stroke': GREY}, 't-txt': {'fill': WHITE},
        'a-box': {'stroke': TEAL}, 'a-txt': {'fill': TEAL},
        'e-rb': {'stroke': YELLOW}, 'e-bs': {'stroke': YELLOW},
        'e-load': {'o': 1},
        'tt-box': {'stroke': YELLOW}, 'tt-val': {'fill': YELLOW},
        's-box': {'stroke': YELLOW}, 's-txt': {'fill': YELLOW},
    })

    # Step 5: B <= 5 cannot beat A = 5, so U is skipped
    sc.change(bi(f'That cached {s_val} shows B is at most {s_val}. It cannot beat A, so branch U is skipped.',
                 f'缓存的 {s_val} 表明 B 最多为 {s_val}，无法超过 A，因此分支 U 直接跳过。'), {
        'e-rb': {'stroke': BLUE}, 'e-bs': {'stroke': TEAL},
        'e-load': {'stroke': TEAL},
        'tt-box': {'stroke': TEAL}, 'tt-val': {'fill': TEAL},
        's-box': {'stroke': TEAL}, 's-txt': {'fill': TEAL},
        'b-box': {'stroke': YELLOW}, 'b-txt': {'text': f'B ≤ {s_val}', 'fill': YELLOW},
        'e-bu': {'o': 1, 'stroke': RED, 'dash': '3 3'},
        'u-box': {'o': 1, 'stroke': YELLOW, 'dash': '4 3'},
        'u-txt': {'o': 1, 'text': bi('U skip ✗', 'U 跳过 ✗'), 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi(f'In this graph, caching cuts leaf checks from {plain_ev} to {cached_ev}; saving exact-or-bound tags keeps reuse accurate.',
                 f'本例中置换表把叶子评分从 {plain_ev} 次减为 {cached_ev} 次；保存精确或上下界标签才能安全复用。'), {
        'b-box': {'stroke': BLUE}, 'b-txt': {'fill': WHITE},
        'u-box': {'stroke': RED}, 'u-txt': {'fill': RED},
        'r-box': {'stroke': TEAL}, 'r-txt': {'text': f'R: {root_val} ✓', 'fill': TEAL},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims = {'shared-position-reuse': scene_shared_position_reuse().write(OUT, 'shared-position-reuse')}
print(json.dumps(dims))
