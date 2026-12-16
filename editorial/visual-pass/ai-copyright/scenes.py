import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ai-copyright')
V = int(ns['V'])
DUPS = [int(d) for d in ns['DUPS']]
PER_BUCKET = int(ns['PER_BUCKET'])
sample_doc = ns['sample_doc']
near_copy = ns['near_copy']
add_counts = ns['add_counts']
dedup = ns['dedup']
rate = ns['rate']

# Replay the deterministic duplication sweep from seed 0
ns['rng'] = np.random.default_rng(0)
for _a in range(V):
    ns['rng'].choice(V, size=10, replace=False)
    ns['rng'].dirichlet(np.ones(10))
_bg = [sample_doc() for _ in range(3000)]
_base = {}
add_counts(_base, _bg)

raw_map, ded_map, near_map = {}, {}, {}
for d in DUPS:
    _targets = [sample_doc() for _ in range(PER_BUCKET)]
    raw_map[d] = float(rate(_base, _targets, lambda doc: [doc] * d)[0])
    ded_map[d] = float(rate(_base, _targets, lambda doc: dedup([doc] * d))[0])
    near_map[d] = float(rate(_base, _targets,
                             lambda doc: dedup([doc] + [near_copy(doc) for _ in range(d - 1)]) if d else [])[0])

pos_dups = [d for d in DUPS if d >= 1]
raw_8 = raw_map[8]
raw_16 = raw_map[16]
raw_128 = raw_map[128]
ded_128 = ded_map[128]
near_128 = near_map[128]

assert round(raw_16, 2) == 0.26 and round(raw_128, 2) == 0.96 and round(near_128, 2) == 0.92

OUT = R / 'public' / 'anim' / 'ai-copyright'
dims = {}


def pts_path(xs, ys):
    return ' '.join(f"{'M' if i == 0 else 'L'}{x:.2f} {y:.2f}" for i, (x, y) in enumerate(zip(xs, ys)))


