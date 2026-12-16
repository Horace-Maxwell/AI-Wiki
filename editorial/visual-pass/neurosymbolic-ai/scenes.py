import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('neurosymbolic-ai')
SIZES = list(ns['SIZES'])
per_seed = ns['per_seed']
VALID = ns['VALID']

chance = float(np.max(np.bincount(VALID.ravel())) / 100.0)
acc_a = [float(np.mean(per_seed[n]['A'])) for n in SIZES]
acc_b = [float(np.mean(per_seed[n]['B'])) for n in SIZES]
acc_b4 = [float(np.mean(per_seed[n]['B4'])) for n in SIZES]
dig_100 = float(np.mean(per_seed[100]['Bdig']))
stuck_25 = float(min(per_seed[25]['Bdig']))

assert [round(x, 3) for x in acc_a] == [0.128, 0.163, 0.324, 0.615]
assert [round(x, 3) for x in acc_b] == [0.273, 0.871, 0.907, 0.940]
assert [round(x, 3) for x in acc_b4] == [0.083, 0.752, 0.814, 0.873]
assert (round(dig_100, 3), round(stuck_25, 2), round(chance, 2)) == (0.938, 0.01, 0.10)

OUT = R / 'public' / 'anim' / 'neurosymbolic-ai'


def scene_learning_digits_through_sum_rules():
    sc = Scene(bi('Built-in addition rule vs end-to-end net',
                  '内置加法规则与端到端网络对比'), h=264)

    # Left panel: log-spaced pair axis (25, 100, 400, 1600) with exact article tick values
    sc.text('ax-hdr', 103, 20, bi('test sum accuracy', '测试集求和准确率'),
            size=13, fill=WHITE, weight=700, o=0)

    x0, y0, pw, ph = 36.0, 34.0, 132.0, 134.0
    xs_px = [x0 + i * (pw / 3.0) for i in range(4)]

    def py(v):
        return y0 + ph - (v / 1.05) * ph

    sc.line('ax-x', x0, y0 + ph, x0 + pw, y0 + ph, stroke=GREY, width=1.5, o=0)
    sc.line('ax-y', x0, y0, x0, y0 + ph, stroke=GREY, width=1.5, o=0)
    for i, n_pairs in enumerate(SIZES):
        sc.text(f'xt-{i}', xs_px[i], y0 + ph + 17, f'{n_pairs}', size=13, fill=GREY, o=0)
    for j, yv in enumerate([0, 1]):
        sc.text(f'yt-{j}', x0 - 6, py(float(yv)) + 4, f'{yv}', size=13, fill=GREY, anchor='end', o=0)

    sc.line('ch-ln', x0, py(chance), x0 + pw, py(chance), stroke=DIM, width=1.2, dash='3 3', o=0)
    sc.polyline('cv-a', [(xs_px[i], py(acc_a[i])) for i in range(4)], stroke=RED, width=1.9, o=0)
    sc.polyline('cv-b', [(xs_px[i], py(acc_b[i])) for i in range(4)], stroke=TEAL, width=2.1, o=0)
    sc.polyline('cv-b4', [(xs_px[i], py(acc_b4[i])) for i in range(4)], stroke=PURPLE, width=1.9, o=0)

    for i in range(4):
        sc.circle(f'da-{i}', xs_px[i], py(acc_a[i]), 3.5, fill=RED, o=0)
        sc.circle(f'db-{i}', xs_px[i], py(acc_b[i]), 3.8, fill=TEAL, o=0)
        sc.circle(f'd4-{i}', xs_px[i], py(acc_b4[i]), 3.5, fill=PURPLE, o=0)

    sc.text('ax-sub', 103, 206, bi(f'training pairs ({SIZES[0]} to {SIZES[-1]})',
                                   f'训练图像对数（{SIZES[0]} 至 {SIZES[-1]}）'),
            size=13, fill=GREY, weight=600, o=0)

    # Right panel: 4 cards (rects drawn before text)
    cards = [
        ('a100', 34, bi(f'No rule: {acc_a[1]:.3f} ✗',
                        f'无规则：{acc_a[1]:.3f} ✗'), RED),
        ('b100', 74, bi(f'With rule: {acc_b[1]:.3f} ✓',
                        f'有规则：{acc_b[1]:.3f} ✓'), TEAL),
        ('st25', 114, bi(f'Unlucky run: {stuck_25:.2f} ✗',
                         f'运气差的一次：{stuck_25:.2f} ✗'), BLUE),
        ('b4', 154, bi(f'Two-digit sums: {acc_b4[3]:.3f} ✓',
                       f'两位数加法：{acc_b4[3]:.3f} ✓'), PURPLE),
    ]
    for key, yb, lbl, col in cards:
        sc.rect(f'bx-{key}', 194, yb, 192, 32, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
        sc.text(f'tx-{key}', 202, yb + 21, lbl, size=13, fill=col, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 224, 368, 30, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244,
            bi('In this toy, a known rule saves data',
               '在这个玩具里，已知规则能省数据'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: End-to-end network on sum labels only
    s1 = {
        'ax-hdr': {'o': 1}, 'ax-sub': {'o': 1},
        'ax-x': {'o': 1}, 'ax-y': {'o': 1}, 'ch-ln': {'o': 1},
        'xt-0': {'o': 1}, 'xt-1': {'o': 1}, 'xt-2': {'o': 1}, 'xt-3': {'o': 1},
        'yt-0': {'o': 1}, 'yt-1': {'o': 1},
        'cv-a': {'o': 1, 'stroke': YELLOW},
        'da-0': {'o': 1}, 'da-1': {'o': 1, 'fill': YELLOW}, 'da-2': {'o': 1}, 'da-3': {'o': 1},
        'bx-a100': {'o': 1, 'stroke': YELLOW}, 'tx-a100': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Toy data: pairs of noisy digit images labelled only with their sum. A network with no rule scores {acc_a[1]:.3f} on 100 pairs and {acc_a[3]:.3f} on 1600.',
                 f'玩具数据：成对的带噪数字图像，只标了两数之和。没有规则的网络用 100 对只得 {acc_a[1]:.3f}，用 1600 对也只有 {acc_a[3]:.3f}。'), s1)

    # Step 2: Neural digit perceptor + built-in sum rule reaches 0.871 at 100 pairs
    sc.change(bi(f'Now give the model the addition rule. With only 100 pairs it scores {acc_b[1]:.3f}, and it reads single digits ({dig_100:.3f}) without any digit labels.',
                 f'现在把加法规则交给模型。只用 100 对就得 {acc_b[1]:.3f}，没有数字标签，它也学会认单个数字（{dig_100:.3f}）。'), {
        'cv-a': {'stroke': RED}, 'da-1': {'fill': RED},
        'bx-a100': {'stroke': DIM}, 'tx-a100': {'fill': RED},
        'cv-b': {'o': 1, 'stroke': YELLOW},
        'db-0': {'o': 1}, 'db-1': {'o': 1, 'fill': YELLOW}, 'db-2': {'o': 1}, 'db-3': {'o': 1},
        'bx-b100': {'o': 1, 'stroke': YELLOW}, 'tx-b100': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Latent sum supervision can get stuck at 25 pairs (one seed at 0.01)
    sc.change(bi(f'With very little data it can still get stuck: at 25 pairs the average is {acc_b[0]:.3f}, and one unlucky run scores only {stuck_25:.2f}.',
                 f'数据太少时它仍可能卡住：25 对时平均只有 {acc_b[0]:.3f}，运气差的一次只得 {stuck_25:.2f}。'), {
        'cv-b': {'stroke': TEAL}, 'db-1': {'fill': TEAL},
        'bx-b100': {'stroke': DIM}, 'tx-b100': {'fill': TEAL},
        'db-0': {'fill': YELLOW, 'r': 5.0},
        'bx-st25': {'o': 1, 'stroke': YELLOW}, 'tx-st25': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Zero-retraining reuse on 2-digit numbers (4 images)
    sc.change(bi(f'With no retraining, the same digit reader can add two-digit numbers: {acc_b4[1]:.3f} after 100 pairs and {acc_b4[3]:.3f} after 1600.',
                 f'不用重新训练，同一个认数字的部分就能做两位数加法：学过 100 对得 {acc_b4[1]:.3f}，学过 1600 对得 {acc_b4[3]:.3f}。'), {
        'db-0': {'fill': TEAL, 'r': 3.8},
        'bx-st25': {'stroke': DIM}, 'tx-st25': {'fill': BLUE},
        'cv-b4': {'o': 1, 'stroke': YELLOW},
        'd4-0': {'o': 1}, 'd4-1': {'o': 1, 'fill': YELLOW}, 'd4-2': {'o': 1}, 'd4-3': {'o': 1, 'fill': YELLOW},
        'bx-b4': {'o': 1, 'stroke': YELLOW}, 'tx-b4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy test, giving a network a known rule saved data and let it be reused, because we knew the true rule.',
                 '在这个玩具测试里，给网络一条已知规则，既省了数据又能重复使用，因为我们知道真正的规则。'), {
        'cv-b4': {'stroke': PURPLE}, 'd4-1': {'fill': PURPLE}, 'd4-3': {'fill': PURPLE},
        'bx-b4': {'stroke': DIM}, 'tx-b4': {'fill': PURPLE},
        'bx-b100': {'stroke': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims = {'learning-digits-through-sum-rules': scene_learning_digits_through_sum_rules().write(OUT, 'learning-digits-through-sum-rules')}
print(json.dumps(dims))
