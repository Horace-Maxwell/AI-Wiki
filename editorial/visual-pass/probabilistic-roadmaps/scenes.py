import heapq, json, math, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('probabilistic-roadmaps')
BASE = ns['BASE']
V = ns['V']                         # (300, 2)
draws = int(ns['draws'])            # 417
results = ns['results']
adj_f, _ = results[True]            # forest (299 edges, 521 checks)
adj_g, _ = results[False]           # cycle-allowing graph (2512 edges, 2945 checks)
link = ns['link']
build_prm = ns['build_prm']
visibility_optimum = ns['visibility_optimum']
bad_mask = ns['bad']                # 65 colliding edges when new box added
E_list = ns['E']                    # 2512 edges
dead_nodes = int(ns['dead_nodes'])  # 2

_, _, checks_f, edges_f = build_prm(V, BASE, forest=True)
_, _, checks_g, edges_g = build_prm(V, BASE, forest=False)
n_bad_edges = int(bad_mask.sum())   # 65

s1, g1 = (1.0, 1.0), (9.0, 9.0)
s2, g2 = (0.5, 9.5), (9.5, 0.5)
opt_1 = float(visibility_optimum(s1, g1, BASE))     # 12.5749


def shortest_route(adj, s, g):
    n = len(V)
    ls, cs = link(V, s, BASE, 10)
    lg, cg = link(V, g, BASE, 10)
    ext = [list(row) for row in adj] + [[(j, w) for j, w in ls], []]
    for j, w in lg:
        ext[j] = ext[j] + [(n + 1, w)]
    dist = [math.inf] * (n + 2)
    prev = [-1] * (n + 2)
    dist[n] = 0.0
    pq = [(0.0, n)]
    while pq:
        du, u = heapq.heappop(pq)
        if du > dist[u]:
            continue
        for v, w in ext[u]:
            if du + w < dist[v]:
                dist[v] = du + w
                prev[v] = u
                heapq.heappush(pq, (dist[v], v))
    coords = list(V) + [np.array(s), np.array(g)]
    chain = []
    cur = n + 1
    while cur != -1:
        chain.append(coords[cur])
        cur = prev[cur]
    return np.array(chain[::-1]), float(dist[n + 1]), int(cs + cg)


route_f1, len_f1, _ = shortest_route(adj_f, s1, g1)         # 26.6858
route_g1, len_g1, q_chk = shortest_route(adj_g, s1, g1)     # 13.6986, 20
route_g2, len_g2, _ = shortest_route(adj_g, s2, g2)         # 14.5737
ratio_f1 = len_f1 / opt_1                                   # 2.122
ratio_g1 = len_g1 / opt_1                                   # 1.089

bad_indices = np.nonzero(bad_mask)[0][:12]                  # sample of broken edges for clean display

OUT = R / 'public' / 'anim' / 'probabilistic-roadmaps'
dims = {}


