import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
CARD = '#172136'
ns = article_ns('trpo')
theta, steps = [0., 0.], []
for _ in range(12):
    theta, info = ns['trust_step'](theta, ns['batch'](theta))
    steps.append((theta, info))
first, info1 = steps[0]
assert info1['accepted'] and info1['fraction'] == 1.0
start = ns['batch']([0., 0.])
big, half, ok = [ns['mean_kl']([f * a for a in first], start) for f in (4, 2, 1)]
LIMIT = 0.01
assert big > half > LIMIT > ok


def right(th):
    """Chance of the rewarded move in each of the three situations."""
    out = []
    for x, (r0, r1) in zip(ns['FEATURES'], ns['REWARDS']):
        p = ns['sigmoid'](ns['dot'](th, x))
        out.append(p if r1 > r0 else 1 - p)
    return out


def pct(v):
    return bi('over 99%', '超过 99%') if v > 0.995 else f'{v:.0%}'


now, one, many = right([0., 0.]), right(first), right(steps[-1][0])
OUT = R / 'public' / 'anim' / 'trpo'

sc = Scene(bi('Improving one careful step at a time', '一次只改一小步地变好'), h=318)
sc.text('h', 200, 22, bi('chance of picking the right move', '选对动作的机会'), size=13, fill=GREY, o=0)
for i in range(3):
    y = 34 + i * 38
    sc.text(f'n{i}', 14, y + 19, bi(f'situation {i + 1}', f'情况 {i + 1}'), size=13, anchor='start', o=0)
    sc.rect(f't{i}', 100, y, 214, 28, fill=CARD, stroke=DIM, sw=1.1, rx=5, o=0)
    sc.rect(f'b{i}', 100, y, 214 * now[i], 28, fill=BLUE, stroke=None, rx=5, o=0)
    sc.text(f'v{i}', 320, y + 19, f'{now[i]:.0%}', size=14, anchor='start', weight=700, o=0)
sc.text('mh', 200, 170, bi('how far the behaviour moved, on average', '行为平均改变了多少'), size=13, fill=GREY, o=0)
SC = 300 / big
sc.rect('mt', 40, 182, 300, 20, fill=CARD, stroke=DIM, sw=1.1, rx=5, o=0)
sc.rect('mf', 40, 182, 1, 20, fill=RED, stroke=None, rx=5, o=0)
sc.line('lim', 40 + LIMIT * SC, 176, 40 + LIMIT * SC, 212, stroke=YELLOW, sw=2.5, o=0)
sc.text('limt', 40, 232, bi(f'yellow line: the limit, {LIMIT}', f'黄线是上限 {LIMIT}'), size=13, fill=YELLOW, anchor='start', o=0)
sc.text('mv', 360, 232, '', size=15, anchor='end', weight=700, o=0)
sc.text('verdict', 200, 268, '', size=15, weight=700, o=0)
sc.text('end', 200, 300, bi('the limit is an average, not for every case', '上限管的是平均值，不是每一种情况'), size=13, fill=GREY, o=0)
on = lambda *i: {x: {'o': 1} for x in i}
rows = on('h', *[f'{k}{i}' for k in 'ntbv' for i in range(3)])
sc.change(bi('A made-up task with three situations. At the start, the program picks the right move half of the time.',
             '一个虚构任务，有三种情况。一开始，程序只有一半机会选对。'),
          {**rows, **{f'b{i}': {'o': 1, 'fill': YELLOW} for i in range(3)}})
meter = on('mh', 'mt', 'lim', 'limt')
sc.change(bi('Imagine a big change to its habits. A yardstick for “how differently it now acts” shoots past the limit.',
             '设想把习惯改一大步。衡量“做法变了多少”的数值一下冲过了上限。'),
          {**{f'b{i}': {'fill': BLUE} for i in range(3)}, **meter, 'mf': {'o': 1, 'width': big * SC},
           'mv': {'o': 1, 'text': f'{big:.2f}', 'fill': YELLOW},
           'verdict': {'o': 1, 'text': bi('too far: do not take it ✗', '改得太多：不接受 ✗'), 'fill': RED}})
sc.change(bi('So halve the step and measure again. It is still past the limit, so halve it once more.',
             '那就把步子减半再量一次。还是超过上限，于是再减半。'),
          {'mf': {'width': half * SC}, 'mv': {'text': f'{half:.3f}', 'fill': YELLOW},
           'verdict': {'text': bi('still too far ✗', '还是太多 ✗')}})
sc.change(bi('Now the change is within the limit and the expected reward goes up, so this smaller step is taken.',
             '这一步没超上限，预计得分也提高了，于是采用这小一步。'),
          {'mf': {'width': ok * SC, 'fill': TEAL}, 'mv': {'text': f'{ok:.4f}', 'fill': TEAL},
           'verdict': {'text': bi('inside the limit: take it ✓', '在上限以内：采用 ✓'), 'fill': TEAL},
           **{f'b{i}': {'width': 214 * one[i], 'fill': YELLOW} for i in range(3)},
           **{f'v{i}': {'text': f'{one[i]:.0%}', 'fill': YELLOW} for i in range(3)}})
sc.change(bi(f'After {len(steps)} such checked steps, it almost always picks the right move in this small task.',
             f'这样一步一检查，走了 {len(steps)} 步之后，在这个小任务里几乎总能选对。'),
          {**{f'b{i}': {'width': 214 * many[i], 'fill': YELLOW} for i in range(3)},
           **{f'v{i}': {'text': pct(many[i]), 'fill': YELLOW} for i in range(3)},
           'mf': {'width': max(1, steps[-1][1]['kl'] * SC)}, 'mv': {'text': f'{steps[-1][1]["kl"]:.4f}', 'fill': WHITE},
           'verdict': {'text': bi('last step: inside the limit ✓', '最后一步：在上限以内 ✓')}})
sc.change(bi('Try a step, check how far behaviour moves, shrink if needed. A rare situation can still change a lot.',
             '试一步，量一量做法变了多少，超了就缩小。不过罕见情况仍可能变化很大。'),
          {'end': {'o': 1, 'fill': YELLOW}, **{f'b{i}': {'fill': TEAL} for i in range(3)}, **{f'v{i}': {'fill': TEAL} for i in range(3)}})
print(json.dumps({'halve-the-step-until-safe': sc.write(OUT, 'halve-the-step-until-safe')}))
