import json, sys
sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *
import numpy as np

R = Path(__file__).resolve().parents[3]
ns = article_ns('rnnt')
acoustic = np.array([[.3, .1, -.2], [-.1, .2, .4]])          # the article's example inputs
prediction = np.array([[.1, .2, 0], [.2, -.1, .3], [.4, .1, -.2]])
enum = ns['enumerate_alignments'](ns['additive_joiner'](acoustic, prediction), [1, 1])
p = [a['probability'] for a in enum['alignments']]
total = enum['probability']
p01 = p[0] + p[1]
assert len(p) == 3 and abs(sum(p) - total) < 1e-12

OUT = R / 'public' / 'anim' / 'rnnt'
GX, GY = [84, 200, 316], [190, 128, 66]
# (slices used, letters written) visited by each of the three routes, in the program's order
ROUTES = [[(0, 0), (0, 1), (0, 2), (1, 2), (2, 2)],
          [(0, 0), (0, 1), (1, 1), (1, 2), (2, 2)],
          [(0, 0), (1, 0), (1, 1), (1, 2), (2, 2)]]
MOVES = [bi('a, a, next, next', 'a、a、下一段、下一段'), bi('a, next, a, next', 'a、下一段、a、下一段'),
         bi('next, a, a, next', '下一段、a、a、下一段')]


def path(r):
    return 'M ' + ' L '.join(f'{GX[t]} {GY[u]}' for t, u in ROUTES[r])


def scene():
    sc = Scene(bi('Three ways to write “aa” from two sounds', '两段声音写出“aa”的三种走法'), h=300)
    for t in range(3):
        sc.line(f'gv{t}', GX[t], GY[0], GX[t], GY[2], color=DIM, sw=1.3, o=0)
        sc.line(f'gh{t}', GX[0], GY[t], GX[2], GY[t], color=DIM, sw=1.3, o=0)
    for u, lab in enumerate([bi('nothing', '空'), bi('a', 'a'), bi('aa', 'aa')]):
        sc.text(f'u{u}', 32, GY[u] + 5, lab, size=14, o=0)
    sc.text('s1', 142, 214, bi('sound slice 1', '第 1 段声音'), size=13, fill=GREY, o=0)
    sc.text('s2', 258, 214, bi('sound slice 2', '第 2 段声音'), size=13, fill=GREY, o=0)
    sc.text('how', 200, 30, bi('up = write “a” · right = go to next slice', '向上 = 写一个 a · 向右 = 换下一段'), size=14, o=0)
    for r in range(3):
        sc.path(f'p{r}', path(r), stroke=YELLOW, width=5, o=0)
    sc.circle('dot', GX[0], GY[0], 9, fill=WHITE, o=0)
    sc.circle('goal', GX[2], GY[2], 13, fill=TEAL, o=0)
    sc.text('moves', 200, 246, '', size=14, fill=YELLOW, weight=700, o=0)
    sc.text('sum', 200, 276, '', size=15, weight=700, o=0)

    base = {**{f'g{k}{t}': {'o': 1} for k in 'vh' for t in range(3)}, **{f'u{u}': {'o': 1} for u in range(3)},
            's1': {'o': 1}, 's2': {'o': 1}}
    sc.change(bi('A computer hears two slices of sound and should write “aa”. It moves through this small map.',
                 '电脑听到两段声音，应该写出“aa”。它要在这张小地图上走过去。'),
              {**base, 'how': {'o': 1, 'fill': YELLOW}, 'dot': {'o': 1}, 'goal': {'o': 1}})

    def route(r, running):
        out = {f'p{k}': {'o': 1 if k == r else 0, 'stroke': YELLOW} for k in range(3)}
        out.update({'dot': {'cx': GX[2], 'cy': GY[2]}, 'how': {'fill': WHITE},
                    'moves': {'o': 1, 'text': MOVES[r]},
                    'sum': {'o': 1, 'fill': YELLOW if r == 2 else WHITE, 'text': running}})
        return out

    sc.change(bi('Route 1 writes both letters during the first slice. “Next” can then be said twice.',
                 '走法 1：在第一段就把两个字母写完，然后连说两次“下一段”。'),
              route(0, bi(f'chance of this route: {p[0]:.4f}', f'这条走法的概率：{p[0]:.4f}')))
    sc.change(bi('Route 2 writes one letter in each slice. It spells the same “aa”.',
                 '走法 2：每段各写一个字母，拼出的还是“aa”。'),
              route(1, bi(f'two routes so far: {p01:.4f}', f'两条走法合计：{p01:.4f}')))
    sc.change(bi('Route 3 writes nothing in the first slice, then both letters in the second.',
                 '走法 3：第一段什么也不写，到第二段连写两个字母。'),
              route(2, bi(f'all three routes: {total:.4f}', f'三条走法合计：{total:.4f}')))
    sc.change(bi('The computer is not told which route is true. So it adds up the chances of all three.',
                 '电脑并不知道哪条走法是真的，所以把三条的概率加起来。'),
              {**{f'p{k}': {'o': .6, 'stroke': YELLOW} for k in range(3)},
               'moves': {'text': bi('every route ends with “next”', '每条走法最后都是“下一段”')},
               'sum': {'fill': TEAL, 'text': bi(f'chance of “aa”: {total:.4f}', f'写出“aa”的概率：{total:.4f}')}})
    return sc


print(json.dumps({'lattice-path-walk': scene().write(OUT, 'lattice-path-walk')}))
