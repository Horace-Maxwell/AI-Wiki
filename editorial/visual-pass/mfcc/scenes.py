import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('mfcc')
np = ns['np']
z = np.array([0, 1, 2, .5])          # first frame of the article's example, after the logarithm
C = ns['basis'](4)
coef = C @ z
rebuilt = {k: C[:k].T @ coef[:k] for k in (1, 2, 3, 4)}
miss = {k: float(np.sum((z - rebuilt[k]) ** 2)) for k in rebuilt}
assert miss[4] < 1e-20 and miss[1] > miss[2] > miss[3]

OUT = R / 'public' / 'anim' / 'mfcc'
NAME = 'rough-outline-first'
XS = [80, 160, 240, 320]


def Y(v):
    return 196 - float(v) * 70


def line_pts(v):
    return 'M' + 'L'.join(f'{x} {Y(a):.1f}' for x, a in zip(XS, v))


def scene():
    sc = Scene(bi('Keeping only the rough outline of a sound', '只记下声音的大致轮廓'), h=300)
    sc.line('base', 40, Y(0), 370, Y(0), stroke=DIM, width=1.3, o=0)
    for i, x in enumerate(XS):
        sc.rect(f'bar{i}', x - 22, Y(z[i]), 44, max(1, Y(0) - Y(z[i])), fill='#26324d', rx=0, o=0)
        sc.text(f'bl{i}', x, Y(0) + 34, bi(f'band {i + 1}', f'频带 {i + 1}'), size=13, fill=GREY, o=0)
    sc.path('curve', line_pts(rebuilt[1]), stroke=YELLOW, width=3.5, o=0)
    for i, x in enumerate(XS):
        sc.circle(f'pt{i}', x, Y(rebuilt[1][i]), 5, fill=YELLOW, o=0)
    sc.text('n', 200, 256, '', size=14, fill=YELLOW, weight=700, o=0)
    sc.text('m', 200, 286, '', size=13, fill=WHITE, o=0)

    def keep(k):
        res = {'curve': {'o': 1, 'd': line_pts(rebuilt[k]), 'stroke': YELLOW},
               'n': {'o': 1, 'text': bi(f'numbers kept: {k} of 4', f'记下的数：4 个里的 {k} 个')},
               'm': {'o': 1, 'text': bi(f'how far off: {miss[k]:.2f}', f'偏差：{miss[k]:.2f}')}}
        for i in range(4):
            res[f'pt{i}'] = {'o': 1, 'cy': Y(rebuilt[k][i])}
        return res

    sc.change(bi('A short slice of sound, measured in 4 pitch bands, low to high. Taller means stronger.',
                 '一小段声音，按音高从低到高分成四个频带。柱子越高越强。'),
              {'base': {'o': 1}, **{f'bar{i}': {'o': 1, 'fill': '#8a7a3a', 'stroke': YELLOW} for i in range(4)}, **{f'bl{i}': {'o': 1} for i in range(4)}})
    sc.change(bi('Can fewer numbers describe this shape? With one number, all we can draw is a flat line: the overall level.',
                 '能不能用更少的数描述这个形状？只用一个数，只能画一条平线：整体高低。'),
              {**{f'bar{i}': {'fill': '#26324d', 'stroke': 'none'} for i in range(4)}, **keep(1)})
    sc.change(bi('A second number adds one smooth wave, from one side to the other. It shows which side is stronger.',
                 '第二个数加上一条从一头到另一头的缓波，说明哪一边更强。'), keep(2))
    sc.change(bi('A third adds a bend: the middle can now stand above both ends. The outline is very close.',
                 '第三个数加上一个弯，中间就能高过两头。轮廓已经很接近了。'), keep(3))
    sc.change(bi('With all four numbers, the shape comes back exactly. Nothing was thrown away.',
                 '四个数全留下，形状原样回来，什么都没丢。'), keep(4))
    sc.change(bi('A recipe called MFCC often keeps only the first few numbers: the rough outline stays, fine detail goes.',
                 '叫 MFCC 的做法常只留前几个数：大轮廓还在，细节丢掉了。'),
              {**keep(3), 'n': {'o': 1, 'text': bi('keep the first few', '只留前几个'), 'fill': WHITE}})
    return sc


print(json.dumps({NAME: scene().write(OUT, NAME)}))