def scene_duplication_and_near_copies():
    sc = Scene(bi('How repeated data drives exact copying',
                  '重复训练数据为何导致逐字复制'), h=296)

    y_lo, y_mid, y_hi = 0.0, 0.5, 1.0
    x0, step_x = 52.0, 34.0
    y_bot, h_ax = 186.0, 148.0

    def XK(k):
        return x0 + k * step_x

    def YV(v):
        return y_bot - float(v) * h_ax

    sc.text('y-hd', 18, 20, bi('Exact copy share', '逐字复现比例'),
            size=13, fill=GREY, anchor='start', weight=600, o=0)
    sc.line('ax-x', x0, y_bot, XK(7) + 6, y_bot, stroke=GREY, width=1.5, o=0)
    sc.line('ax-y', x0, y_bot - h_ax - 4, x0, y_bot, stroke=GREY, width=1.5, o=0)

    axis_ids = ['y-hd', 'ax-x', 'ax-y']
    for idx_y, yv in enumerate((y_lo, y_mid, y_hi)):
        axis_ids.append(sc.text(f'yt-{idx_y}', x0 - 8, YV(yv) + 4, f'{yv:.1f}',
                                size=13, fill=GREY, anchor='end', o=0))
    for k, d in enumerate(pos_dups):
        axis_ids.append(sc.text(f'xt-{k}', XK(k), y_bot + 19, str(d),
                                size=13, fill=GREY, o=0))
    axis_ids.append(sc.text('x-hd', (x0 + XK(7)) / 2, y_bot + 41,
                            bi('Copies in training set', '训练集中的重复份数'),
                            size=13, fill=GREY, o=0))

    xs_all = [XK(k) for k in range(len(pos_dups))]
    ys_raw_low = [YV(raw_map[d]) for d in pos_dups[:4]] + [YV(raw_map[8])] * 4
    ys_raw_full = [YV(raw_map[d]) for d in pos_dups]
    ys_ded_full = [YV(ded_map[d]) for d in pos_dups]
    ys_near_full = [YV(near_map[d]) for d in pos_dups]

    sc.path('cur-raw', pts_path(xs_all, ys_raw_low), stroke=BLUE, width=2.5, o=0)
    sc.circle('dot-raw', XK(7), YV(raw_128), 4.2, fill=BLUE, o=0)
    sc.text('lbl-raw', XK(7) + 10, 36,
            bi(f'Raw {raw_128:.2f}', f'未去重 {raw_128:.2f}'),
            size=13, fill=BLUE, anchor='start', weight=700, o=0)

    sc.path('cur-ded', pts_path(xs_all, ys_ded_full), stroke=TEAL, width=2.5, o=0)
    sc.circle('dot-ded', XK(7), YV(ded_128), 4.2, fill=TEAL, o=0)
    sc.text('lbl-ded', XK(7) + 10, 184,
            bi(f'✓ Dedup {ded_128:.2f}', f'✓ 去重 {ded_128:.2f}'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)

    sc.path('cur-near', pts_path(xs_all, ys_near_full), stroke=RED, width=2.4, dash='5 3', o=0)
    sc.circle('dot-near', XK(7), YV(near_128), 4.2, fill=RED, o=0)
    sc.text('lbl-near', XK(7) + 10, 60,
            bi(f'✗ Near {near_128:.2f}', f'✗ 近重复 {near_128:.2f}'),
            size=13, fill=RED, anchor='start', weight=700, o=0)

    # Dots on 1..8 copies for Step 1
    low_dots = [sc.circle(f'dl-{k}', XK(k), YV(raw_map[pos_dups[k]]), 3.6, fill=YELLOW, o=0)
                for k in range(4)]

    # Bottom takeaway banner
    sc.rect('take-bg', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 250 + 17 + 5,
            bi('Exact dedup helps, but near-copies still leak',
               '精确去重能降低逐字复现，但挡不住近重复副本'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: 1 to 8 copies stay at 0.00
    s1 = {aid: {'o': 1} for aid in axis_ids}
    s1['cur-raw'] = {'o': 1, 'stroke': YELLOW}
    for did in low_dots:
        s1[did] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this synthetic count model, 1 to 8 copies of a text are outvoted by common phrases, so exact copying stays at {raw_8:.2f}.',
                 f'在这个合成计数模型中，1 到 8 份副本敌不过常见词句的票数，逐字复现率保持在 {raw_8:.2f}。'), s1)

    # Step 2: 16 to 128 copies surge from 0.26 to 0.96
    s2 = {
        'cur-raw': {'d': pts_path(xs_all, ys_raw_full), 'stroke': YELLOW},
        'dot-raw': {'o': 1, 'fill': YELLOW},
        'lbl-raw': {'o': 1, 'fill': YELLOW},
    }
    for did in low_dots:
        s2[did] = {'fill': BLUE}
    sc.change(bi(f'Once copies outvote rival words at every step, exact copying climbs from {raw_16:.2f} at 16 copies to {raw_128:.2f} at 128.',
                 f'一旦副本在每一步都压过竞争词，逐字复现率便从 16 份时的 {raw_16:.2f} 飙升至 128 份时的 {raw_128:.2f}。'), s2)

    # Step 3: Exact deduplication collapses identical copies to 0.00
    sc.change(bi(f'Removing identical duplicates before training collapses extra copies to 1, cutting exact copying back down to {ded_128:.2f}.',
                 f'训练前删除完全相同的重复文档，会把多余副本合并为 1 份，复现率随之降回 {ded_128:.2f}。'), {
        'cur-raw': {'stroke': BLUE}, 'dot-raw': {'fill': BLUE}, 'lbl-raw': {'fill': BLUE},
        'cur-ded': {'o': 1, 'stroke': YELLOW},
        'dot-ded': {'o': 1, 'fill': YELLOW},
        'lbl-ded': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Near-copies (1 word changed) bypass exact deduplication -> 0.92 at 128
    sc.change(bi(f'If each extra copy changes just 1 word, exact deduplication keeps them all, and copying climbs back to {near_128:.2f} at 128 copies.',
                 f'若每份额外副本只改 1 个词，精确去重会全部保留，128 份时复现率又回到 {near_128:.2f}。'), {
        'cur-ded': {'stroke': TEAL}, 'dot-ded': {'fill': TEAL}, 'lbl-ded': {'fill': TEAL},
        'cur-near': {'o': 1, 'stroke': YELLOW},
        'dot-near': {'o': 1, 'fill': YELLOW},
        'lbl-near': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy, heavy duplication drives verbatim copying, and exact deduplication misses near-copies that differ by a single word.',
                 '在这个玩具例子中，大量重复会引发逐字复制，而精确去重拦不住只差一词的近重复。'), {
        'cur-near': {'stroke': RED}, 'dot-near': {'fill': RED}, 'lbl-near': {'fill': RED},
        'take-bg': {'o': 1},
        'take-txt': {'o': 1},
    })

    return sc


dims['duplication-and-near-copies'] = scene_duplication_and_near_copies().write(OUT, 'duplication-and-near-copies')
print(json.dumps(dims))
