import json, sys

sys.path.insert(0, __file__.rsplit("/", 4)[0] + "/scripts")
from animkit import *

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'object-tracking'
ns = article_ns('object-tracking')
np = ns['np']
A, B = [2, 4], [8, 6]                 # made-up positions of two walkers in the first two pictures
new = [4, 6]                          # the two boxes found in the third picture


def pairs(expected):
    cost = np.array([[abs(e - n) for n in new] for e in expected], float)
    return [new[c] for _, c in ns['assignment'](cost)]


naive = pairs([A[1], B[1]])
guess = [2 * A[1] - A[0], 2 * B[1] - B[0]]
smart = pairs(guess)
assert naive == [4, 6] and guess == [6, 4] and smart == [6, 4]
X = lambda p: 20 + p * 40
YA, YB, YN = 90, 140, 215


def scene():
    sc = Scene(bi('Guess where each one will be next', '先猜每个人下一步在哪'), h=300)
    sc.line('road', 40, 250, 380, 250, stroke=GREY, width=1.3)
    for p in range(1, 10):
        sc.text(f'k{p}', X(p), 270, str(p), size=13, fill=GREY)
    sc.text('road-t', 20, 292, bi('position along a path', '在路上的位置'), size=13, fill=GREY, anchor='start')
    for k, pos, y, c, name in (('a', A, YA, BLUE, bi('1', '1')), ('b', B, YB, TEAL, bi('2', '2'))):
        sc.rect(f'{k}', X(pos[0]) - 17, y - 17, 34, 34, fill=c, rx=17, o=0)
        sc.text(f'{k}-t', X(pos[0]), y + 5, name, size=15, fill=BG, weight=700, o=0)
        sc.rect(f'{k}g', X(guess[0 if k == 'a' else 1]) - 17, y - 17, 34, 34, fill='none', stroke=YELLOW, sw=2.5, rx=17, stroke_dasharray='5 4', o=0)
    for i, p in enumerate(new):
        sc.rect(f'n{i}', X(p) - 17, YN - 17, 34, 34, fill='#172136', stroke=WHITE, sw=2, rx=5, o=0)
        sc.text(f'n{i}-t', X(p), YN + 5, '?', size=15, weight=700, o=0)
    sc.text('head', 200, 36, bi('picture 1', '第 1 张画面'), size=15, weight=700)

    def move(k, p):
        return {k: {'x': X(p) - 17}, f'{k}-t': {'x': X(p)}}

    def show(c=YELLOW):
        return {'a': {'o': 1}, 'a-t': {'o': 1}, 'b': {'o': 1}, 'b-t': {'o': 1}}

    sc.change(bi('A made-up video of two people. The program calls them 1 and 2 and must keep the numbers right.',
                 '一段虚构的视频，里面有两个人。程序把他们叫作 1 号和 2 号，号码不能弄错。'),
              {**show(), 'a': {'o': 1, 'stroke': YELLOW, 'stroke_width': 3}, 'b': {'o': 1, 'stroke': YELLOW, 'stroke_width': 3},
               'head': {'fill': YELLOW}})
    sc.change(bi('In picture 2, person 1 has moved right and person 2 has moved left. They are about to pass each other.',
                 '第 2 张画面里，1 号向右走了，2 号向左走了。两人马上要擦身而过。'),
              {**move('a', A[1]), **move('b', B[1]), 'a': {'x': X(A[1]) - 17, 'stroke': YELLOW},
               'b': {'x': X(B[1]) - 17, 'stroke': YELLOW}, 'head': {'text': bi('picture 2', '第 2 张画面'), 'fill': WHITE}})
    boxes = {f'n{i}': {'o': 1} for i in range(2)}
    boxes.update({f'n{i}-t': {'o': 1} for i in range(2)})
    sc.change(bi('Picture 3 shows two people, but not who is who. “Take whoever is closest to the old spot” gets it wrong.',
                 '第 3 张画面里有两个人，但不知道谁是谁。“挑离原位置最近的”会认错。'),
              {**boxes, 'a': {'stroke': BG}, 'b': {'stroke': BG}, 'head': {'text': bi('picture 3', '第 3 张画面')},
               'n0': {'o': 1, 'stroke': RED}, 'n0-t': {'o': 1, 'text': '1', 'fill': YELLOW},
               'n1': {'o': 1, 'stroke': RED}, 'n1-t': {'o': 1, 'text': '2', 'fill': YELLOW}})
    sc.change(bi('Better: first guess where each will be if they keep walking the same way. The dashed rings are the guesses.',
                 '更好的办法：先猜一猜，如果照原样走，两人会到哪里。虚线圈就是猜的位置。'),
              {'ag': {'o': 1, 'stroke': YELLOW}, 'bg': {'o': 1, 'stroke': YELLOW}, 'n0': {'stroke': WHITE}, 'n1': {'stroke': WHITE},
               'n0-t': {'text': '?', 'fill': WHITE}, 'n1-t': {'text': '?', 'fill': WHITE}})
    sc.change(bi('Now match each guess with the nearest box. The numbers come out the other way round, and correct here.',
                 '再让每个猜测去配最近的框。号码和刚才正好相反，在这个例子里是对的。'),
              {'n0': {'stroke': YELLOW}, 'n1': {'stroke': YELLOW}, 'n0-t': {'text': '2', 'fill': YELLOW},
               'n1-t': {'text': '1', 'fill': YELLOW}})
    sc.change(bi('So a tracker uses movement as a clue, not only position. People who turn suddenly can still fool it.',
                 '所以跟踪时不只看位置，还要看走向。不过突然拐弯的人还是可能骗过它。'),
              {'n0': {'stroke': TEAL}, 'n0-t': {'fill': TEAL}, 'n1': {'stroke': BLUE}, 'n1-t': {'fill': BLUE}})
    return sc


print(json.dumps({'guess-then-match': scene().write(OUT, 'guess-then-match')}))
