import json, math, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('multimodal-alignment')
np = ns['np']
pics = ns['geometry']()
sounds = pics @ ns['rotation'](.8)
right, _ = ns['align'](sounds, pics)
wrong, _ = ns['align'](sounds, np.roll(pics, 2, axis=0))


def hits(points):
    return int(round(8 * ns['retrieval'](points, pics)[0]))


assert hits(sounds) == 0 and hits(sounds @ right) == 8 and hits(sounds @ wrong) == 0
ang = lambda p: math.atan2(float(p[1]), float(p[0]))


def turn_of(W):
    a = ang((sounds @ W)[0]) - ang(sounds[0])
    return (a + math.pi) % (2 * math.pi) - math.pi


T_RIGHT, T_WRONG = turn_of(right), turn_of(wrong)

OUT = R / 'public' / 'anim' / 'multimodal-alignment'
NAME = 'pairs-decide-the-turn'
CX, CY, RAD = 200, 134, 88


def at(a, r=RAD):
    return CX + r * math.cos(a), CY - r * math.sin(a)


def scene():
    sc = Scene(bi('The example pairs decide the matching', '给什么配对，就学成什么对应'), h=308)
    for i in range(8):
        x, y = at(ang(pics[i]))
        sc.rect(f'P{i}', x - 15, y - 15, 30, 30, fill='none', stroke=TEAL, stroke_width=2.5, rx=15, o=0)
        lx, ly = at(ang(pics[i]), RAD + 29)
        sc.text(f'pl{i}', lx, ly + 5, str(i + 1), size=14, fill=TEAL, weight=700, o=0)
    for i in range(8):
        x, y = at(ang(sounds[i]))
        sc.rect(f'S{i}', x - 11, y - 11, 22, 22, fill=BLUE, rx=11, o=0)
        sc.text(f'sl{i}', x, y + 5, str(i + 1), size=13, fill=BG, weight=700, o=0)
    sc.text('key', 200, 274, bi('rings: pictures; dots: sounds; same number, same thing', '圆圈是图片，圆点是声音；同号指同一事物'),
            size=13, fill=GREY, o=0)
    sc.text('tot', 200, 298, '', size=15, fill=YELLOW, weight=700, o=0)

    def place(turn):
        out = {}
        for i in range(8):
            x, y = at(ang(sounds[i]) + turn)
            out[f'S{i}'] = {'o': 1, 'x': x - 11, 'y': y - 11}
            out[f'sl{i}'] = {'o': 1, 'x': x, 'y': y + 5}
        return out

    def total(n):
        return {'o': 1, 'text': bi(f'sounds nearest their own picture: {n} of 8', f'离自己图片最近的声音：8 个中 {n} 个'), 'fill': YELLOW}

    rings = {f'{k}{i}': {'o': 1} for i in range(8) for k in ('P', 'pl')}
    sc.change(bi('Made-up data: eight things, each as a picture and as a sound. A computer stores each as a point.',
                 '虚构数据：八样东西，各有图片和声音。电脑把每一个都存成一个点。'),
              {**rings, **place(0), **{f'S{i}': {**place(0)[f'S{i}'], 'fill': YELLOW} for i in range(8)}, 'key': {'o': 1}})
    sc.change(bi('The two kinds were stored in different layouts, so every sound sits near the wrong picture.',
                 '两类数据各用各的摆法，所以每个声音都挨着别人的图片。'),
              {**{f'S{i}': {'fill': BLUE} for i in range(8)}, 'S0': {'fill': YELLOW}, 'P0': {'stroke': YELLOW}, 'tot': total(0)})
    sc.change(bi('Show the computer correct pairs. It turns all sounds together until each pair meets.',
                 '给电脑看正确的配对。它把所有声音整体旋转，让每一对对上。'),
              {**place(T_RIGHT), 'S0': {**place(T_RIGHT)['S0'], 'fill': YELLOW}, 'P0': {'stroke': YELLOW}, 'tot': total(8)})
    sc.change(bi('Now start over and feed it wrong pairs: each sound is labelled as a different thing’s picture.',
                 '现在重来，喂给它错的配对：每个声音都配上了别的东西的图片。'),
              {**place(0), 'S0': {**place(0)['S0'], 'fill': YELLOW}, 'P0': {'stroke': TEAL}, 'P6': {'stroke': YELLOW},
               'tot': {'o': 0}})
    sc.change(bi('It fits those wrong pairs perfectly. Sound 1 lands on picture 7, and none finds its own.',
                 '它把错配对拟合得分毫不差。声音 1 落到图片 7 上，没有一个找对。'),
              {**place(T_WRONG), 'S0': {**place(T_WRONG)['S0'], 'fill': YELLOW}, 'tot': total(0)})
    sc.change(bi('A neat fit is not proof. Alignment is only as right as the pairs it learned from.',
                 '拟合得整齐不代表对。对应得准不准，取决于学习用的配对对不对。'),
              {'S0': {'fill': BLUE}, 'P6': {'stroke': TEAL}, 'tot': {'fill': WHITE}, 'key': {'fill': YELLOW}})
    return sc


hit = int(np.argmax(ns['retrieval'](sounds @ wrong, pics)[1][0]))
assert hit == 6, hit
print(json.dumps({NAME: scene().write(OUT, NAME)}))
