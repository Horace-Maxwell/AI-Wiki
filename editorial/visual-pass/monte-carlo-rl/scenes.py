import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('monte-carlo-rl')
env = ns['Arcade'](31)
games = [ns['sample_episode'](env) for _ in range(5000)]
G = [ns['returns'](rewards)[0] for states, rewards in games]
NS = (1, 2, 5, 100, 5000)
avg = {n: sum(G[:n]) / n for n in NS}
rule = 360 / 79          # the article's value worked out from the rules
assert abs(avg[5000] - ns['estimate'](games)['values'][0]) < 1e-9

OUT = R / 'public' / 'anim' / 'monte-carlo-rl'
NAME = 'average-settles-with-more-games'
AY = 190


def X(v):
    return 30 + v / 10 * 340


def scene():
    sc = Scene(bi('Learning a value by playing many games', '多玩几局，估出一个位置值多少'), h=296)
    sc.line('axis', X(0), AY, X(10), AY, stroke=GREY, width=2, o=0)
    for v in (0, 2, 4, 6, 8, 10):
        sc.line(f'tk{v}', X(v), AY - 4, X(v), AY + 4, stroke=GREY, width=1.4, o=0)
        sc.text(f'tl{v}', X(v), AY + 23, str(v), size=13, fill=GREY, o=0)
    sc.text('axl', 200, AY + 44, bi('total score of a game', '一局的总分'), size=13, fill=GREY, o=0)
    seen = []
    for k in range(5):
        same = sum(1 for g in seen if abs(g - G[k]) < .25)
        seen.append(G[k])
        sc.circle(f'g{k}', X(G[k]), AY - 16 - 17 * same, 7, fill=BLUE, o=0)
    sc.line('avgl', X(avg[1]), 84, X(avg[1]), AY, stroke=YELLOW, width=3, o=0)
    sc.line('rule', X(rule), 84, X(rule), AY, stroke=TEAL, width=2, dash='5 4', o=0)
    sc.text('rl', X(rule) - 8, 76, bi(f'from the rules: {rule:.2f}', f'按规则算：{rule:.2f}'), size=13, fill=TEAL, weight=700,
            anchor='end', o=0)
    sc.text('n', 200, 24, '', size=15, fill=WHITE, weight=700, o=0)
    sc.text('a', 200, 50, '', size=16, fill=YELLOW, weight=700, o=0)
    sc.text('key', 200, 278, bi('dot: one game’s score; yellow line: average', '圆点：一局的分数；黄线：平均分'), size=13, fill=GREY, o=0)

    def at(n):
        word = 'game' if n == 1 else 'games'
        out = {'n': {'o': 1, 'text': bi(f'{n} {word} played', f'玩了 {n} 局')},
               'a': {'o': 1, 'text': bi(f'average: {avg[n]:.2f}', f'平均分：{avg[n]:.2f}'), 'fill': YELLOW},
               'avgl': {'o': 1, 'x1': X(avg[n]), 'x2': X(avg[n])}}
        for k in range(5):
            out[f'g{k}'] = {'o': 1 if k < min(n, 5) else 0, 'fill': YELLOW if n <= 5 and k == n - 1 else BLUE}
        return out

    axis = {k: {'o': 1} for k in ['axis', 'axl'] + [f'tk{v}' for v in (0, 2, 4, 6, 8, 10)] + [f'tl{v}' for v in (0, 2, 4, 6, 8, 10)]}
    sc.change(bi('A made-up arcade game with some luck in it. How many points is its starting position worth?',
                 '一个带运气成分的虚构街机游戏。从起点出发，大约值多少分？'),
              {**axis, 'n': {'o': 1, 'text': bi('unknown', '还不知道'), 'fill': YELLOW}})
    sc.change(bi('Just play. One whole game gave this score. Points that come later count a little less.',
                 '直接玩。完整玩一局，得到这个总分。越晚拿到的分，折算得越少。'),
              {**at(1), 'n': {**at(1)['n'], 'fill': WHITE}, 'key': {'o': 1}})
    sc.change(bi('A second game came out much lower. The estimate is the average of the two.',
                 '第二局低得多。估计值取两局的平均。'), at(2))
    sc.change(bi('After five games the average has moved again. One lucky game can still pull it around.',
                 '五局后平均又变了。只要一局运气好，就能把它拉偏。'), {**at(5), 'g4': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('With a hundred games, each new one changes the average only a little.',
                 '到一百局时，每多一局只能让平均值动一点点。'), at(100))
    sc.change(bi('After 5000 games it sits very near the value worked out from the rules, without ever using them.',
                 '五千局后，它很接近按规则算出的值，而玩的过程中从没用到规则公式。'),
              {**at(5000), 'rule': {'o': 1}, 'rl': {'o': 1}})
    return sc


print(json.dumps({NAME: scene().write(OUT, NAME)}))
