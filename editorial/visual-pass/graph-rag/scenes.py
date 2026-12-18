import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('graph-rag')
res = ns['demo']()
q_best = res['modularity']
n_edges = len(res['edges'])
n_local = len(res['local_sources'])
n_global = len(res['global_sources'])
n_internal = sum(len(g['internal_sources']) for g in res['communities'])

OUT = R / 'public' / 'anim' / 'graph-rag'
dims = {}


def scene_local_vs_global_bridge():
    sc = Scene(bi('From local lookup to full graph coverage',
                  '从局部查找到保留跨组桥的全局覆盖'), h=308)

    # Two triangles ABC (left) and DEF (right) with bridge C--D
    pos = {
        'A': (64, 72), 'B': (64, 174), 'C': (152, 123),
        'D': (248, 123), 'E': (336, 72), 'F': (336, 174),
    }
    r = 16

    # Community boxes (behind nodes)
    sc.rect('box-1', 36, 44, 144, 158, fill='#172136', stroke=BLUE, sw=1.5, rx=10, fill_opacity=0.45, o=0)
    sc.rect('box-2', 220, 44, 144, 158, fill='#172136', stroke=PURPLE, sw=1.5, rx=10, fill_opacity=0.45, o=0)

    # Edges: s1=A-B, s2=A-C, s3=B-C, s4=D-E, s5=D-F, s6=E-F, s7=C-D
    edge_defs = [
        ('s1', 'A', 'B', 3), ('s2', 'A', 'C', 3), ('s3', 'B', 'C', 3),
        ('s4', 'D', 'E', 3), ('s5', 'D', 'F', 3), ('s6', 'E', 'F', 3),
        ('s7', 'C', 'D', 1),
    ]
    for eid, u, v, w in edge_defs:
        x1, y1 = pos[u]; x2, y2 = pos[v]
        dx, dy = x2 - x1, y2 - y1
        dist = (dx * dx + dy * dy) ** 0.5
        ux, uy = dx / dist, dy / dist
        pad = r + 1
        sc.line(eid, x1 + ux * pad, y1 + uy * pad, x2 - ux * pad, y2 - uy * pad, color=GREY,
                sw=2.8 if w == 3 else 2.2, dash='4 3' if w == 1 else '', o=0)

    # Nodes as circular rounded rects
    for name_n, (cx, cy) in pos.items():
        sc.rect(f'n-{name_n}', cx - r, cy - r, 2 * r, 2 * r, fill='#172136', stroke=BLUE, sw=2, rx=r, o=0)
        sc.text(f'nt-{name_n}', cx, cy + 5, name_n, size=14, color=WHITE, weight=700, o=0)

    # Bridge label above C--D
    sc.text('br-lbl', 200, 108, bi('bridge s7', '桥 s7'), size=13, color=RED, weight=700, o=0)

    # Top coverage badge
    sc.text('cov', 200, 28, bi(f'7 sources in graph', f'图中共 {n_edges} 条来源'), size=14, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 238, 364, 42, fill='#172136', stroke=YELLOW, sw=1.4, rx=8, o=0)
    sc.text('bt', 200, 238 + 21 + 5,
            bi('Keep bridge edges so cross-group facts are not lost',
               '保留跨组桥，社区汇总才不会丢掉组间证据'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Full 6-node graph
    s1 = {'cov': {'o': 1}}
    for eid, _, _, _ in edge_defs:
        s1[eid] = {'o': 1, 'stroke': YELLOW if eid == 's7' else GREY}
    for name_n in pos:
        s1[f'n-{name_n}'] = {'o': 1}
        s1[f'nt-{name_n}'] = {'o': 1}
    sc.change(bi(f'In this authored six-node graph, two strong triangles (weight 3) connect through one weak bridge (weight 1), giving {n_edges} sources.',
                 f'在这个六节点虚构图里，两个强三角形（边权 3）由一条弱桥（边权 1）相连，共 {n_edges} 条来源。'), s1)

    # Step 2: Local lookup around A -> 2/7 sources
    sc.change(bi(f'A local lookup around node A finds only its two incident edges, covering just {n_local}/{n_edges} of the graph sources.',
                 f'只围绕节点 A 做局部查找，只能拿到与它相连的两条边，仅覆盖 {n_local}/{n_edges} 的图来源。'), {
        'cov': {'text': bi(f'Local around A: {n_local}/{n_edges} sources', f'A 局部查找：{n_local}/{n_edges} 来源'), 'fill': YELLOW},
        's1': {'stroke': YELLOW}, 's2': {'stroke': YELLOW},
        's3': {'stroke': DIM}, 's4': {'stroke': DIM}, 's5': {'stroke': DIM}, 's6': {'stroke': DIM}, 's7': {'stroke': DIM},
        'n-A': {'stroke': YELLOW, 'fill': '#2b2412'},
    })

    # Step 3: Community partition ABC + DEF -> 6/7 sources, bridge s7 missed!
    sc.change(bi(f'Grouping into ABC and DEF (modularity {q_best:.2f}) covers every node and {n_internal}/{n_edges} sources, but drops bridge s7.',
                 f'分成 ABC 与 DEF 两组（模块度 {q_best:.2f}）虽覆盖全部节点与 {n_internal}/{n_edges} 来源，却漏掉了桥 s7。'), {
        'cov': {'text': bi(f'Internal only: {n_internal}/{n_edges} (s7 lost)', f'仅组内边：{n_internal}/{n_edges}（漏 s7）'), 'fill': YELLOW},
        'box-1': {'o': 1}, 'box-2': {'o': 1},
        'n-A': {'stroke': BLUE, 'fill': '#172136'},
        's1': {'stroke': BLUE}, 's2': {'stroke': BLUE}, 's3': {'stroke': BLUE},
        's4': {'stroke': PURPLE}, 's5': {'stroke': PURPLE}, 's6': {'stroke': PURPLE},
        's7': {'stroke': RED}, 'br-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Keep bridge s7 -> 7/7 sources
    sc.change(bi(f'Saving bridge sources alongside both groups recovers s7 and lifts coverage to all {n_global}/{n_edges} graph sources.',
                 f'在两个社区之外同时保留跨组桥来源，就能找回 s7，覆盖全部 {n_global}/{n_edges} 条来源。'), {
        'cov': {'text': bi(f'Groups + bridge: {n_global}/{n_edges} sources', f'社区加桥：{n_global}/{n_edges} 来源'), 'fill': YELLOW},
        's7': {'stroke': YELLOW, 'dash': ''}, 'br-lbl': {'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small graph, assigning every node to a group is not enough: cross-group bridges carry evidence that internal summaries miss.',
                 '在这个小图里，把所有节点都分进社区还不够，跨组桥承载着组内摘要会漏掉的证据。'), {
        'cov': {'fill': TEAL}, 's7': {'stroke': TEAL}, 'br-lbl': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


name = 'local-vs-global-bridge-coverage'
dims[name] = scene_local_vs_global_bridge().write(OUT, name)
print(json.dumps(dims))
