import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'n-step-returns'
ns = article_ns('n-step-returns')
d = ns['demo']()
one, two, full = (d['fixed_value_targets'][k][0] for k in ('1', '2', '3'))
assert [round(x, 2) for x in (one, two, full)] == [1.8, 2.25, 3.06]
X = [20, 118, 216, 314]


def scene():
    sc = Scene(bi('Look a few steps, then guess the rest', '先看几步，剩下的靠猜'), h=290)
    names = [bi('place A', '地点 A'), bi('place B', '地点 B'), bi('A again', '又到 A'), bi('the end', '终点')]
    guesses = ['1', '2', '1', '0']
    for i, x in enumerate(X):
        sc.rect(f'n{i}', x, 42, 66, 34, fill='#172136', stroke=DIM, sw=1.5, rx=8, o=0)
        sc.text(f'nt{i}', x + 33, 64, names[i], size=13, weight=700, o=0)
        sc.text(f'g{i}', x + 33, 96, bi(f'guess {guesses[i]}', f'估计 {guesses[i]}'), size=13, fill=GREY, o=0)
    for i, p in enumerate(['0', '1.6', '2']):
        sc.arrow(f'e{i}', X[i] + 68, 59, X[i + 1] - 2, 59, o=0)
        sc.text(f'r{i}', X[i] + 82, 30, f'+{p}', size=13, fill=GREY, weight=700, o=0)
    rows = [('one', 132, bi('look 1 step', '看 1 步'), f'0 + 0.9 × 2 = {one:.2f}'),
            ('two', 176, bi('look 2 steps', '看 2 步'), f'0 + 0.9 × 1.6 + 0.81 × 1 = {two:.2f}'),
            ('all', 220, bi('look to the end', '看到终点'), f'0 + 0.9 × 1.6 + 0.81 × 2 = {full:.2f}')]
    for k, y, a, b in rows:
        sc.rect(f'{k}-r', 14, y, 372, 36, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
        sc.text(f'{k}-a', 26, y + 23, a, size=13, fill=GREY, weight=700, anchor='start', o=0)
        sc.text(f'{k}-b', 374, y + 23, b, size=14, weight=700, anchor='end', o=0)

    base = {f'{p}{i}': {'o': 1} for p in ('n', 'nt', 'g') for i in range(4)}
    base.update({f'{p}{i}': {'o': 1} for p in ('e', 'r') for i in range(3)})
    sc.change(bi('A made-up walk that scores points. We have a rough guess of what each place is worth. How good was the first A?',
                 '虚构的一段路，路上能得分。每个地点值多少，我们先有个粗略估计。最初的 A 到底值多少？'),
              {**base, 'n0': {'o': 1, 'stroke': YELLOW}, 'nt0': {'o': 1, 'fill': YELLOW}})

    def look(k, upto):
        out = {'n0': {'stroke': TEAL}, 'nt0': {'fill': TEAL}}
        for i in range(3):
            c = YELLOW if i < upto else GREY
            out[f'e{i}'] = {'stroke': c}
            out[f'r{i}'] = {'fill': c}
        for i in range(1, 4):
            out[f'n{i}'] = {'stroke': YELLOW if i == upto else DIM}
            out[f'g{i}'] = {'fill': YELLOW if i == upto else GREY}
        for j in ('one', 'two', 'all'):
            if j == k:
                out.update({f'{j}-r': {'o': 1, 'stroke': YELLOW}, f'{j}-a': {'o': 1}, f'{j}-b': {'o': 1, 'fill': YELLOW}})
            else:
                out.update({f'{j}-r': {'stroke': DIM}, f'{j}-b': {'fill': WHITE}})
        return out

    sc.change(bi(f'Look 1 step: take the points won, 0, then trust the guess for B, counted a bit less. Result: {one:.2f}.',
                 f'只看 1 步：记下这步得的 0 分，再相信 B 的估计（打一点折扣）。结果是 {one:.2f}。'), look('one', 1))
    sc.change(bi(f'Look 2 steps: now 1.6 real points are in. Then trust the guess for A. Result: {two:.2f}.',
                 f'看 2 步：真实拿到的 1.6 分也算进来，再相信 A 的估计。结果是 {two:.2f}。'), look('two', 2))
    sc.change(bi(f'Look to the end: only real points, nothing left to guess. Result: {full:.2f}.',
                 f'一直看到终点：全是真实得分，不用再猜。结果是 {full:.2f}。'), look('all', 3))
    end = {f'{j}-b': {'fill': WHITE} for j in ('one', 'two', 'all')}
    end.update({f'{j}-r': {'stroke': TEAL} for j in ('one', 'two', 'all')})
    end.update({f'e{i}': {'stroke': TEAL} for i in range(3)})
    end.update({f'r{i}': {'fill': TEAL} for i in range(3)})
    end.update({'g3': {'fill': GREY}, 'n3': {'stroke': DIM}})
    sc.change(bi('Looking further uses more real points but makes you wait longer. Farther is not always better.',
                 '看得越远，用到的真实得分越多，但也要等得越久。并不是越远越好。'), end)
    return sc


print(json.dumps({'look-then-guess': scene().write(OUT, 'look-then-guess')}))
