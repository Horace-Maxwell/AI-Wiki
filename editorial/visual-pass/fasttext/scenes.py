import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('fasttext')
d = ns['demo']()


def breakdown(q):
    total = q['feature_count']
    touched = q['used_in_update_occurrences']
    seen = sum(1 for r in q['trace'] if r['kind'] == 'whole_word' or r['seen_gram'])
    coll = touched - seen
    untrained = total - touched
    return dict(word=q['word'], total=total, seen=seen, coll=coll, untrained=untrained, touched=touched)


q_cats, q_catlike, q_tokyo = [breakdown(q) for q in d['queries']]

OUT = R / 'public' / 'anim' / 'fasttext'


def scene_where_oov_pieces_come_from():
    sc = Scene(bi('Where a new word’s vector pieces come from',
                  '新词向量的片段究竟从哪来'), h=298)

    # Query header box
    sc.rect('q-box', 18, 14, 364, 42, fill='#172136', stroke=BLUE, sw=1.4, rx=7, o=0)
    sc.text('q-txt', 200, 40,
            bi(f'Query: "cats"  ({q_cats["total"]} pieces)',
               f'查询词：“cats”（共 {q_cats["total"]} 个片段）'),
            size=14, fill=BLUE, weight=700, o=0)

    # Three live count bars (max count = 13)
    BX, BW, MAX_N = 136, 186, max(q_cats['total'], q_catlike['total'], q_tokyo['total'])

    def bw(n):
        return max(2.0, BW * (n / MAX_N))

    # Row 1: Seen in training
    sc.text('l-s', 18, 102, bi('Seen pieces', '已见片段'), size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.rect('t-s', BX, 86, BW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('b-s', BX, 86, bw(q_cats['seen']), 22, fill=TEAL, rx=4, o=0)
    sc.text('v-s', BX + BW + 10, 102, str(q_cats['seen']), size=13, fill=TEAL, anchor='start', weight=700, o=0)

    # Row 2: Unseen, hash collision into a trained bucket
    sc.text('l-c', 18, 142, bi('Shared slot only', '仅因撞槽'), size=13, fill=PURPLE, anchor='start', weight=700, o=0)
    sc.rect('t-c', BX, 126, BW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('b-c', BX, 126, bw(q_cats['coll']), 22, fill=PURPLE, rx=4, o=0)
    sc.text('v-c', BX + BW + 10, 142, str(q_cats['coll']), size=13, fill=PURPLE, anchor='start', weight=700, o=0)

    # Row 3: Untrained random rows
    sc.text('l-u', 18, 182, bi('Untrained slots', '未训练槽'), size=13, fill=RED, anchor='start', weight=700, o=0)
    sc.rect('t-u', BX, 166, BW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('b-u', BX, 166, bw(q_cats['untrained']), 22, fill=RED, rx=4, o=0)
    sc.text('v-u', BX + BW + 10, 182, str(q_cats['untrained']), size=13, fill=RED, anchor='start', weight=700, o=0)

    # Summary line showing touched vs seen
    sc.text('sum-t', 200, 218,
            bi(f'Trained slots used: {q_cats["touched"]} (seen: {q_cats["seen"]})',
               f'用到已训练槽：{q_cats["touched"]}（真正见过：{q_cats["seen"]}）'),
            size=13, fill=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 240, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 263,
            bi('A trained slot does not prove the piece was seen',
               '槽位训练过，不代表这个片段见过'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Known word "cats" -> 8 seen, 0 collisions, 0 untrained
    sc.change(
        bi(f'fastText builds a word from letter pieces. In a tiny invented text, all {q_cats["seen"]} pieces of "cats" were seen in training.',
           f'fastText 用字母片段拼出词向量。在一小段虚构文本里，“cats”的 {q_cats["seen"]} 个片段训练时都见过。'),
        {
            'q-box': {'o': 1, 'stroke': YELLOW}, 'q-txt': {'o': 1, 'fill': YELLOW},
            'l-s': {'o': 1}, 't-s': {'o': 1}, 'b-s': {'o': 1, 'fill': YELLOW}, 'v-s': {'o': 1, 'fill': YELLOW},
            'l-c': {'o': 1}, 't-c': {'o': 1}, 'b-c': {'o': 1}, 'v-c': {'o': 1},
            'l-u': {'o': 1}, 't-u': {'o': 1}, 'b-u': {'o': 1}, 'v-u': {'o': 1},
            'sum-t': {'o': 1},
        },
    )

    # Step 2: New word "catlike" -> 3 seen, 7 untrained random rows
    sc.change(
        bi(f'New word "catlike": only {q_catlike["seen"]} of {q_catlike["total"]} pieces were seen. Each piece gets a numbered slot; {q_catlike["untrained"]} land in untrained ones.',
           f'新词“catlike”的 {q_catlike["total"]} 个片段只见过 {q_catlike["seen"]} 个。每个片段对应一个编号槽，{q_catlike["untrained"]} 个落在没训练过的槽里。'),
        {
            'q-box': {'stroke': BLUE},
            'q-txt': {'text': bi(f'Query: "catlike"  ({q_catlike["total"]} pieces)',
                                 f'查询词：“catlike”（共 {q_catlike["total"]} 个片段）'), 'fill': BLUE},
            'b-s': {'width': bw(q_catlike['seen']), 'fill': TEAL}, 'v-s': {'text': str(q_catlike['seen']), 'fill': TEAL},
            'b-c': {'width': bw(q_catlike['coll']), 'fill': PURPLE}, 'v-c': {'text': str(q_catlike['coll']), 'fill': PURPLE},
            'b-u': {'width': bw(q_catlike['untrained']), 'fill': YELLOW}, 'v-u': {'text': str(q_catlike['untrained']), 'fill': YELLOW},
            'sum-t': {'text': bi(f'Trained slots used: {q_catlike["touched"]} (seen: {q_catlike["seen"]})',
                                 f'用到已训练槽：{q_catlike["touched"]}（真正见过：{q_catlike["seen"]}）')},
        },
    )

    # Step 3: Highlight the 3 hash collisions in "catlike"
    sc.change(
        bi(f'{q_catlike["coll"]} other unseen pieces share a slot that training did use. This is a hash collision: different pieces, one slot.',
           f'另有 {q_catlike["coll"]} 个没见过的片段，恰好和训练过的槽撞在一起。这叫哈希碰撞：不同片段共用一槽。'),
        {
            'b-u': {'fill': RED}, 'v-u': {'fill': RED},
            'b-c': {'fill': YELLOW}, 'v-c': {'fill': YELLOW},
            'sum-t': {'fill': YELLOW},
        },
    )

    # Step 4: Unseen script "東京" -> 0 seen, 2 collisions, 1 untrained
    sc.change(
        bi(f'For "東京", {q_tokyo["seen"]} of its {q_tokyo["total"]} pieces were seen, yet {q_tokyo["coll"]} still land in trained slots by sharing.',
           f'再看“東京”：{q_tokyo["total"]} 个片段见过 {q_tokyo["seen"]} 个，却仍有 {q_tokyo["coll"]} 个因撞槽落在训练过的槽里。'),
        {
            'q-box': {'stroke': YELLOW},
            'q-txt': {'text': bi(f'Query: "東京"  ({q_tokyo["total"]} pieces)',
                                 f'查询词：“東京”（共 {q_tokyo["total"]} 个片段）'), 'fill': YELLOW},
            'b-s': {'width': bw(q_tokyo['seen']), 'fill': TEAL}, 'v-s': {'text': str(q_tokyo['seen']), 'fill': TEAL},
            'b-c': {'width': bw(q_tokyo['coll']), 'fill': YELLOW}, 'v-c': {'text': str(q_tokyo['coll']), 'fill': YELLOW},
            'b-u': {'width': bw(q_tokyo['untrained']), 'fill': RED}, 'v-u': {'text': str(q_tokyo['untrained']), 'fill': RED},
            'sum-t': {'text': bi(f'Trained slots used: {q_tokyo["touched"]} (seen: {q_tokyo["seen"]})',
                                 f'用到已训练槽：{q_tokyo["touched"]}（真正见过：{q_tokyo["seen"]}）'), 'fill': YELLOW},
        },
    )

    # Step 5: Takeaway
    sc.change(
        bi('In this small run, a new word\'s vector can come from shared and untrained random slots, not only from seen pieces.',
           '在这个小例子里，新词的向量可能来自撞上的槽和随机的未训练槽，而不只是见过的片段。'),
        {
            'q-box': {'stroke': BLUE}, 'q-txt': {'fill': BLUE},
            'b-c': {'fill': PURPLE}, 'v-c': {'fill': PURPLE},
            'sum-t': {'fill': GREY},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'where-oov-pieces-come-from': scene_where_oov_pieces_come_from().write(OUT, 'where-oov-pieces-come-from')}
print(json.dumps(dims))
