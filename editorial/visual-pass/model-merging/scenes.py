import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
import numpy as np

OUT = R / 'public' / 'anim' / 'model-merging'
ns = article_ns('model-merging')
V = np.array([[.8, .1, -.5, 0, .7, -.2], [.7, -.6, -.4, .2, -.6, .1], [-.1, -.5, -.2, .1, .5, -.9]])
d = ns['demo']()
assert np.allclose(V, d['task_vectors'])
mean = V.mean(0)
ties = d['ties']
T, delta = np.array(ties['trimmed']), ties['delta']
C = 4
assert abs(mean[C] - 0.2) < 1e-9 and abs(delta[C] - 0.6) < 1e-9 and all(T[:, C] == V[:, C])
XS = [112 + j * 50 for j in range(6)]
fmt = lambda v: f'{v:.1f}' if abs(v) > 1e-9 else '0'


def scene():
    sc = Scene(bi('Adding up what three copies learned', '把三个副本学到的东西合起来'), h=318)
    sc.text('h', 14, 20, bi('How far each copy moved six numbers', '每个副本把六个数改了多少'), size=13, fill=GREY, anchor='start')
    for j, x in enumerate(XS):
        sc.text(f'n{j}', x, 46, bi(f'no. {j + 1}', f'{j + 1} 号'), size=13, fill=GREY)
    for i, name in enumerate([bi('copy A', '副本甲'), bi('copy B', '副本乙'), bi('copy C', '副本丙')]):
        y = 78 + i * 36
        sc.text(f'c{i}', 14, y, name, size=14, anchor='start', weight=700)
        for j, x in enumerate(XS):
            sc.text(f'v{i}{j}', x, y, fmt(V[i, j]), size=14)
    sc.rect('col', XS[C] - 23, 58, 46, 102, fill='none', stroke=YELLOW, sw=2, rx=7, o=0)
    sc.line('sep', 14, 172, 386, 172, stroke=DIM, width=1.5)
    sc.text('m', 14, 202, bi('average', '直接平均'), size=14, anchor='start', weight=700, o=0)
    sc.text('t', 14, 244, bi('TIES', 'TIES 法'), size=14, anchor='start', weight=700, o=0)
    for j, x in enumerate(XS):
        sc.text(f'm{j}', x, 202, fmt(mean[j]), size=14, o=0)
        sc.text(f't{j}', x, 244, fmt(delta[j]), size=14, o=0)
    sc.text('end', 200, 296, bi('Merge without retraining, then test every task.', '不用重新训练就能合并，合完每项任务都要测。'),
            size=13, fill=YELLOW, weight=700, o=0)

    sc.change(bi('Three copies of one model each learned a different task. These made-up numbers show what changed.',
                 '同一个模型的三个副本各学了一项任务。这些虚构的数是各自的改动。'),
              {f'c{i}': {'fill': YELLOW} for i in range(3)})
    s = {f'c{i}': {'fill': WHITE} for i in range(3)}
    s['m'] = {'o': 1, 'fill': YELLOW}
    s.update({f'm{j}': {'o': 1, 'fill': YELLOW} for j in range(6)})
    sc.change(bi('Merging combines the changes, with no new training. The simplest way is to average them.',
                 '合并就是把这些改动凑成一份，不用重新训练。最简单的办法是求平均。'), s)
    s = {'m': {'fill': WHITE}, **{f'm{j}': {'fill': YELLOW if j == C else WHITE} for j in range(6)}, 'col': {'o': 1}}
    s.update({f'v{i}{C}': {'fill': YELLOW} for i in range(3)})
    sc.change(bi('Look at number 5: two copies push it up, one down. They partly cancel, leaving only 0.2.',
                 '看 5 号：两个副本往上改，一个往下改。互相抵消后只剩 0.2。'), s)
    s = {'col': {'o': 0}, f'm{C}': {'fill': WHITE}}
    for i in range(3):
        for j in range(6):
            dropped = T[i, j] == 0
            s[f'v{i}{j}'] = {'fill': DIM if dropped else WHITE}
    s['h'] = {'fill': YELLOW}
    sc.change(bi('Another way, called TIES, first ignores the smaller half of each copy’s changes (now dim).',
                 '另一种叫 TIES 的办法，先忽略每个副本里较小的一半改动（变暗的）。'), s)
    s = {'h': {'fill': GREY}, 't': {'o': 1, 'fill': YELLOW}, **{f't{j}': {'o': 1, 'fill': WHITE} for j in range(6)},
         f't{C}': {'o': 1, 'fill': YELLOW}, 'col': {'o': 1}, f'v0{C}': {'fill': YELLOW}, f'v2{C}': {'fill': YELLOW},
         f'v1{C}': {'fill': DIM}}
    sc.change(bi('Next, adding the kept changes picks up or down for each number. Only that side is averaged: number 5 gets 0.6.',
                 '再把保留的改动相加，定出每个数往上还是往下，只平均这一方：5 号得 0.6。'), s)
    sc.change(bi('Neither way always wins. A merged model has to be tested on every task it should still do.',
                 '哪种办法都不保证更好。合并后的模型，要逐项任务测过才算数。'),
              {'col': {'o': 0}, f't{C}': {'fill': WHITE}, 't': {'fill': WHITE}, 'end': {'o': 1},
               f'v0{C}': {'fill': WHITE}, f'v2{C}': {'fill': WHITE}})
    return sc


print(json.dumps({'combine-three-changes': scene().write(OUT, 'combine-three-changes')}))
