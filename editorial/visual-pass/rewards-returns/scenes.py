import json, sys
sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ret = article_ns('rewards-returns')['discounted']
SHORT, LONG = [2], [0, 0, 3]
s9, l9 = ret(SHORT, .9), ret(LONG, .9)
S1, L1 = [r - 1 for r in SHORT], [r - 1 for r in LONG]
s_pay, l_pay = ret(S1, .9), ret(L1, .9)

OUT = R / 'public' / 'anim' / 'rewards-returns'
X = [66, 156, 246]


def sign(v):
    return f'+{v}' if v > 0 else f'{v}'


def scene():
    sc = Scene(bi('Why a small fee can change the best route', '为什么一点小扣分会换掉最优路线'), h=288)
    for row, (name, rewards, y) in enumerate([(bi('Short route: 1 move', '短路线：走 1 步'), SHORT, 40),
                                              (bi('Long route: 3 moves', '长路线：走 3 步'), LONG, 150)]):
        sc.text(f'h{row}', 20, y - 12, name, size=14, anchor='start', weight=700, o=0)
        sc.circle(f's{row}', 36, y + 24, 9, fill=GREY, o=0)
        for i, r in enumerate(rewards):
            sc.line(f'l{row}{i}', X[i] - (18 if i == 0 else 20), y + 24, X[i], y + 24, color=GREY, sw=2, o=0)
            sc.rect(f'c{row}{i}', X[i], y, 70, 48, fill='#172136', stroke=DIM, sw=1.5, rx=8, o=0)
            sc.text(f'r{row}{i}', X[i] + 35, y + 30, sign(r), size=17, weight=700, o=0)
        sc.text(f'tl{row}', 358, y + 8, bi('total', '总分'), size=13, fill=GREY, o=0)
        sc.text(f't{row}', 358, y + 34, '', size=20, weight=700, o=0)
    sc.text('note', 200, 236, '', size=14, fill=YELLOW, weight=700, o=0)
    sc.text('note2', 200, 262, bi('More moves, more fees.', '步数越多，扣得越多。'), size=14, o=0)

    def route(row, n):
        return {f'h{row}': {'o': 1}, f's{row}': {'o': 1},
                **{f'{k}{row}{i}': {'o': 1} for k in 'lcr' for i in range(n)}}

    def total(row, v, col, text=None):
        return {f'tl{row}': {'o': 1}, f't{row}': {'o': 1, 'text': text or f'{v:g}', 'fill': col}}

    def cells(row, n, col):
        return {f'c{row}{i}': {'stroke': col} for i in range(n)}

    first = {**route(0, 1), **route(1, 3)}
    for k, v in {**cells(0, 1, YELLOW), **cells(1, 3, YELLOW)}.items():
        first[k] = {**first[k], **v}
    sc.change(bi('Two made-up ways to finish a game. Each box is one move, with the points that move earns.',
                 '虚构的两种通关办法。每个方框是一步，里面是这一步得到的分。'), first)
    sc.change(bi('In this example, later points count for less: each move of waiting keeps only nine tenths.',
                 '在这个例子里，越晚拿到的分越打折：每晚一步，只算原来的十分之九。'),
              {**cells(0, 1, DIM), **cells(1, 3, DIM), 'c12': {'stroke': YELLOW},
               'note': {'o': 1, 'text': bi(f'late 3 counts as 3 × 0.9 × 0.9 = {l9:g}', f'晚到的 3 分 = 3 × 0.9 × 0.9 = {l9:g}')}})
    sc.change(bi(f'Add up each route. The long route is worth {l9:g}, the short one {s9:g}: take the long way.',
                 f'分别算总分。长路线值 {l9:g}，短路线值 {s9:g}：走长路划算。'),
              {**total(0, s9, WHITE), **total(1, l9, YELLOW)})
    sc.change(bi('Now charge 1 point for every move. The long route has to pay three times.',
                 '现在规定每走一步扣 1 分。长路线要被扣三次。'),
              {**{f'r0{i}': {'text': sign(r), 'fill': YELLOW} for i, r in enumerate(S1)},
               **{f'r1{i}': {'text': sign(r), 'fill': YELLOW} for i, r in enumerate(L1)},
               **cells(1, 3, YELLOW), **cells(0, 1, YELLOW), 't0': {'text': '?'}, 't1': {'text': '?', 'fill': WHITE},
               'note': {'text': bi('fee: 1 point per move', '每步扣 1 分')}})
    sc.change(bi('Add up again, shrinking later points as before. The long route drops below zero, so the short one wins.',
                 '照样给晚到的分打折，重新算。长路线跌到零以下，换成短路线胜出。'),
              {**cells(0, 1, DIM), **cells(1, 3, DIM), 'r00': {'fill': WHITE}, **{f'r1{i}': {'fill': WHITE} for i in range(3)},
               **total(0, s_pay, YELLOW), **total(1, l_pay, RED, f'{l_pay:.2f}'),
               'note': {'text': bi(f'short {s_pay:g}  vs  long {l_pay:.2f}', f'短路线 {s_pay:g}，长路线 {l_pay:.2f}')}})
    sc.change(bi('Lesson: the same fee on every move is not the same fee for every route. It can change what is best.',
                 '结论：每步扣一样多，并不等于每条路扣一样多。最优选择可能因此改变。'),
              {'note2': {'o': 1}, **cells(0, 1, TEAL), 't0': {'fill': TEAL}})
    return sc


print(json.dumps({'discount-and-shift-flip': scene().write(OUT, 'discount-and-shift-flip')}))
