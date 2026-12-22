import json, sys

sys.path.insert(0, __file__.rsplit("/", 4)[0] + "/scripts")
from animkit import *

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'representation-geometry'
ns = article_ns('representation-geometry')
np = ns['np']
P = np.array([[0., 0.], [1., 0.], [0., 2.]])          # made-up: cat, dog, car
turned, stretched = P @ ns['Q'], P @ ns['STRETCH']
gaps = lambda M: [round(float(np.linalg.norm(M[0] - M[i])), 3) for i in (1, 2)]
assert gaps(P) == [1, 2] and gaps(turned) == [1, 2] and gaps(stretched) == [5, .4]
S = lambda p: (80 + 58 * float(p[0]), 170 - 58 * float(p[1]))


def scene():
    sc = Scene(bi('Who is the cat’s closest neighbour?', '离猫最近的是谁？'), h=300)
    names = [bi('cat', '猫'), bi('dog', '狗'), bi('car', '汽车')]
    cols = [YELLOW, BLUE, TEAL]
    sc.line('near', *S(P[0]), *S(P[1]), stroke=YELLOW, width=3, o=0)
    for i, (n, c) in enumerate(zip(names, cols)):
        x, y = S(P[i])
        sc.circle(f'd{i}', x, y, 9, fill=c, o=0)
        sc.text(f'l{i}', x if i == 1 else x - 15, y + 28 if i == 1 else y + 5, n, size=14, fill=c, weight=700, anchor='middle' if i == 1 else 'end', o=0)
    sc.text('say', 200, 272, ' ', size=15, weight=700, o=0)

    def place(M):
        out = {}
        for i in range(3):
            x, y = S(M[i])
            out[f'd{i}'] = {'o': 1, 'cx': x, 'cy': y}
            out[f'l{i}'] = {'o': 1, 'x': x, 'y': y + 28} if i == 1 else {'o': 1, 'x': x - 15, 'y': y + 5}
        return out

    def near(M, j):
        x1, y1 = S(M[0])
        x2, y2 = S(M[j])
        return {'near': {'o': 1, 'x1': x1, 'y1': y1, 'x2': x2, 'y2': y2}}

    def say(t, c=YELLOW):
        return {'say': {'o': 1, 'text': t, 'fill': c}}

    gap = lambda a, b: bi(f'cat to dog {a}, cat to car {b}', f'猫到狗 {a}，猫到汽车 {b}')
    sc.change(bi('A made-up map inside a computer: each thing is a dot. Dots close together are treated as alike.',
                 '虚构的一张电脑内部“地图”：每样东西是一个点。靠得近的点，会被当作相似。'),
              {**place(P), 'say': {'o': 1}, **{f'd{i}': {**place(P)[f'd{i}'], 'stroke': YELLOW} for i in range(3)}})
    sc.change(bi('The cat’s closest dot is the dog, at distance 1. The car is twice as far, at 2.',
                 '离猫最近的点是狗，距离 1。汽车远一倍，距离 2。'), {**near(P, 1), **say(gap(1, 2)), **{f'd{i}': {'stroke': BG} for i in range(3)}})
    sc.change(bi('Turn the whole map by a quarter turn. Every dot moves, but no distance changes: still the dog.',
                 '把整张图转四分之一圈。点都挪了位置，距离一点没变：最近的还是狗。'),
              {**place(turned), **near(turned, 1), **say(gap(1, 2))})
    sc.change(bi('Instead, stretch it sideways 5 times and press it flat. Now the car, at 0.4, is much closer than the dog, at 5.',
                 '换个改法：横向拉长到 5 倍，竖向压扁。这下汽车只有 0.4，比距离 5 的狗近得多。'),
              {**place(stretched), **near(stretched, 2), **say(gap(5, 0.4), RED), 'd2': {**place(stretched)['d2'], 'stroke': YELLOW}})
    sc.change(bi('Both changes can be undone, so nothing was lost. Yet here only the turn kept who is near whom.',
                 '两种改法都能复原，信息没有丢。可是在这个例子里，只有旋转保住了“谁离谁近”。'),
              {**say(bi('turn: same neighbour · stretch: new one', '旋转：邻居不变 · 拉伸：邻居换了'), TEAL), 'near': {'stroke': TEAL}})
    return sc


print(json.dumps({'nearest-neighbour-changes': scene().write(OUT, 'nearest-neighbour-changes')}))
