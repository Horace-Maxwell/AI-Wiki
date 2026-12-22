import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
CARD = '#172136'
ns = article_ns('simulated-annealing')
E = (5, 3, 1, 4, 6, 2, 0, 3)          # made-up heights of a walk
start, seed = 2, 4
run = ns['anneal'](E, start, steps=400, seed=seed)
path = [row[0] for row in run['trace']]
low = E.index(min(E))
assert run['state'] == low == run['best'] and E[start - 1] > E[start] < E[start + 1]
top = path.index(4)
assert max(path[:top]) == 3 and path[top + 1] in (3, 5) and low not in path[:top]
hot, cold = ns['acceptance'](E[3] - E[2], 8.0), ns['acceptance'](E[3] - E[2], 0.5)
OUT = R / 'public' / 'anim' / 'simulated-annealing'
X = lambda i: 40 + i * 46
Y = lambda h: 214 - h * 20

sc = Scene(bi('A walker looking for the lowest ground', '雾里找最低处的行人'), h=312)
for i, h in enumerate(E):
    sc.rect(f'g{i}', X(i) - 19, Y(h), 38, 222 - Y(h), fill='#2a3756', stroke=None, rx=4, o=0)
    sc.text(f'h{i}', X(i), 242, str(h), size=14, fill=GREY, o=0)
sc.text('hl', 200, 262, bi('height of each spot', '每个位置的高度'), size=13, fill=GREY, o=0)
sc.circle('me', X(start), Y(E[start]) - 10, 8, fill=YELLOW, o=0)
sc.text('low', X(low), Y(E[low]) - 26, bi('lowest', '最低'), size=13, fill=TEAL, weight=700, o=0)
sc.text('cl', 200, 26, '', size=13, fill=GREY, o=0)
sc.rect('mt', 100, 38, 200, 14, fill=CARD, stroke=DIM, sw=1.2, rx=7, o=0)
sc.rect('mf', 100, 38, 200 * hot, 14, fill=YELLOW, stroke=None, rx=7, o=0)
sc.text('pc', 312, 50, '', size=14, anchor='start', weight=700, o=0)
sc.text('end', 200, 296, bi('Bold first, careful later', '先大胆，后谨慎'), size=15, fill=YELLOW, weight=700, o=0)
at = lambda i: {'cx': X(i), 'cy': Y(E[i]) - 10}
ground = {f'{k}{i}': {'o': 1} for k in 'gh' for i in range(len(E))}
sc.change(bi('A made-up walk in thick fog. The walker wants the lowest spot, and can only try one step left or right.',
             '一个虚构的场景：浓雾里，行人想找最低处，每次只能试着向左或向右迈一步。'),
          {**ground, 'hl': {'o': 1}, 'me': {'o': 1, 'fill': YELLOW}})
sc.change(bi('Rule one: only step down. Here both neighbours are higher, so the walker is stuck, short of the lowest spot.',
             '规则一：只往低处走。可左右两边都更高，行人就卡住了，到不了真正的最低处。'),
          {f'g{start-1}': {'fill': RED}, f'g{start+1}': {'fill': RED}, 'low': {'o': 1, 'fill': YELLOW}})
sc.change(bi(f'New rule: sometimes accept a step up. When bold, a step up of {E[3]-E[2]} is taken about {hot:.0%} of the time.',
             f'新规则：偶尔也肯往高处走。胆子大时，升高 {E[3]-E[2]} 的一步约有 {hot:.0%} 的机会被接受。'),
          {f'g{start-1}': {'fill': '#2a3756'}, f'g{start+1}': {'fill': YELLOW}, 'low': {'fill': TEAL},
           'cl': {'o': 1, 'text': bi(f'chance of taking a step up of {E[3]-E[2]}', f'接受升高 {E[3]-E[2]} 的机会')},
           'mt': {'o': 1}, 'mf': {'o': 1}, 'pc': {'o': 1, 'text': f'{hot:.0%}'}})
sc.change(bi('While still bold, this walker climbs over the hill. Going uphill for a while opens the way.',
             '趁胆子还大，这次行人爬过了山头。暂时走高一点，路才打得开。'),
          {'me': at(5), f'g{start+1}': {'fill': '#2a3756'}, 'g5': {'fill': YELLOW}})
sc.change(bi(f'Bit by bit the walker grows careful. Later the same step up is taken only about {cold:.1%} of the time.',
             f'行人的胆子一点点变小。到后来，同样的一步只有约 {cold:.1%} 的机会被接受。'),
          {'g5': {'fill': '#2a3756'}, 'mf': {'width': max(3, 200 * cold)}, 'pc': {'text': f'{cold:.1%}', 'fill': YELLOW}})
sc.change(bi('In this run the walker settles in the lowest spot. Other runs can end elsewhere: there is no guarantee.',
             '这一次，行人最后停在了最低处。换一次运气可能停在别处，并没有保证。'),
          {'me': at(low), f'g{low}': {'fill': TEAL}, 'pc': {'fill': WHITE}, 'end': {'o': 1}})
print(json.dumps({'walker-crosses-a-hill': sc.write(OUT, 'walker-crosses-a-hill')}))
