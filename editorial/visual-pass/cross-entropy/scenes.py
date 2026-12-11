import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('cross-entropy')
cross_entropy = ns['cross_entropy']
cross_entropy_logits = ns['cross_entropy_logits']

p_vec = ns['p']                                         # [0.5, 0.25, 0.25]
q_vec = ns['q']                                         # [0.8, 0.1, 0.1]
h_pp = cross_entropy(p_vec, p_vec)                      # 1.039721 nats
h_pq = cross_entropy(p_vec, q_vec)                      # 1.262864 nats
kl_pq = h_pq - h_pp                                     # 0.223144 nats
h_qq = cross_entropy(q_vec, q_vec)                      # 0.639032 nats
h_qp = cross_entropy(q_vec, p_vec)                      # 0.831777 nats

p_oh1, q_oh1, p_oh2 = [1, 0], [1, 0], [0, 1]
p_oh1_s = '[' + ','.join(str(v) for v in p_oh1) + ']'
q_oh1_s = '[' + ','.join(str(v) for v in q_oh1) + ']'
p_oh2_s = '[' + ','.join(str(v) for v in p_oh2) + ']'
ce_zero = cross_entropy(p_oh1, q_oh1)                   # 0.0
ce_inf = cross_entropy(p_oh2, q_oh1)                    # inf
z_ext = [1000.0, -1000.0]
z_max = max(z_ext)                                      # 1000.0
z_shift = [v - z_max for v in z_ext]                    # [0.0, -2000.0]
ce_logit = cross_entropy_logits(p_oh2, z_ext)           # 2000.0

OUT = R / 'public' / 'anim' / 'cross-entropy'
dims = {}


