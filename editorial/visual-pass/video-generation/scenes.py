import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
import math

OUT = R / 'public' / 'anim' / 'video-generation'
ns = article_ns('video-generation')
d = ns['demo']()
mass = {m: d['models'][m]['coherent_mass'] for m in ('independent', 'first', 'second')}
assert round(mass['second']) == 1 and mass['first'] == 0.25 or abs(mass['first'] - 0.25) < 1e-9


def pick(model, good):
    x = ns['sample'](model)
    return [int(v) for v in x[list(ns['coherent'](x)).index(good)]]


clip = {'independent': pick('independent', False), 'first': pick('first', False), 'second': pick('second', True)}
XS = [36, 104, 172, 240]
YS = {'independent': 98, 'first': 178, 'second': 258}
NAME = {'independent': bi('Maker 1: looks at nothing before', '一号：不看前面的画面'),
        'first': bi('Maker 2: looks at the last picture', '二号：看前一张画面'),
        'second': bi('Maker 3: looks at the last two', '三号：看前两张画面')}


def at(cx, cy, k):
    a = -math.pi / 2 + 2 * math.pi * k / 5
    return round(cx + 18 * math.cos(a), 2), round(cy + 18 * math.sin(a), 2)


def bad_steps(c):
    deltas = [(b - a) % 5 for a, b in zip(c, c[1:])]
    way = next((x for x in deltas if x in (1, 4)), None)
    return [i for i, x in enumerate(deltas) if x != way]


def scene():
    sc = Scene(bi('Why a video maker needs a memory', '做视频的模型为什么要有记性'), h=318)
    sc.text('rule', 200, 20, bi('Good video: one step each time, same way round', '好视频：每张走一格，方向不变'),
            size=13, weight=700)
    for j, x in enumerate(XS):
        sc.text(f'f{j}', x, 44, bi(f'picture {j + 1}', f'第 {j + 1} 张'), size=13, fill=GREY)
    for m, y in YS.items():
        sc.text(f'n-{m}', 14, y - 30, NAME[m], size=13, anchor='start', weight=700, o=0)
        for j, x in enumerate(XS):
            sc.circle(f'o-{m}{j}', x, y, 18, fill='none', stroke=DIM, sw=1.3, o=0)
            for k in range(5):
                sc.circle(f'p-{m}{j}{k}', *at(x, y, k), 2.5, fill=GREY, o=0)
            cx, cy = at(x, y, clip[m][j])
            sc.circle(f'd-{m}{j}', cx, cy, 6, fill=BLUE, o=0)
        for i in bad_steps(clip[m]):
            sc.text(f'x-{m}{i}', (XS[i] + XS[i + 1]) / 2, y + 5, '✗', size=17, fill=RED, weight=700, o=0)
        sc.text(f'r-{m}', 332, y, bi(f'{100 * mass[m]:.0f} in 100', f'100 段中 {100 * mass[m]:.0f} 段'), size=15, weight=700, o=0)
        sc.text(f'rs-{m}', 332, y + 20, bi('come out right', '的视频是对的'), size=13, fill=GREY, o=0)

    def row(m, color):
        out = {f'n-{m}': {'o': 1}}
        for j in range(4):
            out[f'o-{m}{j}'] = {'o': 1}
            out.update({f'p-{m}{j}{k}': {'o': 1} for k in range(5)})
            out[f'd-{m}{j}'] = {'o': 1, 'fill': color}
        out.update({f'x-{m}{i}': {'o': 1} for i in bad_steps(clip[m])})
        return out

    def calm(m):
        return {f'd-{m}{j}': {'fill': BLUE} for j in range(4)}

    sc.change(bi('A tiny video of 4 pictures: a dot moves on a ring of 5 places. It should step on, always one way.',
                 '一段 4 张画面的小视频：点在 5 个位置的圆环上走，应一直朝一个方向。'),
              {'rule': {'fill': YELLOW}})
    sc.change(bi('Maker 1 draws each picture without looking back. Each looks fine alone, but the dot jumps about.',
                 '一号画每张都不回头看。单看每张没问题，连起来点却乱跳。'),
              {'rule': {'fill': WHITE}, **row('independent', YELLOW)})
    sc.change(bi(f'Over all videos it could make, only about {100 * mass["independent"]:.0f} in 100 move correctly.',
                 f'它可能做出的所有视频里，100 段只有约 {100 * mass["independent"]:.0f} 段走得对。'),
              {**calm('independent'), 'r-independent': {'o': 1, 'fill': YELLOW}, 'rs-independent': {'o': 1}})
    sc.change(bi(f'Maker 2 looks one picture back. The dot steps to a neighbour, but may turn round: {100 * mass["first"]:.0f} in 100 right.',
                 f'二号回看一张：点只走到邻位，却可能掉头。100 段对 {100 * mass["first"]:.0f} 段。'),
              {'r-independent': {'fill': WHITE}, **row('first', YELLOW), 'r-first': {'o': 1, 'fill': YELLOW}, 'rs-first': {'o': 1}})
    sc.change(bi('Maker 3 looks two back, so it can tell which way the dot is heading. Now every video is right.',
                 '三号回看两张，能看出点在往哪边走。现在每段都走对了。'),
              {**calm('first'), 'r-first': {'fill': WHITE}, **row('second', YELLOW),
               'r-second': {'o': 1, 'fill': YELLOW}, 'rs-second': {'o': 1}})
    sc.change(bi('Good single pictures are not enough for video. In this toy, remembering earlier ones fixed the motion.',
                 '视频光有好看的单张不够。在这个小玩具里，记住前面的画面，动作就对了。'),
              {**calm('second'), 'r-second': {'fill': TEAL}})
    return sc


print(json.dumps({'memory-keeps-the-dot-moving': scene().write(OUT, 'memory-keeps-the-dot-moving')}))
