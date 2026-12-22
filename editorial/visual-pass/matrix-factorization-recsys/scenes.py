import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('matrix-factorization-recsys')
np = ns['np']
truth, train, test = ns['fixture']()
mu, bu, bi_, p, q = ns['fit'](train)[0]
U, I = 10, 9      # one held-out cell (person 11, film 10)
assert test[U, I]
match = float(p[U] @ q[I])
s1, s2, s3 = float(mu), float(mu + bu[U]), float(mu + bu[U] + bi_[I])
final = s3 + match
real = float(truth[U, I])
assert abs(final - real) < .2

OUT = R / 'public' / 'anim' / 'matrix-factorization-recsys'
NAME = 'filling-one-empty-cell'
LO, HI = 1.5, 4.5


def X(v):
    return 40 + (v - LO) / (HI - LO) * 320


def scene():
    sc = Scene(bi('How a blank rating gets guessed', '一个空着的评分怎样猜出来'), h=296)
    films = [I - 2, I - 1, I, I + 1]
    for c, i in enumerate(films):
        sc.text(f'f{c}', 126 + c * 68, 20, bi(f'film {i + 1}', f'影片 {i + 1}'), size=13, fill=GREY, o=0)
    for r, u in enumerate((U - 1, U, U + 1)):
        y = 30 + r * 34
        sc.text(f'u{r}', 18, y + 21, bi(f'person {u + 1}', f'观众 {u + 1}'), size=13, fill=GREY, anchor='start', o=0)
        for c, i in enumerate(films):
            sc.rect(f'cell{r}{c}', 94 + c * 68, y, 64, 30, fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
            known = bool(np.isfinite(train[u, i]))
            sc.text(f'v{r}{c}', 126 + c * 68, y + 21, f'{train[u, i]:.1f}' if known else '?', size=14,
                    fill=WHITE if known else GREY, o=0)
    ty = 214
    sc.line('axis', X(LO), ty, X(HI), ty, stroke=GREY, width=2, o=0)
    for v in (2, 3, 4):
        sc.line(f'tk{v}', X(v), ty - 4, X(v), ty + 4, stroke=GREY, width=1.5, o=0)
        sc.text(f'tl{v}', X(v), ty + 24, str(v), size=13, fill=GREY, o=0)
    sc.circle('true', X(real), ty, 10, fill='none', stroke=TEAL, stroke_width=2.5, o=0)
    sc.text('truel', X(real) + 4, ty - 22, bi(f'real: {real:.2f}', f'真实：{real:.2f}'), size=13, fill=TEAL, weight=700,
            anchor='start', o=0)
    sc.circle('dot', X(s1), ty, 6, fill=YELLOW, o=0)
    sc.text('dl', 200, 168, bi(f'guess: {s1:.2f}', f'猜测：{s1:.2f}'), size=16, fill=YELLOW, weight=700, o=0)
    sc.text('how', 200, 272, bi('start: the average rating', '起点：平均分'), size=13, fill=WHITE, o=0)

    def move(v, en, zh):
        return {'dot': {'o': 1, 'cx': X(v)}, 'dl': {'o': 1, 'text': bi(f'guess: {v:.2f}', f'猜测：{v:.2f}')},
                'how': {'o': 1, 'text': bi(en, zh), 'fill': YELLOW}}

    target = 'cell12'
    table = {f'f{c}': {'o': 1} for c in range(4)}
    table.update({f'u{r}': {'o': 1} for r in range(3)})
    table.update({f'{k}{r}{c}': {'o': 1} for k in ('cell', 'v') for r in range(3) for c in range(4)})
    sc.change(bi(f'A corner of a made-up rating table. Person {U + 1} has not rated film {I + 1}. What would they give it?',
                 f'虚构评分表的一角。观众 {U + 1} 还没给影片 {I + 1} 打分，他会打几分？'),
              {**table, target: {'o': 1, 'stroke': YELLOW, 'stroke-width': 2.5}, 'v12': {'o': 1, 'fill': YELLOW}})
    axis = {k: {'o': 1} for k in ['axis'] + [f'tk{v}' for v in (2, 3, 4)] + [f'tl{v}' for v in (2, 3, 4)]}
    sc.change(bi('Start with the average of all known ratings in the whole table. It knows nothing about this pair yet.',
                 '先取全表已知评分的平均值。这时还完全没考虑是谁、看哪部。'),
              {**axis, **move(s1, 'start: the average rating', '起点：平均分')})
    sc.change(bi(f'Does this person tend to score high or low? The learned adjustment moves the guess by {s2 - s1:+.2f}.',
                 f'这位观众打分偏高还是偏低？学到的调整让猜测移动 {s2 - s1:+.2f}。'),
              move(s2, f'+ this person\'s habit: {s2 - s1:+.2f}', f'加上观众的习惯：{s2 - s1:+.2f}'))
    sc.change(bi(f'Is this film usually rated high or low? That adjustment moves the guess by {s3 - s2:+.2f}.',
                 f'这部影片通常得分高还是低？这项调整让猜测移动 {s3 - s2:+.2f}。'),
              move(s3, f'+ this film\'s standing: {s3 - s2:+.2f}', f'加上影片的口碑：{s3 - s2:+.2f}'))
    sc.change(bi(f'Last, taste: a few learned numbers for the person and the film are combined. Here: {match:+.2f}.',
                 f'最后看口味：把观众和影片各自学到的几个数合起来，这里是 {match:+.2f}。'),
              move(final, f'+ how well their tastes match: {match:+.2f}', f'加上口味合不合：{match:+.2f}'))
    sc.change(bi(f'In this made-up table the true score was held back: {real:.2f}. The guess, {final:.2f}, lands close.',
                 f'这张虚构表里事先藏起的真实分是 {real:.2f}。猜的 {final:.2f} 很接近。'),
              {'true': {'o': 1}, 'truel': {'o': 1}, 'how': {'fill': WHITE, 'text': bi('average + habit + standing + taste', '平均分 + 习惯 + 口碑 + 口味')},
               'v12': {'text': bi(f'{final:.2f}', f'{final:.2f}'), 'fill': YELLOW}})
    return sc


print(json.dumps({NAME: scene().write(OUT, NAME)}))
