import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'bengio'
dims = {}


def scene_shared_word_vectors():
    yr_nplm = 2003
    v_cat = (1.0, 0.0)
    v_dog = (0.8, 0.2)
    v_trk = (0.0, 1.0)
    c1 = (1, 0)
    c2 = (0, 1)

    def dot(u, v):
        return round(u[0] * v[0] + u[1] * v[1], 2)

    s1_cat, s1_dog, s1_trk = int(dot(v_cat, c1)), dot(v_dog, c1), int(dot(v_trk, c1))  # 1, 0.8, 0
    s2_cat, s2_dog, s2_trk = int(dot(v_cat, c2)), dot(v_dog, c2), int(dot(v_trk, c2))  # 0, 0.2, 1
    raw_sum = round(s1_cat + s1_dog + s1_trk, 1)                                       # 1.8

    sc = Scene(bi('Shared word vectors across contexts',
                  '跨上下文复用的共享词向量'), h=250)

    ax = Axes(sc, 'ax', x=44, y=22, w=144, h=144,
              xlim=(-0.1, 1.2), ylim=(-0.1, 1.2),
              xticks=[0, 0.5, 1], yticks=[0, 0.5, 1],
              xlabel='v₁', ylabel='v₂',
              shown=False, equal=True)

    # Three stored 2D word vectors
    sc.line('ln-cat', ax.X(0), ax.Y(0), ax.X(v_cat[0]), ax.Y(v_cat[1]), color=BLUE, sw=2.0, o=0)
    sc.circle('d-cat', ax.X(v_cat[0]), ax.Y(v_cat[1]), 4.6, fill=BLUE, o=0)

    sc.line('ln-dog', ax.X(0), ax.Y(0), ax.X(v_dog[0]), ax.Y(v_dog[1]), color=TEAL, sw=2.0, o=0)
    sc.circle('d-dog', ax.X(v_dog[0]), ax.Y(v_dog[1]), 4.6, fill=TEAL, o=0)

    sc.line('ln-trk', ax.X(0), ax.Y(0), ax.X(v_trk[0]), ax.Y(v_trk[1]), color=PURPLE, sw=2.0, o=0)
    sc.circle('d-trk', ax.X(v_trk[0]), ax.Y(v_trk[1]), 4.6, fill=PURPLE, o=0)

    # Rotating context arrow
    sc.arrow('a-ctx', ax.X(0), ax.Y(0), ax.X(c1[0]), ax.Y(c1[1]), color=YELLOW, width=2.6, o=0)

    # Right side: live dot-product score bars
    bx, bw = 268, 76
    sc.text('t-ctx', 298, 36, bi('Stored 2D vectors', '同一组存储词向量'),
            size=13, color=YELLOW, weight=700, o=0)

    sc.text('l-cat', 260, 74, bi('cat', 'cat(猫)'), size=13, color=BLUE, anchor='end', weight=600, o=0)
    sc.rect('b-cat', bx, 60, 2, 18, fill=BLUE, rx=3, o=0)
    sc.text('n-cat', 352, 74, str(s1_cat), size=13, color=YELLOW, anchor='start', weight=700, o=0)

    sc.text('l-dog', 260, 112, bi('dog', 'dog(狗)'), size=13, color=TEAL, anchor='end', weight=600, o=0)
    sc.rect('b-dog', bx, 98, 2, 18, fill=TEAL, rx=3, o=0)
    sc.text('n-dog', 352, 112, str(s1_dog), size=13, color=YELLOW, anchor='start', weight=700, o=0)

    sc.text('l-trk', 260, 150, bi('truck', 'truck(车)'), size=13, color=PURPLE, anchor='end', weight=600, o=0)
    sc.rect('b-trk', bx, 136, 2, 18, fill=PURPLE, rx=3, o=0)
    sc.text('n-trk', 352, 150, str(s1_trk), size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Takeaway
    sc.text('t-end', 200, 236,
            bi('Shared vectors generalize; test unseen word pairs',
               '共享向量支持跨上下文泛化，但相似性必须留出检验'),
            size=13, color=WHITE, anchor='middle', weight=700, o=0)

    # Step 1: Three stored 2D vectors
    s1 = ax.show(1)
    s1.update({
        'ln-cat': {'o': 1, 'stroke': YELLOW}, 'd-cat': {'o': 1, 'fill': YELLOW},
        'ln-dog': {'o': 1, 'stroke': YELLOW}, 'd-dog': {'o': 1, 'fill': YELLOW},
        'ln-trk': {'o': 1}, 'd-trk': {'o': 1},
        't-ctx': {'o': 1, 'fill': YELLOW},
        'l-cat': {'o': 1}, 'l-dog': {'o': 1}, 'l-trk': {'o': 1},
    })
    sc.change(bi('In a made-up word space, cat (1, 0) and dog (0.8, 0.2) point in nearby directions, far from truck.',
                 '在一个虚构二维词空间里，cat (1, 0) 与 dog (0.8, 0.2) 方向相近，远离 truck。'), s1)

    # Step 2: Context (1, 0) -> scores 1, 0.8, 0
    sc.step(bi(f'Against context {c1}, dot products score cat at {s1_cat} and dog at {s1_dog}, while truck scores zero.',
               f'在上下文 {c1} 下，点积给 cat 打 {s1_cat} 分、dog 打 {s1_dog} 分，truck 则为零分。'),
            ln__cat={'stroke': BLUE}, d__cat={'fill': BLUE},
            ln__dog={'stroke': TEAL}, d__dog={'fill': TEAL},
            a__ctx={'o': 1, 'stroke': YELLOW},
            t__ctx={'fill': YELLOW, 'text': bi(f'Context = {c1}', f'上下文 = {c1}')},
            b__cat={'o': 1, 'width': max(2, s1_cat * bw), 'fill': YELLOW},
            b__dog={'o': 1, 'width': max(2, s1_dog * bw), 'fill': YELLOW},
            b__trk={'o': 1, 'width': max(2, s1_trk * bw)},
            n__cat={'o': 1, 'fill': YELLOW},
            n__dog={'o': 1, 'fill': YELLOW},
            n__trk={'o': 1, 'fill': GREY})

    # Step 3: Rotate context to (0, 1) -> scores 0, 0.2, 1 using the exact same stored vectors
    sc.step(bi(f'Rotate to context {c2} and the same stored vectors rescore truck at {s2_trk} and dog at {s2_dog}.',
               f'切换到上下文 {c2}，同一组存储向量立刻改给 truck 打 {s2_trk} 分、dog 打 {s2_dog} 分。'),
            a__ctx={'x2': ax.X(c2[0]), 'y2': ax.Y(c2[1]), 'stroke': YELLOW},
            t__ctx={'fill': YELLOW, 'text': bi(f'Context = {c2}', f'上下文 = {c2}')},
            b__cat={'width': max(2, s2_cat * bw), 'fill': BLUE},
            b__dog={'width': max(2, s2_dog * bw), 'fill': YELLOW},
            b__trk={'width': max(2, s2_trk * bw), 'fill': YELLOW},
            n__cat={'fill': GREY, 'text': str(s2_cat)},
            n__dog={'fill': YELLOW, 'text': str(s2_dog)},
            n__trk={'fill': YELLOW, 'text': str(s2_trk)})

    # Step 4: Scores != probabilities (1.8 != 1) + unwanted transfer caveat
    sc.step(bi(f'Raw scores (sum {raw_sum} at first) still need probability normalization, and shared similarity can mislead ({yr_nplm}).',
               f'原始分数（前例和为 {raw_sum}）还需归一化才成概率，且共享相似性也可能误导预测（{yr_nplm}）。'),
            a__ctx={'stroke': GREY},
            b__dog={'fill': TEAL}, b__trk={'fill': PURPLE},
            n__dog={'fill': TEAL}, n__trk={'fill': PURPLE},
            t__ctx={'fill': YELLOW, 'text': bi(f'Raw sum {raw_sum} ≠ total 1', f'原分数和 {raw_sum} ≠ 概率 1')})

    # Step 5: Takeaway
    sc.step(bi('Shared representations let experience transfer across contexts—so test unseen combinations instead of assuming meaning.',
               '共享表示能让一个组合的经验迁移到新上下文——因此必须用未见组合检验迁移是否合理。'),
            t__ctx={'fill': GREY},
            t__end={'o': 1})

    return sc


dims['shared-word-vectors'] = scene_shared_word_vectors().write(OUT, 'shared-word-vectors')
print(json.dumps(dims))
