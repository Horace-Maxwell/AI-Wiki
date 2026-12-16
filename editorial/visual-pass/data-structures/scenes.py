import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('data-structures')
WorkQueue = ns['WorkQueue']

q = WorkQueue()
s_e0 = q.put('embed', 4)
s_i1 = q.put('index', 2)
s_r2 = q.put('rerank', 2)
live0, heap0 = q.sizes()

s_e3 = q.put('embed', 1)
live1, heap1 = q.sizes()

q.cancel('index')
live2, heap2 = q.sizes()

removed = q.compact()
live3, heap3 = q.sizes()

out1 = q.pop()
out2 = q.pop()
p_e0, p_i1, p_r2, p_e3 = 4, 2, 2, out1[1]

OUT = R / 'public' / 'anim' / 'data-structures'
dims = {}


def scene_versioned_heap_lazy_deletion():
    sc = Scene(bi('Keep urgent tasks on top; skip old copies',
                  '把最急的任务放顶部，跳过旧版本'), h=296)

    # Tree node centers: root (0), left (1), right (2), left-left (3)
    P0 = (114, 54)
    P1 = (62, 118)
    P2 = (166, 118)
    P3 = (62, 182)
    pw, ph = 88, 26

    # Background summary card and takeaway bar first
    sc.rect('card', 220, 41, 164, 154, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.rect('bar', 18, 240, 366, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)

    # Heap tree edges (stop cleanly at pill borders so lines never cross text)
    sc.line('e-01', P0[0] - 16, P0[1] + 13, P1[0] + 14, P1[1] - 13, color=GREY, sw=1.8, o=0)
    sc.line('e-02', P0[0] + 16, P0[1] + 13, P2[0] - 14, P2[1] - 13, color=GREY, sw=1.8, o=0)
    sc.line('e-13', P1[0], P1[1] + 13, P3[0], P3[1] - 13, color=GREY, sw=1.8, o=0)

    # 4 heap entry pill boxes (drawn before all node texts)
    init_pos = {'i1': P0, 'e0': P1, 'r2': P2, 'e3': P0}
    for nid, (cx, cy) in init_pos.items():
        sc.rect(f'box-{nid}', cx - pw / 2, cy - ph / 2, pw, ph,
                fill='#172136', stroke=BLUE, sw=1.6, rx=12, o=0)

    # 4 heap entry labels
    init_lbl = {
        'i1': bi(f'index ({p_i1})', f'index（{p_i1}）'),
        'e0': bi(f'embed ({p_e0})', f'embed（{p_e0}）'),
        'r2': bi(f'rerank ({p_r2})', f'rerank（{p_r2}）'),
        'e3': bi(f'embed ({p_e3})', f'embed（{p_e3}）'),
    }
    for nid, (cx, cy) in init_pos.items():
        sc.text(f'txt-{nid}', cx, cy + 5, init_lbl[nid],
                size=13, color=WHITE, weight=700, o=0)

    # Right card rows (active / stored counts + lookup table / run order)
    sc.text('r1', 302, 74,
            bi(f'active: {live0}, stored: {heap0}', f'有效: {live0}，存留: {heap0}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 302, 116,
            bi(f'embed urgent: {p_e3}', f'embed 改急为 {p_e3}'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 302, 158,
            bi(f'run: {out1[0]} → {out2[0]}',
               f'执行: {out1[0]} → {out2[0]}'),
            size=13, color=TEAL, weight=700, o=0)

    sc.text('bt', 201, 240 + 18 + 5,
            bi('Smallest sits on top; table marks active copies',
               '树顶始终放最急任务；记录表标明有效版本'),
            size=13, color=YELLOW, weight=700, o=0)

    def move_node(nid, pos, stroke, txt_col, label=None, dash=None):
        bx = {'x': pos[0] - pw / 2, 'y': pos[1] - ph / 2, 'stroke': stroke, 'o': 1}
        if dash is not None:
            bx['dash'] = dash
        tx = {'x': pos[0], 'y': pos[1] + 5, 'fill': txt_col, 'o': 1}
        if label is not None:
            tx['text'] = label
        return {f'box-{nid}': bx, f'txt-{nid}': tx}

    # Step 1: 3 initial jobs (index:2 at root, embed:4 and rerank:2 as children)
    st1 = {
        'e-01': {'o': 1}, 'e-02': {'o': 1},
        'card': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    }
    for nid, pos in (('i1', P0), ('e0', P1), ('r2', P2)):
        st1.update(move_node(nid, pos, YELLOW, YELLOW))
    sc.change(bi(f'Three tasks wait in a priority tree (smaller number = more urgent), putting index ({p_i1}) on top: {live0} active, {heap0} stored.',
                 f'三个任务放进优先级树（数字越小越紧急），index（{p_i1}）排在最顶上：{live0} 个有效，存了 {heap0} 项。'), st1)

    # Step 2: Updating embed to priority 1 puts a fresh copy on top; old embed (4) drops to P3 and turns outdated
    st2 = {
        'e-13': {'o': 1},
        'r1': {'fill': YELLOW,
               'text': bi(f'active: {live1}, stored: {heap1}', f'有效: {live1}，存留: {heap1}')},
        'r2': {'o': 1, 'fill': YELLOW},
    }
    st2.update(move_node('r2', P2, BLUE, WHITE))
    st2.update(move_node('i1', P1, BLUE, WHITE))
    st2.update(move_node('e3', P0, YELLOW, YELLOW))
    st2.update(move_node('e0', P3, RED, RED,
                         label=bi(f'embed ({p_e0}) ✗', f'embed（{p_e0}）✗'), dash='3 2'))
    sc.change(bi(f'Make embed urgent ({p_e3}): add a fresh copy on top and mark the old {p_e0} copy outdated, leaving {live1} active among {heap1} stored.',
                 f'把 embed 改急为 {p_e3}：新副本直接升到树顶，旧的 {p_e0} 标为过期，此时 {live1} 个有效、存有 {heap1} 项。'), st2)

    # Step 3: Cancel index by removing it from the lookup table; index (2) becomes outdated in the tree (2 active, 4 stored)
    st3 = {
        'box-e3': {'stroke': TEAL}, 'txt-e3': {'fill': TEAL},
        'r1': {'fill': YELLOW,
               'text': bi(f'active: {live2}, stored: {heap2}', f'有效: {live2}，存留: {heap2}')},
        'r2': {'fill': YELLOW,
               'text': bi(f'cancel index ({heap2 - live2} old)', f'取消 index（{heap2 - live2} 项过期）')},
    }
    st3.update(move_node('i1', P1, YELLOW, YELLOW,
                         label=bi(f'index ({p_i1}) ✗', f'index（{p_i1}）✗'), dash='3 2'))
    sc.change(bi(f'Cancel index by crossing it off a side lookup table—no digging through the tree—leaving {live2} active tasks and {heap2} stored copies.',
                 f'取消 index 时只需在旁边的记录表里划掉它，不必翻找整棵树；现在剩 {live2} 个有效任务、{heap2} 个存留项。'), st3)

    # Step 4: Cleanup discards the 2 outdated entries -> (2, 2); tasks run embed (1) then rerank (2)
    st4 = {
        'box-e0': {'o': 0}, 'txt-e0': {'o': 0},
        'box-i1': {'o': 0}, 'txt-i1': {'o': 0},
        'e-02': {'o': 0}, 'e-13': {'o': 0},
        'r1': {'fill': YELLOW,
               'text': bi(f'clean −{removed} → {heap3} stored',
                          f'清理 {removed} 项 → 存 {heap3} 项')},
        'r2': {'fill': GREY},
        'r3': {'o': 1, 'fill': YELLOW},
    }
    st4.update(move_node('e3', P0, YELLOW, YELLOW))
    st4.update(move_node('r2', P1, YELLOW, YELLOW))
    sc.change(bi(f'Cleanup sweeps away the {removed} outdated copies ({heap3} stored left), so tasks run in urgency order: {out1[0]} ({out1[1]}), then {out2[0]} ({out2[1]}).',
                 f'清理掉 {removed} 个过期项后（剩 {heap3} 项），按紧急顺序依次执行 {out1[0]}（{out1[1]}）和 {out2[0]}（{out2[1]}）。'), st4)

    # Step 5: Takeaway
    st5 = {
        'box-e3': {'stroke': TEAL}, 'txt-e3': {'fill': TEAL},
        'box-r2': {'stroke': TEAL}, 'txt-r2': {'fill': TEAL},
        'r1': {'fill': BLUE},
        'r3': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    }
    sc.change(bi('Leaving old copies behind makes updates and cancellations fast, as long as you count the extra memory until cleanup.',
                 '把旧副本留在原地能让更新和取消飞快，只是别忘了在清理前它们仍占着空间和取出成本。'), st5)

    return sc


dims['versioned-heap-lazy-deletion'] = scene_versioned_heap_lazy_deletion().write(OUT, 'versioned-heap-lazy-deletion')
print(json.dumps(dims))
