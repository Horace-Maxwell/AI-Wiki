import json, sys

sys.path.insert(0, __file__.rsplit("/", 4)[0] + "/scripts")
from animkit import *

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'representation-learning'
ns = article_ns('representation-learning')
x, y = ns['data']()
np = ns['np']


def right(keep, ask):
    w = np.eye(2)[keep]
    target = np.sign(x[:, ask])
    return round(ns['accuracy'](x, target, w, ns['probe'](x, target, w)) * len(x))


table = [[right(k, a) for a in (0, 1)] for k in (0, 1)]
assert table == [[4, 2], [2, 4]], table
CARDS = [(bi('big', '大'), bi('red', '红')), (bi('big', '大'), bi('blue', '蓝')),
         (bi('small', '小'), bi('red', '红')), (bi('small', '小'), bi('blue', '蓝'))]
X = [16, 110, 204, 298]


def scene():
    sc = Scene(bi('What you keep decides what you can answer', '留下什么，决定能答什么'), h=300)
    for i, (s, c) in enumerate(CARDS):
        sc.rect(f'c{i}', X[i], 18, 86, 60, fill='#172136', stroke=DIM, sw=1.6, rx=9, o=0)
        sc.text(f's{i}', X[i] + 43, 42, s, size=14, weight=700, o=0)
        sc.text(f'k{i}', X[i] + 43, 66, c, size=14, weight=700, o=0)
    sc.text('h-a', 214, 122, bi('“big or small?”', '“大还是小？”'), size=13, fill=GREY, weight=700, o=0)
    sc.text('h-b', 330, 122, bi('“red or blue?”', '“红还是蓝？”'), size=13, fill=GREY, weight=700, o=0)
    for r, (y_, name) in enumerate(((136, bi('keep only size', '只留大小')), (188, bi('keep only colour', '只留颜色')))):
        sc.rect(f'r{r}', 14, y_, 372, 42, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
        sc.text(f'r{r}-n', 26, y_ + 26, name, size=13, fill=GREY, anchor='start', o=0)
        for a, cx in enumerate((214, 330)):
            sc.text(f'v{r}{a}', cx, y_ + 27, bi(f'{table[r][a]} of 4 right', f'4 个对 {table[r][a]} 个'), size=14, weight=700, o=0)

    on = lambda *k: {i: {'o': 1} for i in k}

    def cards(size=True, colour=True, c=DIM):
        out = {}
        for i in range(4):
            out[f'c{i}'] = {'o': 1, 'stroke': c}
            out[f's{i}'] = {'o': 1 if size else 0.2, 'fill': c if size and c != DIM else WHITE}
            out[f'k{i}'] = {'o': 1 if colour else 0.2, 'fill': c if colour and c != DIM else WHITE}
        return out

    val = lambda r, a, c=YELLOW: {f'v{r}{a}': {'o': 1, 'fill': c}}
    sc.change(bi('Four made-up toys, each with a size and a colour. A computer is allowed to remember only one of the two.',
                 '四个虚构的玩具，各有大小和颜色。电脑只准记住其中一样。'), cards(c=YELLOW))
    sc.change(bi('Keep only the size. “Big or small?” is then easy: all 4 toys right.',
                 '只记大小。问“大还是小？”很容易：4 个全对。'),
              {**cards(colour=False), 'r0': {'o': 1, 'stroke': YELLOW}, 'r0-n': {'o': 1}, **on('h-a'), **val(0, 0)})
    sc.change(bi('But ask “red or blue?” and the colour is gone. The best it can do gets only 2 right.',
                 '可要是问“红还是蓝？”，颜色已经丢了，最好也只能对 2 个。'),
              {**on('h-b'), **val(0, 0, WHITE), **val(0, 1), 'r0': {'stroke': YELLOW}})
    sc.change(bi('Keep only the colour instead, and the results swap: colour questions work, size questions fail.',
                 '改成只记颜色，结果就反过来：颜色的问题答得对，大小的问题答不好。'),
              {**cards(size=False), 'r0': {'stroke': DIM}, 'v01': {'fill': WHITE}, 'r1': {'o': 1, 'stroke': YELLOW}, 'r1-n': {'o': 1},
               **val(1, 0), **val(1, 1)})
    sc.change(bi('A representation is what a computer keeps about a thing. Whether it is good depends on the question.',
                 '电脑对一样东西记下的内容，叫作它的“表示”。好不好，要看问的是什么。'),
              {**cards(), **val(1, 0, WHITE), **val(1, 1, WHITE), 'r1': {'stroke': TEAL}, 'r0': {'stroke': TEAL}})
    return sc


print(json.dumps({'keep-one-thing': scene().write(OUT, 'keep-one-thing')}))
