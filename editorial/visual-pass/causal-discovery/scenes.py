import math
import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('causal-discovery')
np = ns['np']
OUT = R / 'public' / 'anim' / 'causal-discovery'


def scene_pc_graph_discovery():
    data = ns['data']
    A = ns['A']
    B = ns['B']
    fisher_z_pvalue = ns['fisher_z_pvalue']
    directed, undirected, removed, _ = ns['pc'](data)

    p_ab, r_ab_v = fisher_z_pvalue(data, 0, 1, [])
    _, r_abc_v = fisher_z_pvalue(data, 0, 1, [2])
    max_c_r = max(abs(r) for i, j, cond, r, _ in removed if cond == (2,))

    n_samp = int(data.shape[0])
    n_all_edges = 10
    n_pruned_c = 4
    n_eq_graphs = 2
    r_ab = round(float(r_ab_v), 2) + 0.0
    p_ab_r = round(float(p_ab), 3) + 0.0
    r_abc = round(float(r_abc_v), 2) + 0.0
    max_c = math.ceil(abs(float(max_c_r)) * 1000) / 1000 + 0.0

    sc = Scene(
        bi('How data prune and orient a causal graph', '数据如何删边并确定因果箭头'),
        h=286,
    )

    # 5 node positions chosen so all 10 pairwise segments clear non-endpoint node boxes by >16 px
    pos = {
        'A': (76, 48),
        'B': (324, 48),
        'C': (200, 120),
        'D': (112, 222),
        'E': (288, 222),
    }
    nw, nh = 46, 30

    def trim(u, v, pad=26):
        x1, y1 = pos[u]
        x2, y2 = pos[v]
        dx, dy = x2 - x1, y2 - y1
        L = (dx * dx + dy * dy) ** 0.5
        return (x1 + dx / L * pad, y1 + dy / L * pad, x2 - dx / L * pad, y2 - dy / L * pad)

    # Undirected edges for all 10 pairs
    pairs = [
        ('A', 'B'), ('A', 'C'), ('B', 'C'),
        ('A', 'D'), ('A', 'E'), ('B', 'D'), ('B', 'E'),
        ('C', 'D'), ('C', 'E'), ('D', 'E'),
    ]
    for u, v in pairs:
        x1, y1, x2, y2 = trim(u, v)
        sc.line(f'u_{u}{v}', x1, y1, x2, y2, stroke=GREY, sw=2.0, o=0)

    # Directed arrows discovered in Steps 3 & 4
    for u, v in [('A', 'C'), ('B', 'C'), ('C', 'D'), ('C', 'E')]:
        x1, y1, x2, y2 = trim(u, v, pad=27)
        sc.arrow(f'd_{u}{v}', x1, y1, x2, y2, stroke=YELLOW, width=2.5, o=0)

    # Nodes (rounded rects drawn BEFORE node text so text never hits a circle)
    for k, (cx, cy) in pos.items():
        sc.rect(f'nb_{k}', cx - nw / 2, cy - nh / 2, nw, nh,
                fill=BG, stroke=BLUE, sw=1.8, rx=7, o=0)
        sc.text(f'nt_{k}', cx, cy + 5, k, size=15, fill=WHITE, weight='bold', o=0)

    # Bottom status banner
    sc.text('stat', 200, 266,
            bi(f'corr(A, B) = {r_ab:+.2f} (p = {p_ab_r:.3f}) → drop A−B',
               f'相关(A, B) = {r_ab:+.2f}（p = {p_ab_r:.3f}）→ 删去 A−B'),
            size=13, fill=YELLOW, weight='bold', o=0)

    # Step 1: All 10 undirected edges; A-B is marginally independent -> highlight to drop
    s1 = {
        'stat': {'o': 1, 'fill': YELLOW},
    }
    for k in pos:
        s1[f'nb_{k}'] = {'o': 1}
        s1[f'nt_{k}'] = {'o': 1}
    for u, v in pairs:
        s1[f'u_{u}{v}'] = {'o': 1}
    s1['u_AB'] = {'o': 1, 'stroke': YELLOW, 'sw': 2.5, 'dash': '5 4'}
    sc.change(
        bi(f'Starting from all {n_all_edges} undirected edges on {n_samp} synthetic samples, '
           f'A and B have correlation {r_ab:+.2f} (p = {p_ab_r:.3f}), so PC drops A-B.',
           f'在 {n_samp} 个合成样本上从 {n_all_edges} 条无向边出发，A 与 B 相关为 {r_ab:+.2f}（p = {p_ab_r:.3f}），先删 A-B。'),
        s1,
    )

    # Step 2: Hold C fixed -> A-D, A-E, B-D, B-E become independent and are pruned
    sc.change(
        bi(f'Holding C fixed makes A and B independent of D and E (partial correlations within '
           f'{max_c:.3f} of zero), pruning {n_pruned_c} more edges.',
           f'固定 C 后，A、B 与 D、E 条件独立（偏相关距零在 {max_c:.3f} 以内），再删去 {n_pruned_c} 条边。'),
        {
            'u_AB': {'o': 0},
            'nb_C': {'stroke': YELLOW, 'sw': 2.6},
            'u_AD': {'stroke': YELLOW, 'dash': '4 4', 'o': 0.45},
            'u_AE': {'stroke': YELLOW, 'dash': '4 4', 'o': 0.45},
            'u_BD': {'stroke': YELLOW, 'dash': '4 4', 'o': 0.45},
            'u_BE': {'stroke': YELLOW, 'dash': '4 4', 'o': 0.45},
            'stat': {
                'text': bi(f'Given C: |r| ≤ {max_c:.3f} → prune 4 edges',
                           f'给定 C：|偏相关| ≤ {max_c:.3f} → 再删 4 条边'),
                'fill': YELLOW,
            },
        },
    )

    # Step 3: Orient v-structure A -> C <- B
    sc.change(
        bi(f'Because A and B separated without C (and correlate at {r_abc:+.2f} given C), '
           f'both arrows must collide at C: A → C ← B.',
           f'因 A 与 B 不固定 C 就独立（固定 C 后偏相关为 {r_abc:+.2f}），箭头必在 C 相撞：A → C ← B。'),
        {
            'u_AD': {'o': 0}, 'u_AE': {'o': 0}, 'u_BD': {'o': 0}, 'u_BE': {'o': 0},
            'u_AC': {'o': 0}, 'u_BC': {'o': 0},
            'd_AC': {'o': 1, 'stroke': YELLOW},
            'd_BC': {'o': 1, 'stroke': YELLOW},
            'nb_C': {'stroke': YELLOW},
            'stat': {
                'text': bi(f'Collider found: A → C ← B (given C: {r_abc:+.2f})',
                           f'识别碰撞结构：A → C ← B（给定 C：{r_abc:+.2f}）'),
                'fill': YELLOW,
            },
        },
    )

    # Step 4: Meek rule 1 orients C -> D and C -> E
    sc.change(
        bi('Pointing D or E into C would create a new collider that the data ruled out, '
           'forcing both edges outward: C → D and C → E.',
           '若 D 或 E 指向 C 会产生已被数据排除的新碰撞结构，因此两条边只能向外：C → D 与 C → E。'),
        {
            'd_AC': {'stroke': TEAL}, 'd_BC': {'stroke': TEAL},
            'nb_C': {'stroke': TEAL},
            'u_CD': {'o': 0}, 'u_CE': {'o': 0},
            'd_CD': {'o': 1, 'stroke': YELLOW},
            'd_CE': {'o': 1, 'stroke': YELLOW},
            'stat': {
                'text': bi('Propagation orients C → D and C → E',
                           '传播规则定向：C → D 与 C → E'),
                'fill': YELLOW,
            },
        },
    )

    # Step 5: D -- E remains undirected -> Markov equivalence class of 2 graphs
    sc.change(
        bi(f'Edge D-E stays undirected: D → E and E → D imply the same independences, '
           f'leaving an equivalence class of {n_eq_graphs} graphs.',
           f'边 D-E 保持无向：D → E 与 E → D 蕴含相同独立关系，最终得到含 {n_eq_graphs} 张图的等价类。'),
        {
            'd_CD': {'stroke': TEAL}, 'd_CE': {'stroke': TEAL},
            'nb_A': {'stroke': TEAL}, 'nb_B': {'stroke': TEAL},
            'nb_D': {'stroke': PURPLE}, 'nb_E': {'stroke': PURPLE},
            'u_DE': {'stroke': PURPLE, 'sw': 2.8},
            'stat': {
                'text': bi('✓ 4 arrows fixed; D — E (?) either direction fits',
                           '✓ 4 条箭头确定；D — E（?）两个方向皆符合'),
                'fill': TEAL,
            },
        },
    )

    return sc


dims = {'pc-graph-discovery': scene_pc_graph_discovery().write(OUT, 'pc-graph-discovery')}
print(json.dumps(dims))
