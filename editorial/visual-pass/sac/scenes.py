import json, sys
sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *
import numpy as np
import math

R = Path(__file__).resolve().parents[3]
sample = article_ns('sac')['sample']
ALPHA = 0.1                                   # the article's fixed temperature
Z, W = np.polynomial.hermite.hermgauss(120)
Z, W = Z * math.sqrt(2), W / math.sqrt(math.pi)


def measure(sigma):
    """One move at position 0: points are 1 - a*a; variety is minus the average log density."""
    actor = [0.0, 0.0, 0.0, math.log(sigma)]
    out = [sample(actor, 0.0, float(e)) for e in Z]
    points = float(sum(w * (1 - a * a) for w, (a, _, _) in zip(W, out)))
    variety = float(-sum(w * lp for w, (_, lp, _) in zip(W, out)))
    return points, ALPHA * variety, points + ALPHA * variety


SIGMA = [0.05, 1.0, 0.35]
M = [measure(s) for s in SIGMA]
assert M[2][2] > M[0][2] > M[1][2] and M[0][1] < 0 < M[1][1]
# where 21 equally likely moves land
QZ = [-1.98, -1.47, -1.18, -0.96, -0.76, -0.59, -0.43, -0.3, -0.18, -0.06, 0.06, 0.18, 0.3, 0.43, 0.59, 0.76, 0.96, 1.18, 1.47, 1.98]

OUT = R / 'public' / 'anim' / 'sac'
CX, HALF, BASE, TOP = 200, 160, 128, 48


def X(a):
    return CX + HALF * a


def scene():
    sc = Scene(bi('Why stay a little unpredictable?', '为什么要保留一点随机？'), h=300)
    sc.text('hill-t', 200, 24, bi('points for each move (best in the middle)', '每种动作能得几分（中间最高）'), size=13, fill=GREY, o=0)
    pts = [(X(a), BASE - (BASE - TOP) * (1 - a * a)) for a in np.linspace(-1, 1, 41)]
    sc.polyline('hill', pts, color=BLUE, sw=2.5, o=0)
    sc.line('axis', X(-1), BASE, X(1), BASE, color=GREY, sw=1.3, o=0)
    sc.text('left', X(-1), BASE + 36, bi('hard left', '左打到底'), size=13, fill=GREY, anchor='start', o=0)
    sc.text('right', X(1), BASE + 36, bi('hard right', '右打到底'), size=13, fill=GREY, anchor='end', o=0)
    for i, z in enumerate(QZ):
        sc.circle(f'd{i}', CX, BASE + 12, 4, fill=YELLOW, o=0)
    rows = [bi('points (average)', '平均得分'), bi('for variety', '多样性加减分'), bi('total', '总分')]
    for k, lab in enumerate(rows):
        y = 204 + k * 32
        sc.text(f'rl{k}', 196, y, lab, size=14, anchor='end', o=0)
        sc.text(f'rv{k}', 214, y, '', size=16, weight=700, anchor='start', o=0)

    def moves(sigma, col=YELLOW):
        return {f'd{i}': {'o': 1, 'cx': X(math.tanh(sigma * z)), 'fill': col} for i, z in enumerate(QZ)}

    def rows_(m, hot):
        points, var, tot = m
        texts = [f'{points:.2f}', f'{var:+.2f}', f'{tot:.2f}']
        return {**{f'rl{k}': {'o': 1, 'fill': YELLOW if k == hot else WHITE} for k in range(3)},
                **{f'rv{k}': {'o': 1, 'text': texts[k], 'fill': YELLOW if k == hot else WHITE} for k in range(3)}}

    sc.change(bi('A made-up steering task. The middle move earns the most; moves to either side earn less.',
                 '虚构的方向盘任务。打在中间得分最高，越往两边得分越低。'),
              {'hill-t': {'o': 1, 'fill': YELLOW}, 'hill': {'o': 1, 'stroke': YELLOW}, 'axis': {'o': 1}, 'left': {'o': 1}, 'right': {'o': 1}})
    sc.change(bi('Each dot is a move the program might make. Almost always the middle: many points, but no variety.',
                 '每个点是程序可能做的一个动作。几乎总打中间：得分高，但毫无变化。'),
              {'hill-t': {'fill': GREY}, 'hill': {'stroke': BLUE}, **moves(SIGMA[0]), **rows_(M[0], 1)})
    sc.change(bi('Very wild moves: variety earns a bonus, but the points drop so much that the total is worse.',
                 '动作很乱：多样性有加分，可是得分掉得太多，总分更差。'),
              {**moves(SIGMA[1]), **rows_(M[1], 0)})
    sc.change(bi('A little spread: most moves stay near the middle, and the total is the highest of the three.',
                 '稍微散开一点：大多数动作仍靠近中间，总分是三种里最高的。'),
              {**moves(SIGMA[2]), **rows_(M[2], 2)})
    sc.change(bi('SAC scores itself this way: points plus a little for variety, so it keeps some choices open.',
                 'SAC 就这样给自己打分：得分之外再算一点多样性，于是会保留一些选择。'),
              {**moves(SIGMA[2], TEAL), **rows_(M[2], -1), 'rv2': {'fill': TEAL}})
    return sc


print(json.dumps({'tanh-jacobian-squash': scene().write(OUT, 'tanh-jacobian-squash')}))
