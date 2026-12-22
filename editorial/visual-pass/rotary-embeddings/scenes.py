import json, sys, math

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
rotate = article_ns('rotary-embeddings')['rotate']


def arrow_at(p):
    """Where the article's turning rule sends the arrow (1, 0) at position p."""
    v = rotate([[1., 0.]], [p])[0]
    return float(v[0]), float(v[1])


def match(a, b):
    u, v = arrow_at(a), arrow_at(b)
    return u[0] * v[0] + u[1] * v[1]


m1, m2, m3 = match(1, 2), match(3, 4), match(0, 4)
assert abs(m1 - m2) < 1e-9 and m3 < 0 < m1

OUT = R / 'public' / 'anim' / 'rotary-embeddings'
CX, CY, RAD = 200, 126, 76


def scene():
    sc = Scene(bi('How turning arrows mark word positions', '用转动的箭头记下词的位置'), h=308)
    sc.path('ring', f'M{CX - RAD},{CY} a{RAD},{RAD} 0 1,0 {2 * RAD},0 a{RAD},{RAD} 0 1,0 {-2 * RAD},0', stroke=DIM, width=1.4)
    for n, col in (('A', BLUE), ('B', PURPLE)):
        sc.arrow(f'a-{n}', CX, CY, CX + RAD, CY, stroke=col, width=3.5)
        sc.text(f't-{n}', CX + RAD + 20, CY + (-6 if n == 'A' else 20), n, size=16, fill=col, weight=700)
    sc.text('pa', 104, 236, bi('word A: no position yet', '词 A：还没标位置'), size=13, fill=BLUE, weight=700, anchor='middle', o=0)
    sc.text('pb', 296, 236, bi('word B: no position yet', '词 B：还没标位置'), size=13, fill=PURPLE, weight=700, o=0)
    sc.text('gap', 200, 266, bi('', ''), size=14, weight=700, o=0)
    sc.text('score', 200, 294, bi('', ''), size=15, weight=700, o=0)

    def put(a, b, hi=False):
        u = {}
        for n, p, side in (('A', a, 'a'), ('B', b, 'b')):
            x, y = arrow_at(p)
            u[f'a-{n}'] = {'x2': CX + RAD * x, 'y2': CY - RAD * y}
            u[f't-{n}'] = {'x': CX + (RAD + 18) * x, 'y': CY - (RAD + 18) * y + 6}
        u['pa'] = {'o': 1, 'text': bi(f'word A: position {a}', f'词 A：第 {a} 个位置')}
        u['pb'] = {'o': 1, 'text': bi(f'word B: position {b}', f'词 B：第 {b} 个位置')}
        u['gap'] = {'o': 1, 'text': bi(f'positions apart: {b - a}', f'两个位置相隔：{b - a}'), 'fill': WHITE}
        u['score'] = {'o': 1, 'text': bi(f'match score: {match(a, b):+.2f}', f'匹配分：{match(a, b):+.2f}'),
                      'fill': YELLOW if hi else WHITE}
        return u

    start = {'a-A': {'stroke': YELLOW}, 'a-B': {'stroke': YELLOW}, 't-A': {'y': CY - 10}, 't-B': {'y': CY + 24},
             'pa': {'o': 1}, 'pb': {'o': 1}}
    sc.change(bi('Two words that start as the same arrow. How can a model know where each one stands in the sentence?',
                 '两个词起初是一样的箭头。模型怎么知道它们各在句子的哪里？'), start)
    s = put(1, 2)
    s.update({'a-A': {**s['a-A'], 'stroke': BLUE}, 'a-B': {**s['a-B'], 'stroke': PURPLE},
              'pa': {**s['pa'], 'fill': YELLOW}, 'pb': {**s['pb'], 'fill': YELLOW}})
    sc.change(bi('RoPE turns each arrow by its position: one notch per place. A is at position 1, B at position 2.',
                 'RoPE 按位置转动箭头：每往后一位多转一格。A 在第 1 位，B 在第 2 位。'), s)
    s = put(1, 2, True)
    s.update({'pa': {'fill': BLUE}, 'pb': {'fill': PURPLE}})
    sc.change(bi(f'The model compares arrows: the closer they point, the higher the match score. Here it is {m1:.2f}.',
                 f'模型比较两支箭头：指向越接近，匹配分越高。这里是 {m1:.2f}。'), s)
    sc.change(bi(f'Move both words two places later. Both arrows turn together, and the score stays {m2:.2f}.',
                 f'把两个词都往后挪两位。两支箭头一起转，匹配分还是 {m2:.2f}。'), put(3, 4, True))
    s = put(0, 4, True)
    s['gap']['fill'] = YELLOW
    sc.change(bi(f'Now wrongly reset only A to position 0. The words seem 4 apart, and the score drops to −{-m3:.2f}.',
                 f'如果错把 A 单独归到第 0 位，两个词就像隔了 4 位，匹配分掉到 −{-m3:.2f}。'), s)
    s = put(1, 2)
    s['gap']['fill'] = YELLOW
    sc.change(bi('So in this trick the score depends on the gap between words, not on where the sentence starts.',
                 '所以用这个办法，匹配分看的是两个词隔多远，而不是从哪里开始数。'), s)
    return sc


name = json.loads((Path(__file__).parent / 'placement.json').read_text())[0]['name']
print(json.dumps({name: scene().write(OUT, name)}))
