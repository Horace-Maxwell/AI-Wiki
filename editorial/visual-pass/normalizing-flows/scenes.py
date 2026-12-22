import json, sys

sys.path.insert(0, __file__.rsplit("/", 4)[0] + "/scripts")
from animkit import *

import math

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'normalizing-flows'
ns = article_ns('normalizing-flows')
cdf = lambda v: (1 + math.erf(v / math.sqrt(2))) / 2
P = [cdf(k + 1) - cdf(k) for k in range(-2, 2)]     # shares of a bell curve in 4 slices of width 1
MID, U, BASE, K = 200, 44, 224, 230


def bars(width, height, color):
    return {f'b{i}': {'o': 1, 'x': MID + (i - 2) * U * width, 'width': U * width, 'y': BASE - p * height * K,
                      'height': p * height * K, 'fill': color} for i, p in enumerate(P)}


def scene():
    sc = Scene(bi('Stretch it wider and it must get lower', '拉宽了，就必须变矮'), h=300)
    sc.line('base', 12, BASE, 388, BASE, stroke=GREY, width=1.3, o=0)
    for i, p in enumerate(P):
        sc.rect(f'b{i}', MID, BASE, 1, 1, fill=BLUE, stroke=BG, sw=2, rx=2, o=0)
    for k in (-4, -2, 0, 2, 4):
        sc.text(f'x{k}', MID + k * U, BASE + 20, str(k).replace('-', '−'), size=13, fill=GREY, o=0)
    sc.rect('tot', 90, 16, 220, 40, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('tot-t', 200, 42, bi('total area', '总面积'), size=15, weight=700, o=0)
    sc.text('note', 200, 282, bi('height × width = share of the readings', '高 × 宽 = 落在这里的比例'), size=13, fill=GREY, o=0)
    total = sum(P)
    t = lambda v: bi(f'total area: {v}', f'总面积：{v}')
    sc.change(bi('Made-up sensor readings, 95% of them between −2 and 2. The area of each block is its share of them.',
                 '虚构的传感器读数，95% 在 −2 到 2 之间。每块的面积就是它占的比例。'),
              {**bars(1, 1, YELLOW), 'base': {'o': 1}, **{f'x{k}': {'o': 1} for k in (-4, -2, 0, 2, 4)},
               'note': {'o': 1}, 'tot': {'o': 1}, 'tot-t': {'o': 1, 'text': t('0.95')}})
    assert f'{total:.2f}' == '0.95'
    sc.change(bi('Now double every reading. The blocks spread out to twice the width. If they keep their height, area doubles.',
                 '把每个读数乘以 2，各块就宽了一倍。要是高度不变，面积就翻倍了。'),
              {**bars(2, 1, RED), 'tot': {'stroke': YELLOW}, 'tot-t': {'fill': YELLOW, 'text': t(f'{2 * total:.2f}')}})
    sc.change(bi('But no new readings appeared, so the area cannot grow. Every block must be half as tall.',
                 '可是读数一个也没多，面积不能变大。所以每块必须矮一半。'),
              {**bars(2, .5, YELLOW), 'tot-t': {'fill': YELLOW, 'text': t(f'{total:.2f}')}})
    sc.change(bi('Squeeze to half the width instead, and every block must grow twice as tall. The area stays put again.',
                 '反过来压到一半宽，每块就要高一倍。面积还是不变。'),
              {**bars(.5, 2, YELLOW)})
    sc.change(bi('A normalizing flow chains changes like these that can be undone, and corrects the height after each one.',
                 '“归一化流”就是把这类能倒回去的变换接成一串，每一步都把高度改对。'),
              {**bars(1, 1, TEAL), 'tot': {'stroke': TEAL}, 'tot-t': {'fill': TEAL}})
    return sc


print(json.dumps({'wider-means-lower': scene().write(OUT, 'wider-means-lower')}))
