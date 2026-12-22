import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('mcts')
runs = {}
for n in (2, 8, 32, 128):
    res = ns['search'](4, n)
    runs[n] = {e['action']: (e['visits'], round((e['mean'] + 1) * e['visits'] / 2)) for e in res['edges']}
assert runs[2] == {1: (1, 1), 2: (1, 0)}
assert ns['search'](4, 128)['action'] == 1 and ns['exact_value'](3) == -1

OUT = R / 'public' / 'anim' / 'mcts'
NAME = 'tries-pile-up-on-the-better-move'
BX, BW = 26, 348
ROWS = {1: 120, 2: 196}


def scene():
    sc = Scene(bi('Finding a good move by trying games', '靠反复试玩找出好走法'), h=300)
    for k in range(4):
        sc.circle(f'st{k}', 158 + 28 * k, 24, 10, fill=WHITE, o=0)
    sc.text('rule', 200, 62, bi('take 1 or 2; the last stone wins', '每次拿 1 或 2 颗，拿到最后一颗赢'), size=13, fill=GREY, o=0)
    for a, name in ((1, bi('move A: take 1', '走法甲：拿 1 颗')), (2, bi('move B: take 2', '走法乙：拿 2 颗'))):
        y = ROWS[a]
        sc.text(f'm{a}', BX, y - 10, name, size=14, fill=WHITE, weight=700, anchor='start', o=0)
        sc.text(f's{a}', BX + BW, y - 10, '', size=13, fill=GREY, anchor='end', o=0)
        sc.rect(f'bg{a}', BX, y, BW, 26, fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
        sc.rect(f'tr{a}', BX, y, 1, 26, fill='#3a4866', rx=4, o=0)
        sc.rect(f'wn{a}', BX, y, 1, 26, fill=TEAL, rx=4, o=0)
    sc.text('key', 200, 252, bi('bar length: share of the tries; green: wins', '长条：占全部尝试的多少；绿色：赢的'), size=13, fill=GREY, o=0)
    sc.text('tot', 200, 282, '', size=14, fill=YELLOW, weight=700, o=0)

    def show(n):
        out = {'tot': {'o': 1, 'text': bi(f'{n} practice games', f'试玩 {n} 局')}, 'key': {'o': 1}}
        for a in (1, 2):
            v, w = runs[n][a]
            out[f'bg{a}'] = {'o': 1}
            out[f'tr{a}'] = {'o': 1, 'width': BW * v / n}
            out[f'wn{a}'] = {'o': 1 if w else 0, 'width': max(1, BW * w / n)}
            out[f's{a}'] = {'o': 1, 'text': bi(f'tried {v}, won {w}', f'试 {v} 次，赢 {w} 次'), 'fill': YELLOW}
        return out

    head = {f'st{k}': {'o': 1} for k in range(4)}
    head.update({'rule': {'o': 1}, 'm1': {'o': 1, 'fill': YELLOW}, 'm2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Four stones, two players. You may take one or two. Which first move is better?',
                 '四颗石子，两人轮流拿，每次一或两颗。第一步拿几颗更好？'), head)
    sc.change(bi('A program does not know. It tries each move once and plays the game out at random: A won, B lost.',
                 '程序并不知道。它先把两种走法各试一次，之后随机下完：甲赢，乙输。'),
              {'m1': {'fill': WHITE}, 'm2': {'fill': WHITE}, **show(2)})
    sc.change(bi('Each new game goes to a move that has done well, or has hardly been tried. Here A gets most of them.',
                 '每开一局，它优先选成绩好或还没怎么试过的走法。这里甲分到了大部分。'), show(8))
    sc.change(bi('More games, same habit. Move B is still checked now and then, in case it was just unlucky.',
                 '局数增加，习惯不变。乙仍然偶尔被再试一下，万一之前只是运气差。'),
              {**show(32), 'm2': {'fill': YELLOW}})
    sc.change(bi(f'After 128 games, almost all went to A. The program now picks the most tried move: take one.',
                 f'试了一百二十八局，几乎都给了甲。最后选试得最多的走法：拿一颗。'),
              {**show(128), 'm2': {'fill': WHITE}, 'm1': {'fill': YELLOW}})
    sc.change(bi('Indeed: leave your opponent three stones, play well, and you win. In this small game, the tries found it.',
                 '的确，给对手留下三颗，之后下对就必胜。在这个小游戏里，试玩找到了它。'),
              {'st3': {'fill': '#3a4866'}, 'tot': {'fill': WHITE}, 'm1': {'fill': TEAL}, 's1': {'fill': WHITE}, 's2': {'fill': WHITE}})
    return sc


print(json.dumps({NAME: scene().write(OUT, NAME)}))
