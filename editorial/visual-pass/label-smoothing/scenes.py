import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('label-smoothing')
target_distribution = ns['target_distribution']
loss_grad = ns['loss_grad']

k_classes = 3
eps_val = 0.2
steps_n = 120

q_hard = target_distribution(k_classes, 1, 0.0)
q_smooth = target_distribution(k_classes, 1, eps_val)
q_right = float(q_smooth[1])
q_other = float(q_smooth[0])
opt_gap = float(np.log(13.0))

def trace_gap(eps):
    z = np.zeros(k_classes)
    pts = [(0, 0.0)]
    for s in range(1, steps_n + 1):
        _, grad, _ = loss_grad(z, 1, eps)
        z = z - 0.5 * grad
        if s % 4 == 0:
            pts.append((s, float(z[1] - z[0])))
    return pts

pts_hard = trace_gap(0.0)
pts_smooth = trace_gap(eps_val)
gap_hard_end = pts_hard[-1][1]
gap_smooth_end = pts_smooth[-1][1]

OUT = R / 'public' / 'anim' / 'label-smoothing'


def scene_soft_target_caps_gap():
    sc = Scene(bi('Softening labels caps the score gap',
                  '把硬标签改软为何能封顶得分差距'), h=250)

    # ---- Left panel: 3 target probability bars ----
    sc.text('l-hdr', 95, 22, bi('target probabilities', '目标概率分布'),
            size=13, fill=BLUE, weight=700, o=0)
    y_qbase = 198.0
    bh_max = 130.0
    cxs = [48.0, 95.0, 142.0]

    sc.line('q-base', 24, y_qbase, 166, y_qbase, stroke=GREY, width=1.5, o=0)
    for i, cx in enumerate(cxs):
        h0 = float(q_hard[i]) * bh_max
        sc.rect(f'qbar-{i}', cx - 13, y_qbase - h0, 26, h0,
                fill=YELLOW if i == 1 else BLUE, rx=3, o=0)
        vtxt = '1.00' if i == 1 else '0'
        sc.text(f'qval-{i}', cx, y_qbase - h0 - 7, vtxt,
                size=13, fill=YELLOW if i == 1 else GREY, weight=700, o=0)
        clbl = bi('2 ✓', '2 ✓') if i == 1 else str(i + 1)
        sc.text(f'qlbl-{i}', cx, y_qbase + 18, clbl, size=13, fill=GREY, o=0)

    sc.text('q-foot', 95, 238, bi(f'{k_classes} classes', f'{k_classes} 个类别'),
            size=13, fill=GREY, o=0)

    # ---- Right panel: Score gap over 120 steps ----
    sc.text('r-hdr', 294, 22, bi('score gap (right − wrong)', '得分差距（正确减其余）'),
            size=13, fill=TEAL, weight=700, o=0)
    ax = Axes(sc, 'ax', x=216, y=44, w=156, h=154,
              xlim=(0, 120), ylim=(0, 5.2),
              xticks=[0, 60, 120], yticks=[0, 2, 4],
              xlabel=bi('step', '更新步数'), shown=False)

    sc.polyline('c-hard', [(ax.X(s), ax.Y(g)) for s, g in pts_hard],
                stroke=RED, width=2.3, o=0)
    sc.text('lbl-hard', 228, 56,
            bi(f'hard: {gap_hard_end:.1f} ↑', f'硬标签：{gap_hard_end:.1f} ↑'),
            size=13, fill=RED, anchor='start', weight=700, o=0)

    sc.line('ceil-ln', ax.X(0), ax.Y(opt_gap), ax.X(120), ax.Y(opt_gap),
            stroke=TEAL, width=1.4, dash='4 3', o=0)
    sc.polyline('c-smooth', [(ax.X(s), ax.Y(g)) for s, g in pts_smooth],
                stroke=TEAL, width=2.5, o=0)
    sc.text('lbl-smooth', 370, 142,
            bi(f'smooth: {opt_gap:.2f} ✓', f'软标签：{opt_gap:.2f} ✓'),
            size=13, fill=TEAL, anchor='end', weight=700, o=0)

    # Step 1: Hard one-hot target (0, 1, 0)
    s1 = {'l-hdr': {'o': 1}, 'q-base': {'o': 1}, 'q-foot': {'o': 1}}
    for i in range(k_classes):
        s1[f'qbar-{i}'] = {'o': 1, 'fill': YELLOW if i == 1 else BLUE}
        s1[f'qval-{i}'] = {'o': 1, 'fill': YELLOW if i == 1 else GREY}
        s1[f'qlbl-{i}'] = {'o': 1}
    sc.change(bi('A hard label gives probability 1 to the labeled class and 0 to the other two.',
                 '硬标签把概率 1 全给标注类别，其余两个类别都给 0。'), s1)

    # Step 2: Soften target with epsilon = 0.2 -> (1/15, 13/15, 1/15) ≈ (0.07, 0.87, 0.07)
    s2 = {}
    for i, cx in enumerate(cxs):
        hs = float(q_smooth[i]) * bh_max
        s2[f'qbar-{i}'] = {'y': y_qbase - hs, 'height': hs, 'fill': YELLOW}
        s2[f'qval-{i}'] = {'y': y_qbase - hs - 7, 'text': f'{float(q_smooth[i]):.2f}', 'fill': YELLOW}
    sc.change(bi(f'Label smoothing shares {eps_val:g} across all {k_classes} classes: the right class drops to {q_right:.2f} and each other gets {q_other:.2f}.',
                 f'标签平滑把 {eps_val:g} 均分给 {k_classes} 个类别：正确类降为 {q_right:.2f}，其余各类分到 {q_other:.2f}。'), s2)

    # Step 3: Show right panel — hard label keeps widening score gap endlessly (4.7 at step 120)
    s3 = ax.show(1)
    s3.update({
        'qbar-0': {'fill': BLUE}, 'qval-0': {'fill': BLUE},
        'qbar-1': {'fill': TEAL}, 'qval-1': {'fill': TEAL},
        'qbar-2': {'fill': BLUE}, 'qval-2': {'fill': BLUE},
        'r-hdr': {'o': 1},
        'c-hard': {'o': 1, 'stroke': YELLOW},
        'lbl-hard': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With the hard label, the score gap keeps widening and has reached {gap_hard_end:.1f} by step {steps_n}.',
                 f'用硬标签训练时，正确与错误类的得分差距不断拉大，到第 {steps_n} 步已升至 {gap_hard_end:.1f}。'), s3)

    # Step 4: Smoothed target levels off at log 13 ≈ 2.56
    sc.change(bi(f'With the softened target, once predictions match {q_right:.2f} and {q_other:.2f} the push stops, capping the gap at {opt_gap:.2f}.',
                 f'改用软目标后，预测贴近 {q_right:.2f} 与 {q_other:.2f} 时推力归零，得分差距封顶在 {opt_gap:.2f}。'), {
        'c-hard': {'stroke': RED}, 'lbl-hard': {'fill': RED},
        'ceil-ln': {'o': 1, 'stroke': YELLOW},
        'c-smooth': {'o': 1, 'stroke': YELLOW},
        'lbl-smooth': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Sharing a small slice of target probability caps runaway score gaps, though it does not guarantee calibrated probabilities.',
                 '分出一小部分目标概率能阻止得分差距无限拉大，但这并不保证输出概率已校准。'), {
        'ceil-ln': {'stroke': TEAL},
        'c-smooth': {'stroke': TEAL},
        'lbl-smooth': {'fill': TEAL},
    })

    return sc


dims = {'soft-target-caps-gap': scene_soft_target_caps_gap().write(OUT, 'soft-target-caps-gap')}
print(json.dumps(dims))
