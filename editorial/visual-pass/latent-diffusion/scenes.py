import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'latent-diffusion'
import numpy as np

ns = article_ns('latent-diffusion')
N, SEED = 40, 61
_, var, scale = ns['codec'](2)
v = var * scale ** 2
beta = np.linspace(.01, .2, 24)
alpha = 1 - beta
a = np.cumprod(alpha)
prev = np.r_[1, a[:-1]]
vt = a[:, None] * v + 1 - a[:, None]
vp = prev[:, None] * v + 1 - prev[:, None]
rng = np.random.default_rng(SEED)
z = rng.normal(size=(N, 2)) * np.sqrt(vt[-1])
start = z.copy()
for t in range(23, -1, -1):
    z = z * (np.sqrt(alpha[t]) * vp[t] / vt[t]) + rng.normal(size=z.shape) * np.sqrt(beta[t] * vp[t] / vt[t])
    if t == 12:
        half = z.copy()
assert np.allclose(z, ns['latent_sample'](N, 2, SEED))   # the same chain as the article's sampler
assert v[0] > v[1]
full = ns['decode'](z[:1])[0]
CX, CY, K = 200, 138, 36
PICK = 0


def scene():
    sc = Scene(bi('Making new data inside a small code', '在“小代码”里生成新数据'), h=330)
    sc.text('h', 200, 24, bi('each dot is a code of 2 numbers', '每个点是由 2 个数组成的代码'), size=13, fill=GREY, o=0)
    sc.line('ax', 70, CY, 330, CY, stroke=DIM, width=1.2, o=0)
    sc.line('ay', CX, 44, CX, 232, stroke=DIM, width=1.2, o=0)
    pts = np.clip(start, -2.55, 2.55)
    for i in range(N):
        sc.circle(f'p{i}', CX + K * pts[i, 0], CY - K * pts[i, 1], 3.5, fill=BLUE, o=0)
    sc.rect('b4', 14, 250, 150, 34, fill='#172136', stroke=BLUE, sw=1.4, rx=7)
    sc.text('t4', 89, 272, bi('data: 4 numbers', '数据：4 个数'), size=13)
    sc.arrow('ar', 172, 267, 222, 267, o=0)
    sc.text('al', 197, 252, bi('pack', '压缩'), size=13, o=0)
    sc.rect('b2', 230, 250, 156, 34, fill='#172136', stroke=BLUE, sw=1.4, rx=7, o=0)
    sc.text('t2', 308, 272, bi('code: 2 numbers', '代码：2 个数'), size=13, o=0)
    sc.text('out', 200, 310, ', '.join(f'{x:.2f}' for x in full), size=15, weight=700, o=0)

    def cloud(arr, color):
        c = np.clip(arr, -2.55, 2.55)
        return {f'p{i}': {'o': 1, 'cx': CX + K * float(c[i, 0]), 'cy': CY - K * float(c[i, 1]), 'fill': color} for i in range(N)}

    sc.change(bi('Made-up data: each item is 4 numbers. A packer squeezes it into a code of just 2, losing a little.',
                 '虚构数据：每条是 4 个数。压缩器把它挤成只有 2 个数的代码，会丢一点细节。'),
              {'ar': {'o': 1}, 'al': {'o': 1}, 'b2': {'o': 1, 'stroke': YELLOW}, 't2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('To make something new, start with random codes. Each dot is pure chance for now.',
                 '要造新东西，先随机取一批代码。现在每个点都纯属碰运气。'),
              {'b2': {'stroke': BLUE}, 't2': {'fill': WHITE}, 'h': {'o': 1}, 'ax': {'o': 1}, 'ay': {'o': 1}, **cloud(start, YELLOW)})
    sc.change(bi('A cleaner adjusts every dot a little, round after round. Here it is halfway.',
                 '“去噪器”一轮一轮地微调每个点。这是做到一半的样子。'), cloud(half, YELLOW))
    sc.change(bi('At the end the cloud is wider than it is tall, which is the shape of real codes in this example.',
                 '最后这团点变得横向宽、纵向窄，正是本例里真实代码的形状。'), cloud(z, YELLOW))
    s = cloud(z, BLUE)
    s[f'p{PICK}'].update(fill=YELLOW, r=7)
    s.update({'out': {'o': 1, 'fill': YELLOW}, 'al': {'text': bi('unpack', '解压')},
              'ar': {'x1': 222, 'x2': 172, 'stroke': YELLOW}})
    sc.change(bi('Take one finished code and unpack it into 4 numbers: a new item.',
                 '取一个做好的代码，解压回 4 个数，就得到一条新数据。'), s)
    sc.change(bi('The slow cleaning happens on the small code. What the packer threw away does not come back.',
                 '费时的去噪只在小代码上做。压缩时丢掉的东西，解压也找不回来。'),
              {'out': {'fill': WHITE}, f'p{PICK}': {'fill': BLUE, 'r': 3.5}, 'ar': {'stroke': GREY},
               'b2': {'stroke': YELLOW}, 't2': {'fill': YELLOW}})
    return sc


print(json.dumps({'clean-up-small-codes': scene().write(OUT, 'clean-up-small-codes')}))