def scene_prm_roadmap_forest_vs_cycles():
    sc = Scene(bi('Build a roadmap once, answer many queries',
                  '概率路线图：一次采样建网，反复快速查询'), h=332)

    ax = Axes(sc, 'ax', x=84, y=28, w=232, h=170,
              xlim=(0, 10), ylim=(0, 10),
              xticks=[0, 5, 10], yticks=[0, 5, 10],
              xlabel='x', ylabel='y', shown=False, equal=True)

    # 5 static obstacles (wall with narrow 0.4 doorway at y in [4.8, 5.2] + 3 blocks)
    for bi_idx, (x0, y0, x1, y1) in enumerate(BASE):
        sc.rect(f'ob-{bi_idx}', ax.X(x0), ax.Y(y1),
                ax.X(x1) - ax.X(x0), ax.Y(y0) - ax.Y(y1),
                fill='#2b3448', stroke=GREY, sw=1.1, o=0)

    # Subsample 90 of the 300 nodes so the map stays airy and readable (plus any inside the gap)
    in_gap = np.nonzero((V[:, 0] >= 4.3) & (V[:, 0] <= 5.7) & (V[:, 1] >= 4.6) & (V[:, 1] <= 5.4))[0]
    vis_idx = sorted(set(range(0, 300, 4)) | set(int(i) for i in in_gap))
    for k, vi in enumerate(vis_idx):
        is_gap = int(vi) in set(int(i) for i in in_gap)
        sc.circle(f'nd-{k}', ax.X(float(V[vi, 0])), ax.Y(float(V[vi, 1])),
                  2.6 if is_gap else 1.8, fill=YELLOW if is_gap else BLUE, o=0)

    # Query 1 & Query 2 endpoints
    sc.circle('q1-s', ax.X(s1[0]), ax.Y(s1[1]), 4.2, fill=WHITE, o=0)
    sc.circle('q1-g', ax.X(g1[0]), ax.Y(g1[1]), 4.2, fill=WHITE, o=0)
    sc.circle('q2-s', ax.X(s2[0]), ax.Y(s2[1]), 4.0, fill=PURPLE, o=0)
    sc.circle('q2-g', ax.X(g2[0]), ax.Y(g2[1]), 4.0, fill=PURPLE, o=0)

    # Forest long detour path (26.6858) vs cycle-keeping graph routes (13.6986 and 14.5737)
    sc.polyline('rt-for', ax.pts(route_f1[:, 0], route_f1[:, 1]),
                stroke=RED, width=2.2, dash='4 2', o=0)
    sc.polyline('rt-gr1', ax.pts(route_g1[:, 0], route_g1[:, 1]),
                stroke=TEAL, width=2.6, o=0)
    sc.polyline('rt-gr2', ax.pts(route_g2[:, 0], route_g2[:, 1]),
                stroke=PURPLE, width=2.3, o=0)

    # Part 6 added obstacle [2.5, 0.5, 4.0, 1.5] and broken edges across it
    sc.rect('ob-new', ax.X(2.5), ax.Y(1.5), ax.X(4.0) - ax.X(2.5), ax.Y(0.5) - ax.Y(1.5),
            fill='#47232c', stroke=RED, sw=1.8, o=0)
    for bi_e, ei in enumerate(bad_indices):
        u_i, v_i = E_list[int(ei)]
        sc.line(f'be-{bi_e}', ax.X(float(V[u_i, 0])), ax.Y(float(V[u_i, 1])),
                ax.X(float(V[v_i, 0])), ax.Y(float(V[v_i, 1])),
                stroke=RED, width=1.6, o=0)

    # Clean readout card below axes
    sc.rect('card', 12, 236, 376, 34, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    sc.text('st-txt', 200, 258,
            bi('300 free spots; the middle wall has a narrow doorway',
               '300 个可用的点；中间的墙只有一个窄门洞'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 282, 376, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 305,
            bi('Build once; later queries are cheap if nothing moves',
               '建一次图；场景不变时，之后每次查询都很便宜'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Sample 300 collision-free milestones across the room and narrow 0.4 gap
    s_step1 = ax.show(1)
    for i in range(5):
        s_step1[f'ob-{i}'] = {'o': 1}
    for k in range(len(vis_idx)):
        s_step1[f'nd-{k}'] = {'o': 0.85}
    s_step1.update({'card': {'o': 1}, 'st-txt': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f"On this synthetic map, a robot picks random spots and keeps {draws} tries as 300 free spots (nodes). Few land near the narrow doorway.",
                 f"在这张合成地图上，机器人随机挑位置，{draws} 次尝试留下 300 个可用的点（节点）。靠近窄门洞的很少。"), s_step1)

    # Step 2: Forest connection (skip cycles, 521 checks) forces a 26.6858 detour (2.122x)
    s_step2 = {f'nd-{k}': {'fill': BLUE, 'o': 0.45} for k in range(len(vis_idx))}
    s_step2.update({
        'q1-s': {'o': 1}, 'q1-g': {'o': 1},
        'rt-for': {'o': 1, 'stroke': YELLOW},
        'st-txt': {'text': bi(f'No loops: {ratio_f1:.2f}× the best path ✗',
                              f'不成环：是最短路径的 {ratio_f1:.2f} 倍 ✗'),
                   'fill': YELLOW},
    })
    sc.change(bi(f"Joining nodes without ever making a loop is cheap ({checks_f} checks), but the path must take a long detour: {ratio_f1:.2f} times the best.",
                 f"连接各点时不允许成环，花费少（{checks_f} 次检查），但路径要绕远路：是最短的 {ratio_f1:.2f} 倍。"), s_step2)

    # Step 3: Cycle-keeping graph (2945 build checks once) answers queries in 20 checks -> 13.6986 (1.089x) + 2nd query!
    sc.change(bi(f"Allowing loops costs more once ({checks_g} checks), but paths go through the doorway, and a new query needs only {q_chk} checks.",
                 f"允许成环一次花费更多（{checks_g} 次检查），但路径穿过门洞（是最短的 {ratio_g1:.2f} 倍），之后每次新查询只需 {q_chk} 次检查。"), {
        'rt-for': {'stroke': RED, 'o': 0.45},
        'rt-gr1': {'o': 1, 'stroke': YELLOW},
        'q2-s': {'o': 1}, 'q2-g': {'o': 1},
        'rt-gr2': {'o': 1, 'stroke': PURPLE},
        'st-txt': {'text': bi(f'With loops: {ratio_g1:.2f}× the best, {q_chk} checks ✓',
                              f'成环：是最短的 {ratio_g1:.2f} 倍，查询 {q_chk} 次检查 ✓'),
                   'fill': YELLOW},
    })

    # Step 4: Static-world caveat: adding one new box breaks 65 edges and 2 nodes
    s_step4 = {
        'rt-for': {'o': 0}, 'rt-gr1': {'stroke': TEAL},
        'ob-new': {'o': 1, 'stroke': YELLOW},
        'st-txt': {'text': bi(f'New box blocks {n_bad_edges} of {edges_g} links and {dead_nodes} spots!',
                              f'新方块挡住 {edges_g} 条连线中的 {n_bad_edges} 条和 {dead_nodes} 个点！'),
                   'fill': YELLOW},
    }
    for bi_e in range(len(bad_indices)):
        s_step4[f'be-{bi_e}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f"The map assumes the world stays still. Put one new box in, and {n_bad_edges} saved links and {dead_nodes} nodes are blocked.",
                 f"这张图假设世界不变。放进一个新方块，就有 {n_bad_edges} 条已存的连线和 {dead_nodes} 个点被挡住。"), s_step4)

    # Step 5: Takeaway
    s_step5 = {'ob-new': {'stroke': RED}, 'st-txt': {'fill': RED}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for bi_e in range(len(bad_indices)):
        s_step5[f'be-{bi_e}'] = {'stroke': RED}
    sc.change(bi(f"In this synthetic example, spending effort once to build the map makes later queries in an unchanged scene cheap.",
                 f"在这个合成例子里，一次花力气建好地图，之后在不变的场景里每次查询都很便宜。"), s_step5)

    return sc


dims['prm-roadmap-forest-vs-cycles'] = scene_prm_roadmap_forest_vs_cycles().write(
    OUT, 'prm-roadmap-forest-vs-cycles'
)
print(json.dumps(dims))
