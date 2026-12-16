import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('mechanistic-interpretability')
np = ns['np']
n = int(ns['n'])
m = int(ns['m'])
importance = ns['importance']
W = ns['W']
U = ns['U']
pre = ns['pre']
after = np.maximum(pre, 0)
S = ns['S']
best_cos = (U.T @ S['Wd'].T).max(1)

# Re-run the very first model (linear, sparse) with the article's seed 17
ns['rng'] = np.random.default_rng(17)
W_lin, _ = ns['train_toy'](n, m, 0.05, importance, False)
norms_lin = np.linalg.norm(W_lin, axis=0)
norms_sp = np.linalg.norm(W, axis=0)

lin_kept = int((norms_lin > 0.5).sum())
sp_kept = int((norms_sp > 0.5).sum())
lin_n0 = float(norms_lin[0])
p_sparse = 0.05
l1_strong = 0.3

# Axis-1 alignments (|cos| with horizontal hidden axis)
cos_ax1 = np.abs(U[0])
top2_ax1 = np.argsort(cos_ax1)[-2:]
i_ax_a, i_ax_b = int(top2_ax1[0]), int(top2_ax1[1])
c1_a, c1_b = float(cos_ax1[i_ax_a]), float(cos_ax1[i_ax_b])

# Order neighbours and opposite features when feature 0 fires
after0 = float(after[0])
pos_leaks = sorted([(float(after[i]), i) for i in range(1, n) if after[i] > 0.01])
leak1, idx_l1 = pos_leaks[0]
leak2, idx_l2 = pos_leaks[1]
clipped_idxs = [i for i in range(1, n) if after[i] <= 1e-6]

# Match each true feature direction U[:, i] to its closest SAE unit decoder row
Wd = S['Wd']
matched_wd = []
for i in range(n):
    j = int(np.argmax(U[:, i] @ Wd.T))
    matched_wd.append((float(Wd[j, 0]), float(Wd[j, 1])))
min_cos = float(best_cos.min())

OUT = R / 'public' / 'anim' / 'mechanistic-interpretability'
dims = {}


