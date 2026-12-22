import json, sys
sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('search-relevance-judgments')
d = ns['demo']()
RUNS = {'A': ['a', 'b', 'c', 'd'], 'B': ['b', 'c', 'a', 'd'], 'C': ['e', 'f', 'a', 'c']}
ORACLE = {'a': 2, 'b': 0, 'c': 1, 'd': 0, 'e': 2, 'f': 0}
assert d['pools']['deeper'] == {k: ORACLE[k] for k in 'abc'}
before, after = d['newcomer_zero']['precision'], d['newcomer_expanded']['precision']
old = d['established_a']['precision']

OUT = R / 'public' / 'anim' / 'search-relevance-judgments'
X = [110, 172, 250, 312]
Y = {'A': 46, 'B': 102, 'C': 170}
MARK = {2: '✓✓', 1: '✓', 0: '✗'}


def scene():
    sc = Scene(bi('Why a new search engine can look bad', '为什么新搜索引擎会显得很差'), h=304)
    sc.text('top', 167, 24, bi('top two: graded', '前两名：有人打分'), size=13, fill=GREY, o=0)
    for n, run in RUNS.items():
        sc.text(f'n{n}', 20, Y[n] + 26, bi(f'engine {n}', f'引擎 {n}'), size=14, anchor='start', weight=700, o=0)
        for k, doc in enumerate(run):
            sc.rect(f'{n}{k}', X[k], Y[n], 54, 40, fill='#172136', stroke=DIM, sw=1.6, rx=7, o=0)
            sc.text(f'{n}{k}t', X[k] + 27, Y[n] + 17, bi(f'page {doc}', f'网页{doc}'), size=13, o=0)
            sc.text(f'{n}{k}m', X[k] + 27, Y[n] + 34, '?', size=14, fill=GREY, weight=700, o=0)
    sc.line('cut', 238, 34, 238, 214, color=GREY, sw=1.3, dash='5 5', o=0)
    sc.text('s1', 200, 248, '', size=16, weight=700, o=0)
    sc.text('s2', 200, 278, '', size=14, o=0)

    def row(n):
        return {f'n{n}': {'o': 1}, **{f'{n}{k}{t}': {'o': 1} for k in range(4) for t in ('', 't', 'm')}}

    def marks(n, known, hot=()):
        out = {}
        for k, doc in enumerate(RUNS[n]):
            g = ORACLE[doc] if doc in known else None
            out[f'{n}{k}m'] = {'o': 1, 'text': '?' if g is None else MARK[g],
                               'fill': GREY if g is None else RED if g == 0 else TEAL}
            out[f'{n}{k}'] = {'o': 1, 'stroke': YELLOW if doc in hot else DIM}
        return out

    def text(n, known, hot=()):
        out = row(n)
        for k, v in marks(n, known, hot).items():
            out[k] = {**out[k], **v}
        return out

    sc.change(bi('Two old search engines, A and B, list pages for one question. Nobody has graded anything yet.',
                 '两个老搜索引擎 A 和 B 针对同一个问题列出网页。还没有人打过分。'),
              {**text('A', '', 'ab'), **text('B', '', 'bc'), 'cut': {'o': 1}, 'top': {'o': 1}})
    sc.change(bi('A person grades only the top two of each engine. Two ticks mean very helpful, a cross means useless.',
                 '人只给每个引擎的前两名打分。两个勾是很有用，叉是没用。'),
              {**marks('A', 'abc', 'ab'), **marks('B', 'abc', 'bc'), 'top': {'fill': YELLOW}})
    sc.change(bi('A new engine, C, finds pages e and f first. They were never graded, so they count as useless.',
                 '新引擎 C 把网页 e 和 f 排在最前。它们从没被打过分，只好按没用算。'),
              {**marks('A', 'abc'), **marks('B', 'abc'), **text('C', 'abc', 'ef'), 'top': {'fill': GREY},
               's1': {'o': 1, 'fill': YELLOW, 'text': bi(f'useful share of C’s top two: {before:.0%}', f'C 前两名里有用的占比：{before:.0%}')},
               's2': {'o': 1, 'text': bi(f'engine A: {old:.0%}', f'引擎 A：{old:.0%}')}})
    sc.change(bi('Now let the person grade C’s top two as well. Page e turns out to be very helpful.',
                 '现在请人把 C 的前两名也打分。结果网页 e 非常有用。'),
              {**marks('C', 'abcef', 'ef'), 'top': {'o': 1, 'text': bi('now C’s top two too', 'C 的前两名也打分')}})
    sc.change(bi(f'C did not change at all, yet its score goes from {before:.0%} to {after:.0%}: level with engine A.',
                 f'C 的结果一点没变，分数却从 {before:.0%} 变成 {after:.0%}，和引擎 A 持平。'),
              {**marks('C', 'abcef'), 's1': {'fill': YELLOW, 'text': bi(f'useful share of C’s top two: {after:.0%}', f'C 前两名里有用的占比：{after:.0%}')}})
    sc.change(bi('So “never graded” is not the same as “useless”. Always check how many results anyone has graded.',
                 '所以“没打过分”不等于“没用”。要看结果里到底有多少被人评过。'),
              {'s1': {'fill': TEAL}, 's2': {'text': bi('“?” is unknown, not wrong', '“?”是不知道，不是错')}})
    return sc


print(json.dumps({'pool-and-condensed-swing': scene().write(OUT, 'pool-and-condensed-swing')}))
