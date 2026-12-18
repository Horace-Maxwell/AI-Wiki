import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('hnsw')
res = ns['demo']()
levels = res['levels']          # [120, 29, 13, 2]
rows = {r['ef']: r for r in res['rows']}
r5, r10 = rows[5], rows[10]

OUT = R / 'public' / 'anim' / 'hnsw'
dims = {}


def scene_layered_shortcut_descent():
    sc = Scene(bi("Jumping down HNSW's shortcut layers",
                  'HNSW 如何沿稀疏上层捷径逐层逼近'), h=308)

    # 4 horizontal layers: L3 (top) -> L0 (bottom)
    ly = {3: 54, 2: 98, 1: 142, 0: 186}
    x0, x1 = 92, 344

    # Layer strips and node counts
    for lv in (3, 2, 1, 0):
        y = ly[lv]
        sc.line(f'l-{lv}', x0, y, x1, y, color=DIM, sw=2, o=0)
        sc.text(f'll-{lv}', 18, y + 4, bi(f'Layer {lv}', f'第 {lv} 层'), size=13, color=GREY, anchor='start', o=0)
        sc.text(f'lc-{lv}', 386, y + 4, f'{levels[lv]}', size=13, color=BLUE, anchor='end', weight=700, o=0)

    # Representative nodes on each layer (sparse at top, denser below)
    pts = {
        3: [120, 240],
        2: [110, 155, 200, 240, 285, 325],
        1: [104, 132, 160, 188, 216, 244, 272, 300, 328],
        0: [98 + i * 16 for i in range(16)],
    }
    for lv, xs in pts.items():
        for i, x in enumerate(xs):
            sc.circle(f'd-{lv}-{i}', x, ly[lv], 4 if lv > 0 else 3, fill=BLUE if lv > 0 else GREY, o=0)

    # Query search path: jump along L3 -> drop to L2 -> L1 -> search window on L0
    sc.arrow('hop-3', 120, ly[3] - 10, 236, ly[3] - 10, color=YELLOW, sw=2.2, o=0)
    sc.arrow('drop-32', 240, ly[3] + 6, 240, ly[2] - 6, color=YELLOW, sw=2, o=0)
    sc.arrow('hop-2', 240, ly[2] - 10, 281, ly[2] - 10, color=YELLOW, sw=2.2, o=0)
    sc.arrow('drop-21', 285, ly[2] + 6, 285, ly[1] - 6, color=YELLOW, sw=2, o=0)
    sc.arrow('hop-1', 285, ly[1] - 10, 298, ly[1] - 10, color=YELLOW, sw=2.2, o=0)
    sc.arrow('drop-10', 300, ly[1] + 6, 300, ly[0] - 6, color=YELLOW, sw=2, o=0)

    # Bottom search window (ef candidates around target x=306)
    sc.rect('win', 266, ly[0] - 12, 74, 24, fill='#2b2412', stroke=YELLOW, sw=1.8, rx=6, fill_opacity=0.6, o=0)
    sc.circle('target', 306, ly[0], 5.5, fill=TEAL, o=0)

    # Top status badge
    sc.text('stat', 200, 26, bi('4 layers: 2 → 13 → 29 → 120 nodes', '4 层图：2 → 13 → 29 → 120 个节点'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 238, 364, 42, fill='#172136', stroke=YELLOW, sw=1.4, rx=8, o=0)
    sc.text('bt', 200, 238 + 21 + 5,
            bi('Upper layers route fast; layer 0 refines with budget ef',
               '上层用长跳快速定位，底层按预算 ef 精细搜索'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show the 4 layers and their node counts [120, 29, 13, 2]
    s1 = {'stat': {'o': 1}}
    for lv in (3, 2, 1, 0):
        s1[f'l-{lv}'] = {'o': 1}; s1[f'll-{lv}'] = {'o': 1}; s1[f'lc-{lv}'] = {'o': 1, 'fill': YELLOW}
        for i in range(len(pts[lv])):
            s1[f'd-{lv}-{i}'] = {'o': 1}
    sc.change(bi(f'In this synthetic graph, upper layers stay sparse ({levels[3]} and {levels[2]} nodes) while the bottom holds all {levels[0]}.',
                 f'在这个合成图里，上层非常稀疏（仅 {levels[3]} 和 {levels[2]} 个点），底层包含全部 {levels[0]} 个点。'), s1)

    # Step 2: Greedy descent on sparse top layers (budget = 1)
    s2 = {f'lc-{lv}': {'fill': BLUE} for lv in (3, 2, 1, 0)}
    s2.update({'hop-3': {'o': 1}, 'drop-32': {'o': 1}, 'hop-2': {'o': 1},
               'stat': {'text': bi('Upper layers: greedy jumps (budget 1)', '上层：贪心长跳（每层预算 1）'), 'fill': YELLOW}})
    sc.change(bi('A query starts at the top entry node and takes fast greedy hops (budget 1) across sparse upper layers.',
                 '查询从最高层入口出发，在稀疏上层以预算 1 做贪心大步跳跃。'), s2)

    # Step 3: Drop into layer 1 and reach layer 0
    sc.change(bi('Each layer hands its best landmark straight down to the next denser layer, narrowing the neighborhood.',
                 '每一层把找到的最近路标直接传给更密的下一层，不断缩小搜索范围。'), {
        'hop-3': {'stroke': BLUE}, 'drop-32': {'stroke': BLUE}, 'hop-2': {'stroke': BLUE},
        'drop-21': {'o': 1}, 'hop-1': {'o': 1}, 'drop-10': {'o': 1},
        'stat': {'text': bi('Landing near the target on layer 0', '落到第 0 层目标附近'), 'fill': YELLOW},
    })

    # Step 4: Wider bottom-layer search with ef=10
    sc.change(bi(f'On layer 0, widening the candidate heap to {r10["ef"]} lifts mean top-five recall to {r10["recall_at5"]:.2f}, averaging {r10["mean_distance_calls"]:.1f} distance calls.',
                 f'到了第 0 层，把候选预算放宽到 {r10["ef"]}，平均 {r10["mean_distance_calls"]:.1f} 次距离计算即可达到 {r10["recall_at5"]:.2f} 召回。'), {
        'drop-21': {'stroke': BLUE}, 'hop-1': {'stroke': BLUE}, 'drop-10': {'stroke': BLUE},
        'win': {'o': 1}, 'target': {'o': 1, 'fill': YELLOW},
        'stat': {'text': bi(f'ef = {r10["ef"]}: recall {r10["recall_at5"]:.2f} ({r10["mean_distance_calls"]:.1f} calls)',
                            f'ef = {r10["ef"]}：召回 {r10["recall_at5"]:.2f}（{r10["mean_distance_calls"]:.1f} 次）'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small index, sparse upper layers act as highway shortcuts while bottom-layer budget trades effort for recall.',
                 '在这个小索引里，稀疏上层充当远距捷径，底层候选预算则在计算量与召回率之间权衡。'), {
        'win': {'stroke': TEAL}, 'target': {'fill': TEAL}, 'stat': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


name = 'layered-shortcut-descent'
dims[name] = scene_layered_shortcut_descent().write(OUT, name)
print(json.dumps(dims))
