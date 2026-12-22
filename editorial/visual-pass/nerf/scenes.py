import json, sys

sys.path.insert(0, __file__.rsplit("/", 4)[0] + "/scripts")
from animkit import *

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'nerf'
ns = article_ns('nerf')
np = ns['np']
half = float(np.log(2))   # one unit of this thickness stops half the light
color, weights, _ = ns['composite'](np.array([[half, half]]), np.array([[[1., 0, 0], [0, 0, 1.]]]), np.ones((1, 2)), np.ones(3))
red, blue = (float(v) for v in weights[0])
back = 1 - red - blue
assert abs(red - .5) < 1e-9 and abs(blue - .25) < 1e-9 and np.allclose(color[0], [.75, .25, .5])


def scene():
    sc = Scene(bi('How one dot of a picture gets its colour', '画面上一个点的颜色怎么来'), h=290)
    sc.rect('cam', 14, 46, 62, 40, fill='#172136', stroke=GREY, sw=1.5, rx=8, o=0)
    sc.text('cam-t', 45, 71, bi('eye', '眼睛'), size=13, weight=700, o=0)
    sc.arrow('ray', 80, 66, 384, 66, o=0)
    stops = [('a', 118, '#ff0000', bi('red mist', '红雾')), ('b', 206, '#0000ff', bi('blue mist', '蓝雾')),
             ('c', 302, '#ffffff', bi('white wall', '白墙'))]
    for k, x, c, name in stops:
        sc.rect(f'{k}', x, 42, 48, 48, fill=c, stroke=DIM, sw=2, rx=6, o=0, fill_opacity=1 if k == 'c' else 0.55)
        sc.text(f'{k}-n', x + 24, 112, name, size=13, fill=GREY, o=0)
    sc.text('left-t', 14, 150, bi('light still free', '还剩的光'), size=13, fill=GREY, anchor='start', o=0)
    sc.rect('left', 150, 137, 200, 18, fill=YELLOW, rx=4, o=0)
    sc.text('left-v', 386, 151, '1', size=13, anchor='end', weight=700, o=0)
    sc.text('mix-t', 14, 190, bi('the dot gets', '这个点收到'), size=13, fill=GREY, anchor='start', o=0)
    x = 150
    for k, part, c in (('ma', red, '#e0454f'), ('mb', blue, '#4565e0'), ('mc', back, '#ffffff')):
        sc.rect(k, x, 177, 200 * part, 18, fill=c, rx=2, o=0)
        sc.text(f'{k}-v', x + 100 * part, 214, f'{part:g}', size=13, weight=700, o=0)
        x += 200 * part
    sc.rect('dot', 150, 232, 90, 46, fill='#bf4080', stroke=YELLOW, sw=2, rx=8, o=0)
    sc.text('dot-t', 14, 260, bi('final colour', '最后的颜色'), size=13, fill=GREY, anchor='start', o=0)

    on = lambda *k: {i: {'o': 1} for i in k}
    sc.change(bi('To colour one dot, follow a straight line from the eye into the scene and check places along it.',
                 '要给一个点上色，就从眼睛沿直线看进场景，在线上一处处查看。'),
              {**on('cam', 'cam-t', 'a-n', 'b-n', 'c-n', 'a', 'b', 'c', 'left-t', 'left', 'left-v', 'mix-t'),
               'ray': {'o': 1, 'stroke': YELLOW}})
    sc.change(bi('First stop: red mist that blocks half the light. So the dot takes 0.5 red, and only half the light goes on.',
                 '第一处：挡住一半光的红雾。于是这个点收下 0.5 份红，只剩一半光继续往前。'),
              {'ray': {'stroke': GREY}, 'a': {'stroke': YELLOW}, 'left': {'width': 100}, 'left-v': {'text': f'{1 - red:g}', 'fill': YELLOW},
               **on('ma'), 'ma-v': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Second stop: blue mist, also blocking half. It gets half of what is left, so only 0.25.',
                 '第二处：蓝雾，也挡一半。它只能拿剩下那部分的一半，也就是 0.25 份。'),
              {'a': {'stroke': DIM}, 'ma-v': {'fill': WHITE}, 'b': {'stroke': YELLOW}, 'left': {'width': 50},
               'left-v': {'text': f'{back:g}'}, **on('mb'), 'mb-v': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('The white wall at the back takes the rest, 0.25. Mix the three shares: that is the dot’s colour.',
                 '最后面的白墙拿走余下的 0.25 份。三份颜色一混，就是这个点的颜色。'),
              {'b': {'stroke': DIM}, 'mb-v': {'fill': WHITE}, 'c': {'stroke': YELLOW}, 'left': {'width': 0, 'o': 0},
               'left-v': {'text': '0', 'fill': WHITE}, **on('mc', 'dot', 'dot-t'), 'mc-v': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('NeRF learns what colour and how thick each place is, by making such dots match real photos.',
                 'NeRF 要学的就是每个地方是什么颜色、有多浓，办法是让算出的点和真照片一致。'),
              {'c': {'stroke': DIM}, 'mc-v': {'fill': WHITE}, 'dot': {'stroke': TEAL}, 'ray': {'stroke': TEAL}})
    return sc


print(json.dumps({'colour-along-a-line': scene().write(OUT, 'colour-along-a-line')}))
