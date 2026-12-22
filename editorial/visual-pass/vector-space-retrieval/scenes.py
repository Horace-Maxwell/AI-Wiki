import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'vector-space-retrieval'
ns = article_ns('vector-space-retrieval')
demo = ns['demo']()
QUERY = 'bicycle brake cable'
score = demo['scores']
docs = ns['DOCUMENTS']
ROWS = [('q', None, bi('Your search', '你的搜索')), ('a', 0, bi('Page A', '甲页')),
        ('b', 2, bi('Page B', '乙页')), ('c', 4, bi('Page C', '丙页'))]
assert score[4] == 0 and score[0] > score[2] > 0 and len(demo['vocabulary']) == 16
Q = ns['tokens'](QUERY)
counts = {k: [ns['tokens'](QUERY if i is None else docs[i]).count(t) for t in Q]
             + [sum(t not in Q for t in ns['tokens'](QUERY if i is None else docs[i]))] for k, i, _ in ROWS}
SUB = {'a': bi('“repair bicycle brake cable”', '“维修 自行车 刹车 线缆”'),
       'b': bi('“bicycle paint blue frame”', '“自行车 喷漆 蓝色 车架”'),
       'c': bi('“cycle stopping wire replacement”', '“单车 制动 钢丝 更换”'),
       'q': bi('“bicycle brake cable”', '“自行车 刹车 线缆”')}
XS = [152, 204, 252, 306]


def scene():
    sc = Scene(bi('How a computer compares words as numbers', '电脑怎样把文字变成数字来比'), h=316)
    for j, t in enumerate([bi('bicycle', '自行车'), bi('brake', '刹车'), bi('cable', '线缆'), bi('other', '别的词')]):
        sc.text(f'h{j}', XS[j], 20, t, size=13, fill=GREY)
    sc.text('h-s', 366, 20, bi('score', '得分'), size=13, fill=GREY, o=0)
    for r, (k, i, name) in enumerate(ROWS):
        y = 34 + r * 58
        sc.rect(f'r-{k}', 8, y, 384, 50, fill='#172136', stroke=DIM, sw=1.3, rx=7, o=1 if k == 'q' else 0)
        sc.text(f'l-{k}', 18, y + 21, name, size=14, anchor='start', weight=700, o=1 if k == 'q' else 0)
        sc.text(f't-{k}', 18, y + 41, SUB[k], size=13, fill=GREY, anchor='start', o=1 if k == 'q' else 0)
        for j in range(4):
            sc.text(f'v-{k}{j}', XS[j], y + 21, str(counts[k][j]), size=16, weight=700, o=0)
        if i is not None:
            sc.text(f's-{k}', 366, y + 21, (f'{score[i]:.2f}' if score[i] else '0'), size=16, weight=700, o=0)
    sc.text('end', 200, 292, bi('No shared word, no score.', '没有相同的词，就没有分。'),
            size=13, fill=YELLOW, weight=700, o=0)

    sc.change(bi('Your search becomes a row of counts: how many times each word appears.',
                 '你的搜索变成一行数字：每个词出现了几次。'),
              {f'v-q{j}': {'o': 1, 'fill': YELLOW} for j in range(4)})
    s = {f'v-q{j}': {'fill': WHITE} for j in range(4)}
    for k in 'abc':
        s.update({f'r-{k}': {'o': 1}, f'l-{k}': {'o': 1}, f't-{k}': {'o': 1}})
        s.update({f'v-{k}{j}': {'o': 1, 'fill': YELLOW} for j in range(4)})
    sc.change(bi('Three made-up pages become rows too. Here all the other words are lumped into one column.',
                 '三篇虚构的短页面也各变成一行。图里把别的词合成了一栏。'), s)
    s = {f'v-{k}{j}': {'fill': WHITE} for k in 'abc' for j in range(4)}
    s['h-s'] = {'o': 1}
    s.update({f's-{k}': {'o': 1, 'fill': YELLOW} for k in 'abc'})
    sc.change(bi('Compare each row with yours. The more alike, the nearer the score is to 1. Rare words weigh more.',
                 '每一行都和你的比。越像，得分越接近 1。少见的词分量更重。'), s)
    sc.change(bi('Page A has all three of your words, so it ranks first. Page B shares just one and scores far less.',
                 '甲页三个词全有，排第一。乙页只对上一个，得分低得多。'),
              {'r-a': {'stroke': YELLOW}, 's-a': {'fill': YELLOW}, 's-b': {'fill': WHITE}, 's-c': {'fill': WHITE}})
    sc.change(bi('Page C is about a bicycle brake wire, in other words. No word is shared, so it scores 0.',
                 '丙页讲的也是单车刹车钢丝，只是换了说法。没有相同的词，得 0 分。'),
              {'r-a': {'stroke': DIM}, 's-a': {'fill': WHITE}, 'r-c': {'stroke': YELLOW}, 's-c': {'fill': YELLOW}})
    sc.change(bi('Rows of numbers make pages easy to rank. But this way of counting misses words that only mean the same.',
                 '变成数字就好排队了。但这种数法认不出“换了说法的同一个意思”。'),
              {'end': {'o': 1}, 'r-c': {'stroke': RED}})
    return sc


print(json.dumps({'words-as-rows-of-numbers': scene().write(OUT, 'words-as-rows-of-numbers')}))
