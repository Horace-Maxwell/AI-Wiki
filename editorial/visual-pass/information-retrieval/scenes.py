import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'information-retrieval'
ns = article_ns('information-retrieval')
QUERY = 'bicycle brake cable'
score = {v['doc']: v['score'] for v in ns['rank'](QUERY)}
relevant = ns['demo']()['relevant']
SHOWN = [2, 4, 3, 0]
words = {i: ns['tokens'](ns['DOCUMENTS'][i]) for i in SHOWN}
order = sorted(SHOWN, key=lambda i: (-score.get(i, 0), i))
assert order == [0, 3, 2, 4] and 4 in relevant and 3 not in relevant and 4 not in score
ZH = {'bicycle': '自行车', 'paint': '喷漆', 'blue': '蓝色', 'frame': '车架', 'cycle': '单车', 'stopping': '制动',
      'wire': '钢丝', 'replacement': '更换', 'car': '汽车', 'brake': '刹车', 'cable': '线缆', 'repair': '维修'}
Y0, DY, CW = 92, 40, 80
YS = {d: Y0 + r * DY for r, d in enumerate(SHOWN)}


def scene():
    sc = Scene(bi('How a search puts pages in order', '搜索是怎样给文章排队的'), h=294)
    sc.text('q-l', 14, 28, bi('You type:', '你输入：'), size=13, fill=GREY, anchor='start')
    for j, w in enumerate(ns['tokens'](QUERY)):
        sc.text(f'q{j}', 130 + j * 76, 28, bi(w, ZH[w]), size=15, weight=700)
    sc.text('h-s', 368, 68, bi('matches', '对上几个'), size=13, fill=GREY, anchor='end', o=0)
    for d in SHOWN:
        y = YS[d]
        sc.rect(f'r{d}', 10, y, 380, 32, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
        for j, w in enumerate(words[d]):
            sc.text(f'w{d}-{j}', 20 + j * CW, y + 21, bi(w, ZH[w]), size=13, anchor='start', o=0)
        sc.text(f'n{d}', 366, y + 21, str(score.get(d, 0)), size=15, weight=700, o=0)
    sc.line('cut', 10, 0, 390, 0, stroke=YELLOW, width=2, dash='6 5', o=0)
    cut_y = Y0 + 2 * DY - 4
    sc.els[-1]['a'].update(y1=cut_y, y2=cut_y)
    sc.text('end', 200, 278, bi('Matching words is not the same as meaning.', '字面对上，不等于意思对上。'),
            size=13, fill=YELLOW, o=0)

    def row(d, extra):
        out = {f'r{d}': dict(extra.get('r', {})), f'n{d}': dict(extra.get('n', {}))}
        for j in range(len(words[d])):
            out[f'w{d}-{j}'] = dict(extra.get('w', {}))
        return out

    s = {}
    for d in SHOWN:
        s.update(row(d, {'r': {'o': 1}, 'w': {'o': 1}}))
    s.update({f'q{j}': {'fill': YELLOW} for j in range(3)})
    sc.change(bi('You search for three words. Here are four short made-up documents, in no special order.',
                 '你搜三个词。下面是四篇虚构的短文档，还没排过序。'), s)
    s = {'h-s': {'o': 1}, **{f'q{j}': {'fill': WHITE} for j in range(3)}}
    for d in SHOWN:
        s[f'n{d}'] = {'o': 1, 'fill': YELLOW}
        for j, w in enumerate(words[d]):
            if w in ns['tokens'](QUERY):
                s[f'w{d}-{j}'] = {'fill': YELLOW}
    sc.change(bi('The program counts how many of your words each document contains. Matching words turn yellow.',
                 '程序数一数每篇里有几个你搜的词，对上的词标黄。'), s)
    s = {}
    for r, d in enumerate(order):
        y = Y0 + r * DY
        s.update(row(d, {'r': {'y': y}, 'w': {'y': y + 21}, 'n': {'y': y + 21, 'fill': WHITE}}))
        for j, w in enumerate(words[d]):
            s[f'w{d}-{j}']['fill'] = WHITE
    s['r0']['stroke'] = YELLOW
    sc.change(bi('Then it sorts them: the document with the most matches moves to the top.',
                 '然后排队：对上最多的那篇挪到最上面。'), s)
    sc.change(bi('Show only the top two. The second is about a car: it shares words, but it is not what you wanted.',
                 '只给你看前两篇。第二篇讲的是汽车：词对上了，却不是你要的。'),
              {'r0': {'stroke': DIM}, 'cut': {'o': 1}, 'r3': {'stroke': YELLOW},
               **{f'w3-{j}': {'fill': YELLOW} for j, w in enumerate(words[3]) if w == 'car'}})
    s = {'r3': {'stroke': DIM}, 'r4': {'stroke': YELLOW}, 'n4': {'fill': YELLOW},
         **{f'w3-{j}': {'fill': WHITE} for j in range(len(words[3]))},
         **{f'w4-{j}': {'fill': YELLOW} for j in range(len(words[4]))}}
    sc.change(bi('The bottom one is about a bicycle brake wire, in other words. It matches nothing, so it is missed.',
                 '最后一篇讲的正是自行车刹车钢丝，只是换了说法。一个词都没对上，漏掉了。'), s)
    sc.change(bi('A search scores, sorts and shows the top. If it only matches words, it can miss what you meant.',
                 '搜索就是打分、排队、给前几名。只比对字面，就可能漏掉你真正想找的。'),
              {'end': {'o': 1}, 'r4': {'stroke': DIM}, 'n4': {'fill': WHITE},
               **{f'w4-{j}': {'fill': WHITE} for j in range(len(words[4]))}})
    return sc


print(json.dumps({'count-sort-show': scene().write(OUT, 'count-sort-show')}))
