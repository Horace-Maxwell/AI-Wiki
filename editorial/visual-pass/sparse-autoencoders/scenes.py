import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('sparse-autoencoders')
rho = 0.1
_, (_, _, m0, rec0) = ns['train'](0.0)
_, (_, _, m1, rec1) = ns['train'](0.1)
_, (_, _, m2, rec2) = ns['train'](1.0)

m0_l = m0.tolist()
m1_l = m1.tolist()
m2_l = m2.tolist()

balanced = np.array([[0.2, 0.0], [0.0, 0.2]])
same = np.full((2, 2), rho)
b00, b01 = float(balanced[0, 0]), float(balanced[0, 1])

OUT = R / 'public' / 'anim' / 'sparse-autoencoders'
dims = {}


def scene_unit_means_and_patterns():
    sc = Scene(bi('Quieting unit averages in a wider code',
                  '约束宽编码的平均活动水平'), h=252)

    # Left panel: 3 hidden-unit mean activity bars with target line at rho = 0.10
    uxs = [52, 112, 172]
    y_bot = 204.0
    scale = 230.0
    bw = 32.0

    def bar_y(val):
        h = max(3.0, float(val) * scale)
        return y_bot - h, h

    y_rho = y_bot - rho * scale
    sc.line('base-l', 22, y_bot, 204, y_bot, stroke=DIM, width=1.3, o=0)
    sc.line('rho-line', 22, y_rho, 204, y_rho, stroke=PURPLE, width=1.5, dash='4 3', o=0)
    sc.line('div', 220, 20, 220, 232, stroke=DIM, width=1.2, dash='4 3', o=0)

    # All rects drawn before any text
    for i, cx in enumerate(uxs):
        by, bh = bar_y(m0_l[i])
        sc.rect(f'ub-{i}', cx - bw / 2, by, bw, bh, fill=BLUE, rx=4, o=0)

    # Right panel: two 2-row pattern cards sharing the exact same (0.1, 0.1) unit average
    sc.rect('card-a', 234, 42, 152, 74, fill='#172136', stroke=TEAL, sw=1.4, rx=7, o=0)
    sc.rect('card-b', 234, 134, 152, 74, fill='#172136', stroke=PURPLE, sw=1.4, rx=7, o=0)

    # All text elements drawn after rects
    sc.text('hdr-l', 112, 20, bi('3 hidden unit averages', '3 个隐藏单元均值'), size=13, color=GREY, weight=700, o=0)
    sc.text('rho-lbl', 112, 40, bi(f'dashed = target {rho:.2f}', f'虚线 = 目标 {rho:.2f}'),
            size=13, color=PURPLE, weight=600, o=0)

    for i, cx in enumerate(uxs):
        idx = i + 1
        by, _ = bar_y(m0_l[i])
        sc.text(f'uv-{i}', cx, by - 7, f'{m0_l[i]:.2f}', size=13, color=BLUE, weight=700, o=0)
        sc.text(f'ul-{i}', cx, 224, bi(f'u{idx}', f'单元{idx}'), size=13, color=GREY, weight=600, o=0)

    sc.text('hdr-r', 310, 22, bi(f'both average ({rho:.1f}, {rho:.1f})', f'均值同为 ({rho:.1f}, {rho:.1f})'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('ca-t1', 310, 62, bi('one unit per row', '每行只亮一个'), size=13, color=TEAL, weight=700, o=0)
    sc.text('ca-t2', 310, 84, f'({b00:.1f}, {b01:.0f})', size=13, color=WHITE, weight=600, o=0)
    sc.text('ca-t3', 310, 104, f'({b01:.0f}, {b00:.1f})', size=13, color=WHITE, weight=600, o=0)

    sc.text('cb-t1', 310, 154, bi('both units every row', '每行全都微亮'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('cb-t2', 310, 176, f'({rho:.1f}, {rho:.1f})', size=13, color=WHITE, weight=600, o=0)
    sc.text('cb-t3', 310, 196, f'({rho:.1f}, {rho:.1f})', size=13, color=WHITE, weight=600, o=0)

    # Step 1: No activity penalty (beta = 0) -> high unit averages ~ 0.51 - 0.56
    s1 = {'base-l': {'o': 1}, 'hdr-l': {'o': 1}, 'rho-line': {'o': 1}, 'rho-lbl': {'o': 1}}
    for i in range(3):
        s1[f'ub-{i}'] = {'o': 1, 'fill': YELLOW}
        s1[f'uv-{i}'] = {'o': 1, 'fill': YELLOW}
        s1[f'ul-{i}'] = {'o': 1}
    sc.change(bi(f'With three hidden units and no activity penalty, unit averages stay high at {m0_l[0]:.2f}, {m0_l[1]:.2f} and {m0_l[2]:.2f}.',
                 f'三个隐藏单元在不加活动惩罚时，平均活动高达 {m0_l[0]:.2f}、{m0_l[1]:.2f} 和 {m0_l[2]:.2f}。'), s1)

    # Step 2: Mild penalty (beta = 0.1) pulls averages down to 0.22, 0.17, 0.15
    s2 = {'rho-line': {'stroke': YELLOW}, 'rho-lbl': {'fill': YELLOW}}
    for i in range(3):
        by, bh = bar_y(m1_l[i])
        s2[f'ub-{i}'] = {'y': by, 'height': bh, 'fill': YELLOW}
        s2[f'uv-{i}'] = {'y': by - 7, 'text': f'{m1_l[i]:.2f}', 'fill': YELLOW}
    sc.change(bi(f'Adding a mild penalty toward target {rho:.2f} pulls the three unit averages down to {m1_l[0]:.2f}, {m1_l[1]:.2f} and {m1_l[2]:.2f}.',
                 f'加入朝向目标 {rho:.2f} 的轻度惩罚后，三个单元均值降到 {m1_l[0]:.2f}、{m1_l[1]:.2f} 和 {m1_l[2]:.2f}。'), s2)

    # Step 3: Stronger penalty (beta = 1.0) brings averages near 0.11 - 0.12
    s3 = {'rho-line': {'stroke': PURPLE}, 'rho-lbl': {'fill': PURPLE}}
    for i in range(3):
        by, bh = bar_y(m2_l[i])
        s3[f'ub-{i}'] = {'y': by, 'height': bh, 'fill': YELLOW}
        s3[f'uv-{i}'] = {'y': by - 7, 'text': f'{m2_l[i]:.2f}', 'fill': YELLOW}
    sc.change(bi(f'A stronger penalty pulls averages to {m2_l[0]:.2f}, {m2_l[1]:.2f} and {m2_l[2]:.2f}, close to {rho:.2f} while balancing reconstruction.',
                 f'增强惩罚后均值压到 {m2_l[0]:.2f}、{m2_l[1]:.2f} 和 {m2_l[2]:.2f}，兼顾重建而逼近目标 {rho:.2f}。'), s3)

    # Step 4: Same 0.10 unit average can come from very different per-example patterns
    s4 = {
        'div': {'o': 1}, 'hdr-r': {'o': 1, 'fill': YELLOW},
        'card-a': {'o': 1, 'stroke': YELLOW}, 'ca-t1': {'o': 1, 'fill': YELLOW}, 'ca-t2': {'o': 1}, 'ca-t3': {'o': 1},
        'card-b': {'o': 1, 'stroke': YELLOW}, 'cb-t1': {'o': 1, 'fill': YELLOW}, 'cb-t2': {'o': 1}, 'cb-t3': {'o': 1},
    }
    for i in range(3):
        s4[f'ub-{i}'] = {'fill': TEAL}
        s4[f'uv-{i}'] = {'fill': TEAL}
    sc.change(bi(f'On the right, alternating {b00:.1f} and {b01:.0f} gives the exact same {rho:.1f} unit average as a flat {rho:.1f} everywhere.',
                 f'看右侧：轮流激活 {b00:.1f} 与 {b01:.0f}，和每行都取 {rho:.1f}，算出的单元均值同样是 {rho:.1f}。'), s4)

    # Step 5: Final takeaway frame
    sc.change(bi('Average-activity penalties keep a wide code quiet on average, without forcing exact zeros or few active units per example.',
                 '平均活动惩罚能让宽编码整体保持低活跃，但不保证精确为零，也不保证单个样本只激活少数单元。'), {
        'hdr-r': {'fill': GREY},
        'card-a': {'stroke': TEAL}, 'ca-t1': {'fill': TEAL},
        'card-b': {'stroke': PURPLE}, 'cb-t1': {'fill': PURPLE},
    })

    return sc


dims['unit-means-and-patterns'] = scene_unit_means_and_patterns().write(OUT, 'unit-means-and-patterns')
print(json.dumps(dims))
