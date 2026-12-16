import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('benchmark-design')
abilities = np.asarray(ns['abilities'], dtype=float)
easy = np.asarray(ns['easy'], dtype=float)
hard = np.asarray(ns['hard'], dtype=float)
sigmoid = ns['sigmoid']
eps = float(ns['eps'])

acc_easy = [float(sigmoid(1.7 * (a - easy)).mean()) for a in abilities]
acc_hard = [float(sigmoid(1.7 * (a - hard)).mean()) for a in abilities]
obs_easy = [(1.0 - eps) * a + eps * (1.0 - a) for a in acc_easy]

ceil_obs = 1.0 - eps
eps_pct = int(round(eps * 100))
gain_easy_top = round(acc_easy[4], 3) - round(acc_easy[3], 3)
gain_hard_top = round(acc_hard[4], 3) - round(acc_hard[3], 3)

OUT = R / 'public' / 'anim' / 'benchmark-design'
dims = {}


def scene_headroom_and_ceiling():
    sc = Scene(bi('Why easy or noisy benchmarks go blind',
                  '为什么过易或错标的基准会失灵'), h=294)

    px0, px1 = 76, 356
    py0, py1 = 36, 196

    def X(i):
        return 96 + i * 60

    def Y(a):
        return round(py1 - a * (py1 - py0), 1)

    # Axes
    sc.line('y-ax', px0, 34, px0, py1, color=DIM, sw=1.4, o=0)
    sc.line('x-ax', px0, py1, px1, py1, color=DIM, sw=1.4, o=0)
    for yi, yv in enumerate((0.0, 0.5, 1.0)):
        yy = Y(yv)
        sc.line(f'ytk-{yi}', px0 - 5, yy, px0, yy, color=DIM, sw=1.3, o=0)
        sc.text(f'ytl-{yi}', px0 - 9, yy + 4, f'{yv:.1f}', size=13, color=GREY, anchor='end', o=0)
    for gi in range(5):
        gx = X(gi)
        sc.line(f'xtk-{gi}', gx, py1, gx, py1 + 5, color=DIM, sw=1.3, o=0)
        sc.text(f'xtl-{gi}', gx, py1 + 20, f'{gi + 1}', size=13, color=GREY, o=0)
    sc.text('x-lbl', 216, 235,
            bi('Model generation (weak → strong)', '模型代际（由弱到强）'),
            size=13, color=GREY, o=0)

    # Shaded label-noise ceiling band above 0.950 (path so no rect/text box warnings)
    yc = Y(ceil_obs)
    sc.path('ceil-band', f'M {px0} {py0} L {px1} {py0} L {px1} {yc} L {px0} {yc} Z',
            fill=RED, o=0)
    sc.line('ceil-ln', px0, yc, px1, yc, color=RED, sw=1.6, dash='5 3', o=0)
    sc.text('lbl-ceil', 216, 23,
            bi(f'{eps_pct}% wrong labels → {ceil_obs:.3f} cap',
               f'{eps_pct}% 错标 → 上限封在 {ceil_obs:.3f}'),
            size=13, color=RED, weight=700, o=0)

    # Curves: easy, noisy-easy, hard
    pts_easy = [(X(i), Y(v)) for i, v in enumerate(acc_easy)]
    pts_obs = [(X(i), Y(v)) for i, v in enumerate(obs_easy)]
    pts_hard = [(X(i), Y(v)) for i, v in enumerate(acc_hard)]

    sc.polyline('ln-easy', pts_easy, color=BLUE, sw=2.3, o=0)
    sc.polyline('ln-obs', pts_obs, color=RED, sw=2.2, o=0)
    sc.polyline('ln-hard', pts_hard, color=TEAL, sw=2.4, o=0)

    for i in range(5):
        sc.circle(f'ce-{i}', *pts_easy[i], 3.8, fill=BLUE, o=0)
        sc.circle(f'co-{i}', *pts_obs[i], 3.6, fill=RED, o=0)
        sc.circle(f'ch-{i}', *pts_hard[i], 4.0, fill=TEAL, o=0)

    # Labels in verified curve-free regions
    sc.text('lbl-easy', 142, 124,
            bi(f'Easy (+{gain_easy_top:.3f})', f'简单题 (+{gain_easy_top:.3f})'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('lbl-hard', 296, 164,
            bi(f'Hard (+{gain_hard_top:.3f} ✓)', f'高难题 (+{gain_hard_top:.3f} ✓)'),
            size=13, color=TEAL, weight=700, o=0)

    # Takeaway banner
    sc.rect('bar', 18, 248, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 270,
            bi('Keep headroom, clean labels, and enough items',
               '留足难度余量、清理错标并保证题量'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Easy test saturates at the top
    s1 = {'y-ax': {'o': 1}, 'x-ax': {'o': 1}, 'x-lbl': {'o': 1},
          'ln-easy': {'o': 1, 'stroke': YELLOW},
          'lbl-easy': {'o': 1, 'fill': YELLOW}}
    for yi in range(3):
        s1[f'ytk-{yi}'] = {'o': 1}
        s1[f'ytl-{yi}'] = {'o': 1}
    for gi in range(5):
        s1[f'xtk-{gi}'] = {'o': 1}
        s1[f'xtl-{gi}'] = {'o': 1}
        s1[f'ce-{gi}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this synthetic example, on an easy test, five stronger model generations rise from {acc_easy[0]:.3f} to {acc_easy[4]:.3f}, squeezing the last jump to +{gain_easy_top:.3f}.',
                 f'在这个合成例子里，偏易的测试集上，五代模型从 {acc_easy[0]:.3f} 升至 {acc_easy[4]:.3f} 后触顶饱和，最后一代仅涨 +{gain_easy_top:.3f}。'), s1)

    # Step 2: 5% wrong labels cap measured score at 0.950
    s2 = {'ln-easy': {'stroke': BLUE, 'o': 0.45}, 'lbl-easy': {'fill': BLUE},
          'ceil-band': {'o': 0.16},
          'ceil-ln': {'o': 1, 'stroke': YELLOW},
          'lbl-ceil': {'o': 1, 'fill': YELLOW},
          'ln-obs': {'o': 1, 'stroke': YELLOW}}
    for gi in range(5):
        s2[f'ce-{gi}'] = {'fill': BLUE, 'o': 0.45}
        s2[f'co-{gi}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'With {eps_pct}% wrong test labels, even a flawless model caps at {ceil_obs:.3f}, compressing the top two generations to {obs_easy[3]:.3f} and {obs_easy[4]:.3f}.',
                 f'若有 {eps_pct}% 的错误标签，满分模型也只能测出 {ceil_obs:.3f}，前两代进一步被压到 {obs_easy[3]:.3f} 与 {obs_easy[4]:.3f}。'), s2)

    # Step 3: Harder benchmark restores headroom
    s3 = {'ceil-ln': {'stroke': RED}, 'lbl-ceil': {'fill': RED},
          'ln-obs': {'stroke': RED, 'o': 0.65},
          'ln-hard': {'o': 1, 'stroke': YELLOW},
          'lbl-hard': {'o': 1, 'fill': YELLOW}}
    for gi in range(5):
        s3[f'co-{gi}'] = {'fill': RED, 'o': 0.65}
        s3[f'ch-{gi}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'A harder benchmark keeps headroom below the ceiling, separating generations four and five clearly ({acc_hard[3]:.3f} vs {acc_hard[4]:.3f}, +{gain_hard_top:.3f}).',
                 f'换用难度更高的基准才能留出余量，把第四代与第五代清晰拉开（{acc_hard[3]:.3f} 对 {acc_hard[4]:.3f}，相差 +{gain_hard_top:.3f}）。'), s3)

    # Step 4: Floor trade-off on weakest generation
    s4 = {'ln-hard': {'stroke': TEAL}, 'lbl-hard': {'fill': TEAL},
          'ch-0': {'fill': YELLOW}, 'ch-1': {'fill': YELLOW},
          'ch-2': {'fill': TEAL}, 'ch-3': {'fill': TEAL}, 'ch-4': {'fill': TEAL}}
    sc.change(bi(f'That same hard test crushes the earliest model to {acc_hard[0]:.3f}: no single static ruler fits beginners and frontier models forever.',
                 f'但同一套高难题会把初代模型压到 {acc_hard[0]:.3f}：没有一把固定不变的尺子能永远兼顾初代与前沿模型。'), s4)

    # Step 5: Takeaway
    sc.change(bi('A useful benchmark needs room below the label-noise ceiling, no shortcuts, and (in this toy) thousands of items.',
                 '好用的基准既要在错标上限下留有余量，又要排查伪迹捷径，并且在这个玩具例子里要数千道题。'), {
        'ch-0': {'fill': TEAL}, 'ch-1': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })
    return sc


for name, make_sc in [('headroom-and-ceiling', scene_headroom_and_ceiling)]:
    dims[name] = make_sc().write(OUT, name)

print(json.dumps(dims))
