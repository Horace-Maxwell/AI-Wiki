import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
CARD = '#172136'
ns = article_ns('sparse-neural-retrieval')
np = ns['np']
w = np.random.default_rng(13).normal(0, .2, (10, 10)) + np.eye(10)    # the article's train(.03)
for _ in range(400):
    w -= .15 * ns['objective'](w, .03)[1]
q = ns['encode'](w, [ns['QUERIES'][0]])[0][0]
d = ns['encode'](w, [ns['DOCS'][4]])[0][0]
assert ns['QUERIES'][0] == [0, 1, 2, 3] and ns['DOCS'][4] == [4, 5, 6]
score = float(q @ d)
shared = [i for i in range(10) if q[i] > 0 and d[i] > 0]
assert shared == [6]
names = [('repair', '修理'), ('bicycle', '自行车'), ('brake', '刹车'), ('cable', '线缆'), ('cycle', '单车'),
         ('stopping', '制动'), ('wire', '钢丝'), ('car', '汽车'), ('cell', '细胞'), ('research', '研究')]
OUT = R / 'public' / 'anim' / 'sparse-neural-retrieval'

sc = Scene(bi('Finding a page that uses other words', '换了说法的网页怎么找到'), h=318)
sc.text('hq', 160, 24, bi('your search', '你的搜索'), size=13, fill=BLUE, weight=700, o=0)
sc.text('hd', 300, 24, bi('a repair page', '一篇维修页面'), size=13, fill=TEAL, weight=700, o=0)
for i, (en, zh) in enumerate(names):
    y = 36 + i * 24
    sc.rect(f'row{i}', 8, y, 384, 22, fill=CARD, stroke=DIM, sw=1, rx=5, o=0)
    sc.text(f'n{i}', 18, y + 16, bi(en, zh), size=13, anchor='start', o=0)
    sc.rect(f'q{i}', 100, y + 4, 1, 14, fill=BLUE, stroke=None, rx=3, o=0)
    sc.text(f'qv{i}', 200, y + 16, '', size=13, o=0)
    sc.rect(f'd{i}', 240, y + 4, 1, 14, fill=TEAL, stroke=None, rx=3, o=0)
    sc.text(f'dv{i}', 340, y + 16, '', size=13, o=0)
sc.text('res', 200, 302, '', size=15, fill=YELLOW, weight=700, o=0)
rows = {f'{k}{i}': {'o': 1} for k in ('row', 'n') for i in range(10)}
s = {**rows, 'hq': {'o': 1}, 'hd': {'o': 1}}
for i in ns['QUERIES'][0]:
    s[f'qv{i}'] = {'o': 1, 'text': '●', 'fill': BLUE}
    s[f'row{i}'] = {'o': 1, 'stroke': YELLOW}
for i in ns['DOCS'][4]:
    s[f'dv{i}'] = {'o': 1, 'text': '●', 'fill': TEAL}
    s[f'row{i}'] = {'o': 1, 'stroke': YELLOW}
sc.change(bi('You search “repair bicycle brake cable”. A page says “cycle stopping wire”. They share no word.',
             '你搜“修理 自行车 刹车 线缆”，页面写的是“单车 制动 钢丝”，没有一个词相同。'), s)
sc.change(bi('Plain word matching only counts shared words, so this useful page gets a score of zero.',
             '只比对原词的办法只数相同的词，这篇有用的页面就得了零分。'),
          {**{f'row{i}': {'stroke': DIM} for i in range(10)}, 'res': {'o': 1, 'fill': YELLOW, 'text': bi('shared words: 0', '相同的词：0')}})
s = {f'dv{i}': {'text': '', 'o': 0} for i in ns['DOCS'][4]}
s['res'] = {'o': 0, 'fill': WHITE}
for i in range(10):
    if q[i] > 0:
        s[f'q{i}'] = {'o': 1, 'width': 64 * float(q[i]), 'fill': BLUE}
        s[f'qv{i}'] = {'o': 1, 'text': f'{q[i]:.2f}', 'fill': WHITE}
s['row6'] = {'stroke': YELLOW}
s['q6'] = {'o': 1, 'width': 64 * float(q[6]), 'fill': YELLOW}
sc.change(bi('A trained model gives each word of the search a weight, and here it also switches on “wire”, never typed.',
             '训练过的模型给搜索里的每个词一个分量，这里还点亮了你没打过的“钢丝”。'), s)
s = {'q6': {'fill': BLUE}, 'row6': {'stroke': DIM}}
for i in range(10):
    if d[i] > 0:
        s[f'd{i}'] = {'o': 1, 'width': 64 * float(d[i]), 'fill': YELLOW}
        s[f'dv{i}'] = {'o': 1, 'text': f'{d[i]:.2f}', 'fill': YELLOW}
sc.change(bi('It does the same for the page, ahead of time. Most words in the list stay empty.',
             '页面也事先用同样的办法处理好。清单里大部分词都是空着的。'), s)
s = {f'd{i}': {'fill': TEAL} for i in range(10) if d[i] > 0}
s.update({f'dv{i}': {'fill': WHITE} for i in range(10) if d[i] > 0})
s.update({'row6': {'stroke': YELLOW}, 'q6': {'fill': YELLOW}, 'd6': {'fill': YELLOW},
          'res': {'o': 1, 'fill': YELLOW, 'text': f'{q[6]:.2f} × {d[6]:.2f} = {score:.2f}'}})
sc.change(bi('Only words filled on both sides count. Multiply the two weights for “wire” to get the score.',
             '只有两边都有分量的词才算数。把“钢丝”的两个分量相乘，就是得分。'), s)
sc.change(bi('In this tiny trained example the page now scores above zero. Keeping most weights empty keeps search cheap.',
             '在这个训练出来的小例子里，页面不再是零分。大部分位置空着，查找就省力。'),
          {'row6': {'stroke': TEAL}, 'q6': {'fill': TEAL}, 'd6': {'fill': TEAL}})
print(json.dumps({'extra-words-find-the-page': sc.write(OUT, 'extra-words-find-the-page')}))
