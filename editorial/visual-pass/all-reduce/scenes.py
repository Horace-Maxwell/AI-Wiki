import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('all-reduce')
ring_fn = ns['ring_formula']
tree_fn = ns['tree_formula']
cross_bytes = float(ns['cross'])
sim_time = ns['sim_time']
flat_plan = ns['flat']
two_plan = ns['twolevel']
link_fn = ns['link']
len_2l = int(ns['length'])
size_2l = float(ns['size'])

n_cards = 64
cross_kb = cross_bytes / 1e3
t_4k = float(tree_fn(n_cards, 4e3)) * 1e3
r_4k = float(ring_fn(n_cards, 4e3)) * 1e3
t_256m = float(tree_fn(n_cards, 256e6)) * 1e3
r_256m = float(ring_fn(n_cards, 256e6)) * 1e3
c_ms = float(ring_fn(n_cards, cross_bytes)) * 1e3

flat_ms = float(sim_time(flat_plan, len_2l, size_2l, link_fn)) * 1e3
two_ms = float(sim_time(two_plan, len_2l, size_2l, link_fn)) * 1e3
n_2l = int(ns['G']) * int(ns['M'])
slow_flat = sum(any(s // 8 != d // 8 for s, d, *_ in r) for r in flat_plan)
rounds_tree = int(2 * math.log2(n_cards))

# Log10 curves from 4 KB (10^3.602) to 256 MB (10^8.408)
log_xs = [3.602 + k * (8.408 - 3.602) / 36 for k in range(37)]
tree_ys = [math.log10(float(tree_fn(n_cards, 10 ** lx)) * 1e3) for lx in log_xs]
ring_ys = [math.log10(float(ring_fn(n_cards, 10 ** lx)) * 1e3) for lx in log_xs]

OUT = R / 'public' / 'anim' / 'all-reduce'
dims = {}


def scene_tree_vs_ring_crossover():
    sc = Scene(bi('Tree rounds vs ring bandwidth',
                  '全归约：树形省轮数与环形省带宽'), h=296)

    ax = Axes(sc, 'ax', x=48, y=26, w=186, h=168,
              xlim=(3.4, 8.6), ylim=(-1.2, 2.6),
              xticks=[], yticks=[],
              xlabel=bi('message size', '每次汇总的数据大小'),
              ylabel=bi('time (ms)', '耗时 ms'))

    for val, lab in ((4e3, '4K'), (1e6, '1M'), (256e6, '256M')):
        sc.text(f'xt-{lab}', ax.X(math.log10(val)), 26 + 168 + 17, lab, size=13, fill=GREY, o=0)
    for exp, lab in ((-1, '0.1'), (0, '1'), (1, '10'), (2, '100')):
        sc.text(f'yt-{exp}', 42, ax.Y(exp) + 4, lab, size=13, fill=GREY, anchor='end', o=0)

    lx_cross = math.log10(cross_bytes)
    ly_cross = math.log10(c_ms)
    sc.line('cr-ln', ax.X(lx_cross), 26, ax.X(lx_cross), 26 + 168,
            stroke=DIM, width=1.3, dash='4 3', o=0)

    sc.polyline('cv-tree', ax.pts(log_xs, tree_ys), stroke=PURPLE, width=2.4, o=0)
    sc.polyline('cv-ring', ax.pts(log_xs, ring_ys), stroke=BLUE, width=2.4, o=0)

    sc.circle('pt-t4', ax.X(math.log10(4e3)), ax.Y(math.log10(t_4k)), 4.5, fill=PURPLE, stroke=BG, sw=1.2, o=0)
    sc.circle('pt-r4', ax.X(math.log10(4e3)), ax.Y(math.log10(r_4k)), 4.5, fill=BLUE, stroke=BG, sw=1.2, o=0)
    sc.circle('pt-cr', ax.X(lx_cross), ax.Y(ly_cross), 4.8, fill=TEAL, stroke=BG, sw=1.2, o=0)
    sc.circle('pt-t256', ax.X(math.log10(256e6)), ax.Y(math.log10(t_256m)), 4.5, fill=PURPLE, stroke=BG, sw=1.2, o=0)
    sc.circle('pt-r256', ax.X(math.log10(256e6)), ax.Y(math.log10(r_256m)), 4.5, fill=BLUE, stroke=BG, sw=1.2, o=0)

    rx = 320
    sc.text('rh', rx, 36, bi(f'{n_cards} workers:', f'{n_cards} 张卡求和:'), size=13, fill=GREY, weight=700, o=0)
    sc.text('rt4', rx, 64, bi(f'4K tree: {t_4k:.2f} ms ✓', f'4K 树形: {t_4k:.2f} ms ✓'),
            size=13, fill=PURPLE, weight=700, o=0)
    sc.text('rr4', rx, 92, bi(f'4K ring: {r_4k:.2f} ms ✗', f'4K 环形: {r_4k:.2f} ms ✗'),
            size=13, fill=RED, weight=700, o=0)
    sc.text('rcr', rx, 122, bi(f'flip: > {cross_kb:.0f} KB', f'反转点: > {cross_kb:.0f} KB'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('rr256', rx, 152, bi(f'256M ring: {r_256m:.1f} ms ✓', f'256M 环形: {r_256m:.1f} ms ✓'),
            size=13, fill=BLUE, weight=700, o=0)
    sc.text('r2l', rx, 182, bi(f'2-level: {two_ms:.2f} ms ✓', f'两级分层: {two_ms:.2f} ms ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 22,
            bi('Use trees for tiny messages, rings for big ones',
               '短消息用树形省轮数，大梯度用环形省带宽'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Tiny 4 KB message -> Tree beats Ring
    s1 = ax.show()
    s1.update({
        'xt-4K': {'o': 1}, 'xt-1M': {'o': 1}, 'xt-256M': {'o': 1},
        'yt--1': {'o': 1}, 'yt-0': {'o': 1}, 'yt-1': {'o': 1}, 'yt-2': {'o': 1},
        'rh': {'o': 1},
        'cv-tree': {'o': 1, 'stroke': YELLOW},
        'pt-t4': {'o': 1, 'fill': YELLOW},
        'rt4': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'For a tiny 4 KB sum across {n_cards} workers, a tree needs only {rounds_tree} rounds ({t_4k:.2f} ms), while a ring pays start-up delay in every hop.',
                 f'{n_cards} 张卡汇总 4 KB 短消息时，树形只需 {rounds_tree} 轮（{t_4k:.2f} ms），环形却要逐跳承担启动延迟。'), s1)

    # Step 2: Ring curve & 1421 KB crossover
    sc.change(bi(f'A ring slices the array so each worker sends under 2 copies total; at {r_4k:.2f} ms on 4 KB it trails, then overtakes the tree past {cross_kb:.0f} KB.',
                 f'环形把数组切块传，每卡总发送量不足 2 份；4 KB 时需 {r_4k:.2f} ms，超过 {cross_kb:.0f} KB 后反超树形。'),
              {'cv-tree': {'stroke': PURPLE}, 'pt-t4': {'fill': PURPLE}, 'rt4': {'fill': PURPLE},
               'cv-ring': {'o': 1, 'stroke': YELLOW},
               'pt-r4': {'o': 1, 'fill': YELLOW},
               'rr4': {'o': 1, 'fill': RED},
               'cr-ln': {'o': 1},
               'pt-cr': {'o': 1, 'fill': YELLOW},
               'rcr': {'o': 1, 'fill': YELLOW}})

    # Step 3: 256 MB large gradient -> Ring wins 41.6 ms vs Tree 245.9 ms
    sc.change(bi(f'At 256 MB, sending whole copies makes the tree take {t_256m:.1f} ms, whereas the bandwidth-optimal ring finishes in {r_256m:.1f} ms.',
                 f'到了 256 MB 大梯度，每轮发整份的树形飙到 {t_256m:.1f} ms，带宽最优的环形仅需 {r_256m:.1f} ms。'),
              {'cv-ring': {'stroke': BLUE}, 'pt-r4': {'fill': BLUE},
               'pt-cr': {'fill': TEAL}, 'rcr': {'fill': TEAL},
               'pt-t256': {'o': 1, 'fill': YELLOW},
               'pt-r256': {'o': 1, 'fill': YELLOW},
               'rr256': {'o': 1, 'fill': YELLOW}})

    # Step 4: Two-level hierarchical ring across servers (40.30 -> 6.91 ms)
    sc.change(bi(f'In this toy model, summing inside fast servers before crossing slow wires cuts a {n_2l}-card run from {flat_ms:.2f} ms ({slow_flat} slow hops) down to {two_ms:.2f} ms.',
                 f'在这个简化模型里，先在机内高速线汇总、再跨慢网同步，能把 {n_2l} 卡耗时从 {flat_ms:.2f} ms（{slow_flat} 慢轮）压到 {two_ms:.2f} ms。'),
              {'pt-t256': {'fill': PURPLE}, 'pt-r256': {'fill': BLUE}, 'rr256': {'fill': BLUE},
               'r2l': {'o': 1, 'fill': YELLOW}})

    # Step 5: Takeaway
    sc.change(bi('No single method wins everywhere: trees save rounds on tiny buffers, rings save bandwidth on big ones, and two levels cut slow hops.',
                 '没有通吃的算法：短消息靠树形省轮数，大梯度靠环形省带宽，跨服务器则靠两级分层少走慢网。'),
              {'r2l': {'fill': TEAL}, 'bar': {'o': 1}, 'bt': {'o': 1}})

    return sc


dims['tree-vs-ring-crossover'] = scene_tree_vs_ring_crossover().write(OUT, 'tree-vs-ring-crossover')
print(json.dumps(dims))
