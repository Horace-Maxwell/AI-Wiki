import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('tensor-parallelism')
b = int(ns['b'])
s = int(ns['s'])
h = int(ns['h'])
flop_rate = float(ns['flop_rate'])
intra_bw = float(ns['intra_bw'])
inter_bw = float(ns['inter_bw'])
params = float(ns['params'])
flops = float(ns['flops'])

ts = [1, 2, 4, 8, 16, 32]
xs = list(range(len(ts)))
comp_ms = [flops / t / flop_rate * 1e3 for t in ts]
comm_bytes = [2 * 8 * b * s * h * (t - 1) / t for t in ts]
in_ms = [cb / intra_bw * 1e3 for cb in comm_bytes]
out_ms = [cb / inter_bw * 1e3 for cb in comm_bytes]

p_m1 = params / 1e6
p_m8 = params / 8 / 1e6
c1 = comp_ms[0]
c8 = comp_ms[3]
mb8 = comm_bytes[3] / 1e6
in8 = in_ms[3]
out8 = out_ms[3]
bw_in = intra_bw / 1e9
bw_out = inter_bw / 1e9

OUT = R / 'public' / 'anim' / 'tensor-parallelism'
dims = {}


def scene_layer_split_tradeoff():
    sc = Scene(bi('Splitting a layer vs link speed',
                  '层内切分：算力下降与通信代价'), h=296)

    ax = Axes(sc, 'ax', x=46, y=26, w=192, h=168,
              xlim=(0, 5), ylim=(0, 160),
              xticks=[], yticks=[0, 40, 80, 120, 160],
              xlabel=bi('cards sharing one layer', '分担同一层的卡数'),
              ylabel=bi('ms / layer', '每层耗时 ms'))

    for i, t in enumerate(ts):
        sc.text(f'xt-{i}', ax.X(i), 26 + 168 + 17, str(t), size=13, fill=GREY, o=0)

    # Vertical guide at 8 cards (one server)
    x8 = ax.X(3)
    sc.line('srv-line', x8, 26, x8, 26 + 168, stroke=DIM, width=1.3, dash='4 3', o=0)

    # Three curves across t = 1..32
    sc.polyline('cv-comp', ax.pts(xs, comp_ms), stroke=BLUE, width=2.4, o=0)
    sc.polyline('cv-in', ax.pts(xs, in_ms), stroke=TEAL, width=2.4, o=0)
    sc.polyline('cv-out', ax.pts(xs, out_ms), stroke=RED, width=2.4, o=0)

    # Highlight dots at t=1 and t=8
    sc.circle('pt-c1', ax.X(0), ax.Y(c1), 4.5, fill=BLUE, stroke=BG, sw=1.2, o=0)
    sc.circle('pt-c8', x8, ax.Y(c8), 4.5, fill=BLUE, stroke=BG, sw=1.2, o=0)
    sc.circle('pt-in8', x8, ax.Y(in8), 4.5, fill=TEAL, stroke=BG, sw=1.2, o=0)
    sc.circle('pt-out8', x8, ax.Y(out8), 4.5, fill=RED, stroke=BG, sw=1.2, o=0)

    # Right-side readout panel
    rx = 322
    sc.text('rh', rx, 36, bi('1 card → 8 cards', '单卡 → 8 卡同层'), size=13, fill=GREY, weight=700, o=0)
    sc.text('rw', rx, 64, bi(f'weights: {p_m1:.1f} M', f'每卡权重: {p_m1:.1f} M'), size=13, fill=BLUE, weight=700, o=0)
    sc.text('rc', rx, 92, bi(f'math: {c1:.1f} ms', f'计算耗时: {c1:.1f} ms'), size=13, fill=BLUE, weight=700, o=0)
    sc.text('rm', rx, 122, bi(f'sent: {mb8:.0f} MB', f'每卡发送: {mb8:.0f} MB'), size=13, fill=GREY, weight=700, o=0)
    sc.text('ri', rx, 152, bi(f'in-box: {in8:.2f} ms ✓', f'机内同步: {in8:.2f} ms ✓'), size=13, fill=TEAL, weight=700, o=0)
    sc.text('ro', rx, 182, bi(f'across: {out8:.1f} ms ✗', f'跨机同步: {out8:.1f} ms ✗'), size=13, fill=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 22,
            bi('Keep tensor splits inside one fast server',
               '把层内切分留在单台高速互联的服务器内'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: 1 card holds the whole layer
    s1 = ax.show()
    s1.update({f'xt-{i}': {'o': 1} for i in range(len(ts))})
    s1.update({
        'pt-c1': {'o': 1, 'fill': YELLOW},
        'rh': {'o': 1},
        'rw': {'o': 1, 'fill': YELLOW},
        'rc': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On 1 card, a single layer holds {p_m1:.1f} M weights and takes {c1:.1f} ms of math with 0 network wait.',
                 f'单卡独立承担一层时，需存放 {p_m1:.1f} M 权重、计算 {c1:.1f} ms，通信等待为 0。'), s1)

    # Step 2: Splitting across cards cuts weights and math as 1/t
    sc.change(bi(f'Splitting matrices across more cards cuts math in proportion: on 8 cards, weights drop to {p_m8:.1f} M and math to {c8:.1f} ms.',
                 f'把矩阵切给更多卡后算力按比例下降：8 卡同算一层时，每卡剩 {p_m8:.1f} M 权重、计算仅 {c8:.1f} ms。'),
              {'pt-c1': {'fill': BLUE},
               'srv-line': {'o': 1},
               'cv-comp': {'o': 1, 'stroke': YELLOW},
               'pt-c8': {'o': 1, 'fill': YELLOW},
               'rw': {'text': bi(f'weights: {p_m8:.1f} M', f'每卡权重: {p_m8:.1f} M'), 'fill': YELLOW},
               'rc': {'text': bi(f'math: {c8:.1f} ms', f'计算耗时: {c8:.1f} ms'), 'fill': YELLOW}})

    # Step 3: Intra-server fast links keep sync tiny
    sc.change(bi(f'Combining partial slices sends {mb8:.0f} MB per card on 8 cards, taking just {in8:.2f} ms on assumed {bw_in:.0f} GB/s links inside a server.',
                 f'汇总各卡部分结果在 8 卡时每卡发 {mb8:.0f} MB；按假设的机内 {bw_in:.0f} GB/s 链路仅需 {in8:.2f} ms。'),
              {'cv-comp': {'stroke': BLUE},
               'pt-c8': {'fill': BLUE},
               'rw': {'fill': BLUE},
               'rc': {'fill': BLUE},
               'cv-in': {'o': 1, 'stroke': YELLOW},
               'pt-in8': {'o': 1, 'fill': YELLOW},
               'rm': {'o': 1, 'fill': YELLOW},
               'ri': {'o': 1, 'fill': YELLOW}})

    # Step 4: Cross-server slow links overtake compute
    sc.change(bi(f'Across servers on assumed, slower {bw_out:.1f} GB/s links, that same 8-card sync takes {out8:.1f} ms—longer than the {c8:.1f} ms of math.',
                 f'若跨服务器走 {bw_out:.1f} GB/s 慢链路，同样的 8 卡同步要花 {out8:.1f} ms，反而超过 {c8:.1f} ms 的计算。'),
              {'cv-in': {'stroke': TEAL},
               'pt-in8': {'fill': TEAL},
               'rm': {'fill': GREY},
               'ri': {'fill': TEAL},
               'cv-out': {'o': 1, 'stroke': YELLOW},
               'pt-out8': {'o': 1, 'fill': YELLOW},
               'ro': {'o': 1, 'fill': YELLOW}})

    # Step 5: Takeaway
    sc.change(bi('Splitting inside layers shrinks per-card memory and math, but never shrinks traffic—so keep it inside one fast server.',
                 '层内切分能按比例缩减单卡内存与计算，但通信量不减，因此只适合留在单台高速服务器内。'),
              {'cv-out': {'stroke': RED},
               'pt-out8': {'fill': RED},
               'ro': {'fill': RED},
               'bar': {'o': 1},
               'bt': {'o': 1}})

    return sc


dims['layer-split-tradeoff'] = scene_layer_split_tradeoff().write(OUT, 'layer-split-tradeoff')
print(json.dumps(dims))
