import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('softmax')
probabilities = ns['probabilities']
log_softmax = ns['log_softmax']

z_big = [1000.0, 1001.0, 999.0]
z_shift = [v - 1000.0 for v in z_big]
p_big = probabilities(z_big)
p_shift = probabilities(z_shift)
target = 1
grad = [p_big[i] - (1.0 if i == target else 0.0) for i in range(3)]
ls_ext = log_softmax([1000.0, -1000.0])[1]

# Worked examples computed from the article's probabilities() function
p_t1 = probabilities(z_shift)
p_t2 = probabilities([v / 2.0 for v in z_shift])
p_t05 = probabilities([v / 0.5 for v in z_shift])
p_tie = probabilities([5.0, 5.0, 5.0])


def fmt_f(v, n=3):
    return f'{v:.{n}f}'.replace('-', '−')


def fmt_int(v):
    return f'{int(round(v))}'.replace('-', '−')


OUT = R / 'public' / 'anim' / 'softmax'
dims = {}


def scene_shift_and_gradient():
    sc = Scene(bi('Shifting all scores leaves chances unchanged',
                  '同减常数概率不变；交叉熵拉力总和为 0'), h=320)

    # Legend
    sc.rect('lg1-b', 18, 30, 12, 12, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 36, 40, bi('chance p', '概率 p'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 120, 30, 12, 12, fill=RED, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 138, 40, bi('pull p − y (true=2)', '拉力 p − y（真类=2）'), size=13, color=RED, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=158, h=124,
              xlim=(0.4, 3.6), ylim=(-0.45, 0.80),
              xticks=[1, 2, 3], yticks=[-0.4, 0, 0.4, 0.8],
              xlabel=bi('class', '类别'), ylabel=bi('value', '数值'), shown=False)

    y0 = ax.Y(0.0)
    sc.line('z0-h', ax.X(0.4), y0, ax.X(3.6), y0, color=DIM, sw=1.1, dash='3 3', o=0)

    bw = 14
    for idx in range(3):
        cx = ax.X(idx + 1)
        py = ax.Y(p_big[idx])
        sc.rect(f'pb{idx}', cx - bw - 2, py, bw, y0 - py, fill=BLUE, stroke=WHITE, sw=0.8, rx=2, o=0)
        gv = grad[idx]
        gy = ax.Y(gv)
        if gv >= 0:
            sc.rect(f'gb{idx}', cx + 2, gy, bw, y0 - gy, fill=RED, stroke=WHITE, sw=0.8, rx=2, o=0)
        else:
            sc.rect(f'gb{idx}', cx + 2, y0, bw, gy - y0, fill=RED, stroke=WHITE, sw=0.8, rx=2, o=0)

    # Right summary card
    sc.rect('card', 216, 56, 178, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 305, 74, bi('Scores, chances, pull', '原始分、概率与拉力'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 305, 98, 'z=(1000,1001,999)', size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 305, 118, f'p≈{fmt_f(p_big[0])},{fmt_f(p_big[1])},{fmt_f(p_big[2])}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 305, 144, 'z−1000=(0, 1, −1)', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 305, 170, f'p−y≈{fmt_f(grad[0])},{fmt_f(grad[1])},{fmt_f(grad[2])}', size=13, color=RED, weight=700, o=0)
    sc.text('r5', 305, 196, bi(f'log p₂ (gap) = {fmt_int(ls_ext)}', f'极端差 log p₂ = {fmt_int(ls_ext)}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Shifting stops overflow; pull p − y sums to 0',
               '平移防指数溢出；交叉熵拉力 p − y 总和恒为 0'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Raw logits [1000, 1001, 999] -> probabilities
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'z0-h': {'o': 1},
        'pb0': {'o': 1, 'fill': YELLOW}, 'pb1': {'o': 1, 'fill': YELLOW}, 'pb2': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('In a made-up three-class classifier with raw scores (logits) 1000, 1001, and 999, softmax turns them into chances summing to 1.',
                 '在三个类别的虚构分类例子里，原始分数（logit）为 1000、1001、999，softmax 把它们变成总和为 1 的概率。'), s1)

    # Step 2: Shift by -1000 leaves probabilities identical
    sc.change(bi('Subtracting 1000 from every score shifts them to 0, 1, and −1: the chances stay identical while avoiding huge-exponent overflow.',
                 '给每个分数都减去 1000 得到 0、1、−1：转换出的概率分毫不差，同时避免了大指数溢出。'), {
        'pb0': {'fill': BLUE}, 'pb1': {'fill': BLUE}, 'pb2': {'fill': BLUE},
        'r1': {'fill': GREY}, 'r2': {'fill': BLUE},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Cross-entropy gradient p - y
    sc.change(bi(f'When class 2 is the true answer, the cross-entropy slope p − y pulls class 2 by {fmt_f(grad[1])} and balances all pulls to sum to 0.',
                 f'当第 2 类是真实答案时，交叉熵斜率 p − y 在第 2 类上给出 {fmt_f(grad[1])} 的拉力，且三项之和恒为 0。'), {
        'r3': {'fill': TEAL},
        'gb0': {'o': 1, 'fill': YELLOW}, 'gb1': {'o': 1, 'fill': YELLOW}, 'gb2': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Direct log-softmax stays finite even at extreme gaps
    sc.change(bi(f'Even for extreme scores 1000 and −1000, computing log-chance directly gives {fmt_int(ls_ext)} on class 2 instead of rounding p₂ to zero first.',
                 f'即便遇到 1000 与 −1000 的极端差距，直接算第 2 类对数概率仍能得出 {fmt_int(ls_ext)}，不会先下溢成零。'), {
        'gb0': {'fill': RED}, 'gb1': {'fill': RED}, 'gb2': {'fill': RED},
        'r4': {'fill': RED},
        'r5': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_temperature_scaling():
    sc = Scene(bi('Temperature T flattens or sharpens chances',
                  '温度 T 让概率变平缓或更集中'), h=320)

    # Legend
    sc.rect('lg1-b', 18, 30, 12, 12, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 36, 40, 'T = 2', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 92, 30, 12, 12, fill=TEAL, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 110, 40, 'T = 1', size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('lg3-b', 166, 30, 12, 12, fill=PURPLE, stroke='none', rx=2, o=0)
    sc.text('lg3-t', 184, 40, 'T = 0.5', size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=158, h=124,
              xlim=(0.4, 3.6), ylim=(0.0, 1.0),
              xticks=[1, 2, 3], yticks=[0, 0.5, 1],
              xlabel=bi('class', '类别'), ylabel=bi('chance', '概率'), shown=False)

    y0 = ax.Y(0.0)
    bw = 11
    for idx in range(3):
        cx = ax.X(idx + 1)
        for tag, probs, dx, col in [
            ('t2', p_t2, -bw - 6, BLUE),
            ('t1', p_t1, -bw / 2, TEAL),
            ('t05', p_t05, 6, PURPLE),
        ]:
            py = ax.Y(probs[idx])
            sc.rect(f'{tag}_{idx}', cx + dx, py, bw, y0 - py, fill=col, stroke=WHITE, sw=0.7, rx=2, o=0)

    # Right summary card
    sc.rect('card', 216, 56, 178, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 305, 74, bi('Scores z = (0, 1, −1)', '分数 z = (0, 1, −1)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 305, 100, f'T=1 ≈{fmt_f(p_t1[0])},{fmt_f(p_t1[1])},{fmt_f(p_t1[2])}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 305, 126, f'T=2 ≈{fmt_f(p_t2[0])},{fmt_f(p_t2[1])},{fmt_f(p_t2[2])}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 305, 152, f'T=.5 ≈{fmt_f(p_t05[0])},{fmt_f(p_t05[1])},{fmt_f(p_t05[2])}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 305, 182, bi(f'tied z → ≈{fmt_f(p_tie[0])} each', f'平局分数 → 各约 {fmt_f(p_tie[0])}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Temperature changes spread, not factual truth',
               '温度只改变概率集中度，不能证明输出符合事实'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Baseline T = 1
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'lg3-b': {'o': 1}, 'lg3-t': {'o': 1},
        't1_0': {'o': 1, 'fill': YELLOW}, 't1_1': {'o': 1, 'fill': YELLOW}, 't1_2': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this worked three-class example at baseline temperature T = 1, the highest-scoring class 2 gets probability ≈ {fmt_f(p_t1[1])}.',
                 f'在这个三类的算例中，基准温度 T = 1 时得分最高的第 2 类获得约 {fmt_f(p_t1[1])} 的概率。'), s1)

    # Step 2: Higher temperature T = 2 flattens toward uniform
    sc.change(bi(f'Raising temperature to T = 2 divides every score by 2 before normalizing, flattening the top class down to ≈ {fmt_f(p_t2[1])}.',
                 f'把温度升到 T = 2 相当于先把每个分数除以 2，分布变得更均匀，最高类降至约 {fmt_f(p_t2[1])}。'), {
        't1_0': {'fill': TEAL}, 't1_1': {'fill': TEAL}, 't1_2': {'fill': TEAL},
        'r1': {'fill': TEAL},
        't2_0': {'o': 1, 'fill': YELLOW}, 't2_1': {'o': 1, 'fill': YELLOW}, 't2_2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Lower temperature T = 0.5 sharpens onto top logit
    sc.change(bi(f'Lowering temperature to T = 0.5 widens score gaps, concentrating ≈ {fmt_f(p_t05[1])} of the probability onto class 2.',
                 f'把温度降到 T = 0.5 会拉大分数差距，把约 {fmt_f(p_t05[1])} 的概率集中到第 2 类上。'), {
        't2_0': {'fill': BLUE}, 't2_1': {'fill': BLUE}, 't2_2': {'fill': BLUE},
        'r2': {'fill': BLUE},
        't05_0': {'o': 1, 'fill': YELLOW}, 't05_1': {'o': 1, 'fill': YELLOW}, 't05_2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Ties and factual-correctness caveat
    sc.change(bi(f'Equal scores always get equal chances (three equal scores: ≈ {fmt_f(p_tie[0])} each); sharper chances do not prove a prediction is right.',
                 f'分数相同的类别概率总相同（三个分数全相同时各约 {fmt_f(p_tie[0])}）；概率更尖锐并不证明预测在事实上正确。'), {
        't05_0': {'fill': PURPLE}, 't05_1': {'fill': PURPLE}, 't05_2': {'fill': PURPLE},
        'r3': {'fill': PURPLE},
        'r4': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('shift-invariance-and-ce-gradient', scene_shift_and_gradient),
                 ('temperature-scaling-and-calibration', scene_temperature_scaling)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
