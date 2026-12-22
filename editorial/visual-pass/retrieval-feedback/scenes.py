import json, sys
sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('retrieval-feedback')
d = ns['demo']()
rocchio, ranking = ns['rocchio'], ns['ranking']
q0, good, bad = d['original'], d['explicit'], d['pseudo_wrong']
pages = [[0, 1, 0], [0, 0, 1], [.2, 1, 0]]          # the article's three unseen pages
o0, o1, o2 = d['heldout_orders']
assert o0 == o1 == [2, 0, 1] and o2[0] == 1

OUT = R / 'public' / 'anim' / 'retrieval-feedback'
X, U = 150, 62
ROW = [186, 220, 254]
NAMES = [bi('animal page, no “jaguar”', '动物网页，没提“美洲豹”'),
         bi('car engine page, no “jaguar”', '汽车引擎网页，没提“美洲豹”'),
         bi('animal page that says “jaguar”', '写着“美洲豹”的动物网页')]
WORDS = [bi('“jaguar”', '“美洲豹”'), bi('wild animal', '野生动物'), bi('car engine', '汽车引擎')]


def fmt(v):
    return f'{v:g}'


def scene():
    sc = Scene(bi('How one “yes” or “no” changes a search', '点一下“对”或“不对”，搜索怎样变'), h=292)
    sc.text('head', 20, 22, bi('How much the search cares about each word', '搜索有多看重每个词'), size=13, fill=GREY, anchor='start', o=0)
    for i in range(3):
        y = 34 + i * 30
        sc.text(f'w{i}', X - 12, y + 16, WORDS[i], size=14, anchor='end', o=0)
        sc.rect(f'b{i}', X, y + 2, 2, 18, fill=BLUE, o=0)
        sc.text(f'v{i}', X + 10, y + 16, fmt(q0[i]), size=14, anchor='start', weight=700, o=0)
    sc.text('mark', 20, 146, '', size=14, anchor='start', fill=YELLOW, weight=700, o=0)
    sc.text('rk', 20, 176, bi('Three new pages, best on top', '三个新网页，最靠前的排上面'), size=13, fill=GREY, anchor='start', o=0)
    for k, p in enumerate(o0):
        sc.rect(f'c{p}', 20, ROW[k], 360, 28, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
        sc.text(f'n{p}', 34, ROW[k] + 19, NAMES[p], size=14, anchor='start', o=0)

    def bars(q, hot=()):
        out = {}
        for i in range(3):
            col = YELLOW if i in hot else BLUE
            out[f'b{i}'] = {'o': 1, 'width': max(2, q[i] * U), 'fill': col}
            out[f'v{i}'] = {'o': 1, 'x': X + max(2, q[i] * U) + 8, 'text': fmt(q[i]), 'fill': YELLOW if i in hot else WHITE}
        return out

    def order(o, hot=None):
        out = {}
        for k, p in enumerate(o):
            out[f'c{p}'] = {'o': 1, 'y': ROW[k], 'stroke': YELLOW if p == hot else DIM}
            out[f'n{p}'] = {'o': 1, 'y': ROW[k] + 19, 'fill': YELLOW if p == hot else WHITE}
        return out

    sc.change(bi('You search “jaguar” and mean the wild cat. At first, the search only knows that one word.',
                 '你搜“美洲豹”，想找那种野生动物。一开始，搜索只认识这一个词。'),
              {'head': {'o': 1}, **{f'w{i}': {'o': 1} for i in range(3)}, **bars(q0, (0,)), 'rk': {'o': 1}, **order(o0, 2)})
    sc.change(bi('Now you judge two pages: the animal one is right, the car engine one is wrong.',
                 '现在你给两个网页打分：讲动物的那个“对”，讲汽车引擎的那个“不对”。'),
              {**bars(q0), 'mark': {'o': 1, 'fill': YELLOW, 'text': bi('right: the animal page · wrong: the engine page', '对：讲动物的网页 · 不对：讲引擎的网页')}, **order(o0)})
    sc.change(bi(f'The search borrows words from the good page and takes some away for the bad one. “Animal” rises to {good[1]:g}.',
                 f'搜索从“对”的网页借词，也按“不对”的网页扣分。“野生动物”升到 {good[1]:g}。'),
              {**bars(good, (0, 1)), **order(o0)})
    sc.change(bi('What if nobody is asked, and the search wrongly takes an engine page to be right?',
                 '要是没问任何人，搜索又错把一个引擎网页当成“对”的呢？'),
              {**bars(bad, (2,)), 'mark': {'text': bi('A wrong guess: “the engine page is right”', '猜错了：“引擎网页是对的”')}, **order(o0)})
    sc.change(bi('With that wrong guess, the car engine page jumps from the bottom to the top.',
                 '按这个错误的猜测，汽车引擎网页从最后一名跳到第一名。'),
              order(o2, 1))
    sc.change(bi('Lesson from this small example: feedback steers a search, so wrong feedback steers it the wrong way.',
                 '这个小例子说明：反馈会带着搜索走，反馈错了，就带错方向。'),
              {**order(o2), **bars(bad)})
    return sc


print(json.dumps({'em-background-purify': scene().write(OUT, 'em-background-purify')}))
