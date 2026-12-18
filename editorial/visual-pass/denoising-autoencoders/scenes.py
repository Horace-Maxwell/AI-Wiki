import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('denoising-autoencoders')
w_opt = ns['train']()
loss_id = ns['objective'](np.eye(2))[0]
loss_opt = ns['objective'](w_opt)[0]
eig = np.linalg.eigvalsh(ns['COV'])      # [0.2, 1.8]
shrink = eig / (eig + 0.25)              # [0.4444..., 0.8780...]
x_in = np.array([1.0, 0.0])
x_rec = w_opt @ x_in                     # [0.6612..., 0.2168...]

# Strong (common) component of (1,0) is (0.5, 0.5); weak (diff) is (0.5, -0.5)
p_common_raw = np.array([0.5, 0.5])
p_common_shr = shrink[1] * p_common_raw  # (0.439, 0.439)

OUT = R / 'public' / 'anim' / 'denoising-autoencoders'
dims = {}


def scene_pull_toward_correlated_signal():
    sc = Scene(bi('How denoising pulls (1, 0) to the signal',
                  '去噪如何把 (1, 0) 拉向信号方向'), h=298)

    ax = Axes(sc, 'ax', x=44, y=28, w=196, h=172,
              xlim=(-0.2, 1.2), ylim=(-0.3, 1.1),
              xticks=[0, 0.5, 1], yticks=[0, 0.5, 1],
              xlabel=bi('coord 1', '坐标 1'), ylabel=bi('coord 2', '坐标 2'),
              shown=False, equal=True)

    # Diagonal correlation line x1 = x2 (strong signal axis)
    sc.line('diag', ax.X(-0.15), ax.Y(-0.15), ax.X(1.05), ax.Y(1.05),
            color=TEAL, sw=1.8, dash='4 3', o=0)
    sc.text('diag-lbl', ax.X(0.95), ax.Y(1.04), bi('x₁ = x₂', 'x₁ = x₂'),
            size=13, color=TEAL, anchor='end', weight=700, o=0)

    # Projection segment from (1,0) to (0.5,0.5) showing the difference component
    sc.line('diff-seg', ax.X(1.0), ax.Y(0.0), ax.X(0.5), ax.Y(0.5),
            color=RED, sw=1.8, dash='3 3', o=0)

    # Arrow from (1,0) to reconstructed (0.661, 0.217)
    sc.arrow('move-arr', ax.X(1.0), ax.Y(0.0), ax.X(x_rec[0]), ax.Y(x_rec[1]),
             color=YELLOW, sw=2.2, o=0)

    # Dots: input (1,0) and moving point -> reconstructed (0.661, 0.217)
    sc.circle('p-in', ax.X(1.0), ax.Y(0.0), 5.5, fill=BLUE, o=0)
    sc.circle('p-cur', ax.X(1.0), ax.Y(0.0), 6.0, fill=YELLOW, o=0)

    # Right info card
    sc.rect('card', 246, 30, 140, 176, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 52, bi('Shrinkage', '各方向保留比例'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 80, bi('in: (1, 0)', '输入：(1, 0)'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 316, 108, bi(f'same: ×{shrink[1]:.2f}', f'同向：×{shrink[1]:.2f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 316, 134, bi(f'diff: ×{shrink[0]:.2f}', f'差向：×{shrink[0]:.2f}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 316, 162, bi(f'out: ({x_rec[0]:.2f}, {x_rec[1]:.2f})', f'输出：({x_rec[0]:.2f}, {x_rec[1]:.2f})'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 316, 190, bi(f'loss: {loss_id:.2f} -> {loss_opt:.3f}', f'误差：{loss_id:.2f} -> {loss_opt:.3f}'),
            size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Learned correlation fills in the noisy missing coordinate',
               '学到的相关性帮去噪器补回被噪声拉偏的坐标'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Corrupted input (1, 0)
    s1 = ax.show(1)
    s1.update({
        'p-in': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('In our correlated-signal example, a noisy observation arrives at (1, 0).',
                 '在本篇的相关信号例子里，观测到一个带噪输入点 (1, 0)。'), s1)

    # Step 2: Strong correlated signal direction x1 = x2 vs weak difference direction
    sc.change(bi(f'Clean coordinates tend to move together along the diagonal (variance {eig[1]:.1f}), while their difference is weak ({eig[0]:.1f}).',
                 f'干净信号的两维通常沿对角线同步变化（方差 {eig[1]:.1f}），而差值方向很弱（{eig[0]:.1f}）。'), {
        'p-in': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'diag': {'o': 1, 'stroke': YELLOW}, 'diag-lbl': {'o': 1, 'fill': YELLOW},
        'diff-seg': {'o': 1, 'stroke': YELLOW},
    })

    # Step 3: Shrinkage factors: 0.88 along diagonal, 0.44 along difference
    sc.change(bi(f'With noise variance 0.25, the denoiser keeps {shrink[1]:.2f} of the shared part but shrinks the weak difference to {shrink[0]:.2f}.',
                 f'噪声方差为 0.25 时，去噪器对同向分量保留 {shrink[1]:.2f}，对弱差值方向压到 {shrink[0]:.2f}。'), {
        'diag': {'stroke': TEAL}, 'diag-lbl': {'fill': TEAL}, 'diff-seg': {'stroke': RED},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Point moves from (1,0) to (0.66, 0.22), lowering expected half-MSE
    sc.change(bi(f'Recombining moves the point to ({x_rec[0]:.2f}, {x_rec[1]:.2f}), lifting the second coord and cutting loss from {loss_id:.2f} to {loss_opt:.3f}.',
                 f'合成后点移到 ({x_rec[0]:.2f}, {x_rec[1]:.2f})，第二坐标抬高到正数，期望损失从 {loss_id:.2f} 降至 {loss_opt:.3f}。'), {
        'r2': {'fill': TEAL}, 'r3': {'fill': RED},
        'move-arr': {'o': 1},
        'p-cur': {'o': 1, 'cx': ax.X(x_rec[0]), 'cy': ax.Y(x_rec[1]), 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, keeping the clean target forces the map to use coordinate correlation instead of copying noise.',
                 '在这个小例子里，保留干净目标迫使模型利用坐标相关性，而不是原样复制噪声。'), {
        'move-arr': {'stroke': TEAL}, 'p-cur': {'fill': TEAL},
        'r4': {'fill': TEAL}, 'r5': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['pull-toward-correlated-signal'] = scene_pull_toward_correlated_signal().write(OUT, 'pull-toward-correlated-signal')
print(json.dumps(dims))
