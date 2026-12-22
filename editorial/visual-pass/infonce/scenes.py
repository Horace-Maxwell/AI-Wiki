import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'infonce'
import math
import numpy as np

loss = article_ns('infonce')['loss_gradient']
before, after = np.zeros(3), np.array([2.0, 0.0, -1.0])
l0, _, p0 = loss(before)
l1, _, p1 = loss(after)
assert l1 < l0 and p1[0] > p0[0]
NAMES = [bi('true partner', '真正的搭档'), bi('stranger A', '无关项甲'), bi('stranger B', '无关项乙')]
Y = [58, 104, 150]
X0, FULL = 150, 180


def pct(p):
    return f'{100 * p:.0f}%'


def scene():
    sc = Scene(bi('Spot the true partner in a line-up', '从一排候选里认出真搭档'), h=286)
    sc.text('h-n', 20, 28, bi('choice', '候选'), size=13, fill=GREY, anchor='start', o=0)
    sc.text('h-s', 132, 28, bi('score', '打分'), size=13, fill=GREY, anchor='end', o=0)
    sc.text('h-p', X0, 28, bi('share of the model’s bet', '模型把几成把握押给它'), size=13, fill=GREY, anchor='start', o=0)
    for i, (n, y) in enumerate(zip(NAMES, Y)):
        sc.text(f'n{i}', 20, y + 16, n, size=13, anchor='start', o=0)
        sc.text(f's{i}', 132, y + 16, f'{before[i]:.0f}', size=15, weight=700, anchor='end', o=0)
        sc.rect(f'b{i}', X0, y, FULL * p0[i], 24, fill=TEAL if i == 0 else BLUE, o=0)
        sc.text(f'p{i}', X0 + FULL * p0[i] + 8, y + 17, pct(p0[i]), size=14, weight=700, anchor='start', o=0)
    sc.text('pen-l', 20, 218, bi('penalty (smaller is better)', '扣分（越小越好）'), size=14, anchor='start', o=0)
    sc.rect('pen', 20, 230, 250 * l0, 16, fill=RED, o=0)
    sc.text('pen-v', 20 + 250 * l0 + 10, 243, f'{l0:.2f}', size=14, weight=700, anchor='start', o=0)
    sc.text('end', 200, 276, bi('This way of scoring is called InfoNCE.', '这种计分方式叫 InfoNCE。'), size=13, fill=YELLOW, o=0)

    sc.change(bi('A made-up line-up: one item really belongs with our example, two are strangers. The model must pick the partner.',
                 '虚构的一排候选：只有一个和手上的例子是一对，另外两个无关。模型要认出它。'),
              {'h-n': {'o': 1}, 'n0': {'o': 1, 'fill': YELLOW}, 'n1': {'o': 1}, 'n2': {'o': 1}})
    s = {'n0': {'fill': WHITE}, 'h-s': {'o': 1}, 'h-p': {'o': 1}}
    for i in range(3):
        s.update({f's{i}': {'o': 1}, f'b{i}': {'o': 1}, f'p{i}': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('At first all three scores are equal, so the bet is split evenly. That is a blind guess.',
                 '一开始三个分数一样，把握平均分给三个，等于瞎猜。'), s)
    sc.change(bi(f'The penalty measures how little was bet on the true partner. With a blind guess it is {l0:.2f}.',
                 f'扣分看的是押在真搭档上的把握有多少：押得越少扣得越多。现在是 {l0:.2f}。'),
              {'pen-l': {'o': 1}, 'pen': {'o': 1, 'fill': YELLOW}, 'pen-v': {'o': 1, 'fill': YELLOW},
               **{f'p{i}': {'fill': WHITE} for i in range(3)}})
    s = {'pen': {'fill': RED}, 'pen-v': {'fill': WHITE}}
    for i in range(3):
        s[f's{i}'] = {'text': f'{after[i]:.0f}', 'fill': YELLOW}
    sc.change(bi('Suppose training raises the partner’s score and lowers a stranger’s. These are the scores now.',
                 '假设训练把真搭档的分数调高、把无关项乙调低，分数变成这样。'), s)
    s = {}
    for i in range(3):
        s[f's{i}'] = {'fill': WHITE}
        s[f'b{i}'] = {'width': FULL * p1[i]}
        s[f'p{i}'] = {'x': X0 + FULL * p1[i] + 8, 'text': pct(p1[i])}
    s['p0']['fill'] = YELLOW
    s['pen'] = {'width': 250 * l1, 'fill': YELLOW}
    s['pen-v'] = {'x': 20 + 250 * l1 + 10, 'text': f'{l1:.2f}', 'fill': YELLOW}
    sc.change(bi(f'The partner now gets {pct(p1[0])} of the bet, and the penalty shrinks to {l1:.2f}.',
                 f'现在真搭档拿到 {pct(p1[0])} 的把握，扣分缩小到 {l1:.2f}。'), s)
    sc.change(bi('Lesson: the model is trained to give the true partner a higher score than the strangers next to it.',
                 '一句话：训练模型，让真搭档的分数高过摆在旁边的那些无关项。'),
              {'end': {'o': 1}, 'p0': {'fill': WHITE}, 'pen': {'fill': RED}, 'pen-v': {'fill': WHITE}})
    return sc


print(json.dumps({'pick-the-true-partner': scene().write(OUT, 'pick-the-true-partner')}))
