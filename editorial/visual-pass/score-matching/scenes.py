import json, sys
sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *
import numpy as np

R = Path(__file__).resolve().parents[3]
ns = article_ns('score-matching')
means, weights, var = ns['MEANS'], ns['WEIGHTS'], ns['DATA_VAR']


def height(x):
    return float(sum(w * np.exp(-(x - m) ** 2 / (2 * var)) / np.sqrt(2 * np.pi * var) for w, m in zip(weights, means)))


XA, XB = -2.0, -1.5
ha, hb = height(XA), height(XB)
ratio = hb / ha
TIMES = 2

OUT = R / 'public' / 'anim' / 'score-matching'
BASE, U = 226, 165
ARROWS = [-2.2, -1.6, -0.5, 0.4, 1.8]


def X(x):
    return 200 + 66 * x


def curve(k):
    return 'M ' + ' L '.join(f'{X(x):.1f} {BASE - U * k * height(x):.1f}' for x in np.linspace(-2.8, 2.8, 90))


def scene():
    sc = Scene(bi('Arrows that point toward likely data', '指向“数据多的地方”的箭头'), h=304)
    sc.line('base', X(-2.9), BASE, X(2.9), BASE, color=GREY, sw=1.3, o=0)
    sc.path('curve', curve(1), stroke=BLUE, width=2.8, o=0)
    sc.line('a', X(XA), BASE, X(XA), BASE - U * ha, color=YELLOW, sw=7, o=0)
    sc.line('b', X(XB), BASE, X(XB), BASE - U * hb, color=YELLOW, sw=7, o=0)
    sc.text('h', 200, 24, '', size=15, fill=YELLOW, weight=700, o=0)
    sc.text('h2', 200, 48, '', size=14, o=0)
    for i, x in enumerate(ARROWS):
        e = 1e-5
        d = (np.log(height(x + e)) - np.log(height(x - e))) / (2 * e)
        sign = 1 if d > 0 else -1
        sc.arrow(f'ar{i}', X(x) - sign * 17, BASE + 26, X(x) + sign * 17, BASE + 26, color=PURPLE, sw=3.5, o=0)
    sc.circle('ball', X(-0.5), BASE - U * height(-0.5), 9, fill=WHITE, o=0)
    sc.text('foot', 200, 286, '', size=14, fill=GREY, o=0)

    sc.change(bi('Made-up data: the curve is high where many data points sit. It has two hills.',
                 '虚构的数据：曲线高的地方，数据点多。这里有两座小山。'),
              {'base': {'o': 1}, 'curve': {'o': 1, 'stroke': YELLOW}, 'foot': {'o': 1, 'text': bi('position of a data point', '数据点的位置')}})
    sc.change(bi(f'Compare two nearby spots. The right bar is {ratio:.1f} times as tall as the left one.',
                 f'比较两个相邻的位置：右边这根是左边的 {ratio:.1f} 倍高。'),
              {'curve': {'stroke': BLUE}, 'a': {'o': 1, 'stroke': YELLOW}, 'b': {'o': 1, 'stroke': YELLOW},
               'h': {'o': 1, 'text': bi(f'right ÷ left = {ratio:.1f}', f'右 ÷ 左 = {ratio:.1f}')},
               'h2': {'o': 1, 'text': bi(f'heights {ha:.2f} and {hb:.2f}', f'高度 {ha:.2f} 和 {hb:.2f}')}})
    sc.change(bi(f'Make the whole curve {TIMES} times taller. Both bars grow, but the right one is still {ratio:.1f} times the left.',
                 f'把整条曲线拉高到 {TIMES} 倍。两根都变高了，右边仍是左边的 {ratio:.1f} 倍。'),
              {'curve': {'d': curve(TIMES), 'stroke': YELLOW}, 'a': {'y2': BASE - U * ha * TIMES}, 'b': {'y2': BASE - U * hb * TIMES},
               'h2': {'text': bi(f'heights {TIMES * ha:.2f} and {TIMES * hb:.2f}', f'高度 {TIMES * ha:.2f} 和 {TIMES * hb:.2f}')}})
    sc.change(bi('So an arrow built from these comparisons ignores the overall scale. It points where the curve rises.',
                 '所以靠这种比较画出的箭头，和整体放大多少无关。它指向曲线上升的方向。'),
              {'curve': {'d': curve(1), 'stroke': BLUE}, 'a': {'o': 0}, 'b': {'o': 0}, 'h': {'text': bi('the “score” at each spot', '每个位置的“分数箭头”')},
               'h2': {'o': 0}, 'ball': {'o': 1, 'fill': WHITE}, 'foot': {'text': bi('arrows point uphill', '箭头指向上坡')},
               **{f'ar{i}': {'o': 1, 'stroke': YELLOW} for i in range(len(ARROWS))}})
    sc.change(bi('Follow the arrows from a spot between the hills, and you walk up to where data is common.',
                 '从两山之间出发，顺着箭头走，就能走到数据多的地方。'),
              {'ball': {'cx': X(means[0]), 'cy': BASE - U * height(means[0]), 'fill': YELLOW}, **{f'ar{i}': {'stroke': PURPLE} for i in range(len(ARROWS))}})
    sc.change(bi('Score matching learns these arrows from examples, without ever working out the total size of the curve.',
                 '分数匹配就是从样本里学会这些箭头，根本不用算曲线的总面积。'),
              {'ball': {'fill': WHITE}, 'h': {'text': bi('no total needed', '不需要总面积'), 'fill': TEAL}})
    return sc


print(json.dumps({'boundary-term-trap': scene().write(OUT, 'boundary-term-trap')}))
