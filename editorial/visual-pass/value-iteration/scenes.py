import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
CARD = '#172136'
ns = article_ns('value-iteration')
np = ns['np']
N, PRIZE = 5, 10.0                      # made-up hallway: five squares, a prize beyond the right end
P = np.zeros((N + 1, 2, N + 1))
rewards = np.zeros((N + 1, 2))
for s in range(N):
    P[s, 0, max(s - 1, 0)] = 1         # step left
    P[s, 1, s + 1] = 1                 # step right
P[N, :, N] = 1
rewards[N - 1, 1] = PRIZE
trace = ns['value_iteration'](P, rewards, gamma=.9)['trace']
V = [trace[k]['values'][:N] for k in range(N + 1)]
assert [sum(v > 0 for v in row) for row in V] == list(range(N + 1))
assert trace[N]['greedy_actions'][:N] == [1] * N and abs(V[N][N - 1] - PRIZE) < 1e-9
OUT = R / 'public' / 'anim' / 'value-iteration'

sc = Scene(bi('A prize’s worth spreads backwards', '奖励的价值一格格往回传'), h=290)
sc.text('h', 180, 40, bi('a made-up hallway', '一条虚构的走廊'), size=13, fill=GREY, o=0)
for i in range(N):
    x = 16 + i * 66
    sc.rect(f'q{i}', x, 120, 58, 58, fill=CARD, stroke=DIM, sw=1.5, rx=8, o=0)
    sc.text(f'v{i}', x + 29, 155, '0', size=18, weight=700, o=0)
    sc.arrow(f'a{i}', x + 12, 196, x + 46, 196, color=TEAL, o=0)
sc.rect('pz', 346, 120, 46, 58, fill=CARD, stroke=YELLOW, sw=1.8, rx=8, o=0)
sc.text('pzt', 369, 145, bi('prize', '奖励'), size=13, fill=YELLOW, o=0)
sc.text('pzv', 369, 167, '10', size=17, fill=YELLOW, weight=700, o=0)
sc.text('round', 200, 92, '', size=14, weight=700, o=0)
sc.text('rule', 200, 236, bi('each square further from the prize: × 0.9', '离奖励每远一格：× 0.9'), size=13, fill=GREY, o=0)
on = {f'{k}{i}': {'o': 1} for k in 'qv' for i in range(N)}
on.update({'h': {'o': 1}, 'pz': {'o': 1}, 'pzt': {'o': 1}, 'pzv': {'o': 1}})
for i in range(N):
    on[f'v{i}'] = {'o': 1, 'fill': YELLOW}
sc.change(bi('Stepping off the right end wins a prize of 10. How much is it worth to stand on each square? Start at 0.',
             '从右端走出去能得到 10 分奖励。站在每一格值多少？先都记 0。'), on)
CAPS = [
    bi('Round 1: only the square beside the prize can reach it in one step, so it is now worth 10.',
       '第 1 轮：只有紧挨奖励的那一格能一步拿到，于是它值 10。'),
    bi('Round 2: its neighbour is one step further away. A later prize counts a little less: 0.9 × 10 = 9.',
       '第 2 轮：它左边那格远了一步。晚到手的奖励要打点折：0.9 × 10 = 9。'),
    bi('Rounds 3 to 5: each round the news travels one more square back, shrinking a little each time.',
       '第 3 到 5 轮：每一轮消息再往回传一格，每传一格就小一点。'),
]
for n, k in enumerate((1, 2, N)):
    s = {'round': {'o': 1, 'text': bi(f'round {k}', f'第 {k} 轮')}}
    for i in range(N):
        fresh = V[k][i] > 0 and V[[0, 1, 2][n]][i] == 0
        s[f'v{i}'] = {'text': f'{V[k][i]:.2f}'.rstrip('0').rstrip('.'), 'fill': YELLOW if fresh else WHITE}
        s[f'q{i}'] = {'stroke': YELLOW if fresh else DIM}
    if k == 2:
        s['rule'] = {'o': 1, 'fill': YELLOW}
    if k == N:
        s['rule'] = {'fill': GREY}
    sc.change(CAPS[n], s)
s = {f'q{i}': {'stroke': DIM} for i in range(N)}
s.update({f'v{i}': {'fill': WHITE} for i in range(N)})
s.update({f'a{i}': {'o': 1, 'stroke': YELLOW} for i in range(N)})
sc.change(bi('Now the way is clear from any square: step towards the neighbour worth more. That is value iteration.',
             '现在从哪一格出发都知道怎么走：往价值更高的邻格去。这就是价值迭代。'), s)
print(json.dumps({'worth-flows-back-from-the-prize': sc.write(OUT, 'worth-flows-back-from-the-prize')}))
