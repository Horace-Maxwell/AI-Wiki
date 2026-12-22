import json, sys
sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('rl-evaluation')
raw, _ = ns['synthetic'](0)
per = {}
for k in 'AB':
    z = ns['normalize'](raw[k])
    per[k] = [sum(row[t] for row in z) / len(z) for t in range(6)]
allm = {k: sum(v) / 6 for k, v in per.items()}
five = {k: sum(v[:5]) / 5 for k, v in per.items()}
lead_a = sum(a > b for a, b in zip(per['A'], per['B']))
assert abs(allm['B'] - ns['result']['metrics']['B']['mean']) < 1e-9 and allm['B'] > allm['A'] and five['A'] > five['B'] and lead_a == 4

OUT = R / 'public' / 'anim' / 'rl-evaluation'
BASE, U = 190, 27
X = [22 + i * 62 for i in range(6)]


def scene():
    sc = Scene(bi('Can one game decide who is better?', '一个游戏能决定谁更强吗？'), h=292)
    sc.text('ka', 22, 24, bi('■ program A', '■ 程序 A'), size=14, fill=BLUE, anchor='start', weight=700, o=0)
    sc.text('kb', 130, 24, bi('■ program B', '■ 程序 B'), size=14, fill=PURPLE, anchor='start', weight=700, o=0)
    sc.line('base', 16, BASE, 388, BASE, color=GREY, sw=1.5, o=0)
    for i in range(6):
        for j, k in enumerate('AB'):
            sc.rect(f'{k}{i}', X[i] + j * 22, BASE, 20, 0, fill=BLUE if k == 'A' else PURPLE, rx=3, o=0)
        sc.text(f'g{i}', X[i] + 21, BASE + 20, bi(f'game {i + 1}', f'游戏 {i + 1}'), size=13, fill=GREY, o=0)
    sc.text('big', X[5] + 32, BASE - per['B'][5] * U - 8, f"{per['B'][5]:.1f}", size=14, weight=700, o=0)
    sc.text('avg', 200, 244, '', size=16, weight=700, o=0)
    sc.text('verdict', 200, 272, '', size=14, fill=YELLOW, o=0)

    def bars(hot=(), faded=()):
        out = {}
        for i in range(6):
            for k, c in (('A', BLUE), ('B', PURPLE)):
                h = per[k][i] * U
                out[f'{k}{i}'] = {'o': .2 if i in faded else 1, 'y': BASE - h, 'height': h, 'fill': YELLOW if (k, i) in hot else c}
        return out

    def avg(m, col):
        return {'o': 1, 'fill': col, 'text': bi(f"average: A {m['A']:.2f} · B {m['B']:.2f}", f"平均分：A {m['A']:.2f} · B {m['B']:.2f}")}

    ahead = [('A' if per['A'][i] > per['B'][i] else 'B', i) for i in range(6)]
    sc.change(bi('Two made-up game programs, A and B, each play six games. A taller bar means a better score.',
                 '虚构的两个游戏程序 A 和 B，各玩六个游戏。柱子越高，成绩越好。'),
              {'ka': {'o': 1}, 'kb': {'o': 1}, 'base': {'o': 1}, **{f'g{i}': {'o': 1} for i in range(6)}, **bars(), 'g0': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Compare game by game: A is ahead in {lead_a} games, B in only {6 - lead_a}.',
                 f'一个游戏一个游戏地比：A 在 {lead_a} 个里领先，B 只赢了 {6 - lead_a} 个。'),
              {'g0': {'fill': GREY}, **bars(hot=ahead),
               'verdict': {'o': 1, 'text': bi('yellow bar = winner of that game', '黄柱 = 这个游戏的赢家')}})
    sc.change(bi('But average all six and B comes out far ahead. Its huge score in game 6 does that.',
                 '可是把六个平均一下，B 反而遥遥领先。靠的是游戏 6 那个特别高的分。'),
              {**bars(hot=[('B', 5)]), 'big': {'o': 1, 'fill': YELLOW}, 'avg': avg(allm, YELLOW),
               'verdict': {'text': bi('winner by average: B', '按平均分：B 赢')}})
    sc.change(bi('Set game 6 aside and average the other five. Now A is ahead: the ranking has flipped.',
                 '暂时拿掉游戏 6，只平均其余五个。这下 A 领先了，名次反过来了。'),
              {**bars(faded=(5,)), 'big': {'o': .2, 'fill': GREY}, 'g5': {'fill': YELLOW}, 'avg': avg(five, YELLOW),
               'verdict': {'text': bi('winner without game 6: A', '去掉游戏 6：A 赢')}})
    sc.change(bi('So in this made-up run, do not trust one average alone. Look at each game too.',
                 '所以在这次虚构的实验里，别只信一个平均分，还要逐个游戏看。'),
              {**bars(), 'big': {'o': 1, 'fill': WHITE}, 'g5': {'fill': GREY}, 'avg': avg(allm, WHITE),
               'verdict': {'text': bi('one game carried the average', '一个游戏撑起了整个平均分')}})
    return sc


print(json.dumps({'mean-vs-iqm-trim': scene().write(OUT, 'mean-vs-iqm-trim')}))
