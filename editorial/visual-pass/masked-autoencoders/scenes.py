import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('masked-autoencoders')
np = ns['np']
truth = np.array([.5, -.6]) + np.array([[-.3, .1], [-.1, -.1], [.1, .2], [.3, -.2]])
HID = [0, 1, 3]
ROUNDS = (0, 900, 1800)
guess, miss = {}, {}
for n in ROUNDS:
    theta = ns['train'](n)[0]
    guess[n] = ns['predict'](truth, [2], theta)
    miss[n] = float(np.mean((guess[n][HID] - truth[HID]) ** 2))
assert miss[0] > miss[900] > miss[1800]

OUT = R / 'public' / 'anim' / 'masked-autoencoders'
NAME = 'guesses-improve-with-practice'
XS = [70, 152, 234, 316]


def shade(v):
    g = int(round(40 + (min(1.0, max(-1.0, v)) + 1) / 2 * 200))
    return f'#{g:02x}{g:02x}{g:02x}'


def f(v):
    return f'{v:.1f}'.replace('-0.0', '0.0')


def scene():
    sc = Scene(bi('Learning to guess the covered parts', '练习猜出被盖住的部分'), h=290)
    sc.text('lt', 8, 54, bi('picture', '原图'), size=13, fill=GREY, anchor='start', o=0)
    sc.text('lg', 8, 164, bi('guess', '猜测'), size=13, fill=GREY, anchor='start', o=0)
    for i, x in enumerate(XS):
        for row, y in (('t', 28), ('g', 138)):
            vals = truth[i] if row == 't' else guess[0][i]
            sc.rect(f'{row}box{i}', x - 4, y - 4, 76, 48, fill='none', stroke=DIM, sw=1.3, rx=6, o=0)
            for j in (0, 1):
                sc.rect(f'{row}{i}{j}', x + j * 34, y, 34, 40, fill=shade(float(vals[j])), rx=0, o=0)
                sc.text(f'{row}n{i}{j}', x + 17 + j * 34, y + 60, f(float(vals[j])), size=13, fill=WHITE, o=0)
        sc.rect(f'cover{i}', x, 28, 68, 40, fill='#26324d', rx=0, o=0)
        sc.text(f'hide{i}', x + 34, 53, bi('hidden', '已盖住'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('err', 200, 236, bi(f'miss on the hidden parts: {miss[0]:.3f}', f'盖住部分的偏差：{miss[0]:.3f}'),
            size=14, fill=YELLOW, weight=700, o=0)
    sc.text('nograde', XS[2] + 34, 122, bi('not marked', '不打分'), size=13, fill=RED, weight=700, o=0)
    sc.text('key', 200, 268, bi('each square: one brightness number', '每个方块：一个亮度数字'), size=13, fill=GREY, o=0)

    def row(r, o=1):
        return {**{f'{r}box{i}': {'o': o} for i in range(4)},
                **{f'{k}{i}{j}': {'o': o} for i in range(4) for j in (0, 1) for k in (r, f'{r}n')}}

    def guesses(n):
        out = {'err': {'o': 1, 'fill': YELLOW, 'text': bi(f'miss on the hidden parts: {miss[n]:.3f}', f'盖住部分的偏差：{miss[n]:.3f}')}}
        for i in range(4):
            out[f'gbox{i}'] = {'o': 1, 'stroke': YELLOW if i in HID else DIM}
            for j in (0, 1):
                v = float(guess[n][i][j])
                out[f'g{i}{j}'] = {'o': 1, 'fill': shade(v)}
                out[f'gn{i}{j}'] = {'o': 1, 'text': bi(f(v), f(v))}
        return out

    sc.change(bi('A made-up picture in 4 pieces. Each piece is two squares, and each square has a brightness number.',
                 '虚构的小图切成四块。每块两个方格，每个方格有一个亮度数字。'),
              {**row('t'), **{f'tbox{i}': {'o': 1, 'stroke': YELLOW} for i in range(4)}, 'lt': {'o': 1}, 'key': {'o': 1}})
    hide = {f'tbox{i}': {'stroke': YELLOW if i == 2 else DIM} for i in range(4)}
    for i in HID:
        hide[f'hide{i}'] = {'o': 1}
        hide[f'cover{i}'] = {'o': 1}
        for j in (0, 1):
            hide[f'tn{i}{j}'] = {'o': 0}
            hide[f't{i}{j}'] = {'o': 0}
    sc.change(bi('Cover three pieces. The model gets to see only the third one, and must guess all the others.',
                 '盖住三块。模型只能看到第三块，其余的都要靠猜。'), hide)
    sc.change(bi('Before any practice its guesses are nearly flat grey, far from the covered pieces.',
                 '还没练习时，它猜的几乎是一片灰，和被盖住的部分差得很远。'),
              {**guesses(0), 'lg': {'o': 1}, 'tbox2': {'stroke': DIM}})
    sc.change(bi('It practises on four small pictures, this one too: guess, compare, adjust. After 900 rounds it is closer.',
                 '它在四张小图（含这张）上反复练：猜、对比、调整。练九百轮后，近了一些。'), guesses(900))
    reveal = guesses(1800)
    for i in HID:
        reveal[f'hide{i}'] = {'o': 0}
        reveal[f'cover{i}'] = {'o': 0}
        for j in (0, 1):
            reveal[f'tn{i}{j}'] = {'o': 1}
            reveal[f't{i}{j}'] = {'o': 1}
    sc.change(bi('After 1800 rounds, uncover the picture: in the three hidden places the guesses are now close.',
                 '练到一千八百轮，揭开原图对照：三块被盖住的地方，猜得很接近了。'), reveal)
    sc.change(bi('A piece in view is never marked, so its guess is wrong here. Lesson: practice fixes what gets marked.',
                 '看得见的块从不打分，所以这里它猜错了：打了分的地方才练得好。'),
              {**{f'gbox{i}': {'stroke': DIM} for i in HID}, 'gbox2': {'stroke': RED, 'stroke-width': 2.5},
               'nograde': {'o': 1}, 'tbox2': {'stroke': TEAL}, 'err': {'fill': WHITE}})
    return sc


print(json.dumps({NAME: scene().write(OUT, NAME)}))
