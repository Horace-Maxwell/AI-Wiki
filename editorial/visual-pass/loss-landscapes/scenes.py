import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('loss-landscapes')
loss = ns['loss']
rescale = ns['rescale']

base = np.array([1.0, 1.0])
stretched = rescale([1, 1], 10)
prod_base = float(np.prod(base))
prod_str = float(np.prod(stretched))

d_max = 0.1
pct = int(round(d_max * 100))
xs = [float(u) for u in np.linspace(-d_max, d_max, 41)]
ys_base = [loss(base + [0.0, u]) for u in xs]
ys_str_abs = [loss(stretched + [0.0, u]) for u in xs]
ys_str_rel = [loss(stretched + [0.0, u * abs(stretched[1])]) for u in xs]

l_base = round(loss(base + [0.0, d_max]), 9)
l_str_abs = round(loss(stretched + [0.0, d_max]), 9)
l_str_rel = round(loss(stretched + [0.0, d_max * abs(stretched[1])]), 9)
ratio = int(round(l_str_abs / l_base))

OUT = R / 'public' / 'anim' / 'loss-landscapes'
dims = {}


def scene_rescaling_sharpness_illusion():
    sc = Scene(bi('Why the same model can look far sharper',
                  '同一模型为何会显得尖锐百倍'), h=274)

    ax = Axes(sc, 'ax', x=52, y=34, w=184, h=144,
              xlim=(-0.11, 0.12), ylim=(-0.03, 0.55),
              xticks=[-0.1, 0.0, 0.1], yticks=[0.0, 0.25, 0.5],
              xlabel=bi('nudge size', '扰动步长'),
              ylabel=bi('loss', '损失'), shown=False)

    sc.polyline('c-base', ax.pts(xs, ys_base), color=BLUE, sw=2.6, o=0)
    sc.polyline('c-str', ax.pts(xs, ys_str_abs), color=RED, sw=2.6, o=0)

    sc.circle('p0', ax.X(0.0), ax.Y(0.0), 4.5, fill=TEAL, o=0)
    sc.circle('p-base', ax.X(d_max), ax.Y(l_base), 4.8, fill=BLUE, o=0)
    sc.circle('p-str', ax.X(d_max), ax.Y(l_str_abs), 4.8, fill=RED, o=0)

    # Right summary card
    sc.rect('card', 246, 34, 140, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 56, bi(f'product = {fmt(prod_base)}', f'乘积 = {fmt(prod_base)}'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 84, bi(f'(1, 1): {l_base}', f'(1, 1)：{l_base}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 316, 112,
            bi(f'({fmt(stretched[0])}, {fmt(stretched[1])}): {l_str_abs}',
               f'({fmt(stretched[0])}, {fmt(stretched[1])})：{l_str_abs}'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r3', 316, 140,
            bi(f'{pct}% nudge: {l_str_rel}', f'{pct}% 扰动：{l_str_rel}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 316, 166,
            bi('curves overlap', '两条曲线重合'),
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 230, 364, 34, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('bt', 200, 252,
            bi('Sharpness depends on how weight nudges are scaled',
               '尖锐与否取决于如何衡量权重扰动的尺度'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Shallow slice around (1, 1)
    s1 = ax.show(1)
    s1.update({
        'p0': {'o': 1},
        'c-base': {'o': 1, 'stroke': YELLOW},
        'p-base': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up model, weights (1, 1) have zero loss; nudging the second weight by +{d_max} raises loss to only {l_base}.',
                 f'在这个虚构模型里，权重 (1, 1) 损失为零；把第二权重加 {d_max}，损失只升到 {l_base}。'), s1)

    # Step 2: Rescale to (10, 0.1) -> identical product and predictions
    sc.change(bi(f'Rescale the weights to ({fmt(stretched[0])}, {fmt(stretched[1])}): their product is still {fmt(prod_str)}, so every prediction stays identical.',
                 f'把权重缩放为 ({fmt(stretched[0])}, {fmt(stretched[1])})：乘积仍是 {fmt(prod_str)}，对所有输入的预测完全不变。'), {
        'c-base': {'stroke': BLUE}, 'p-base': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'p0': {'fill': YELLOW}, 'ch': {'fill': YELLOW},
    })

    # Step 3: Fixed +0.1 nudge on (10, 0.1) gives 0.5 (100x higher)
    sc.change(bi(f'Yet the same fixed +{d_max} nudge now shoots the loss up to {l_str_abs}—{ratio} times higher, looking like a sharp cliff.',
                 f'但同样加固定量 {d_max}，损失却飙到 {l_str_abs}（高出 {ratio} 倍），显得像陡峭悬崖。'), {
        'p0': {'fill': TEAL}, 'ch': {'fill': GREY},
        'c-str': {'o': 1, 'stroke': YELLOW},
        'p-str': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Morph steep curve onto shallow curve via 10% relative nudge
    sc.change(bi(f'Scale the nudge to {pct}% of each weight instead: the steep curve drops onto the shallow one at loss {l_str_rel}.',
                 f'改按各自权重的 {pct}% 施加扰动：陡曲线立刻落回缓曲线上，损失同为 {l_str_rel}。'), {
        'r2': {'fill': RED},
        'c-str': {'points': pts_str(ax.pts(xs, ys_str_rel)), 'stroke': YELLOW},
        'p-str': {'cy': ax.Y(l_str_rel), 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small linear example, apparent sharpness came from fixed-step coordinates, not a different model—check how slices are scaled.',
                 '在这个双权重小例子里，表面上的陡峭来自固定步长坐标而非函数变化——看曲面图先看尺度。'), {
        'c-str': {'stroke': TEAL, 'dash': '5 4'},
        'p-str': {'fill': TEAL},
        'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('rescaling-sharpness-illusion', scene_rescaling_sharpness_illusion)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
