import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'inverse-rl'
import random

ns = article_ns('inverse-rl')
r = ns['experiment']()
F, counts, N = r['features'], r['demo_counts'], r['demonstrations']
obs = ns['sample'](r['true_probabilities'], N, random.Random(0))
assert [obs.count(i) for i in range(4)] == counts and sum(counts) == N


def at(steps):
    w = ns['fit'](obs, F, steps=steps)['weights'] if steps else [0.0, 0.0, 0.0]
    return w, ns['distribution'](w, F)[0]


(w0, p0), (w1, p1), (w2, p2) = at(0), at(10), at(800)
expected_walks = [round(p * N) for p in p0 + p1 + p2]
assert w2[0] > 0 > w2[1] and abs(p2[3] - counts[3] / N) < 0.02
Y = [62, 100, 138, 176]
BX, FULL = 196, 150


def scene():
    sc = Scene(bi('Guessing likes from the routes taken', '看走哪条路，猜出喜好'), h=326)
    for x, t in ((48, bi('route', '路线')), (104, bi('shade', '树荫')), (158, bi('crowd', '人挤'))):
        sc.text(f'h{x}', x, 24, t, size=13, fill=GREY)
    sc.text('h-w', BX, 16, bi('grey: really walked', '灰条：实际走的'), size=13, fill=GREY, anchor='start', o=0)
    sc.text('h-g', BX, 36, bi('blue: program’s guess', '蓝条：程序猜的'), size=13, fill=BLUE, anchor='start', o=0)
    for i, y in enumerate(Y):
        sc.text(f'r{i}', 48, y + 6, f'{i + 1}', size=15, weight=700)
        sc.text(f's{i}', 104, y + 6, f'{F[i][0]:.0f}', size=15)
        sc.text(f'c{i}', 158, y + 6, f'{F[i][1]:.0f}', size=15)
        sc.rect(f'w{i}', BX, y - 10, FULL * counts[i] / N, 10, fill=GREY, rx=2, o=0)
        sc.text(f'wn{i}', BX + FULL * counts[i] / N + 6, y, str(counts[i]), size=13, anchor='start', o=0)
        sc.rect(f'g{i}', BX, y + 4, FULL * p0[i], 10, fill=BLUE, rx=2, o=0)
        sc.text(f'gn{i}', BX + FULL * p0[i] + 6, y + 15, f'{p0[i] * N:.0f}', size=13, fill=BLUE, anchor='start', o=0)
    sc.text('t1', 20, 232, bi('guessed liking for shade', '猜测：对树荫的喜欢'), size=13, anchor='start', o=0)
    sc.text('v1', 380, 232, f'{w0[0]:.2f}', size=15, weight=700, anchor='end', o=0)
    sc.text('t2', 20, 260, bi('guessed liking for crowds', '猜测：对人挤的喜欢'), size=13, anchor='start', o=0)
    sc.text('v2', 380, 260, f'{w0[1]:.2f}', size=15, weight=700, anchor='end', o=0)
    sc.text('end', 200, 306, bi('From what was done, guess what was wanted.', '从做了什么，反推想要什么。'), size=13, fill=YELLOW, o=0)

    def guess(w, p, color):
        out = {'v1': {'o': 1, 'text': f'{w[0]:.2f}', 'fill': color}, 'v2': {'o': 1, 'text': f'{w[1]:.2f}', 'fill': color}}
        for i in range(4):
            out[f'g{i}'] = {'o': 1, 'width': FULL * p[i]}
            out[f'gn{i}'] = {'o': 1, 'x': BX + FULL * p[i] + 6, 'text': f'{p[i] * N:.0f}', 'fill': color}
        return out

    sc.change(bi('A made-up park has four routes. Each one has some shade and some crowding, shown as points.',
                 '虚构的公园里有四条路线，每条路上的树荫和拥挤程度用分数表示。'),
              {f'{k}{i}': {'fill': YELLOW} for k in 'sc' for i in range(4)})
    s = {f'{k}{i}': {'fill': WHITE} for k in 'sc' for i in range(4)}
    s['h-w'] = {'o': 1}
    for i in range(4):
        s[f'w{i}'] = {'o': 1}
        s[f'wn{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'We watch {N} walks. Route 4, the shady and quiet one, is chosen most: {counts[3]} times.',
                 f'观察了 {N} 次散步。走得最多的是第 4 条：荫多人少，走了 {counts[3]} 次。'), s)
    s = {**{f'wn{i}': {'fill': WHITE} for i in range(4)}, **guess(w0, p0, YELLOW), 'h-g': {'o': 1}, 't1': {'o': 1}, 't2': {'o': 1}}
    sc.change(bi('The program does not know what the walker likes. It starts at zero, so it expects all routes equally.',
                 '程序不知道这人喜欢什么。两项喜好先设为零，于是猜四条路走得一样多。'), s)
    sc.change(bi('It nudges the two likings so its guess moves toward the real walks. Liking for shade goes up.',
                 '它一点点调整两项喜好，让猜测靠近实际走法。对树荫的喜欢升高了。'), guess(w1, p1, YELLOW))
    sc.change(bi('After many nudges the guess nearly matches. It says: likes shade, dislikes crowds.',
                 '调了很多次，猜测和实际几乎一致。结论：喜欢树荫，不喜欢拥挤。'), guess(w2, p2, YELLOW))
    sc.change(bi('The reasons were never told. They were worked out from choices, using a model we had to assume.',
                 '理由从没人告诉它，是从选择里推出来的，前提是先假设了一个模型。'),
              {'end': {'o': 1}, 'v1': {'fill': WHITE}, 'v2': {'fill': WHITE}, **{f'gn{i}': {'fill': BLUE} for i in range(4)}})
    return sc


print(json.dumps({'guess-likes-from-routes': scene().write(OUT, 'guess-likes-from-routes')}))
