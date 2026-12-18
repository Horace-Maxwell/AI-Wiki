import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('glove')
demo_res = ns['demo']()
ni = demo_res['nonidentifiability']

a_old = np.array([[1.0, 0.0], [1.0, 1.0]])
b_old = np.array([[0.2, 0.5], [-0.4, 0.3]])
transform = np.diag([2.0, 0.5])
a_new = a_old @ transform
b_new = b_old @ np.linalg.inv(transform).T

old_scores = np.array(ni['old_pair_scores'], dtype=float)
new_scores = np.array(ni['new_pair_scores'], dtype=float)
assert np.allclose(old_scores, new_scores)

OUT = R / 'public' / 'anim' / 'glove'
dims = {}


def scene_invariance_word_angles():
    s00 = float(old_scores[0, 0])
    s01 = float(old_scores[0, 1])
    s10 = float(old_scores[1, 0])
    s11 = float(old_scores[1, 1])
    c_old = float(ni['old_word_cosine'])
    c_new = float(ni['new_word_cosine'])
    sx, sy = 2.0, 0.5

    sc = Scene(bi('Stretching axes: same scores, new angles',
                  '拉伸坐标轴：点积不变，夹角却变'), h=284)

    ax = Axes(sc, 'ax', x=38, y=28, w=196, h=140,
              xlim=(-0.6, 2.2), ylim=(-0.4, 1.6),
              xticks=[0, 1, 2], yticks=[0, 1],
              xlabel=bi('axis 1', '坐标 1'),
              ylabel=bi('axis 2', '坐标 2'),
              shown=False, equal=True)

    ox, oy = ax.X(0.0), ax.Y(0.0)

    # Word vectors u_1, u_2
    sc.arrow('u1', ox, oy, ax.X(a_old[0, 0]), ax.Y(a_old[0, 1]), stroke=BLUE, width=2.4, o=0)
    sc.text('lu1', ax.X(a_old[0, 0]), oy + 16, 'u_1', size=13, fill=BLUE, weight=700, o=0)

    sc.arrow('u2', ox, oy, ax.X(a_old[1, 0]), ax.Y(a_old[1, 1]), stroke=BLUE, width=2.4, o=0)
    sc.text('lu2', ax.X(a_old[1, 0]), ax.Y(a_old[1, 1]) - 14, 'u_2', size=13, fill=BLUE, weight=700, o=0)

    # Context vectors v_1, v_2
    sc.arrow('v1', ox, oy, ax.X(b_old[0, 0]), ax.Y(b_old[0, 1]), stroke=PURPLE, width=2.2, o=0)
    sc.text('lv1', ax.X(b_old[0, 0]), ax.Y(b_old[0, 1]) - 14, 'v_1', size=13, fill=PURPLE, weight=700, o=0)

    sc.arrow('v2', ox, oy, ax.X(b_old[1, 0]), ax.Y(b_old[1, 1]), stroke=PURPLE, width=2.2, o=0)
    sc.text('lv2', ax.X(b_old[1, 0]) + 2, ax.Y(b_old[1, 1]) - 14, 'v_2', size=13, fill=PURPLE, weight=700, o=0)

    # Right readout card
    sc.rect('card', 246, 28, 140, 174, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch1', 316, 50, bi('Cross-scores u·v', '跨表点积 u·v'), size=13, fill=GREY, weight=700, o=0)
    sc.text('cs1', 316, 74, f'u_1·v: {s00:.1f}, {s01:.1f}', size=13, fill=WHITE, weight=700, o=0)
    sc.text('cs2', 316, 98, f'u_2·v: {s10:.1f}, {s11:.1f}', size=13, fill=WHITE, weight=700, o=0)
    sc.line('cdiv', 258, 114, 374, 114, stroke=DIM, width=1.2, o=0)
    sc.text('ch2', 316, 134, bi('Word cosine', '词向量余弦'), size=13, fill=GREY, weight=700, o=0)
    sc.text('cw1', 316, 158, bi(f'before: {c_old:.2f}', f'变换前: {c_old:.2f}'),
            size=13, fill=BLUE, weight=700, o=0)
    sc.text('cw2', 316, 184, bi(f'after: {c_new:.2f}', f'变换后: {c_new:.2f}'),
            size=13, fill=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 228, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 228 + 18 + 5,
            bi('Same cross-scores allow different word angles',
               '跨表点积完全不变时，词向量夹角仍可改变'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Two word vectors start at 45 degrees (cosine 0.71)
    s1 = ax.show(1)
    s1.update({
        'u1': {'o': 1, 'stroke': YELLOW}, 'lu1': {'o': 1, 'fill': YELLOW},
        'u2': {'o': 1, 'stroke': YELLOW}, 'lu2': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch2': {'o': 1}, 'cw1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this two-vector hand example, two word vectors meet at forty-five degrees with cosine {c_old:.2f}.',
                 f'在这个双向量手算例子里，两个词向量初始夹角为四十五度，余弦相似度为 {c_old:.2f}。'), s1)

    # Step 2: Context vectors fix the 4 cross-table dot products
    sc.change(bi(f'Adding two context vectors fixes the four word-context dot products ({s00:.1f}, {s01:.1f}, {s10:.1f}, {s11:.1f}).',
                 f'加入两个上下文向量后，确定了四个跨表点积（{s00:.1f}、{s01:.1f}、{s10:.1f}、{s11:.1f}）。'), {
        'u1': {'stroke': BLUE}, 'lu1': {'fill': BLUE},
        'u2': {'stroke': BLUE}, 'lu2': {'fill': BLUE},
        'cw1': {'fill': BLUE},
        'v1': {'o': 1, 'stroke': YELLOW}, 'lv1': {'o': 1, 'fill': YELLOW},
        'v2': {'o': 1, 'stroke': YELLOW}, 'lv2': {'o': 1, 'fill': YELLOW},
        'ch1': {'o': 1}, 'cdiv': {'o': 1},
        'cs1': {'o': 1, 'fill': YELLOW}, 'cs2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Scale words by (2, 0.5) and contexts inversely -> cross-scores unchanged
    sc.change(bi(f'Scaling words by ({sx:.0f}, {sy:.1f}) and contexts inversely moves every vector while keeping all cross-scores identical.',
                 f'把词坐标按 ({sx:.0f}, {sy:.1f}) 缩放、上下文反向缩放后，箭头改变但四个跨表点积完全不变。'), {
        'u1': {'x2': ax.X(a_new[0, 0]), 'y2': ax.Y(a_new[0, 1]), 'stroke': BLUE},
        'lu1': {'x': ax.X(a_new[0, 0])},
        'u2': {'x2': ax.X(a_new[1, 0]), 'y2': ax.Y(a_new[1, 1]), 'stroke': BLUE},
        'lu2': {'x': ax.X(a_new[1, 0]), 'y': ax.Y(a_new[1, 1]) - 14},
        'v1': {'x2': ax.X(b_new[0, 0]), 'y2': ax.Y(b_new[0, 1]), 'stroke': PURPLE},
        'lv1': {'x': ax.X(b_new[0, 0]), 'y': ax.Y(b_new[0, 1]) - 14, 'fill': PURPLE},
        'v2': {'x2': ax.X(b_new[1, 0]), 'y2': ax.Y(b_new[1, 1]), 'stroke': PURPLE},
        'lv2': {'x': ax.X(b_new[1, 0]) - 2, 'y': ax.Y(b_new[1, 1]) - 14, 'fill': PURPLE},
        'cs1': {'fill': YELLOW}, 'cs2': {'fill': YELLOW},
    })

    # Step 4: Word-to-word cosine jumps from 0.71 to 0.97
    sc.change(bi(f'Because axes stretch unevenly, the two word vectors swing closer and their cosine jumps from {c_old:.2f} to {c_new:.2f}.',
                 f'由于两个坐标轴缩放比例不同，两个词向量靠得更拢，余弦从 {c_old:.2f} 升至 {c_new:.2f}。'), {
        'cs1': {'fill': WHITE}, 'cs2': {'fill': WHITE},
        'u1': {'stroke': YELLOW}, 'lu1': {'fill': YELLOW},
        'u2': {'stroke': YELLOW}, 'lu2': {'fill': YELLOW},
        'cw2': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, matching word-context dot products does not uniquely fix word-to-word cosine similarity.',
                 '在这个小例子里，仅拟合词与上下文的点积，并不能唯一确定词向量之间的余弦相似度。'), {
        'u1': {'stroke': BLUE}, 'lu1': {'fill': BLUE},
        'u2': {'stroke': BLUE}, 'lu2': {'fill': BLUE},
        'cw2': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['invariance-word-angles'] = scene_invariance_word_angles().write(OUT, 'invariance-word-angles')
print(json.dumps(dims))
