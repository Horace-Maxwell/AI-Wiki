import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'knowledge-graph-completion'
ns = article_ns('knowledge-graph-completion')
train = {('a', 'r', 'b'), ('b', 'r', 'd'), ('a', 'r', 'c'), ('c', 'r', 'e'), ('x', 'r', 'd')}
score = ns['scores'](train, 'a', 'r', list('abcdex'))
assert score == ns['demo']()['scores']
into = {n: sum(t == n for _, _, t in train) for n in 'abcdex'}
assert abs(score['d'] - (1 + 0.1 * into['d'])) < 1e-9 and abs(score['e'] - (1 + 0.1 * into['e'])) < 1e-9
POS = {'a': (40, 100), 'b': (150, 55), 'c': (150, 145), 'd': (260, 55), 'e': (260, 145), 'x': (360, 55)}
rank = sorted('bcde', key=lambda n: (-score[n], n != 'd'))
assert rank[:2] == ['d', 'e']


def scene():
    sc = Scene(bi('Guessing a link that is not written down', '猜一条没有写下来的连线'), h=330)

    def edge(i, h, t, stroke, **a):
        (x1, y1), (x2, y2) = POS[h], POS[t]
        dx, dy = x2 - x1, y2 - y1
        n = (dx * dx + dy * dy) ** 0.5
        sc.arrow(i, x1 + 18 * dx / n, y1 + 18 * dy / n, x2 - 19 * dx / n, y2 - 19 * dy / n, stroke=stroke, **a)

    for k, (h, _, t) in enumerate(sorted(train)):
        edge(f'e-{h}{t}', h, t, GREY)
    for n, (x, y) in POS.items():
        sc.rect(f'n-{n}', x - 16, y - 16, 32, 32, rx=16, fill='#172136', stroke=BLUE, sw=1.5)
        sc.text(f't-{n}', x, y + 5, n, size=15, weight=700)
    sc.text('q', 14, 24, bi('arrow = “links to”', '箭头表示“连到”'), size=13, fill=GREY, anchor='start')
    sc.text('p-d', 260, 26, '', size=15, weight=700, o=0)
    sc.text('p-e', 260, 185, '', size=15, weight=700, o=0)
    sc.text('p-b', 150, 26, '', size=15, weight=700, o=0)
    sc.text('p-c', 150, 185, '', size=15, weight=700, o=0)
    sc.text('h', 14, 218, bi('best guesses for a new arrow from a', '从 a 出发的新连线，猜测排名'), size=13, fill=GREY, anchor='start', o=0)
    for i, n in enumerate(rank):
        y = 230 + i * 24
        sc.text(f'k{i}', 40, y + 13, n, size=15, weight=700, o=0)
        sc.rect(f'kb{i}', 60, y + 1, 220 * score[n] / score[rank[0]], 14, fill=BLUE, rx=3, o=0)
        sc.text(f'kv{i}', 66 + 220 * score[n] / score[rank[0]], y + 13, f'{score[n]:.1f}', size=13, anchor='start', o=0)

    sc.change(bi('A made-up map of known facts: each arrow says one thing links to another. Some true arrows are missing.',
                 '虚构的事实图：每个箭头表示一个东西连到另一个。有些本该有的箭头没记下。'),
              {f'e-{h}{t}': {'stroke': YELLOW} for h, _, t in train})
    s = {f'e-{h}{t}': {'stroke': GREY} for h, _, t in train}
    s.update({'n-a': {'stroke': YELLOW}, 't-a': {'fill': YELLOW}})
    sc.change(bi('Question: which other thing might “a” link to? It already links to b and c.',
                 '问题：“a”还可能连到谁？它已经连到 b 和 c。'), s)
    s = {f'e-{e}': {'stroke': YELLOW} for e in ('ab', 'bd', 'ac', 'ce')}
    s.update({'p-d': {'o': 1, 'text': '+1', 'fill': YELLOW}, 'p-e': {'o': 1, 'text': '+1', 'fill': YELLOW},
              'n-d': {'stroke': YELLOW}, 'n-e': {'stroke': YELLOW}})
    sc.change(bi('One simple clue: follow two arrows from a. That reaches d and e, so each earns 1 point.',
                 '一条简单线索：从 a 连走两步，能走到 d 和 e，两者各加 1 分。'), s)
    s = {f'e-{h}{t}': {'stroke': YELLOW if t in 'bcde' else GREY} for h, _, t in train}
    for n in 'bcde':
        s[f'p-{n}'] = {'o': 1, 'text': f'{score[n]:.1f}', 'fill': YELLOW}
    sc.change(bi('Second clue: a small bonus of 0.1 for every arrow already pointing at a thing. d has two.',
                 '第二条线索：每有一个箭头指向它，就再加 0.1 分。指向 d 的有两个。'), s)
    s = {f'e-{h}{t}': {'stroke': GREY} for h, _, t in train}
    s.update({f'p-{n}': {'fill': WHITE} for n in 'bcde'})
    s['h'] = {'o': 1}
    for i, n in enumerate(rank):
        for p in ('k', 'kb', 'kv'):
            s[f'{p}{i}'] = {'o': 1}
    s['kb0'] = {'o': 1, 'fill': YELLOW}
    s['k0'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Sort by points. d comes first and e is close behind, so these are the two likeliest new links.',
                 '按分数排队：d 第一，e 紧随其后，它们最可能是缺掉的连线。'), s)
    sc.change(bi('Completion ranks possible links from known ones. A high score is a guess, not a proven fact.',
                 '图谱补全靠已知连线给可能的连线排名。分高只是猜得靠前，不是事实。'),
              {'kb0': {'fill': BLUE}, 'k0': {'fill': WHITE}, 'n-d': {'stroke': BLUE}, 'n-e': {'stroke': BLUE},
               'n-a': {'stroke': BLUE}, 't-a': {'fill': WHITE}})
    return sc


print(json.dumps({'guess-missing-link': scene().write(OUT, 'guess-missing-link')}))
