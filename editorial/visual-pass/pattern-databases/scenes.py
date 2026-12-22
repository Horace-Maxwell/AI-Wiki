import json, sys

sys.path.insert(0, __file__.rsplit("/", 4)[0] + "/scripts")
from animkit import *

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'pattern-databases'
ns = article_ns('pattern-databases')
board = (0, 5, 4, 2, 1, 3)
v = ns['lookup'](board, ns['ordinary'])
real = ns['build_pdb']((1, 2, 3, 4, 5))[ns['project'](board, (1, 2, 3, 4, 5))]
assert v == (7, 9, 5) and real == 11
XY = [(110 + 62 * (i % 3), 26 + 62 * (i // 3)) for i in range(6)]


def scene():
    sc = Scene(bi('A small puzzle gives a safe hint', '小谜题给出靠得住的提示'), h=300)
    for i, t in enumerate(board):
        x, y = XY[i]
        sc.rect(f'c{i}', x, y, 56, 56, fill='#172136' if t else BG, stroke=DIM, sw=1.6, rx=8, o=0)
        sc.text(f't{i}', x + 28, y + 36, str(t) if t else ' ', size=20, weight=700, o=0)
    rows = [('p0', 170, bi('watch only tiles 1, 2', '只盯着 1、2'), v[0]), ('p1', 204, bi('watch only tiles 3, 4', '只盯着 3、4'), v[1]),
            ('p2', 238, bi('watch only tile 5', '只盯着 5'), v[2])]
    for k, y, name, n in rows:
        sc.rect(k, 30, y, 340, 30, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
        sc.text(f'{k}-a', 42, y + 20, name, size=13, fill=GREY, anchor='start', o=0)
        sc.text(f'{k}-b', 358, y + 20, bi(f'{n} moves', f'{n} 步'), size=14, weight=700, anchor='end', o=0)
    sc.text('end', 200, 290, ' ', size=15, weight=700, o=0)

    def tiles(watch, c=YELLOW):
        out = {}
        for i, t in enumerate(board):
            hot = t in watch
            out[f'c{i}'] = {'o': 1, 'stroke': c if hot else DIM}
            out[f't{i}'] = {'o': 1, 'text': (str(t) if (hot or not watch) else '?') if t else ' ', 'fill': c if hot else WHITE}
        return out

    def row(k, c=YELLOW):
        return {k: {'o': 1, 'stroke': c}, f'{k}-a': {'o': 1}, f'{k}-b': {'o': 1, 'fill': c}}

    calm = lambda k: {k: {'stroke': DIM}, f'{k}-b': {'fill': WHITE}}
    sc.change(bi('A sliding puzzle: push tiles into the gap until the numbers are in order. From here, how many moves at least?',
                 '滑块游戏：把方块推进空格，直到数字按顺序排好。从现在算起，至少要几步？'),
              tiles((1, 2, 3, 4, 5)))
    sc.change(bi('Make it simpler: care only about tiles 1 and 2. That small puzzle, solved in advance, needs 7 moves.',
                 '把问题变简单：只管 1 和 2。这个小谜题事先解过并记下，需要 7 步。'),
              {**tiles((1, 2)), **row('p0')})
    sc.change(bi('The full puzzle must do at least that much too, so 7 is a safe floor. Tiles 3 and 4 give 9.',
                 '完整的谜题至少也得做到这一点，所以 7 是保底数。只看 3 和 4，则是 9。'),
              {**tiles((3, 4)), **calm('p0'), **row('p1')})
    sc.change(bi('Tile 5 alone gives 5. These counts share moves, so do not add them. Keep the largest: 9.',
                 '只看 5 则是 5。这几个数里有重复计算的步子，不能相加，取最大的：9。'),
              {**tiles((5,)), **calm('p1'), **row('p2'), 'p1': {'stroke': TEAL}, 'p1-b': {'fill': TEAL},
               'end': {'o': 1, 'text': bi('at least 9 moves', '至少 9 步'), 'fill': TEAL}})
    sc.change(bi(f'Solving the whole puzzle shows it takes {real}. The hint of 9 never overshot, and it was ready at once.',
                 f'把整个谜题解出来，实际要 {real} 步。提示的 9 没有超过它，而且一查就有。'),
              {**tiles((1, 2, 3, 4, 5), WHITE), **calm('p2'),
               'end': {'o': 1, 'text': bi(f'hint 9 ≤ real {real}', f'提示 9 ≤ 实际 {real}'), 'fill': YELLOW}})
    return sc


print(json.dumps({'small-puzzle-hint': scene().write(OUT, 'small-puzzle-hint')}))
