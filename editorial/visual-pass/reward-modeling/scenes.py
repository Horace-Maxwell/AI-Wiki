import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *
import numpy as np

R = Path(__file__).resolve().parents[3]
ns = article_ns('reward-modeling')
d = ns['demo']()
targets, final = d['targets'], d['scores']
assert d['unseen_losses'][0] == d['unseen_losses'][1] or abs(d['unseen_losses'][0] - d['unseen_losses'][1]) < 1e-9


def after(steps):
    """The article's own fit, stopped early."""
    s = ns['fit_scores'](ns['PAIRS'], np.array(targets), steps=steps)
    return s.tolist(), round(100 * float(ns['sigmoid'](s[0] - s[1])))


s0, p0 = after(0)
s1, p1 = after(1)
s3, p3 = after(5)
sf, pf = after(2000)
want = round(100 * targets[0])
assert pf == want == 80

OUT = R / 'public' / 'anim' / 'reward-modeling'
MID, U = 150, 62          # score 0 sits at y=MID, one point is U units
XS = [70, 150, 230]


def Y(s):
    return MID - s * U


def scene():
    sc = Scene(bi('How a model learns to score answers', '模型怎样学会给回答打分'), h=318)
    sc.text('hi', 380, 30, bi('higher score', '分数更高'), size=13, fill=GREY, anchor='end')
    sc.text('lo', 30, 262, bi('lower score', '分数更低'), size=13, fill=GREY, anchor='start')
    for i, n in enumerate('ABC'):
        sc.circle(f'd-{i}', XS[i], Y(0), 17, fill=BLUE)
        sc.text(f'n-{i}', XS[i] - 30, Y(0) + 5, n, size=15, weight=700)
        sc.text(f'v-{i}', XS[i] - 6, Y(0) - 24, '0', size=13, o=0)
    sc.circle('d-3', 320, Y(0), 17, fill=DIM, o=0)
    sc.text('n-3', 290, Y(0) + 5, 'D', size=15, weight=700, o=0)
    sc.text('v-3', 320, Y(0) - 28, '?', size=14, fill=YELLOW, weight=700, o=0)
    sc.text('ppl', 200, 288, bi(f'people pick A over B: {want}% of the time', f'人在 A、B 里选 A：{want}%'),
            size=14, weight=700, o=0)
    sc.text('mdl', 200, 312, bi(f'the model expects: {p0}%', f'模型估计：{p0}%'), size=14, fill=BLUE, weight=700, o=0)

    def move(s, p):
        u = {}
        for i in range(3):
            v = f'{s[i]:+.2f}' if round(s[i], 2) else '0'
            u[f'd-{i}'] = {'cy': Y(s[i])}
            u[f'n-{i}'] = {'y': Y(s[i]) + 5}
            u[f'v-{i}'] = {'o': 1, 'y': Y(s[i]) - 24, 'text': v}
        u['mdl'] = {'o': 1, 'text': bi(f'the model expects: {p}%', f'模型估计：{p}%')}
        return u

    hot = lambda color: {f'd-{i}': {'fill': color} for i in range(3)}

    def both(a, b):
        return {k: {**a.get(k, {}), **b.get(k, {})} for k in set(a) | set(b)}

    sc.change(bi('Three answers to one question, in a made-up example. The model starts by giving all three the score 0.',
                 '虚构例子：同一个问题的三个回答。一开始，模型给三个都打 0 分。'), both(move(s0, p0), hot(YELLOW)))
    sc.change(bi(f'People compare them in pairs. Between A and B they pick A {want}% of the time; the model says {p0}%.',
                 f'人把它们两两比较。A、B 里有 {want}% 选 A；模型却只估计 {p0}%。'),
              both({'ppl': {'o': 1, 'fill': YELLOW}, 'mdl': {'o': 1, 'fill': YELLOW}}, hot(BLUE)))
    sc.change(bi(f'So the scores are nudged to shrink the mismatch: A goes up, C goes down. The model now says {p1}%.',
                 f'于是微调分数来缩小差距：A 上升，C 下降。模型的估计变成 {p1}%。'),
              both(move(s1, p1), {**hot(YELLOW), 'ppl': {'fill': WHITE}}))
    sc.change(bi(f'After more nudges the gap keeps closing: the model says {p3}%.',
                 f'继续微调，差距越来越小：模型估计 {p3}%。'), both(move(s3, p3), {'mdl': {'fill': YELLOW}}))
    sc.change(bi(f'When training ends, the model says {pf}%, matching the people. These scores are the “reward”.',
                 f'训练结束时，模型估计 {pf}%，和人一致。这些分数就是“奖励”。'), both(both(move(sf, pf), hot(TEAL)), {'mdl': {'fill': YELLOW}}))
    sc.change(bi('Answer D was never compared. A score of −4 or +4 fits the choices equally well: it is a blind guess.',
                 '回答 D 从没被比较过。给它 −4 或 +4，都同样符合这些选择：只能瞎猜。'),
              {'d-3': {'o': 1, 'fill': YELLOW}, 'n-3': {'o': 1}, 'v-3': {'o': 1, 'text': '−4 … +4 ?'}})
    return sc


name = json.loads((Path(__file__).parent / 'placement.json').read_text())[0]['name']
print(json.dumps({name: scene().write(OUT, name)}))
