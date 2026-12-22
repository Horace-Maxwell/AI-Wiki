import json, sys, math
import numpy as np

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('variational-autoencoders')
d = ns['demo']()
a, c, w, b, r, s = d['parameters']
data = [float(v) for v in ns['DATA']]
code = [w * x + b for x in data]                                   # middle of each code
spread = [math.exp(.5 * (r + s * x)) for x in data]                # its width
back = [a * m + c for m in code]
NEW = 0.5
new_out = a * NEW + c
assert min(abs(new_out - x) for x in data) > 0.15

OUT = R / 'public' / 'anim' / 'variational-autoencoders'


def X(v):
    return 200 + 68 * v


def scene():
    sc = Scene(bi('Squeeze into a code, then rebuild', '先压成代码，再还原出来'), h=320)
    for k, y, label in (('d', 56, bi('data: six numbers', '数据：六个数')), ('z', 160, bi('codes', '代码')),
                        ('o', 262, bi('rebuilt numbers', '还原出的数'))):
        sc.line(f'ax-{k}', 30, y, 370, y, stroke=DIM, width=1.5)
        sc.text(f'l-{k}', 30, y - 30, label, size=13, anchor='start', weight=700)
    for i, x in enumerate(data):
        sc.circle(f'x-{i}', X(x), 56, 6, fill=BLUE)
        sc.rect(f'z-{i}', X(code[i] - spread[i]), 148, 68 * 2 * spread[i], 24, fill=PURPLE, fill_opacity=0.28, rx=12, o=0)
        sc.circle(f'm-{i}', X(x), 56, 4, fill=PURPLE, o=0)
        sc.circle(f'y-{i}', X(code[i]), 160, 5, fill=TEAL, o=0)
    pts = ' '.join(f'{X(t):.1f},{182 + 28 * (1 - math.exp(-t * t / 2)):.1f}' for t in np.linspace(-2.4, 2.4, 49))
    sc.el('bell', 'polyline', points=pts, stroke=YELLOW, stroke_width=2, fill='none', o=0)
    sc.circle('new', X(NEW), 200, 8, fill=YELLOW, o=0)
    sc.text('new-v', 200, 306, bi(f'new code {NEW}  →  new number {new_out:.2f}', f'新代码 {NEW}  →  新数 {new_out:.2f}'),
            size=14, fill=YELLOW, weight=700, o=0)
    sc.text('ex', 200, 306, bi(f'{data[0]:.0f} comes back as {back[0]:.2f}', f'{data[0]:.0f} 还原成 {back[0]:.2f}'), size=14, weight=700, o=0)

    sc.change(bi('A made-up data set: six numbers. A variational autoencoder learns to describe each one by a short code.',
                 '虚构数据：六个数。“变分自编码器”要学会给每个数配一个简短的代码。'),
              {**{f'x-{i}': {'fill': YELLOW} for i in range(6)}, 'l-d': {'fill': YELLOW}})
    s = {f'x-{i}': {'fill': BLUE} for i in range(6)}
    s.update({f'z-{i}': {'o': 1} for i in range(6)})
    s.update({f'm-{i}': {'o': 1, 'cx': X(code[i]), 'cy': 160, 'fill': YELLOW} for i in range(6)})
    s.update({'l-d': {'fill': WHITE}, 'l-z': {'fill': YELLOW}})
    sc.change(bi('One half, the encoder, turns each number into a code. The code is a fuzzy range, not an exact point.',
                 '前半部分叫编码器，把每个数变成代码。代码是一小段模糊范围，不是精确一点。'), s)
    s = {f'y-{i}': {'o': 1, 'cx': X(back[i]), 'cy': 262, 'fill': TEAL} for i in range(6)}
    s.update({f'm-{i}': {'fill': PURPLE} for i in range(6)})
    s.update({'l-z': {'fill': WHITE}, 'l-o': {'fill': YELLOW}, 'ex': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('The other half, the decoder, rebuilds a number from each code: close to the original, not exact.',
                 '后半部分叫解码器，从代码还原出数：和原来接近，但不完全一样。'), s)
    sc.change(bi('Training also keeps the codes inside one standard bell-shaped spread, so there are no far-off islands.',
                 '训练时还要求代码都待在一个标准的钟形分布里，不会散成远处的孤岛。'),
              {'bell': {'o': 1, 'stroke': YELLOW}, 'l-o': {'fill': WHITE}, 'ex': {'fill': WHITE}})
    sc.change(bi('That lets us invent: pick a new code from the bell and decode it. Out comes a number not in the data.',
                 '于是可以造新数据：从钟形里挑一个新代码再解码，得到数据里没有的数。'),
              {'new': {'o': 1, 'cy': 160, 'fill': YELLOW}, 'ex': {'o': 0}, 'new-v': {'o': 1}})
    sc.change(bi('So in this example it learned both to rebuild what it saw and to make something new but similar.',
                 '在这个例子里，它既学会了还原见过的数，也能造出相似的新数。'),
              {'new': {'cx': X(new_out), 'cy': 262}, 'new-v': {'fill': WHITE}, 'bell': {'stroke': DIM}})
    return sc


name = json.loads((Path(__file__).parent / 'placement.json').read_text())[0]['name']
print(json.dumps({name: scene().write(OUT, name)}))
