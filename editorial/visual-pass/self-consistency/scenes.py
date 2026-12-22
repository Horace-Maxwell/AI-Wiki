import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('self-consistency')
d = ns['demo']()
p = d['probabilities']
nine = {r['n']: r for r in d['rows']}[9]
one = round(100 * p[0])
indep, shared = round(100 * nine['independent']), round(100 * nine['correlated'])
bad51 = d['wrong_modal_accuracy_n51']
assert bad51 < 0.02

# One real round of nine tries from the article's simulation: the first try is wrong, the vote is right.
ANS = [18, 16, 20]
draws = np.random.default_rng(37).choice(3, size=(20000, 9), p=np.array(p))
for row in draws:
    counts = [int((row == i).sum()) for i in range(3)]
    if row[0] != 0 and counts[0] > max(counts[1:]) + 1:
        break
picks = [ANS[i] for i in row]

OUT = R / 'public' / 'anim' / 'self-consistency'


def scene():
    sc = Scene(bi('Ask many times, then take a vote', '多问几次，然后投票'), h=316)
    sc.text('q', 200, 26, bi('one maths question · right answer: 18', '一道数学题 · 正确答案：18'), size=14, weight=700)
    for k, v in enumerate(picks):
        x = 20 + k * 41
        sc.rect(f'c-{k}', x, 50, 34, 34, fill='#172136', stroke=DIM, sw=1.5, rx=7, o=0)
        sc.text(f't-{k}', x + 17, 73, str(v), size=15, weight=700, o=0)
    for i, a in enumerate(ANS):
        sc.text(f'tally-{i}', 80 + i * 120, 118, bi(f'{a}: {counts[i]} vote' + ('s' if counts[i] != 1 else ''), f'{a}：{counts[i]} 票'), size=14, weight=700, o=0)
    rows = [('one', bi('ask once', '只问一次'), one), ('ind', bi('vote of 9 separate tries', '9 次独立回答投票'), indep),
            ('sh', bi('vote of 9 that copy mistakes', '9 次回答常常一起错'), shared)]
    for j, (k, label, v) in enumerate(rows):
        y = 152 + j * 50
        sc.text(f'l-{k}', 40, y, label, size=13, anchor='start', o=0)
        sc.rect(f'b-{k}', 40, y + 8, 3.2 * v, 18, fill=BLUE, rx=3, o=0)
        sc.text(f'v-{k}', 40 + 3.2 * v + 8, y + 22, bi(f'right {v}%', f'答对 {v}%'), size=13, weight=700, anchor='start', o=0)
    sc.text('warn', 200, 308, bi('', ''), size=14, fill=RED, weight=700, o=0)

    chips = lambda k, **kw: {**{f'c-{i}': {'o': 1, **kw} for i in k}, **{f't-{i}': {'o': 1} for i in k}}
    bar = lambda k, color: {f'l-{k}': {'o': 1}, f'b-{k}': {'o': 1, 'fill': color}, f'v-{k}': {'o': 1, 'fill': color}}

    sc.change(bi(f'A made-up model solves one question. It gets it right only {one}% of the time, and this try is wrong.',
                 f'虚构的模型做一道题。它只有 {one}% 的机会答对，这一次就答错了。'),
              {**chips([0], stroke=YELLOW), **bar('one', YELLOW)})
    sc.change(bi('Self-consistency means: ask the same question again and again, here nine times.',
                 '“自洽性”做法：同一道题反复问，这里问九次。'),
              {**chips(range(9), stroke=YELLOW), 'b-one': {'fill': BLUE}, 'v-one': {'fill': WHITE}})
    right = {f'c-{k}': {'stroke': TEAL if v == 18 else DIM, 'fill': '#1d3d3a' if v == 18 else '#172136'} for k, v in enumerate(picks)}
    sc.change(bi('Then count the answers and keep the most common one. In this round, the vote picks 18, which is right.',
                 '然后数一数，选出现最多的答案。这一轮投票选中 18，答对了。'),
              {**right, **{f'tally-{i}': {'o': 1, 'fill': YELLOW if i == 0 else WHITE} for i in range(3)}})
    sc.change(bi(f'One lucky round proves little. Over all rounds, voting is right {indep}% of the time instead of {one}%.',
                 f'一轮碰巧说明不了什么。算上所有轮次，投票答对 {indep}%，而单次是 {one}%。'),
              {**bar('ind', YELLOW), 'tally-0': {'fill': WHITE}})
    sc.change(bi(f'But tries from one model often repeat the same mistake. Then voting helps less: {shared}%.',
                 f'可同一个模型的回答常常犯同样的错。这样投票帮得就少了：{shared}%。'),
              {**bar('sh', YELLOW), 'b-ind': {'fill': BLUE}, 'v-ind': {'fill': WHITE}})
    sc.change(bi('And if a wrong answer is the model’s favourite, more votes pick it: with 51, it is right under 2%.',
                 '如果模型最爱的是个错答案，票越多越会选它：投 51 次，答对率不到 2%。'),
              {'b-sh': {'fill': BLUE}, 'v-sh': {'fill': WHITE},
               'warn': {'o': 1, 'fill': YELLOW, 'text': bi('favourite answer wrong: more votes hurt', '最爱的答案是错的：越投越糟')}})
    return sc


name = json.loads((Path(__file__).parent / 'placement.json').read_text())[0]['name']
print(json.dumps({name: scene().write(OUT, name)}))
