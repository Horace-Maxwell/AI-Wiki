import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
# the two-move game from the article's opening paragraph
replies = {'A': [3, 8], 'B': [-2, 11]}
worst = {k: min(v) for k, v in replies.items()}
assert max(worst, key=worst.get) == 'A'

OUT = R / 'public' / 'anim' / 'minimax'
NAME = 'judge-a-move-by-the-worst-reply'
MX = {'A': 108, 'B': 292}
LX = {'A': [62, 154], 'B': [246, 338]}


def sign(v):
    return f'+{v}' if v > 0 else f'−{-v}'


def scene():
    sc = Scene(bi('Judge a move by the reply it allows', '看一步棋，要看对手能怎么回'), h=296)
    sc.rect('root', 150, 8, 100, 34, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('roott', 200, 30, bi('your turn', '轮到你'), size=13, fill=WHITE, weight=700, o=0)
    for k in 'AB':
        sc.line(f'e{k}', 200, 42, MX[k], 96, stroke=DIM, width=2, o=0)
        sc.rect(f'm{k}', MX[k] - 62, 96, 124, 46, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
        sc.text(f'mt{k}', MX[k], 116, bi(f'move {k}', f'走法 {k}'), size=14, fill=WHITE, weight=700, o=0)
        sc.text(f'mv{k}', MX[k], 135, bi('opponent replies', '对手回应'), size=13, fill=GREY, o=0)
        for j, v in enumerate(replies[k]):
            x = LX[k][j]
            sc.line(f'l{k}{j}', MX[k], 142, x, 196, stroke=DIM, width=2, o=0)
            sc.rect(f'c{k}{j}', x - 26, 198, 52, 40, fill='#172136', stroke=BLUE, stroke_width=2, rx=10, o=0)
            sc.text(f'v{k}{j}', x, 223, sign(v), size=15, fill=WHITE, weight=700, o=0)
    sc.text('note', 200, 276, bi('numbers: points you get', '数字：你能得到的分'), size=13, fill=GREY, o=0)

    all_on = {k: {'o': 1} for k in ['root', 'roott', 'note']}
    for k in 'AB':
        for p in ('e', 'm', 'mt', 'mv'):
            all_on[f'{p}{k}'] = {'o': 1}
        for j in (0, 1):
            for p in ('l', 'c', 'v'):
                all_on[f'{p}{k}{j}'] = {'o': 1}
    all_on['root'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('A made-up game: you pick move A or B, then your opponent picks the reply. You want many points.',
                 '虚构小游戏：你先选走法 A 或 B，再由对手选怎么回应。你想多得分。'), all_on)
    sc.change(bi('The 11 under B looks tempting. But you do not choose that reply. Your opponent does.',
                 'B 下面的 11 很诱人。可是选哪个回应的不是你，是对手。'),
              {'root': {'stroke': DIM}, 'cB1': {'stroke': YELLOW, 'stroke-width': 3.5}, 'vB1': {'fill': YELLOW}})
    fa = {'cB1': {'stroke': BLUE, 'stroke-width': 2}, 'vB1': {'fill': WHITE}}
    sc.change(bi('After A, a careful opponent leaves you the smaller number. So move A is worth 3.',
                 '走 A 之后，精明的对手会留给你小的那个数。所以走法 A 值 3。'),
              {**fa, 'lA0': {'stroke': YELLOW, 'stroke-width': 3.5}, 'cA0': {'stroke': YELLOW, 'stroke-width': 3.5},
               'cA1': {'o': 0.35}, 'vA1': {'o': 0.35}, 'mvA': {'text': bi('worth +3', '值 +3'), 'fill': YELLOW}})
    sc.change(bi('After B, the same opponent leaves you −2. So move B is worth −2, whatever the 11 promised.',
                 '走 B 之后，对手同样留给你 −2。所以走法 B 值 −2，11 只是空欢喜。'),
              {'lB0': {'stroke': YELLOW, 'stroke-width': 3.5}, 'cB0': {'stroke': YELLOW, 'stroke-width': 3.5},
               'cB1': {'o': 0.35}, 'vB1': {'o': 0.35}, 'mvB': {'text': bi('worth −2', '值 −2'), 'fill': YELLOW}})
    sc.change(bi('Now you choose: 3 beats −2, so take A. You are sure of at least 3.',
                 '现在轮到你挑：3 比 −2 好，选 A。至少能稳拿 3 分。'),
              {'mA': {'stroke': YELLOW, 'stroke-width': 3.5}, 'eA': {'stroke': YELLOW, 'stroke-width': 3.5},
               'mvA': {'fill': YELLOW}, 'mvB': {'fill': GREY}, 'roott': {'text': bi('pick A', '选 A')}})
    sc.change(bi('This is minimax: assume the best reply against you, then pick the move whose worst case is highest.',
                 '这就是极小化极大：假定对手回得最狠，再选“最坏结果最好”的那一步。'),
              {'mA': {'stroke': TEAL}, 'lB0': {'stroke': DIM}, 'cB0': {'stroke': BLUE}, 'eA': {'stroke': TEAL}, 'mvA': {'fill': TEAL}, 'lA0': {'stroke': TEAL}, 'cA0': {'stroke': TEAL}})
    return sc


print(json.dumps({NAME: scene().write(OUT, NAME)}))
