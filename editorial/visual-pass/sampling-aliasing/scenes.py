import json, sys
sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *
import math

R = Path(__file__).resolve().parents[3]
ns = article_ns('sampling-aliasing')
RATE, HIGH, LOW = 8000, 6500, 1500
assert abs(ns['tone'](HIGH, RATE, 64) - ns['tone'](LOW, RATE, 64)).max() < 1e-9

OUT = R / 'public' / 'anim' / 'sampling-aliasing'
CX, CY, RR = 200, 130, 66


def pos(turns, r=RR):
    # clockwise from the top
    a = 2 * math.pi * turns
    return CX + r * math.sin(a), CY - r * math.cos(a)


def arc(t0, t1, r):
    return 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in (pos(t0 + (t1 - t0) * i / 40, r) for i in range(41)))


def scene():
    sc = Scene(bi('Why a fast sound can pose as a slow one', '快的声音为什么会冒充慢的'), h=300)
    sc.text('hdr', 200, 22, '', size=14, fill=GREY, o=0)
    sc.circle('ring', CX, CY, RR, fill=BG, stroke=GREY, sw=2, o=0)
    for n in range(1, 4):
        x, y = pos(n * HIGH / RATE)
        sc.circle(f'ph{n}', x, y, 9, fill=BLUE, o=0)
        tx, ty = pos(n * HIGH / RATE, RR + 48)
        sc.text(f'pt{n}', tx, ty + 5, bi(f'photo {n + 1}', f'照片 {n + 1}'), size=13, fill=GREY, o=0)
    x0, y0 = pos(0)
    sc.circle('dot', x0, y0, 10, fill=YELLOW, o=0)
    sc.text('p0', x0, y0 - 18, bi('photo 1', '照片 1'), size=13, fill=GREY, o=0)
    sc.path('long', arc(0, HIGH / RATE, RR - 18), stroke=YELLOW, width=4, o=0)
    sc.path('short', arc(0, -LOW / RATE, RR - 36), stroke=PURPLE, width=4, o=0)
    sc.text('l1', 200, 264, '', size=14, weight=700, o=0)
    sc.text('l2', 200, 288, '', size=14, weight=700, o=0)

    sc.change(bi(f'Picture a sound as a dot going round {HIGH:,} times a second. A camera takes {RATE:,} photos a second.',
                 f'把一个声音想成每秒转 {HIGH} 圈的小圆点，相机每秒给它拍 {RATE} 张照片。'),
              {'hdr': {'o': 1, 'text': bi('the dot turns clockwise', '圆点顺时针转')}, 'ring': {'o': 1}, 'dot': {'o': 1, 'fill': YELLOW}, 'p0': {'o': 1}})
    sc.change(bi('Between photo 1 and photo 2 it goes most of the way round: thirteen sixteenths of a turn.',
                 '从第 1 张到第 2 张之间，它转了大半圈：十六分之十三圈。'),
              {'long': {'o': 1}, 'ph1': {'o': 1, 'fill': YELLOW}, 'pt1': {'o': 1}, 'dot': {'o': 0},
               'l1': {'o': 1, 'fill': YELLOW, 'text': bi('really: 13/16 of a turn forward', '实际：向前 13/16 圈')}})
    sc.change(bi('But photos show no motion. The same two pictures also fit a small step backwards.',
                 '可是照片拍不到运动。同样两张照片，也像是往回挪了一小步。'),
              {'long': {'o': .3}, 'short': {'o': 1, 'stroke': YELLOW}, 'ph1': {'fill': BLUE},
               'l1': {'fill': GREY}, 'l2': {'o': 1, 'fill': YELLOW, 'text': bi('or: 3/16 of a turn backward', '也可能：向后 3/16 圈')}})
    sc.change(bi(f'A dot going backwards only {LOW:,} times a second lands on exactly the same spot in every photo.',
                 f'另一个每秒只倒转 {LOW} 圈的点，在每张照片里都落在完全相同的位置。'),
              {'long': {'o': 0}, 'short': {'stroke': PURPLE}, 'hdr': {'text': bi('both dots give these photos', '两个点拍出的照片一样')},
               **{f'ph{n}': {'o': 1, 'fill': YELLOW} for n in (1, 2, 3)}, 'pt2': {'o': 1}, 'pt3': {'o': 1}})
    sc.change(bi('A sound has no left or right turn, so these two tones give the same numbers. Fast poses as slow.',
                 '声音不分正转反转，所以这两个音记下的数字一模一样：快的冒充了慢的。'),
              {**{f'ph{n}': {'fill': BLUE} for n in (1, 2, 3)},
               'l1': {'fill': WHITE, 'text': bi(f'{HIGH:,} Hz and {LOW:,} Hz', f'{HIGH} Hz 和 {LOW} Hz')},
               'l2': {'fill': YELLOW, 'text': bi('same samples: nobody can tell', '采到的数相同：无法分辨')}})
    sc.change(bi('So before keeping fewer samples, filter out the sounds that are too fast for the new rate.',
                 '所以在减少采样之前，要先滤掉对新采样率来说太快的声音。'),
              {'short': {'o': 0}, 'l2': {'fill': TEAL, 'text': bi('filter first, then keep fewer', '先过滤，再减少采样')},
               'l1': {'fill': GREY}})
    return sc


print(json.dumps({'filter-before-decimate': scene().write(OUT, 'filter-before-decimate')}))
