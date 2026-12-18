import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('bag-of-words')
res = ns['demo']()

vocab = [v[0] for v in res['vocabulary']]
active_cols = [vocab.index('nurses'), vocab.index('pilots'), vocab.index('train')]
d0 = [res['dense_counts'][0][c] for c in active_cols]
d1 = [res['dense_counts'][1][c] for c in active_cols]
w_act = [res['linear_weights'][c] for c in active_cols]
s0 = float(res['linear_scores'][0])
s1 = float(res['linear_scores'][1])

bg_model = ns['fit'](res['training'], order=2)
bg_ab = ns['dense'](ns['transform'](bg_model, res['training'][:2]))
shared_pairs = sum(1 for u, v in zip(bg_ab[0], bg_ab[1]) if u > 0 and v > 0)

OUT = R / 'public' / 'anim' / 'bag-of-words'
dims = {}


def scene_role_swap_bag_collision():
    sc = Scene(bi('Swapped word roles give the same vector',
                  '交换角色为何会得到相同的词袋向量'), h=298)

    cx = [92, 184, 276]
    bw, bh = 78, 28

    # Column headers (hidden until step 2)
    col_names = [bi('nurses', '护士'), bi('pilots', '飞行员'), bi('train', '培训')]
    for i, nm in enumerate(col_names):
        sc.text(f'ch-{i}', cx[i], 42, nm, size=13, fill=GREY, weight=700, o=0)

    # Row labels A and B
    sc.text('la', 28, 75, 'A', size=14, fill=BLUE, weight=700, o=0)
    sc.text('lb', 28, 117, 'B', size=14, fill=TEAL, weight=700, o=0)

    # Sentence A chips: initially "nurses" (0), "train" (1), "pilots" (2)
    sc.rect('ra-n', cx[0] - bw / 2, 56, bw, bh, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('ta-n', cx[0], 75, bi('nurses', '护士'), size=13, fill=WHITE, weight=700, o=0)

    sc.rect('ra-t', cx[1] - bw / 2, 56, bw, bh, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('ta-t', cx[1], 75, bi('train', '培训'), size=13, fill=WHITE, weight=700, o=0)

    sc.rect('ra-p', cx[2] - bw / 2, 56, bw, bh, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('ta-p', cx[2], 75, bi('pilots', '飞行员'), size=13, fill=WHITE, weight=700, o=0)

    # Sentence B chips: initially "pilots" (0), "train" (1), "nurses" (2)
    sc.rect('rb-p', cx[0] - bw / 2, 98, bw, bh, fill='#172136', stroke=TEAL, sw=1.5, rx=6, o=0)
    sc.text('tb-p', cx[0], 117, bi('pilots', '飞行员'), size=13, fill=WHITE, weight=700, o=0)

    sc.rect('rb-t', cx[1] - bw / 2, 98, bw, bh, fill='#172136', stroke=TEAL, sw=1.5, rx=6, o=0)
    sc.text('tb-t', cx[1], 117, bi('train', '培训'), size=13, fill=WHITE, weight=700, o=0)

    sc.rect('rb-n', cx[2] - bw / 2, 98, bw, bh, fill='#172136', stroke=TEAL, sw=1.5, rx=6, o=0)
    sc.text('tb-n', cx[2], 117, bi('nurses', '护士'), size=13, fill=WHITE, weight=700, o=0)

    # Weights row and right-hand scores
    for i, wv in enumerate(w_act):
        sc.text(f'wt-{i}', cx[i], 152, f'w = {fmt(wv)}', size=13, fill=PURPLE, weight=700, o=0)
    sc.text('sa', 356, 75, f'= {fmt(s0)}', size=14, fill=BLUE, weight=700, o=0)
    sc.text('sb', 356, 117, f'= {fmt(s1)}', size=14, fill=TEAL, weight=700, o=0)

    # Bigram contrast strip
    sc.rect('pbox', 22, 174, 356, 36, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('ptxt', 200, 174 + 18 + 5,
            bi(f'Adjacent word pairs: {shared_pairs} shared pairs (A and B separate)',
               f'相邻二元词对：重合词对为 {shared_pairs}（A 与 B 被区分开）'),
            size=13, fill=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 18 + 5,
            bi('Single-word counts drop order; swapped roles tie',
               '单字词袋丢掉词序，角色互换会得到同一向量'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Two opposite sentences in original reading order
    sc.change(bi('In this made-up example, sentence A ("nurses train pilots") and sentence B ("pilots train nurses") swap who trains whom.',
                 '在这个虚构例子里，句子 A（护士培训飞行员）与句子 B（飞行员培训护士）交换了谁培训谁。'), {
        'la': {'o': 1}, 'lb': {'o': 1},
        'ra-n': {'o': 1, 'stroke': YELLOW}, 'ta-n': {'o': 1, 'fill': YELLOW},
        'ra-t': {'o': 1}, 'ta-t': {'o': 1},
        'ra-p': {'o': 1, 'stroke': YELLOW}, 'ta-p': {'o': 1, 'fill': YELLOW},
        'rb-p': {'o': 1, 'stroke': YELLOW}, 'tb-p': {'o': 1, 'fill': YELLOW},
        'rb-t': {'o': 1}, 'tb-t': {'o': 1},
        'rb-n': {'o': 1, 'stroke': YELLOW}, 'tb-n': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Slide tokens into alphabetical vocabulary columns and turn into counts (1, 1, 1)
    sc.change(bi(f'Sorting words into fixed vocabulary columns discards positions, giving both sentences the exact same counts ({d0[0]}, {d0[1]}, {d0[2]}).',
                 f'把词放进固定词表列会丢掉位置，两句话变成完全相同的计数向量（{d0[0]}, {d0[1]}, {d0[2]}）。'), {
        'ch-0': {'o': 1, 'fill': YELLOW}, 'ch-1': {'o': 1, 'fill': YELLOW}, 'ch-2': {'o': 1, 'fill': YELLOW},
        'ra-n': {'x': cx[0] - bw / 2, 'stroke': YELLOW}, 'ta-n': {'x': cx[0], 'text': str(d0[0]), 'fill': YELLOW},
        'ra-p': {'x': cx[1] - bw / 2, 'stroke': YELLOW}, 'ta-p': {'x': cx[1], 'text': str(d0[1]), 'fill': YELLOW},
        'ra-t': {'x': cx[2] - bw / 2, 'stroke': YELLOW}, 'ta-t': {'x': cx[2], 'text': str(d0[2]), 'fill': YELLOW},
        'rb-n': {'x': cx[0] - bw / 2, 'stroke': YELLOW}, 'tb-n': {'x': cx[0], 'text': str(d1[0]), 'fill': YELLOW},
        'rb-p': {'x': cx[1] - bw / 2, 'stroke': YELLOW}, 'tb-p': {'x': cx[1], 'text': str(d1[1]), 'fill': YELLOW},
        'rb-t': {'x': cx[2] - bw / 2, 'stroke': YELLOW}, 'tb-t': {'x': cx[2], 'text': str(d1[2]), 'fill': YELLOW},
    })

    # Step 3: Supplied linear weights produce equal scores 1.5 and 1.5
    sc.change(bi(f'With supplied weights ({fmt(w_act[0])}, {fmt(w_act[1])}, {fmt(w_act[2])}), both rows score {fmt(s0)}: no classifier on these counts can separate them.',
                 f'用指定权重（{fmt(w_act[0])}, {fmt(w_act[1])}, {fmt(w_act[2])}）打分，两行都得 {fmt(s0)}：仅靠该向量无法区分它们。'), {
        'ch-0': {'fill': GREY}, 'ch-1': {'fill': GREY}, 'ch-2': {'fill': GREY},
        'ra-n': {'stroke': BLUE}, 'ra-p': {'stroke': BLUE}, 'ra-t': {'stroke': BLUE},
        'ta-n': {'fill': WHITE}, 'ta-p': {'fill': WHITE}, 'ta-t': {'fill': WHITE},
        'rb-n': {'stroke': TEAL}, 'rb-p': {'stroke': TEAL}, 'rb-t': {'stroke': TEAL},
        'tb-n': {'fill': WHITE}, 'tb-p': {'fill': WHITE}, 'tb-t': {'fill': WHITE},
        'wt-0': {'o': 1, 'fill': YELLOW}, 'wt-1': {'o': 1, 'fill': YELLOW}, 'wt-2': {'o': 1, 'fill': YELLOW},
        'sa': {'o': 1, 'fill': YELLOW}, 'sb': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Adjacent word pairs separate the two role-swapped sentences
    sc.change(bi(f'Counting adjacent two-word pairs instead leaves {shared_pairs} shared pairs here, though longer strings can still collide.',
                 f'改数相邻二元词对后，这两句的重合词对为 {shared_pairs}；但更长序列仍可能发生碰撞。'), {
        'wt-0': {'fill': PURPLE}, 'wt-1': {'fill': PURPLE}, 'wt-2': {'fill': PURPLE},
        'sa': {'fill': BLUE}, 'sb': {'fill': TEAL},
        'pbox': {'o': 1, 'stroke': YELLOW}, 'ptxt': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, a single-word bag turns text into fixed counts by forgetting word order—and no later layer can bring it back.',
                 '在这个小例子里，单字词袋通过舍弃词序换来固定长度的计数，后续网络层也无法恢复丢掉的顺序。'), {
        'pbox': {'stroke': TEAL}, 'ptxt': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['role-swap-bag-collision'] = scene_role_swap_bag_collision().write(OUT, 'role-swap-bag-collision')
print(json.dumps(dims))
