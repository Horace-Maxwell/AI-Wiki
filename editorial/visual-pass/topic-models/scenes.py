import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
CARD = '#172136'
ns = article_ns('topic-models')
res = ns['demo']()
docs = res['training']
x, _ = ns['vectorize'](docs, res['vocabulary'])
FRUIT = {'apple', 'pear', 'orchard'}
STEPS = [0, 3, 5, 80]
TH = {s: ns['fit'](x, steps=s)['theta'] for s in STEPS}
last = TH[80]
fruit = int(last[0].argmax())          # the group that the first, all-fruit note ends in
share = {s: [float(t[fruit]) for t in TH[s]] for s in STEPS}
assert [round(v, 2) for v in share[80]] == [1, 1, 0, 0, 0.5, 0.5]
zh = {'apple': '苹果', 'pear': '梨', 'orchard': '果园', 'rocket': '火箭', 'orbit': '轨道', 'planet': '行星'}
OUT = R / 'public' / 'anim' / 'topic-models'
W0, L = 112, 270

sc = Scene(bi('Finding themes in notes without labels', '不给标签，怎样看出笔记的主题'), h=318)
sc.text('h1', 16, 24, bi('six made-up notes', '六条虚构笔记'), size=13, fill=GREY, anchor='start', o=0)
sc.text('h2', L + W0 / 2, 24, bi('mix of two themes', '两个主题的占比'), size=13, fill=GREY, o=0)
for i, doc in enumerate(docs):
    y = 36 + i * 36
    sc.rect(f'r{i}', 8, y, 384, 30, fill=CARD, stroke=DIM, sw=1.1, rx=6, o=0)
    sc.text(f'd{i}', 16, y + 20, bi(' '.join(doc), '、'.join(zh[w] for w in doc)), size=13, anchor='start', o=0)
    sc.rect(f'a{i}', L, y + 7, W0 / 2, 16, fill=BLUE, stroke=None, rx=2, o=0)
    sc.rect(f'b{i}', L + W0 / 2, y + 7, W0 / 2, 16, fill=PURPLE, stroke=None, rx=2, o=0)
sc.rect('k0', 40, 264, 14, 14, fill=BLUE, stroke=None, rx=3, o=0)
sc.text('kt0', 60, 276, bi('theme 1', '主题 1'), size=13, anchor='start', o=0)
sc.rect('k1', 230, 264, 14, 14, fill=PURPLE, stroke=None, rx=3, o=0)
sc.text('kt1', 250, 276, bi('theme 2', '主题 2'), size=13, anchor='start', o=0)
sc.text('end', 200, 306, '', size=13, fill=YELLOW, weight=700, o=0)


def mix(s):
    d = {}
    for i, v in enumerate(share[s]):
        d[f'a{i}'] = {'o': 1, 'width': max(.01, W0 * v)}
        d[f'b{i}'] = {'o': 1, 'x': L + W0 * v, 'width': max(.01, W0 * (1 - v))}
    return d


s = {'h1': {'o': 1}}
for i in range(6):
    s[f'r{i}'] = {'o': 1}
    s[f'd{i}'] = {'o': 1, 'fill': YELLOW}
sc.change(bi('Six made-up notes and no labels. Can a program notice which words tend to appear together?',
             '六条虚构笔记，没有任何标签。程序能看出哪些词常常一起出现吗？'), s)
s = {f'd{i}': {'fill': WHITE} for i in range(6)}
s.update({'h2': {'o': 1, 'fill': YELLOW}, 'k0': {'o': 1}, 'k1': {'o': 1}, 'kt0': {'o': 1}, 'kt1': {'o': 1}, **mix(0)})
sc.change(bi('Ask for two themes. To start, each note gets a random mix of them, shown by the two colours.',
             '指定要找两个主题。开始时，每条笔记随机分到一个占比，用两种颜色表示。'), s)
sc.change(bi('Each round, guess which theme each word came from, then recount every mix from those guesses.',
             '每一轮先猜每个词来自哪个主题，再按这些猜测重新计算占比。'), {'h2': {'fill': YELLOW}, **mix(3)})
sc.change(bi('A few rounds later, the fruit notes lean one way and the space notes the other.',
             '再过几轮，讲水果的笔记偏向一边，讲太空的偏向另一边。'),
          {'h2': {'fill': GREY}, **mix(5), **{f'r{i}': {'stroke': YELLOW} for i in range(4)}})
s = {f'r{i}': {'stroke': DIM} for i in range(4)}
s.update({'r4': {'stroke': YELLOW}, 'r5': {'stroke': YELLOW}, **mix(80)})
sc.change(bi('After many rounds, four notes hold one theme each. The last two mix fruit and space words, half and half.',
             '很多轮之后，前四条各归一个主题。后两条既有水果词又有太空词，于是一半一半。'), s)
sc.change(bi('The program only numbered the themes. Calling them “fruit” and “space” is our own reading.',
             '程序只给主题编了号。叫它们“水果”和“太空”，是我们自己读出来的。'),
          {'r4': {'stroke': DIM}, 'r5': {'stroke': DIM},
           'kt0': {'text': bi(f'theme {1}: we say “{"fruit" if fruit == 0 else "space"}”', f'主题 1：我们叫它“{"水果" if fruit == 0 else "太空"}”'), 'fill': YELLOW},
           'kt1': {'text': bi(f'theme {2}: “{"space" if fruit == 0 else "fruit"}”', f'主题 2：“{"太空" if fruit == 0 else "水果"}”'), 'fill': YELLOW}})
print(json.dumps({'notes-sort-into-themes': sc.write(OUT, 'notes-sort-into-themes')}))
