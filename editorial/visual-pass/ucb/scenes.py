import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
CARD = '#172136'
ns = article_ns('ucb')
agent, env = ns['UCB1'](3), ns['Bernoulli']([.25, .45, .7], 0)
snap = {}
for n in range(800):
    a = agent.select()
    agent.observe(a, env.pull(a))
    if n + 1 in (3, 12, 800):
        snap[n + 1] = (list(agent.counts), list(agent.values), agent.scores())
c3, c12, c800 = (snap[k] for k in (3, 12, 800))
assert c3[0] == [1, 1, 1] and c12[2][0] == max(c12[2]) and c12[1][0] == 0 and c12[0][0] < min(c12[0][1:]) and c800[0][2] > 600
OUT = R / 'public' / 'anim' / 'ucb'
BASE, U = 232, 60

sc = Scene(bi('Why go back to an unlucky stall?', '没吃到好饭的摊位，为何还去'), h=318)
sc.line('base', 30, BASE, 370, BASE, stroke=DIM, sw=1.4, o=0)
for k in range(3):
    x = 68 + k * 112
    sc.rect(f'm{k}', x, BASE - 1, 40, 1, fill=BLUE, stroke=None, rx=3, o=0)
    sc.rect(f'u{k}', x, BASE - 2, 40, 1, fill=TEAL, stroke=None, rx=3, o=0)
    sc.text(f's{k}', x + 20, BASE - 8, '', size=14, weight=700, o=0)
    sc.text(f'n{k}', x + 20, 251, bi(f'stall {k + 1}', f'摊位 {k + 1}'), size=14, weight=700, o=0)
    sc.text(f'c{k}', x + 20, 271, '', size=13, fill=GREY, o=0)
sc.rect('k0', 30, 22, 12, 12, fill=BLUE, stroke=None, rx=2, o=0)
sc.text('kt0', 48, 33, bi('share of good meals so far', '到目前好饭的比例'), size=13, anchor='start', o=0)
sc.rect('k1', 30, 42, 12, 12, fill=TEAL, stroke=None, rx=2, o=0)
sc.text('kt1', 48, 53, bi('bonus for “not tried much”', '“还没怎么试”的加分'), size=13, anchor='start', o=0)
sc.text('end', 200, 304, '', size=13, fill=YELLOW, weight=700, o=0)


def state(snapshot, pick=None):
    counts, values, scores = snapshot
    d = {}
    for k in range(3):
        m, t = U * values[k], U * (scores[k] - values[k])
        d[f'm{k}'] = {'o': 1, 'y': BASE - max(m, 1), 'height': max(m, 1)}
        d[f'u{k}'] = {'o': 1, 'y': BASE - m - t, 'height': t, 'fill': TEAL}
        d[f's{k}'] = {'o': 1, 'y': BASE - m - t - 8, 'text': f'{scores[k]:.2f}', 'fill': YELLOW if k == pick else WHITE}
        d[f'c{k}'] = {'o': 1, 'text': bi(f'visits: {counts[k]}', f'去过 {counts[k]} 次')}
    return d


on = lambda *i: {x: {'o': 1} for x in i}
sc.change(bi('Three food stalls, made up. Each serves a good meal with a chance you are not told. Where to eat?',
             '虚构的三个小吃摊，各有一定机会做出好饭，但没人告诉你是多少。去哪家？'),
          {**on('base', 'n0', 'n1', 'n2'), **{f'n{k}': {'o': 1, 'fill': YELLOW} for k in range(3)}})
sc.change(bi('Try each once. Then rank by two things added: how good it has been, plus a bonus for being little tried.',
             '先各去一次。之后按两项之和排名：以往表现，加上“试得少”的加分。'),
          {**{f'n{k}': {'fill': WHITE} for k in range(3)}, **on('k0', 'k1', 'kt0', 'kt1'), **state(c3, 1)})
sc.change(bi('Later, stall 1 has had no good meal but few visits. Its bonus is big enough to put it on top again.',
             '后来，摊位 1 一顿好饭都没有，但去得少。加分够大，它又排到了第一。'), state(c12, 0))
sc.change(bi(f'After {800} visits, stall 3 has had most of them. Its good record now speaks for itself.',
             f'去过 {800} 次后，大部分都去了摊位 3。它靠实打实的成绩胜出。'), state(c800, 2))
sc.change(bi('The bonus shrinks each time a stall is tried, but the others are still checked now and then.',
             '每多去一次，这家的加分就缩小；其他摊位偶尔仍会再去看看。'),
          {**{f's{k}': {'fill': WHITE} for k in range(3)}, 'u0': {'fill': YELLOW},
           'end': {'o': 1, 'text': bi('try what is good, and what is still unknown', '好的要去，没摸清的也要试')}})
print(json.dumps({'bonus-for-the-little-tried': sc.write(OUT, 'bonus-for-the-little-tried')}))