def scene_superposition_pentagon():
    sc = Scene(bi('Packing five features into two numbers',
                  '用两个数装下五个特征'), h=292)

    ax = Axes(sc, 'ax', x=42, y=20, w=190, h=190,
              xlim=(-1.65, 1.65), ylim=(-1.65, 1.65),
              xticks=[-1, 0, 1], yticks=[-1, 0, 1],
              xlabel=bi('hidden 1', '隐藏数 1'),
              ylabel=bi('hidden 2', '隐藏数 2'),
              shown=False, equal=True)

    cx0, cy0 = ax.X(0.0), ax.Y(0.0)
    # Subtle origin reference axis-1 guide for Step 3
    sc.line('ax1-guide', ax.X(-1.32), cy0, ax.X(1.32), cy0,
            color=GREY, sw=1.3, dash='4 3', o=0)

    # Projection lines onto hidden axis 1 for the two most aligned features
    for idx in (i_ax_a, i_ax_b):
        wx, wy = float(W[0, idx]), float(W[1, idx])
        sc.line(f'proj-{idx}', ax.X(wx), ax.Y(wy), ax.X(wx), cy0,
                color=YELLOW, sw=1.6, dash='3 3', o=0)

    # 5 feature arrows: start at linear model W_lin, grow into sparse ReLU pentagon W
    for i in range(n):
        lx, ly = float(W_lin[0, i]), float(W_lin[1, i])
        sc.arrow(f'f-{i}', cx0, cy0, ax.X(lx), ax.Y(ly),
                 color=BLUE, width=2.4, o=0)

    # Radial readout labels beyond the sparse ReLU arrow tips (Step 4)
    for i in range(n):
        wx, wy = float(W[0, i]), float(W[1, i])
        ang = math.atan2(wy, wx)
        rx = wx + 0.36 * math.cos(ang)
        ry = wy + 0.36 * math.sin(ang)
        val_txt = f'{after[i]:.2f}' if after[i] > 1e-6 else '0'
        sc.text(f'val-{i}', ax.X(rx), ax.Y(ry) + 4, val_txt,
                size=13, color=YELLOW, weight=700, o=0)

    # 5 SAE recovered unit directions (dots on the unit circle)
    for i, (dx, dy) in enumerate(matched_wd):
        sc.circle(f'sae-{i}', ax.X(dx), ax.Y(dy), 4.4,
                  fill=PURPLE, stroke=BG, sw=1.2, o=0)

    # Right-side clean status labels (next to the 2D space, no clutter)
    sc.text('st-1', 318, 56,
            bi(f'stored: {lin_kept} of {n}', f'存下: {lin_kept} / {n}'),
            size=14, color=BLUE, weight=700, o=0)
    sc.text('st-2', 318, 92,
            bi('~72° pentagon', '约 72° 五边形'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('st-3', 318, 128,
            bi(f'axis 1: {c1_a:.2f}, {c1_b:.2f}', f'轴 1 对齐: {c1_a:.2f}, {c1_b:.2f}'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('st-4', 318, 164,
            bi(f'leaks: {leak1:.2f}, {leak2:.2f}', f'相邻漏出: {leak1:.2f}, {leak2:.2f}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('st-5', 318, 200,
            bi(f'recovered: {min_cos:.2f}+', f'字典找回: {min_cos:.2f}+'),
            size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 248, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 17 + 5,
            bi('Rare features overlap to fit; dictionaries unpack them',
               '稀有特征靠重叠挤进低维；稀疏字典再把它们拆开'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Linear model keeps only 2 perpendicular features
    s1 = ax.show(1)
    for i in range(n):
        kept = norms_lin[i] > 0.5
        s1[f'f-{i}'] = {'o': 1 if kept else 0.35, 'stroke': YELLOW if kept else DIM}
    s1['st-1'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'To store {n} features in {m} numbers, a plain linear model keeps only {lin_kept} arrows (length {lin_n0:.2f}) and drops the rest.',
                 f'用 {m} 个数存 {n} 个特征时，普通线性模型只保留 {lin_kept} 个方向（长 {lin_n0:.2f}），其余丢弃。'), s1)

    # Step 2: Rare features + clipping negatives -> all 5 grow into a pentagon
    s2 = {}
    for i in range(n):
        s2[f'f-{i}'] = {
            'o': 1,
            'x2': ax.X(float(W[0, i])),
            'y2': ax.Y(float(W[1, i])),
            'stroke': YELLOW,
        }
    s2['st-1'] = {'fill': YELLOW, 'text': bi(f'stored: {sp_kept} of {n}', f'存下: {sp_kept} / {n}')}
    s2['st-2'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'When features fire rarely ({p_sparse:.2f} chance) and negatives are cut to 0, all {n} spread into a pentagon.',
                 f'当特征很少出现（概率 {p_sparse:.2f}）且负数截为 0 时，{n} 个特征展开成五边形。'), s2)

    # Step 3: Hidden axis 1 mixes multiple features
    s3 = {f'f-{i}': {'stroke': YELLOW if i in (i_ax_a, i_ax_b) else BLUE} for i in range(n)}
    s3.update({
        'st-1': {'fill': BLUE},
        'st-2': {'fill': BLUE},
        'ax1-guide': {'o': 1, 'stroke': YELLOW},
        f'proj-{i_ax_a}': {'o': 1, 'stroke': YELLOW},
        f'proj-{i_ax_b}': {'o': 1, 'stroke': YELLOW},
        'st-3': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Each axis now mixes several features: two different arrows line up with axis 1 at {c1_a:.2f} and {c1_b:.2f}.',
                 f'现在每条坐标轴都混着多个特征：两个不同方向与轴 1 的对齐度达 {c1_a:.2f} 和 {c1_b:.2f}。'), s3)

    # Step 4: Fire feature 0 alone -> opposite negatives clipped to 0, small neighbour leaks
    s4 = {
        'ax1-guide': {'o': 0.35, 'stroke': GREY},
        f'proj-{i_ax_a}': {'o': 0},
        f'proj-{i_ax_b}': {'o': 0},
        'st-3': {'fill': GREY},
        'f-0': {'stroke': TEAL},
        'val-0': {'o': 1, 'fill': TEAL},
        f'f-{idx_l1}': {'stroke': YELLOW},
        f'f-{idx_l2}': {'stroke': YELLOW},
        f'val-{idx_l1}': {'o': 1, 'fill': YELLOW},
        f'val-{idx_l2}': {'o': 1, 'fill': YELLOW},
        'st-4': {'o': 1, 'fill': YELLOW},
    }
    for ci in clipped_idxs:
        s4[f'f-{ci}'] = {'stroke': DIM}
        s4[f'val-{ci}'] = {'o': 1, 'fill': GREY}
    sc.change(bi(f'Fire one feature ({after0:.2f}): negative overlaps drop to 0, leaving only small leaks ({leak1:.2f} and {leak2:.2f}) on neighbours.',
                 f'只激活一个特征（{after0:.2f}）：负重叠被截为 0，仅相邻特征漏出 {leak1:.2f} 和 {leak2:.2f}。'), s4)

    # Step 5: Sparse autoencoder recovers all 5 directions
    s5 = {f'f-{i}': {'stroke': BLUE} for i in range(n)}
    for i in range(n):
        s5[f'val-{i}'] = {'o': 0}
        s5[f'sae-{i}'] = {'o': 1, 'fill': YELLOW}
    s5['st-4'] = {'fill': TEAL}
    s5['st-5'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'A sparse autoencoder (a dictionary learner, penalty {l1_strong}) recovers all {n} directions (match {min_cos:.2f}+).',
                 f'稀疏自编码器（学特征字典，惩罚 {l1_strong}）找回全部 {n} 个方向（匹配度 {min_cos:.2f} 以上）。'), s5)

    # Step 6: Takeaway
    s6 = {f'sae-{i}': {'fill': PURPLE} for i in range(n)}
    s6.update({
        'st-5': {'fill': PURPLE},
        'bar': {'o': 1},
        'bt': {'o': 1},
    })
    sc.change(bi('In this made-up toy, rare features overlap to fit in fewer numbers, and a dictionary learner pulls them apart again.',
                 '在这个虚构的小例子里，稀有特征靠重叠挤进更少的数，字典学习又把它们拆开。'), s6)

    return sc


dims['superposition-pentagon'] = scene_superposition_pentagon().write(OUT, 'superposition-pentagon')
print(json.dumps(dims))
