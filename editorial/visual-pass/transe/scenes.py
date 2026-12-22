import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
CARD = '#172136'
ns = article_ns('transe')


def dist(steps):
    E, Rr, train = ns['train_model'](steps=steps)[:3]
    return train, [[float(v) for v in ns['energy'](E, Rr, [(h, r, e) for e in range(6)])] for h, r, _ in train]


train, before = dist(0)
_, after = dist(600)
assert [(h, t) for h, _, t in train] == [(0, 1), (2, 3), (4, 5)]
assert min(range(6), key=before[0].__getitem__) == 0
assert all(min(range(6), key=d.__getitem__) == t for (_, _, t), d in zip(train, after))
OUT = R / 'public' / 'anim' / 'transe'
NAME = 'ABCDEF'
item = lambda i: bi(f'item {NAME[i]}', f'事物 {NAME[i]}')

sc = Scene(bi('Guessing the missing half of a fact', '猜出一条知识缺的那一半'), h=318)
sc.text('fh', 200, 22, bi('three made-up facts, one kind of link', '三条虚构知识，同一种关系'), size=13, fill=GREY, o=0)
for k, (h, _, t) in enumerate(train):
    x = 16 + k * 126
    sc.rect(f'f{k}', x, 32, 116, 32, fill=CARD, stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text(f'ft{k}', x + 58, 53, f'{NAME[h]}  →  {NAME[t]}', size=16, weight=700, o=0)
sc.text('q', 200, 92, bi('A  →  ?', 'A  →  ？'), size=16, weight=700, o=0)
sc.text('ax', 250, 112, bi('how far each guess misses', '每个答案偏得有多远'), size=13, fill=GREY, o=0)
for i in range(6):
    y = 120 + i * 28
    sc.text(f'n{i}', 20, y + 16, item(i), size=13, anchor='start', o=0)
    sc.rect(f'b{i}', 90, y + 3, 1, 17, fill=BLUE, stroke=None, rx=3, o=0)
    sc.text(f'v{i}', 340, y + 16, '', size=13, o=0)
sc.text('end', 200, 306, '', size=13, fill=YELLOW, weight=700, o=0)


def bars(d, hi, col):
    out = {}
    for i, v in enumerate(d):
        c = col if i == hi else BLUE
        out[f'b{i}'] = {'o': 1, 'width': 90 * v, 'fill': c}
        out[f'v{i}'] = {'o': 1, 'text': f'{v:.2f}', 'fill': c if i == hi else WHITE}
    return out


facts = {f'{k}{i}': {'o': 1} for k in ('f', 'ft') for i in range(3)}
sc.change(bi('A program is given three facts. Each says one item is linked to another in the same way.',
             '程序拿到三条知识，每条都说一个事物以同一种方式连着另一个。'),
          {**facts, 'fh': {'o': 1}, **{f'f{k}': {'o': 1, 'stroke': YELLOW} for k in range(3)}})
s = {f'f{k}': {'stroke': DIM} for k in range(3)}
s.update({'f0': {'stroke': YELLOW}, 'q': {'o': 1, 'fill': YELLOW}, **{f'n{i}': {'o': 1} for i in range(6)}})
sc.change(bi('Test: A links to what? Each item is a point, and the link is a step. Start at A, take the step, see who is near.',
             '考题：A 连着谁？每个事物是一个点，关系是一段位移。从 A 出发走这一步，看谁离得近。'), s)
sc.change(bi('Before training the points are random. The nearest guess is A itself, which is wrong.',
             '训练前，点的位置是随机的。最近的答案是 A 自己，猜错了。'),
          {'q': {'fill': WHITE}, 'ax': {'o': 1}, **bars(before[0], 0, YELLOW)})
sc.change(bi('Training nudges the points and the step: true pairs should end up closer than made-up wrong pairs.',
             '训练时不断微调这些点和这段位移：正确的搭配要比故意造的错误搭配更近。'),
          {**bars(after[0], 1, YELLOW), 'f0': {'stroke': TEAL}})
sc.change(bi('Afterwards item B is the nearest, so the guess is now right. The miss is small, not zero.',
             '训练后最近的是事物 B，猜对了。仍有一点偏差，并不是零。'),
          {**bars(after[0], 1, YELLOW), 'q': {'text': bi('A  →  B ✓', 'A  →  B ✓'), 'fill': TEAL}})
sc.change(bi('The same step works for all three facts here. These are practice facts, so it says nothing about new ones.',
             '同一段位移让三条知识都猜对了。但这些是练过的知识，说明不了没见过的。'),
          {**bars(after[0], 1, TEAL), **{f'f{k}': {'stroke': TEAL} for k in range(3)},
           'end': {'o': 1, 'text': bi('trained facts: 3 of 3 guessed right', '练过的知识：3 条全猜对')}})
print(json.dumps({'one-step-links-the-facts': sc.write(OUT, 'one-step-links-the-facts')}))
