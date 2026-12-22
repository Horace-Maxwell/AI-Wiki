import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'inverted-index'
ns = article_ns('inverted-index')
docs = ns['DOCUMENTS']
index = ns['build']()
A, B = sorted(index['bicycle']), sorted(index['brake'])
both = sorted(set(A) & set(B))
exact = sorted(ns['phrase']('bicycle brake', index, set(range(len(docs)))))
assert both == [0, 1, 5, 7] and exact == [0, 1, 5]
N = len(docs)
X = lambda d: 30 + d * 42


def scene():
    sc = Scene(bi('A word list that says where to look', '一张告诉你去哪里找的词表'), h=268)
    sc.text('h', 14, 30, bi(f'{N} short documents, numbered', f'{N} 篇短文档，编了号'), size=13, fill=GREY, anchor='start')
    for d in range(N):
        sc.rect(f'd{d}', X(d) - 17, 44, 34, 40, fill='#172136', stroke=DIM, sw=1.3, rx=5)
        sc.text(f'dn{d}', X(d), 69, str(d), size=15, weight=700)
    for key, y, word, rows in (('a', 138, bi('“bicycle” is in:', '“自行车”出现在：'), A), ('b', 200, bi('“brake” is in:', '“刹车”出现在：'), B)):
        sc.text(f'{key}l', 14, y - 24, word, size=13, anchor='start', o=0)
        for d in rows:
            sc.rect(f'{key}c{d}', X(d) - 15, y - 15, 30, 30, rx=15, fill='#172136', stroke=BLUE, sw=1.5, o=0)
            sc.text(f'{key}t{d}', X(d), y + 5, str(d), size=14, o=0)
    sc.text('end', 200, 252, bi('This word list is called an inverted index.', '这种词表叫倒排索引。'), size=13, fill=YELLOW, o=0)

    def show(key, rows):
        out = {f'{key}l': {'o': 1}}
        for d in rows:
            out[f'{key}c{d}'] = {'o': 1, 'stroke': YELLOW}
            out[f'{key}t{d}'] = {'o': 1, 'fill': YELLOW}
        return out

    def paint(key, rows, color, o=1):
        out = {}
        for d in rows:
            out[f'{key}c{d}'] = {'stroke': color if color != WHITE else BLUE, 'o': o}
            out[f'{key}t{d}'] = {'fill': color, 'o': o}
        return out

    sc.change(bi('To find a word without help, you would have to read every one of these documents.',
                 '要找一个词，如果没有帮手，就得把这些文档一篇篇读完。'),
              {f'd{d}': {'stroke': YELLOW} for d in range(N)})
    sc.change(bi('So, once and in advance, write down for the word “bicycle” the numbers of the documents holding it.',
                 '于是事先做一次功课：记下“自行车”这个词出现在哪几篇。'),
              {**{f'd{d}': {'stroke': YELLOW if d in A else DIM} for d in range(N)}, **show('a', A)})
    sc.change(bi('Do the same for “brake”. Every word gets its own short list like this.',
                 '“刹车”也一样记下来。每个词都有这样一张小清单。'),
              {**{f'd{d}': {'stroke': YELLOW if d in B else DIM} for d in range(N)}, **paint('a', A, WHITE), **show('b', B)})
    s = {**{f'd{d}': {'stroke': YELLOW if d in both else DIM} for d in range(N)}}
    for key, rows in (('a', A), ('b', B)):
        s.update(paint(key, both, YELLOW))
        s.update(paint(key, [d for d in rows if d not in both], GREY, 0.35))
    sc.change(bi('Search for both words: keep the numbers found in both lists. No document had to be reread.',
                 '两个词一起搜：只留两张清单都有的号码。一篇也不用重读。'), s)
    drop = [d for d in both if d not in exact]
    s = {f'd{d}': {'stroke': YELLOW if d in exact else DIM} for d in range(N)}
    for key in 'ab':
        s.update(paint(key, exact, YELLOW))
        s.update(paint(key, drop, RED))
    sc.change(bi(f'The list can also note word positions. Then we see that document {drop[0]} lacks the phrase “bicycle brake”.',
                 f'清单里还能记下词的位置。一查就知道：{drop[0]} 号里这两个词没按“自行车 刹车”挨着排。'), s)
    s = {f'd{d}': {'stroke': DIM} for d in range(N)}
    for key, rows in (('a', A), ('b', B)):
        s.update(paint(key, exact, WHITE))
    s['end'] = {'o': 1}
    sc.change(bi('Look up the word to get the documents, instead of reading the documents to find the word.',
                 '先查词、直接拿到文档号，而不是翻遍文档去找词。'), s)
    return sc


print(json.dumps({'word-lists': scene().write(OUT, 'word-lists')}))
