import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('stylegan')
start = ns['unpack'](ns['initial']())[2]          # the generator's own start block: 2 channels x 4 positions
STYLES = [(0.5, 1.0), (1.5, -0.5)]                # made-up (strength, level) for the two examples


def styled(strength, level):
    """The article's adain() on the first channel."""
    return ns['adain'](start[None], ns['np'].array([[strength, strength, level, level]], float))[0][0, 0]


first, plain = start[0], styled(1, 0)
a, b = (styled(*s) for s in STYLES)
assert abs(plain.mean()) < 1e-9 and abs(plain.std() - 1) < 1e-3
OUT = R / 'public' / 'anim' / 'stylegan'
ZERO, U, X0, STEP, BW = 116, 30, 40, 56, 40


def bars(vals, color):
    out = {}
    for i, v in enumerate(vals):
        out[f'b-{i}'] = {'o': 1, 'y': ZERO - max(v, 0) * U, 'height': max(abs(v) * U, 1), 'fill': color}
        out[f'v-{i}'] = {'o': 1, 'y': ZERO - v * U + (-7 if v >= 0 else 17), 'text': f'{v:.1f}'.replace('-', '−'), 'fill': color}
    return out


def scene():
    sc = Scene(bi('How one pattern gets a new style', '同一个图案怎样换上新风格'), h=304)
    sc.line('zero', 30, ZERO, 268, ZERO, stroke=GREY, sw=1.2, o=0)
    sc.text('zero-t', 20, ZERO + 5, '0', size=13, fill=GREY, o=0)
    for i in range(4):
        sc.rect(f'b-{i}', X0 + i * STEP, ZERO, BW, 1, fill=BLUE, rx=4, o=0)
        sc.text(f'v-{i}', X0 + i * STEP + BW / 2, ZERO - 8, '0', size=14, fill=BLUE, weight=700, o=0)
    sc.rect('p-box', 284, 40, 100, 132, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('p-name', 334, 64, bi('style', '风格'), size=14, fill=GREY, weight=700, o=0)
    sc.text('p-s', 334, 92, bi('strength', '强弱'), size=13, fill=GREY, o=0)
    sc.text('p-sv', 334, 112, '1', size=16, fill=WHITE, weight=700, o=0)
    sc.text('p-l', 334, 138, bi('level', '高低'), size=13, fill=GREY, o=0)
    sc.text('p-lv', 334, 158, '0', size=16, fill=WHITE, weight=700, o=0)
    sc.rect('take-box', 18, 250, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 273, bi('The pattern stays; the style sets how it looks', '图案不变，风格决定它的样子'),
            size=13, fill=YELLOW, weight=700, o=0)

    sc.change(bi(f'A toy image maker starts from the same small pattern every time. Here are its 4 values: the last is highest, {first[3]:.1f}.',
                 f'一个玩具图像生成器每次都从同一个小图案开始。这是它的 4 个值，最后一个最高：{first[3]:.1f}。'),
              {'zero': {'o': 1}, 'zero-t': {'o': 1}, **bars(first, BLUE), 'b-3': {**bars(first, BLUE)['b-3'], 'fill': YELLOW},
               'v-3': {**bars(first, BLUE)['v-3'], 'fill': YELLOW}})
    panel = {k: {'o': 1} for k in ('p-box', 'p-name', 'p-s', 'p-sv', 'p-l', 'p-lv')}
    sc.change(bi('First wipe out its own level and strength: the average becomes 0 and the usual distance from it 1. High and low places stay.',
                 '先抹掉它自己的高低和强弱：平均值变成 0，离平均值的通常距离变成 1。哪里高、哪里低不变。'), bars(plain, YELLOW))

    def put(vals, name, s, lvl):
        return {**bars(vals, YELLOW), 'p-box': {'o': 1, 'stroke': YELLOW}, 'p-name': {'o': 1, 'text': name, 'fill': YELLOW},
                'p-s': {'o': 1}, 'p-l': {'o': 1},
                'p-sv': {'o': 1, 'text': f'× {s}', 'fill': YELLOW}, 'p-lv': {'o': 1, 'text': lvl, 'fill': YELLOW}}
    sc.change(bi('Now style A: multiply by 0.5, then add 1. The pattern turns gentle, and all of it sits above 0.',
                 '换上风格 A：先乘 0.5，再加 1。图案变得平缓，而且全都在 0 以上。'),
              put(a, bi('style A', '风格 A'), '0.5', '+ 1'))
    sc.change(bi('Style B instead: multiply by 1.5, then subtract 0.5. The same highs and lows, but much stronger.',
                 '改用风格 B：先乘 1.5，再减 0.5。高低的位置一样，对比却强烈得多。'),
              put(b, bi('style B', '风格 B'), '1.5', '− 0.5'))
    sc.change(bi('StyleGAN does this again and again while the picture grows, and each step can get a style of its own.',
                 'StyleGAN 在图片一步步变大时反复这样做，每一步都可以用自己的风格。'),
              {**bars(b, TEAL), 'p-box': {'stroke': TEAL}, 'p-name': {'fill': TEAL}, 'p-sv': {'fill': TEAL}, 'p-lv': {'fill': TEAL},
               'take-box': {'o': 1}, 'take-txt': {'o': 1}})
    return sc


print(json.dumps({'one-pattern-two-styles': scene().write(OUT, 'one-pattern-two-styles')}))
