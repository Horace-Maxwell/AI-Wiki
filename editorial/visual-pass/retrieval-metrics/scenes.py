import json, sys
sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ev = article_ns('retrieval-metrics')['evaluate']
QRELS = {'a': 3, 'b': 1, 'c': 0}          # u was never checked
RUNS = ['aubc', 'abuc', 'bauc', 'ubac']
res = [ev(list(r), QRELS, 2) for r in RUNS]
vals = [[e['precision'], e['rr'], e['ndcg']] for e in res]

OUT = R / 'public' / 'anim' / 'retrieval-metrics'
XS = [22, 112, 202, 292]
NAME = {'a': bi('great', '很好'), 'u': bi('unrated', '没评过'), 'b': bi('okay', '还行'), 'c': bi('useless', '没用')}
COL = {'a': TEAL, 'b': BLUE, 'u': GREY, 'c': RED}
ASK = [bi('Share of the top 2 that help', '前 2 条里有用的占比'),
       bi('How soon the first helpful one comes', '第一条有用的来得多快'),
       bi('Are the best ones on top?', '最好的是否排在前面')]


def scene():
    sc = Scene(bi('One result list, three different scores', '同一份搜索结果，三种打分'), h=292)
    sc.text('top', 106, 22, bi('top two results', '前两条结果'), size=13, fill=GREY, o=0)
    sc.rect('frame', 16, 30, 180, 50, fill='#172136', stroke=GREY, sw=1.2, rx=8, o=0)
    for k, p in enumerate(RUNS[0]):
        sc.rect(f'c{p}', XS[k], 36, 78, 38, fill='#172136', stroke=COL[p], sw=2, rx=6, o=0)
        sc.text(f'n{p}', XS[k] + 39, 60, NAME[p], size=14, o=0)
    for i in range(3):
        y = 114 + i * 60
        sc.text(f'q{i}', 22, y, ASK[i], size=14, anchor='start', o=0)
        sc.rect(f't{i}', 22, y + 10, 300, 18, fill='#1d2840', rx=4, o=0)
        sc.rect(f'b{i}', 22, y + 10, 300 * vals[0][i], 18, fill=BLUE, rx=4, o=0)
        sc.text(f'v{i}', 336, y + 24, f'{vals[0][i]:.2f}', size=15, anchor='start', weight=700, o=0)

    def show(j, hot):
        out = {}
        for k, p in enumerate(RUNS[j]):
            out[f'c{p}'] = {'o': 1, 'x': XS[k]}
            out[f'n{p}'] = {'o': 1, 'x': XS[k] + 39}
        for i in range(3):
            out[f'b{i}'] = {'o': 1, 'width': max(3, 300 * vals[j][i]), 'fill': YELLOW if i in hot else BLUE}
            out[f'v{i}'] = {'o': 1, 'text': f'{vals[j][i]:.2f}', 'fill': YELLOW if i in hot else WHITE}
            out[f'q{i}'] = {'o': 1, 'fill': YELLOW if i in hot else WHITE}
            out[f't{i}'] = {'o': 1}
        return out

    cards = {f'{t}{p}': {'o': 1} for p in 'aubc' for t in 'cn'}
    sc.change(bi('Four made-up search results. A person rated three of them. The unrated one will count as useless.',
                 '虚构的四条搜索结果。有人评过其中三条；没评过的那条按没用算。'),
              {'top': {'o': 1, 'fill': YELLOW}, 'frame': {'o': 1, 'stroke': YELLOW}, **cards})
    sc.change(bi(f'Three questions about one list, each scored from 0 to 1. Only one of the top two helps, so the first gets {vals[0][0]:.2f}.',
                 f'对同一份结果问三个问题，分数在 0 到 1 之间。前两条只有一条有用，第一项得 {vals[0][0]:.2f}。'),
              {'top': {'fill': GREY}, 'frame': {'stroke': GREY}, **show(0, (0,))})
    sc.change(bi('Move the “okay” result up to second place. Both top results help, and all three scores are full.',
                 '把“还行”那条提到第二位。前两条都有用了，三项全是满分。'), show(1, (0, 1, 2)))
    sc.change(bi(f'Now swap the first two. Only the third score drops, to {vals[2][2]:.2f}: the great result is no longer first.',
                 f'再把前两条对调。只有第三项降到 {vals[2][2]:.2f}：最好的那条不在第一了。'), show(2, (2,)))
    sc.change(bi('Put the unrated result first. Now all three scores fall, the third one almost to zero.',
                 '把没评过的那条放到第一。三项分数都降了，第三项几乎到零。'), show(3, (0, 1, 2)))
    sc.change(bi('So first decide what you care about: how many help, how soon, or whether the best come first.',
                 '所以要先想清楚在乎什么：有用的有几条、来得多快，还是最好的有没有排前面。'), show(2, ()))
    return sc


print(json.dumps({'swap-order-metrics': scene().write(OUT, 'swap-order-metrics')}))
