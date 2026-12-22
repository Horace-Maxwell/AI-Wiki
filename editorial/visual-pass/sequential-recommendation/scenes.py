import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
CARD = '#172136'
ns = article_ns('sequential-recommendation')
seen = []
fit = ns['fit']
ns['fit'] = lambda train, **kw: (seen.append(train), fit(train, **kw))[1]
res = ns['demo']()
ns['fit'] = fit
train = seen[0]
C = fit(train)['counts']
a3, a4 = int(C[(1,)][3]), int(C[(1,)][4])
l3, l4, r4 = int(C[(0, 1)][3]), int(C[(0, 1)][4]), int(C[(2, 1)][4])
paths = sorted({tuple(s) for s in train}, key=lambda s: (-train.count(list(s)), s[0]))
assert len(train) == 30 and (l3, l4, r4) == (12, 0, 18) and a4 > a3 and len(paths) == 3
OUT = R / 'public' / 'anim' / 'sequential-recommendation'

sc = Scene(bi('Why the order of clicks matters', '看过的先后，为什么要紧'), h=318)
arrow = lambda s: ' → '.join(map(str, s))
for k, (x, who, hist) in enumerate([(16, bi('first reader', '读者甲'), (0, 1)), (206, bi('second reader', '读者乙'), (2, 1))]):
    sc.rect(f'u{k}', x, 22, 178, 58, fill=CARD, stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text(f'un{k}', x + 89, 43, who, size=13, fill=GREY, weight=700, o=0)
    sc.text(f'uh{k}', x + 89, 67, arrow(hist) + ' → ?', size=17, weight=700, o=0)
sc.text('pl', 200, 108, bi('past visits: articles opened, in order', '过去的访问：按顺序打开的文章'), size=13, fill=GREY, o=0)
for i, s in enumerate(paths):
    y = 118 + i * 28
    sc.rect(f'p{i}', 80, y, 240, 24, fill=CARD, stroke=DIM, sw=1.1, rx=6, o=0)
    sc.text(f'pt{i}', 96, y + 17, arrow(s), size=14, anchor='start', o=0)
    sc.text(f'pn{i}', 306, y + 17, bi(f'{train.count(list(s))} visits', f'{train.count(list(s))} 次'), size=13, fill=GREY, anchor='end', o=0)
for k, x in enumerate((16, 206)):
    sc.rect(f'c{k}', x, 212, 178, 96, fill=CARD, stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text(f'ch{k}', x + 89, 234, bi('after 1 came', '看完 1 之后'), size=13, fill=GREY, weight=700, o=0)
    for j, (n, v) in enumerate([(3, a3), (4, a4)]):
        sc.text(f'cl{k}{j}', x + 10, 262 + j * 28, bi(f'article {n}: {v}', f'文章 {n}：{v} 次'), size=13, anchor='start', o=0)
        sc.rect(f'cb{k}{j}', x + 104, 250 + j * 28, v * 3.4, 15, fill=BLUE, stroke=None, rx=3, o=0)

on = lambda *i: {x: {'o': 1} for x in i}
sc.change(bi('Two readers have both just opened article 1. Which article will each one open next?',
             '两位读者都刚打开了文章 1。他们各自下一篇会打开哪一篇？'),
          {**on('u0', 'u1', 'un0', 'un1'), 'uh0': {'o': 1, 'fill': YELLOW}, 'uh1': {'o': 1, 'fill': YELLOW}})
s = on('pl', *[f'{k}{i}' for k in ('p', 'pt', 'pn') for i in range(3)])
s.update({f'p{i}': {'o': 1, 'stroke': YELLOW} for i in range(3)})
s.update({'uh0': {'fill': WHITE}, 'uh1': {'fill': WHITE}})
sc.change(bi(f'The program learns by counting {len(train)} made-up past visits. They followed just these three paths.',
             f'程序靠数过去的访问来学习。这里有 {len(train)} 次虚构的访问，只走过这三条路线。'), s)
box = lambda k: on(f'c{k}', f'ch{k}', f'cl{k}0', f'cl{k}1', f'cb{k}0', f'cb{k}1')
s = {**box(0), **box(1)}
s.update({'cb01': {'o': 1, 'fill': YELLOW}, 'cb11': {'o': 1, 'fill': YELLOW}})
s.update({f'p{i}': {'stroke': DIM} for i in range(3)})
sc.change(bi('First try: look only at article 1. After it, people opened article 4 more often than article 3.',
             '先只看最后一篇：文章 1。看完它之后，打开文章 4 的比打开文章 3 的多。'), s)
sc.change(bi('So both readers get the same guess, 4. But suppose the first reader goes on to open 3: a miss.',
             '于是两人得到同一个猜测：4。可假如读者甲接着打开的是 3，就猜错了。'),
          {'uh0': {'text': '0 → 1 → 4 ✗', 'fill': RED}, 'u0': {'stroke': RED}, 'uh1': {'text': '2 → 1 → 4 ?', 'fill': YELLOW}, 'u1': {'stroke': YELLOW}})
sc.change(bi('Now count after the last two articles. Each reader’s pair was followed by a different one.',
             '改为数最后两篇之后打开了什么。两位读者的这两篇后面，接的是不同的文章。'),
          {'ch0': {'text': bi('after 0 then 1', '看完 0、1 之后'), 'fill': YELLOW}, 'ch1': {'text': bi('after 2 then 1', '看完 2、1 之后'), 'fill': YELLOW},
           'cl00': {'text': bi(f'article 3: {l3}', f'文章 3：{l3} 次')}, 'cl01': {'text': bi(f'article 4: {l4}', f'文章 4：{l4} 次')},
           'cl10': {'text': bi('article 3: 0', '文章 3：0 次')}, 'cl11': {'text': bi(f'article 4: {r4}', f'文章 4：{r4} 次')},
           'cb00': {'width': l3 * 3.4, 'fill': YELLOW}, 'cb01': {'width': 1, 'fill': BLUE}, 'cb10': {'width': 1}, 'cb11': {'width': r4 * 3.4},
           'uh0': {'text': '0 → 1 → 3 ✓', 'fill': TEAL}, 'u0': {'stroke': TEAL}, 'uh1': {'text': '2 → 1 → 4 ✓', 'fill': TEAL}, 'u1': {'stroke': TEAL}})
sc.change(bi('Same last click, different paths, different guesses. In this small example, order carries the clue.',
             '最后一次点击相同，来路不同，猜测就不同。在这个小例子里，线索藏在先后顺序里。'),
          {'ch0': {'fill': GREY}, 'ch1': {'fill': GREY}, 'cb00': {'fill': TEAL}, 'cb11': {'fill': TEAL}})
print(json.dumps({'last-two-clicks-change-guess': sc.write(OUT, 'last-two-clicks-change-guess')}))
