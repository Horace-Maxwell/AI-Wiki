import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
CARD = '#172136'
ns = article_ns('two-tower-models')
np = ns['np']
users, items, targets = ns['fixture']()


def sketch(steps):
    model = ns['fit'](users, items, targets, steps=steps)[0]
    q = ns['encode'](users, model[0])[0][0]
    v = ns['encode'](items, model[1])[0]
    return [float(a) for a in q], [[float(a) for a in row] for row in v], [float(a) for a in v @ q]


q0, v0, before = sketch(0)
q, v, after = sketch(600)
want = int(targets[0])
top = lambda s: max(range(6), key=s.__getitem__)
assert want == 0 and top(before) != want and top(after) == want
wrong = top(before)
OUT = R / 'public' / 'anim' / 'two-tower-models'
num = lambda x: f'{x:.2f}'.replace('-0.', '−0.') if abs(x) >= .005 else '0.00'

sc = Scene(bi('Matching a person with six items', '给一位用户从六件物品里挑'), h=318)
sc.rect('u', 8, 22, 384, 34, fill=CARD, stroke=BLUE, sw=1.4, rx=8, o=0)
sc.text('un', 20, 44, bi('person', '用户'), size=14, anchor='start', weight=700, o=0)
sc.text('uq', 250, 44, '   '.join(num(x) for x in q0), size=14, fill=BLUE, o=0)
sc.text('h1', 145, 80, bi('four numbers per item', '每件物品四个数'), size=13, fill=GREY, o=0)
sc.text('h2', 340, 80, bi('score', '匹配分'), size=13, fill=GREY, o=0)
for i in range(6):
    y = 88 + i * 32
    sc.rect(f'r{i}', 8, y, 384, 28, fill=CARD, stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text(f'n{i}', 18, y + 19, bi(f'item {i + 1}', f'物品 {i + 1}'), size=13, anchor='start', o=0)
    sc.text(f'v{i}', 170, y + 19, '   '.join(num(x) for x in v0[i]), size=13, fill=TEAL, o=0)
    sc.text(f's{i}', 340, y + 19, num(before[i]), size=14, weight=700, o=0)
sc.text('end', 200, 302, bi('item numbers are stored; only the person is new', '物品的数事先存好，来人时只算用户'), size=13, fill=YELLOW, weight=700, o=0)
rows = {f'{k}{i}': {'o': 1} for k in 'rn' for i in range(6)}
sc.change(bi('A made-up app must pick, from six items, the one that suits this person.',
             '一个虚构的应用，要从六件物品里挑出最适合这位用户的一件。'),
          {**rows, 'u': {'o': 1, 'stroke': YELLOW}, 'un': {'o': 1, 'fill': YELLOW}})
sc.change(bi('One small network turns each item into four numbers. This is done ahead of time and stored.',
             '一个小网络把每件物品变成四个数。这件事事先做好，存起来。'),
          {'u': {'stroke': BLUE}, 'un': {'fill': WHITE}, 'h1': {'o': 1, 'fill': YELLOW},
           **{f'v{i}': {'o': 1, 'fill': YELLOW} for i in range(6)}})
sc.change(bi('When the person arrives, a second network turns what is known about them into four numbers too.',
             '用户来了，另一个网络把关于这个人的信息也变成四个数。'),
          {'h1': {'fill': GREY}, **{f'v{i}': {'fill': TEAL} for i in range(6)}, 'uq': {'o': 1, 'fill': YELLOW}})
sc.change(bi(f'Score: multiply the matching numbers and add. Before training, item {wrong + 1} scores highest, which is wrong.',
             f'打分：对应的数相乘再相加。训练前得分最高的是物品 {wrong + 1}，选错了。'),
          {'uq': {'fill': BLUE}, 'h2': {'o': 1}, **{f's{i}': {'o': 1} for i in range(6)},
           f'r{wrong}': {'stroke': RED}, f's{wrong}': {'o': 1, 'fill': YELLOW}})
s = {f'r{wrong}': {'stroke': DIM}, f'r{want}': {'stroke': YELLOW}, 'uq': {'text': '   '.join(num(x) for x in q)}}
for i in range(6):
    s[f'v{i}'] = {'text': '   '.join(num(x) for x in v[i])}
    s[f's{i}'] = {'text': num(after[i]), 'fill': YELLOW if i == want else WHITE}
sc.change(bi(f'Training changes both networks, so all the numbers change. Now item {want + 1}, the right one, scores highest.',
             f'训练同时调整两个网络，这些数都变了。现在得分最高的是物品 {want + 1}，正是该推给这个人的。'), s)
sc.change(bi('At search time only the person is computed fresh, then compared with the stored item numbers.',
             '查找时只需现算用户这一边，再和存好的物品数字比一比。'),
          {f'r{want}': {'stroke': TEAL}, f's{want}': {'fill': TEAL}, 'end': {'o': 1}})
print(json.dumps({'two-networks-meet-at-a-score': sc.write(OUT, 'two-networks-meet-at-a-score')}))