def scene_target_weighted_log_score():
    sc = Scene(bi('Cross-entropy in nats: H(p,q) = H(p) + KL',
                  '交叉熵（纳特）：H(p,q) = H(p) + KL 散度'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=204, h=146,
              xlim=(-0.6, 3.6), ylim=(0, 1.52),
              xticks=[], yticks=[0, 0.5, 1.0, 1.5],
              xlabel=bi('score', '指标'), ylabel=bi('nats', '纳特'), shown=False)

    labels = ['H(p,p)', 'H(p,q)', 'H(q)', 'H(q,p)']
    for i, lbl in enumerate(labels):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)

    # Bar 0: H(p,p) = H(p)
    x0 = ax.X(0)
    y0 = ax.Y(h_pp)
    sc.rect('b-pp', x0 - 14, y0, 28, ax.Y(0) - y0,
            fill=TEAL, fill_opacity=0.65, stroke=TEAL, sw=1.3, rx=2, o=0)
    sc.text('l-pp', x0, y0 - 6, f'{h_pp:.4f}', size=13, color=TEAL, weight=700, o=0)

    # Bar 1: H(p,q) stacked = H(p) (TEAL) + KL (PURPLE)
    x1 = ax.X(1)
    y1_base = ax.Y(h_pp)
    y1_top = ax.Y(h_pq)
    sc.rect('b-pq1', x1 - 14, y1_base, 28, ax.Y(0) - y1_base,
            fill=TEAL, fill_opacity=0.45, stroke=TEAL, sw=1.2, rx=2, o=0)
    sc.rect('b-pq2', x1 - 14, y1_top, 28, y1_base - y1_top,
            fill=PURPLE, fill_opacity=0.75, stroke=PURPLE, sw=1.3, rx=2, o=0)
    sc.text('l-pq', x1, y1_top - 6, f'{h_pq:.4f}', size=13, color=PURPLE, weight=700, o=0)

    # Bar 2: Self-scored H(q)
    x2 = ax.X(2)
    y2 = ax.Y(h_qq)
    sc.rect('b-qq', x2 - 14, y2, 28, ax.Y(0) - y2,
            fill=BLUE, fill_opacity=0.65, stroke=BLUE, sw=1.3, rx=2, o=0)
    sc.text('l-qq', x2, y2 - 6, f'{h_qq:.4f}', size=13, color=BLUE, weight=700, o=0)

    # Bar 3: Reversed H(q,p) (asymmetry: not a distance!)
    x3 = ax.X(3)
    y3 = ax.Y(h_qp)
    sc.rect('b-qp', x3 - 14, y3, 28, ax.Y(0) - y3,
            fill=RED, fill_opacity=0.65, stroke=RED, sw=1.3, rx=2, o=0)
    sc.text('l-qp', x3, y3 - 6, f'{h_qp:.4f}', size=13, color=RED, weight=700, o=0)

    # Right summary card
    sc.rect('card', 260, 50, 128, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 324, 70, bi('Natural log (nats)', '自然对数（纳特）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 324, 98, f'H(p) = {h_pp:.4f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 324, 124, f'KL = {kl_pq:.4f}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 324, 150, f'H(q) = {h_qq:.4f}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 324, 178, bi('H(p,q) ≠ H(q,p)', 'H(p,q) ≠ H(q,p)'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Target-weighted (nats); argument order matters',
               '目标加权（纳特）：参数顺序有影响'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Matched H(p,p) = H(p) = 1.0397 nats
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1},
               'b-pp': {'o': 1, 'stroke': YELLOW}, 'l-pp': {'o': 1, 'fill': YELLOW},
               'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'For target p = ({p_vec[0]:g}, {p_vec[1]:g}, {p_vec[2]:g}), matching q = p attains minimum H(p,p) = H(p) ≈ {h_pp:.4f} nats (nonzero for soft p).',
                 f'对目标 p = ({p_vec[0]:g}, {p_vec[1]:g}, {p_vec[2]:g})，完全匹配 q = p 时达最小值 H(p,p) = H(p) ≈ {h_pp:.4f} 纳特（软目标非零）。'), s1)

    # Step 2: Mismatched H(p,q) = H(p) + KL = 1.2629 nats
    sc.change(bi(f'Overconfident q = ({q_vec[0]:g}, {q_vec[1]:g}, {q_vec[2]:g}) raises loss to H(p,q) ≈ {h_pq:.4f} nats, adding D_KL(p‖q) ≈ {kl_pq:.4f} nats.',
                 f'过度自信的 q = ({q_vec[0]:g}, {q_vec[1]:g}, {q_vec[2]:g}) 将损失推高到 H(p,q) ≈ {h_pq:.4f} 纳特，额外增加 KL ≈ {kl_pq:.4f} 纳特。'), {
        'b-pp': {'stroke': TEAL}, 'l-pp': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'b-pq1': {'o': 1}, 'b-pq2': {'o': 1, 'stroke': YELLOW}, 'l-pq': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Self-scored H(q) = 0.6390 nats (confidence, not target loss)
    sc.change(bi(f'Scoring q under its own weights gives predictive entropy H(q) ≈ {h_qq:.4f} nats — confidence, not performance on target p.',
                 f'若用 q 自身加权打分，算出的是预测熵 H(q) ≈ {h_qq:.4f} 纳特——只衡量信心，不衡量在目标 p 上的表现。'), {
        'b-pq2': {'stroke': PURPLE}, 'l-pq': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'b-qq': {'o': 1, 'stroke': YELLOW}, 'l-qq': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Asymmetry H(q,p) = 0.8318 != H(p,q); not a distance (divide by ln 2 for bits)
    sc.change(bi(f'Swapping arguments gives H(q,p) ≈ {h_qp:.4f} ≠ {h_pq:.4f} nats: argument order matters (divide by ln 2 for bits).',
                 f'交换参数得 H(q,p) ≈ {h_qp:.4f} ≠ {h_pq:.4f} 纳特：参数顺序有影响（除以 ln 2 可换算为比特）。'), {
        'b-qq': {'stroke': BLUE}, 'l-qq': {'fill': BLUE}, 'r3': {'fill': BLUE},
        'b-qp': {'o': 1, 'stroke': YELLOW}, 'l-qp': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_zero_support_and_shifted_logits():
    sc = Scene(bi('Zero support & shifted-logit stability (nats)',
                  '零概率边界与平移 logit 数值稳定（纳特）'), h=308)

    # Row 1: Exact one-hot match -> 0 nats
    sc.rect('c1', 18, 52, 364, 54, fill='#172136', stroke=TEAL, sw=1.4, rx=7, o=0)
    sc.text('c1a', 30, 74, bi(f'One-hot match: p={p_oh1_s}, q={q_oh1_s}', f'独热匹配：p={p_oh1_s}, q={q_oh1_s}'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.text('c1b', 30, 95, bi('Skip p_i=0 terms (no 0·log 0)', '跳过 p_i=0 项（不算 0·log 0）'),
            size=13, color=GREY, anchor='start', o=0)
    sc.text('c1c', 370, 84, bi(f'{ce_zero:g} nats', f'{ce_zero:g} 纳特'),
            size=13, color=WHITE, weight=700, anchor='end', o=0)

    # Row 2: Positive target on zero prediction -> +inf
    sc.rect('c2', 18, 114, 364, 54, fill='#172136', stroke=RED, sw=1.4, rx=7, o=0)
    sc.text('c2a', 30, 136, bi(f'Zero support: p={p_oh2_s}, q={q_oh1_s}', f'零预测失配：p={p_oh2_s}, q={q_oh1_s}'),
            size=13, color=RED, weight=700, anchor='start', o=0)
    sc.text('c2b', 30, 157, bi('Declares a possible event impossible', '把可能发生的事件判为概率零'),
            size=13, color=GREY, anchor='start', o=0)
    sc.text('c2c', 370, 146, bi('+∞ nats', '+∞ 纳特'),
            size=13, color=RED, weight=700, anchor='end', o=0)

    # Row 3: Shifted logits [1000, -1000] -> [0, -2000] -> 2000 nats
    sc.rect('c3', 18, 176, 364, 58, fill='#172136', stroke=PURPLE, sw=1.4, rx=7, o=0)
    sc.text('c3a', 30, 198, bi(f'Logits z=[{z_ext[0]:g}, {z_ext[1]:g}], p={p_oh2_s}',
                               f'Logits z=[{z_ext[0]:g}, {z_ext[1]:g}], p={p_oh2_s}'),
            size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.text('c3b', 30, 220, bi(f'Shift by max={z_max:g} → [{z_shift[0]:g}, {z_shift[1]:g}]',
                               f'减 max={z_max:g} 得 [{z_shift[0]:g}, {z_shift[1]:g}]'),
            size=13, color=GREY, anchor='start', o=0)
    sc.text('c3c', 370, 209, bi(f'{ce_logit:g} nats', f'{ce_logit:g} 纳特'),
            size=13, color=WHITE, weight=700, anchor='end', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Work in log space; check if API takes logits or probs',
               '在对数空间计算避免下溢；核对接口要 logits 还是概率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Exact one-hot match -> 0 nats
    sc.change(bi(f'For one-hot p={p_oh1_s} and q={q_oh1_s}, skipping zero target terms gives H = {ce_zero:g} nats without evaluating 0·log 0.',
                 f'独热目标 p={p_oh1_s} 配 q={q_oh1_s} 时跳过零目标项，直接得到 H = {ce_zero:g} 纳特，避免计算 0·log 0。'), {
        'c1': {'o': 1, 'stroke': YELLOW}, 'c1a': {'o': 1}, 'c1b': {'o': 1}, 'c1c': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Zero probability on positive target -> +infinity
    sc.change(bi(f'When p_i > 0 but q_i = 0 (p={p_oh2_s}, q={q_oh1_s}), cross-entropy is +∞ nats: the model declared a real outcome impossible.',
                 f'若 p_i > 0 但 q_i = 0（p={p_oh2_s}, q={q_oh1_s}），交叉熵为 +∞ 纳特：模型把可能事件宣告为不可能。'), {
        'c1': {'stroke': TEAL}, 'c1c': {'fill': WHITE},
        'c2': {'o': 1, 'stroke': YELLOW}, 'c2a': {'o': 1}, 'c2b': {'o': 1}, 'c2c': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Extreme logits [1000, -1000] shifted by max -> 2000 nats
    sc.change(bi(f'For logits [{z_ext[0]:g}, {z_ext[1]:g}], subtracting max(z) = {z_max:g} shifts to [{z_shift[0]:g}, {z_shift[1]:g}] and yields exact {ce_logit:g} nats.',
                 f'对极端 logits [{z_ext[0]:g}, {z_ext[1]:g}]，先减去 max(z) = {z_max:g} 得到 [{z_shift[0]:g}, {z_shift[1]:g}]，精确算出 {ce_logit:g} 纳特。'), {
        'c2': {'stroke': RED}, 'c2c': {'fill': RED},
        'c3': {'o': 1, 'stroke': YELLOW}, 'c3a': {'o': 1}, 'c3b': {'o': 1}, 'c3c': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway — check API contract (logits vs probabilities)
    sc.change(bi('Log-space computation avoids underflowing tiny softmax probabilities; always verify whether an API expects logits or probabilities.',
                 '在对数空间直接计算可避免极小 softmax 概率下溢；使用框架前务必核对接口接收 logits 还是概率。'), {
        'c3': {'stroke': PURPLE}, 'c3c': {'fill': WHITE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('target-weighted-log-score', scene_target_weighted_log_score),
                 ('zero-support-and-shifted-logits', scene_zero_support_and_shifted_logits)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
