import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('spiking-neural-networks')
LAM = float(ns['LAM'])
at_threshold = int(ns['at_threshold'])
acc0 = float(ns['acc0'])
acc1 = float(ns['acc1'])
acc2 = float(ns['acc2'])
x_test = ns['x_test']
y_test = ns['y_test']
c1 = ns['c1']

in_c0 = float(x_test[y_test == 0].sum(axis=(1, 2)).mean())
in_c1 = float(x_test[y_test == 1].sum(axis=(1, 2)).mean())
m0 = c1[y_test == 0].mean(axis=0)
m0_a, m0_b = float(m0[0]), float(m0[1])

assert (at_threshold, round(acc0, 3), round(acc1, 3), round(acc2, 3)) == (0, 0.340, 0.995, 0.500)
assert (round(in_c0, 1), round(in_c1, 1), round(m0_a, 2), round(m0_b, 2)) == (36.0, 36.1, 4.36, 0.74)

OUT = R / 'public' / 'anim' / 'spiking-neural-networks'


def scene_surrogate_gradient_spike_learning():
    sc = Scene(bi('A smooth stand-in helps spikes learn',
                  '用平滑的替身教会脉冲网络'), h=264)

    # Left panel: hard spike step vs smooth surrogate derivative around threshold U = 1
    sc.text('ax-hdr', 103, 20, bi('step and smooth stand-in', '台阶与平滑替身'),
            size=13, fill=WHITE, weight=700, o=0)
    ax = Axes(sc, 'ax', 36, 34, 134, 134, (0.0, 2.0), (0.0, 1.12),
              xticks=[0, 1, 2], yticks=[0, 1])

    us = np.linspace(0.0, 2.0, 85)
    sur_vals = [float(1.0 / (1.0 + LAM * abs(u - 1.0)) ** 2) for u in us]

    sc.line('th-ln', ax.X(1.0), ax.Y(0.0), ax.X(1.0), ax.Y(1.05),
            stroke=DIM, width=1.2, dash='3 3', o=0)
    sc.polyline('cv-step', ax.pts([0.0, 0.999, 1.001, 2.0], [0.0, 0.0, 1.0, 1.0]),
                stroke=GREY, width=1.8, o=0)
    sc.polyline('cv-zero', ax.pts([0.0, 2.0], [0.0, 0.0]),
                stroke=RED, width=2.2, o=0)
    sc.polyline('cv-sur', ax.pts(us, sur_vals),
                stroke=TEAL, width=2.2, o=0)
    sc.circle('pk-dot', ax.X(1.0), ax.Y(1.0), 4.0, fill=TEAL, o=0)

    sc.text('ax-sub', 103, 206, bi('charge level (fires at 1)', '电量（到 1 就发放）'),
            size=13, fill=GREY, weight=600, o=0)

    # Right panel: 4 cards (rects drawn before text)
    cards = [
        ('pre', 34, bi(f'before training: {acc0:.2f}',
                       f'训练前：{acc0:.2f}'), BLUE),
        ('zth', 74, bi(f'step gives no hint ✗',
                       f'台阶没给提示 ✗'), RED),
        ('sur', 114, bi(f'smooth stand-in: {acc1:.2f} ✓',
                        f'用平滑替身：{acc1:.2f} ✓'), TEAL),
        ('big', 154, bi(f'ten times bigger step: {acc2:.2f} ✗',
                        f'步子大十倍：{acc2:.2f} ✗'), PURPLE),
    ]
    for key, yb, lbl, col in cards:
        sc.rect(f'bx-{key}', 182, yb, 204, 32, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
        sc.text(f'tx-{key}', 190, yb + 21, lbl, size=13, fill=col, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 224, 368, 30, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244,
            bi('Real spikes forward, smooth slope when learning',
               '向前发真脉冲，学习时用平滑的坡'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Timing-only made-up spike task starts at 0.340
    s1 = ax.show()
    s1.update({
        'ax-hdr': {'o': 1}, 'ax-sub': {'o': 1}, 'th-ln': {'o': 1},
        'cv-step': {'o': 1, 'stroke': YELLOW},
        'bx-pre': {'o': 1, 'stroke': YELLOW}, 'tx-pre': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Two kinds of synthetic spike trains have the same number of spikes ({in_c0:.0f} each, roughly); only timing differs. Accuracy: {acc0:.2f}.',
                 f'两种合成脉冲序列的脉冲数几乎一样（各约 {in_c0:.0f} 个），只有时间不同。准确率：{acc0:.2f}。'), s1)

    # Step 2: 0 membrane samples hit threshold 1 -> flat zero derivative
    sc.change(bi(f'A spiking neuron either fires or does not, like a step. That step is flat, so it gives learning no hint about which way to change.',
                 f'脉冲神经元要么发放要么不发放，像一级台阶。台阶是平的，没给学习提供往哪边改的提示。'), {
        'cv-step': {'stroke': GREY},
        'bx-pre': {'stroke': DIM}, 'tx-pre': {'fill': BLUE},
        'cv-zero': {'o': 1, 'stroke': YELLOW},
        'bx-zth': {'o': 1, 'stroke': YELLOW}, 'tx-zth': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Smooth surrogate gradient backward reaches 0.995
    sc.change(bi(f'Trick: still fire real spikes going forward, but when learning, pretend the step is a smooth slope. Test accuracy rises to {acc1:.2f}.',
                 f'办法：向前计算时仍然发真正的脉冲，学习时却假装台阶是一条平滑的坡。测试准确率升到 {acc1:.2f}。'), {
        'cv-zero': {'stroke': RED},
        'bx-zth': {'stroke': DIM}, 'tx-zth': {'fill': RED},
        'cv-sur': {'o': 1, 'stroke': YELLOW}, 'pk-dot': {'o': 1, 'fill': YELLOW},
        'bx-sur': {'o': 1, 'stroke': YELLOW}, 'tx-sur': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: 10x larger learning rate silences neurons -> 0.500
    sc.change(bi(f'Trained, the two kinds make {m0_a:.1f} and {m0_b:.1f} spikes. A step size ten times larger silences it: accuracy {acc2:.2f}.',
                 f'训练后两种序列发出 {m0_a:.1f} 和 {m0_b:.1f} 个脉冲。步子放大十倍，神经元就不发放了：准确率 {acc2:.2f}。'), {
        'cv-sur': {'stroke': TEAL}, 'pk-dot': {'fill': TEAL},
        'bx-sur': {'stroke': DIM}, 'tx-sur': {'fill': TEAL},
        'bx-big': {'o': 1, 'stroke': YELLOW}, 'tx-big': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'In this small test, a smooth stand-in for the step lets a spiking network learn timing, but it is sensitive to the step size.',
                 f'在这个小测试里，用平滑的替身代替台阶，脉冲网络就能学会时间模式，但它对学习步子很敏感。'), {
        'bx-big': {'stroke': DIM}, 'tx-big': {'fill': PURPLE},
        'bx-sur': {'stroke': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims = {'surrogate-gradient-spike-learning': scene_surrogate_gradient_spike_learning().write(OUT, 'surrogate-gradient-spike-learning')}
print(json.dumps(dims))
