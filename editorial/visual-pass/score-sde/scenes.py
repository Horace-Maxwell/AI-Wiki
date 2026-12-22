import json, sys
sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *
import numpy as np

R = Path(__file__).resolve().parents[3]
ns = article_ns('score-sde')
marginal, exact_flow, flow = ns['marginal'], ns['exact_flow'], ns['flow']
END, MU, VAR = ns['END'], ns['MU'], ns['VAR']
QZ = np.array([-1.73, -1.15, -.81, -.55, -.32, -.1, .1, .32, .55, .81, 1.15, 1.73])
m_end, v_end = marginal(END)
start = m_end + np.sqrt(v_end) * QZ
half = exact_flow(start, 0.3)
done = exact_flow(start, 0.0)
crushed = flow(start, steps=128, kind='sde')[0]
assert np.var(crushed) < .02 < np.var(done)

OUT = R / 'public' / 'anim' / 'score-sde'
BASE, DOTS = 170, 206


def X(x):
    return 180 + 62 * x


def bell(mean, var):
    return 'M ' + ' L '.join(f'{X(x):.1f} {BASE - 150 * np.exp(-(x - mean) ** 2 / (2 * var)) / np.sqrt(2 * np.pi * var):.1f}'
                             for x in np.linspace(-2.7, 2.9, 90))


def scene():
    sc = Scene(bi('Turning noise back into data, step by step', '一步步把噪声变回数据'), h=300)
    sc.text('h', 200, 24, '', size=15, weight=700, o=0)
    sc.path('goal', bell(MU, VAR), stroke=TEAL, width=2.5, dash='6 5', o=0)
    sc.text('goal-t', 388, 58, bi('dashed: real data', '虚线：真实数据'), size=13, fill=TEAL, anchor='end', o=0)
    sc.path('now', bell(m_end, v_end), stroke=BLUE, width=3, o=0)
    sc.line('axis', 14, DOTS + 18, 386, DOTS + 18, color=GREY, sw=1.2, o=0)
    for i, x in enumerate(start):
        sc.circle(f'd{i}', X(x), DOTS - 6 * (i % 2), 5.5, fill=BLUE, o=0)
    sc.text('f', 200, 262, '', size=14, o=0)
    sc.text('g', 200, 286, '', size=14, fill=GREY, o=0)

    def dots(pos, col):
        return {f'd{i}': {'o': 1, 'cx': X(x), 'fill': col} for i, x in enumerate(pos)}

    def now(t, col):
        m, v = marginal(t)
        return {'o': 1, 'd': bell(m, v), 'stroke': col}

    sc.change(bi('A made-up example. We start from pure noise: dots scattered widely, far from the shape of the real data.',
                 '虚构例子：从纯噪声出发。圆点散得很开，和真实数据的形状对不上。'),
              {'h': {'o': 1, 'text': bi('start: noise', '起点：噪声')}, 'goal': {'o': 1}, 'goal-t': {'o': 1}, 'now': now(END, YELLOW),
               'axis': {'o': 1}, **dots(start, YELLOW)})
    sc.change(bi('Each dot takes a small push toward where data is more likely. Most of the way back, they have begun to gather.',
                 '每个点都朝“数据更可能出现处”被轻推。走了大部分路后，它们开始聚拢。'),
              {'h': {'text': bi('most of the way back', '退回大半')}, 'now': now(0.3, YELLOW), **dots(half, YELLOW)})
    sc.change(bi('At the end the dots have the same spread as the real data. No random shaking was used.',
                 '走到终点，圆点的分布和真实数据一致。全程没有加任何随机抖动。'),
              {'h': {'text': bi('end: data again', '终点：又成了数据')}, 'now': now(0.0, YELLOW), **dots(done, YELLOW)})
    sc.change(bi('A second way adds random shakes and pushes twice as hard. Remove the shakes but keep that push?',
                 '另一种走法：一边随机抖动，一边用两倍的力推。如果去掉抖动、却保留两倍的力呢？'),
              {'h': {'text': bi('start again, push twice as hard', '重新出发，用两倍的力'), 'fill': YELLOW}, 'now': now(END, BLUE), **dots(start, YELLOW),
               'f': {'o': 1, 'text': bi('double push, no shaking', '两倍推力，没有抖动')}})
    sc.change(bi('Then the dots are crushed into a tiny clump, much narrower than the real data.',
                 '结果圆点被挤成一小团，比真实数据窄得多。'),
              {'h': {'text': bi('wrong: crushed together', '错了：挤成一团'), 'fill': RED}, 'now': {'o': 0}, **dots(crushed, RED), 'f': {'fill': YELLOW}})
    sc.change(bi('In this example the two go together: shake and push hard, or do not shake and push half as hard.',
                 '这个例子说明两者要配套：要么抖动加大力推，要么不抖动、只用一半的力。'),
              {'h': {'text': bi('no shaking → half the push', '不抖动 → 力减半'), 'fill': TEAL}, 'now': now(0.0, BLUE), **dots(done, TEAL),
               'f': {'fill': WHITE, 'text': bi('half push, no shaking', '一半推力，没有抖动')}})
    return sc


print(json.dumps({'half-score-variance-collapse': scene().write(OUT, 'half-score-variance-collapse')}))
