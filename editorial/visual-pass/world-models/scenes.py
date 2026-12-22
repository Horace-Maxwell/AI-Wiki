import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
import numpy as np

OUT = R / 'public' / 'anim' / 'world-models'
ns = article_ns('world-models')
res = ns['experiment'](0)
one, two = res['variants']
training = ns['collect'](0, 256)
rng = np.random.default_rng(2000)
xs, vs = rng.uniform(-1, 1, 32), rng.uniform(-.5, .5, 32)
initial = np.column_stack((xs - vs, xs))
k = int(np.argmax(np.abs(xs)))


def path(row):
    model = None if row is None else ns['fit'](training, row['dimension'])
    s = initial[k].copy()
    out = [float(s[1])]
    for _ in range(20):
        if row is None:
            a = 0.0
        else:
            w = np.array(row['weights'])
            a = np.tanh(ns['encode'](model, ns['history'](s)) @ w[:-1] + w[-1])
        s = ns['real_step'](s, a)[0]
        out.append(float(s[1]))
    return out


none, p2, p1 = path(None), path(two), path(one)
assert f'{two["zero_action_real_mean"]:.1f}' == '-21.5' and f'{two["evaluation_real_mean"]:.2f}' == '-0.31'
assert f'{one["evaluation_real_mean"]:.2f}' == '-3.58'
lo, hi = min(none + p1 + p2 + [0]), max(none + p1 + p2 + [0])
Y = lambda v: round(64 + 160 * (hi - v) / (hi - lo), 2)
pts = lambda p: [(24 + 352 * i / 20, Y(v)) for i, v in enumerate(p)]


def scene():
    sc = Scene(bi('Practise in the model’s own pretend world', '先在模型自己想象的世界里练'), h=330)
    sc.text('h', 14, 22, bi('A cart should stop on the dashed middle line', '小车应该停在中间那条虚线上'), size=13, anchor='start')
    sc.text('ax', 14, 44, bi('up and down: where the cart is', '上下：小车的位置'), size=13, fill=GREY, anchor='start')
    sc.text('ax2', 386, 44, bi('time →', '时间 →'), size=13, fill=GREY, anchor='end')
    sc.line('mid', 24, Y(0), 376, Y(0), stroke=GREY, width=1.5, dash='6 5')
    sc.circle('cart', 24, Y(none[0]), 7, fill=BLUE)
    sc.polyline('l-none', pts(none), stroke=GREY, width=2.5, o=0)
    sc.polyline('l-two', pts(p2), stroke=TEAL, width=3, o=0)
    sc.polyline('l-one', pts(p1), stroke=RED, width=3, o=0)
    sc.text('learn', 200, 248, bi('pretend world = a learned guess of what happens', '想象的世界 = 学出来的“接下来会怎样”'),
            size=13, weight=700, o=0)
    sc.text('s0', 14, 272, bi(f'grey, no pushing: average score {two["zero_action_real_mean"]:.1f}', f'灰线，不推：平均分 {two["zero_action_real_mean"]:.1f}'),
            size=13, fill=GREY, anchor='start', o=0)
    sc.text('s2', 14, 296, bi(f'green, position and speed kept: {two["evaluation_real_mean"]:.2f}', f'绿线，记住位置和速度：{two["evaluation_real_mean"]:.2f}'),
            size=13, fill=TEAL, anchor='start', o=0)
    sc.text('s1', 14, 320, bi(f'red, only one number kept: {one["evaluation_real_mean"]:.2f}', f'红线，只记一个数：{one["evaluation_real_mean"]:.2f}'),
            size=13, fill=RED, anchor='start', o=0)

    sc.change(bi('A toy cart must get to the middle and stay. We can push it, but the learner is not told the physics.',
                 '玩具小车要开到中间停住。可以推它，但不告诉学习者任何物理规律。'),
              {'cart': {'fill': YELLOW}})
    sc.change(bi('From recorded random pushes it learns to guess what happens next. That guesser is a world model.',
                 '它从随机推车的记录里学会猜下一步会怎样。这个“猜测器”就是世界模型。'),
              {'cart': {'fill': BLUE}, 'learn': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('With no pushing, this cart drifts in only slowly. Over 32 starts the average score is poor: 0 is perfect.',
                 '不去推它，这辆车只能慢慢靠近。32 个起点的平均分很差，满分是 0。'),
              {'learn': {'fill': WHITE}, 'l-none': {'o': 1}, 's0': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Try many ways of pushing inside the model only. Then run the winner on the real cart: much better.',
                 '只在模型里试很多种推法，再把最好的用到真车上：好多了。'),
              {'s0': {'fill': GREY}, 'l-two': {'o': 1}, 's2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('A model that keeps only one number cannot hold both position and speed. On the real cart it does worse.',
                 '只记一个数的模型，装不下位置和速度两样。用到真车上就差一截。'),
              {'s2': {'fill': TEAL}, 'l-one': {'o': 1}, 's1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Practising in a learned world works if it keeps what matters. Always check on the real thing.',
                 '在学出来的世界里练习，前提是它记住了关键信息。最后一定要上真车检验。'),
              {'s1': {'fill': RED}, 'cart': {'cx': 376, 'cy': Y(p2[-1]), 'fill': TEAL}})
    return sc


print(json.dumps({'practise-in-a-pretend-world': scene().write(OUT, 'practise-in-a-pretend-world')}))
