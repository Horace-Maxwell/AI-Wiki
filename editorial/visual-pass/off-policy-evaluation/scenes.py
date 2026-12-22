import json, sys

sys.path.insert(0, __file__.rsplit("/", 4)[0] + "/scripts")
from animkit import *

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'off-policy-evaluation'
ns = article_ns('off-policy-evaluation')
g = ns['GAMMA']
new = ns['TARGET']
old = [[.7, .3], [.95, .05]]
share = lambda p: [p[0][0], p[0][1] * p[1][0], p[0][1] * p[1][1]]
points = [.4, -.05 + g * 1, -.05 + g * -2]
seen = [round(200 * s) for s in share(old)]
again = [round(200 * s) for s in share(new)]
weight = [n / o for n, o in zip(share(new), share(old))]
assert seen == [140, 57, 3] and again == [40, 48, 112]
avg = lambda c: sum(n * p for n, p in zip(c, points)) / sum(c)
v_old, v_new = avg(seen), avg(again)
assert abs(v_new - ns['exact_value']()) < 1e-9 and abs(v_old - ns['exact_value'](old)) < 1e-9
m = lambda v: f'{v:.2f}'.replace('-', '−')
CX = [150, 246, 344]


def scene():
    sc = Scene(bi('Judge a new habit from old records', '用旧记录评判新做法'), h=290)
    for i, t in enumerate((bi('leave early', '提早离开'), bi('stay, win', '留下，赢'), bi('stay, lose', '留下，输'))):
        sc.text(f'h{i}', CX[i], 28, t, size=13, fill=GREY, weight=700, o=0)
    rows = [('p', 66, bi('points', '得分'), [m(p) for p in points]),
            ('s', 114, bi('old records', '旧记录次数'), [str(v) for v in seen]),
            ('w', 162, bi('count each as', '每次算作'), [f'× {w:.2f}' for w in weight]),
            ('a', 210, bi('new count', '换算后次数'), [str(v) for v in again])]
    for k, y, name, vals in rows:
        sc.text(f'{k}-n', 12, y, name, size=13, fill=GREY, anchor='start', o=0)
        for i, v in enumerate(vals):
            sc.text(f'{k}{i}', CX[i], y, v, size=16, weight=700, o=0)
    sc.rect('res', 30, 236, 340, 40, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('res-t', 200, 262, ' ', size=14, weight=700, o=0)

    def row(k, c=YELLOW):
        return {f'{k}-n': {'o': 1}, **{f'{k}{i}': {'o': 1, 'fill': c} for i in range(3)}}

    white = lambda *ks: {f'{k}{i}': {'fill': WHITE} for k in ks for i in range(3)}
    say = lambda t, c=YELLOW: {'res': {'o': 1, 'stroke': c}, 'res-t': {'o': 1, 'text': t, 'fill': c}}
    sc.change(bi('A made-up game. After going in you may leave early, or stay and then win or lose. Each end gives points.',
                 '一个虚构的游戏：进场后可以提早离开，也可以留下然后赢或输。每种结局都有得分。'),
              {**{f'h{i}': {'o': 1} for i in range(3)}, **row('p')})
    sc.change(bi(f'Records of 200 old visits: the old habit mostly left early. Its average score was {m(v_old)}.',
                 f'200 次旧记录：老做法多半提早离开。它的平均得分是 {m(v_old)}。'),
              {**white('p'), **row('s'), **say(bi(f'old habit, average: {m(v_old)}', f'老做法平均：{m(v_old)}'))})
    sc.change(bi('A new habit stays far more often. We know both habits’ odds, so each old visit can count for more or less.',
                 '新做法更常留下。两种做法各自的几率都知道，所以旧记录可以多算或少算。'),
              {**white('s'), **row('w'), 'res': {'stroke': DIM}, 'res-t': {'fill': WHITE}})
    sc.change(bi(f'The 3 rare losing visits now count as {again[2]}. The many early exits count as only {again[0]}.',
                 f'很少见的 3 次输，现在算成 {again[2]} 次；很多的提早离开，只算 {again[0]} 次。'),
              {**white('w'), **row('a'), 's2': {'fill': YELLOW}, 's0': {'fill': YELLOW}})
    sc.change(bi(f'Average again with the new counts: {m(v_new)}. The new habit is worse, and we never had to try it.',
                 f'按换算后的次数再算平均：{m(v_new)}。新做法更差，而我们根本没去试它。'),
              {**white('a', 's'), **say(bi(f'new habit, average: {m(v_new)}', f'新做法平均：{m(v_new)}'))})
    sc.change(bi('Here the counts are ideal. In a real small log, those rare visits may be missing, and the answer goes wrong.',
                 '这里的次数是理想情况。真实的小记录里，那几次稀有情况可能一次都没有，答案就错了。'),
              {'s2': {'fill': RED}, 'a2': {'fill': RED}, 'res': {'stroke': TEAL}, 'res-t': {'fill': TEAL}})
    return sc


print(json.dumps({'old-records-recounted': scene().write(OUT, 'old-records-recounted')}))
