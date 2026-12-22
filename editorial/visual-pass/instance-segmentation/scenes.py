import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'instance-segmentation'
import numpy as np

ns = article_ns('instance-segmentation')
truth = np.zeros((2, 10, 12), bool)
truth[0, 2:6, 2:5] = True
truth[1, 2:6, 6:9] = True
guesses = np.array([truth[0], truth[0], truth[1]])
res = ns['evaluate'](truth, [1, 1], guesses, [1, 1, 1], [0.9, 0.8, 0.7])
assert res['truePositive'] == [True, False, True] and res['matchedTruthIndices'] == [0, -1, 1]
CELL, GX, GY = 24, 14, 52


def box(mask):
    ys, xs = np.nonzero(mask)
    return GX + CELL * int(xs.min()), GY + CELL * int(ys.min()), CELL * int(xs.max() - xs.min() + 1), CELL * int(ys.max() - ys.min() + 1)


def scene():
    sc = Scene(bi('One object, one credit', '一个物体只能记一次功'), h=292)
    sc.text('h', 14, 30, bi('a tiny picture with two objects', '一张有两个物体的小图'), size=13, fill=GREY, anchor='start')
    for y in range(2, 6):
        for k in range(2):
            for x in np.nonzero(truth[k, y])[0]:
                sc.rect(f't{k}-{y}-{x}', GX + CELL * int(x), GY + CELL * y - CELL, CELL - 2, CELL - 2, fill=GREY, rx=3)
    for i, g in enumerate(guesses):
        x, y, w, h = box(g)
        off = [0, 7, 0][i]
        sc.rect(f'g{i}', x - 3 + off, y - 27 + off, w + 4, h + 4, fill='none', stroke=YELLOW, sw=3, rx=5, o=0)
    for k, n in enumerate((bi('object A', '物体甲'), bi('object B', '物体乙'))):
        x, y, w, h = box(truth[k])
        sc.text(f'n{k}', x + w / 2, 196, n, size=13)
    names = [bi('1st guess', '第 1 个猜测'), bi('2nd guess', '第 2 个猜测'), bi('3rd guess', '第 3 个猜测')]
    marks = [bi('✓ finds A', '✓ 找到甲'), bi('✗ A again', '✗ 又是甲'), bi('✓ finds B', '✓ 找到乙')]
    for i in range(3):
        sc.text(f'a{i}', 250, 66 + 40 * i, names[i], size=13, anchor='start', o=0)
        sc.text(f'm{i}', 250, 84 + 40 * i, marks[i], size=13, fill=TEAL if res['truePositive'][i] else RED, anchor='start', weight=700, o=0)
    sc.text('cnt', 200, 228, bi('correct: 0 of 0 guesses', '猜对：0 个猜测里对 0 个'), size=15, weight=700, o=0)
    sc.text('end', 200, 268, bi('Each real object can be matched only once.', '每个真实物体只能被认领一次。'),
            size=13, fill=YELLOW, o=0)

    def tint(k, color):
        return {f't{k}-{y}-{x}': {'fill': color} for y in range(2, 6) for x in np.nonzero(truth[k, y])[0]}

    def count(n):
        r = sum(res['truePositive'][:n])
        return {'o': 1, 'text': bi(f'correct: {r} of {n} guesses', f'猜对：{n} 个猜测里对 {r} 个'), 'fill': YELLOW}

    sc.change(bi('A made-up picture has two separate objects. A program must outline each one by itself.',
                 '虚构的小图里有两个分开的物体。程序要把它们一个个单独圈出来。'),
              {**tint(0, YELLOW), **tint(1, YELLOW)})
    sc.change(bi('It offers its surest outline first. That one fits object A exactly, so it counts as correct.',
                 '它先交出最有把握的圈。这个圈和物体甲完全吻合，算对。'),
              {**tint(0, TEAL), **tint(1, GREY), 'g0': {'o': 1}, 'a0': {'o': 1, 'fill': YELLOW}, 'm0': {'o': 1}, 'cnt': count(1)})
    sc.change(bi('The second outline is object A again. A is already taken, so this one counts as wrong.',
                 '第二个圈还是物体甲。甲已经被认领过了，所以这个算错。'),
              {'g0': {'stroke': TEAL}, 'g1': {'o': 1}, 'a0': {'fill': WHITE}, 'a1': {'o': 1, 'fill': YELLOW}, 'm1': {'o': 1}, 'cnt': count(2)})
    sc.change(bi('The third outline fits object B, which nobody had claimed. It counts as correct.',
                 '第三个圈套住了还没人认领的物体乙，算对。'),
              {**tint(1, TEAL), 'g1': {'stroke': RED}, 'g2': {'o': 1}, 'a1': {'fill': WHITE}, 'a2': {'o': 1, 'fill': YELLOW},
               'm2': {'o': 1}, 'cnt': count(3)})
    sc.change(bi('So drawing the same object twice does not earn twice. The spare outline lowers the result.',
                 '所以同一个物体圈两次不会得两次分，多出来的圈反而拉低成绩。'),
              {'end': {'o': 1}, 'g2': {'stroke': TEAL}, 'a2': {'fill': WHITE}, 'cnt': {'fill': WHITE}})
    return sc


print(json.dumps({'one-object-one-credit': scene().write(OUT, 'one-object-one-credit')}))
