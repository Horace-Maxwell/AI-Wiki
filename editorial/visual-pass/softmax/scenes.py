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
    sc = Scene(bi('Shift invariance and gradient p − y',
                  '平移不变性与交叉熵梯度 p − y'), h=320)

    # Legend
    sc.rect('lg1-b', 18, 30, 12, 12, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 36, 40, bi('prob p', '概率 p'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 104, 30, 12, 12, fill=RED, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 122, 40, bi('grad p − y (y₂=1)', '梯度 p − y (y₂=1)'), size=13, color=RED, weight=700, anchor='start', o=0)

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

    # Right summary card (w=178 for clean margin at size=13)
    sc.rect('card', 216, 56, 178, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 305, 74, bi('Logits, probs, grad', '分数、概率与梯度'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 305, 98, 'z=(1000,1001,999)', size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 305, 118, f'p≈{fmt_f(p_big[0])},{fmt_f(p_big[1])},{fmt_f(p_big[2])}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 305, 144, 'z−1000=(0, 1, −1)', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 305, 170, f'g≈{fmt_f(grad[0])},{fmt_f(grad[1])},{fmt_f(grad[2])}', size=13, color=RED, weight=700, o=0)
    sc.text('r5', 305, 196, bi(f'log_sm(cls 2)={fmt_int(ls_ext)}', f'log_sm(第2类)={fmt_int(ls_ext)}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Shift avoids overflow; gradient p − y sums to 0',
               '平移可防溢出；交叉熵梯度 p − y 之和恒为 0'),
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
    sc.change(bi(f'Softmax turns raw logits (1000, 1001, 999) into probabilities ≈ ({fmt_f(p_big[0])}, {fmt_f(p_big[1])}, {fmt_f(p_big[2])}) summing to 1.',
                 f'Softmax 将分数 (1000, 1001, 999) 转为和为 1 的概率约 ({fmt_f(p_big[0])}, {fmt_f(p_big[1])}, {fmt_f(p_big[2])})。'), s1)

    # Step 2: Shift by -1000 leaves probabilities identical
    sc.change(bi(f'Subtracting 1000 gives (0, 1, −1) with identical probabilities ≈ ({fmt_f(p_shift[0])}, {fmt_f(p_shift[1])}, {fmt_f(p_shift[2])}) and avoids exp(1001) overflow.',
                 f'整体减去 1000 变成 (0, 1, −1)，概率完全不变，同时避免 exp(1001) 溢出。'), {
        'pb0': {'fill': BLUE}, 'pb1': {'fill': BLUE}, 'pb2': {'fill': BLUE},
        'r1': {'fill': GREY}, 'r2': {'fill': BLUE},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Cross-entropy gradient p - y
    sc.change(bi(f'For target class 2, cross-entropy gradient p − y is ≈ ({fmt_f(grad[0])}, {fmt_f(grad[1])}, {fmt_f(grad[2])}): negative on the true class, summing to 0.',
                 f'当目标为第 2 类时，交叉熵梯度 p − y 约 ({fmt_f(grad[0])}, {fmt_f(grad[1])}, {fmt_f(grad[2])})：在真实类别上为负，总和为 0。'), {
        'r3': {'fill': TEAL},
        'gb0': {'o': 1, 'fill': YELLOW}, 'gb1': {'o': 1, 'fill': YELLOW}, 'gb2': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Direct log-softmax stays finite even at extreme gaps
    sc.change(bi(f'For extreme logits (1000, −1000), direct log-softmax on class 2 returns {fmt_int(ls_ext)} cleanly, whereas taking log(exp(−2000)) underflows.',
                 f'面对极端分数 (1000, −1000)，直接计算第 2 类 log-softmax 仍得 {fmt_int(ls_ext)}，不会先下溢再取对数。'), {
        'gb0': {'fill': RED}, 'gb1': {'fill': RED}, 'gb2': {'fill': RED},
        'r4': {'fill': RED},
        'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_temperature_scaling():
    sc = Scene(bi('Temperature scaling softmax(z / T)',
                  'z = (0, 1, −1) 上的温度缩放 softmax(z / T)'), h=320)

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
              xlabel=bi('class', '类别'), ylabel=bi('prob', '概率'), shown=False)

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

    # Right summary card (w=178 for clean margin at size=13)
    sc.rect('card', 216, 56, 178, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 305, 74, bi('Worked example', '示例 z = (0, 1, −1)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 305, 100, f'T=1 ≈{fmt_f(p_t1[0])},{fmt_f(p_t1[1])},{fmt_f(p_t1[2])}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 305, 126, f'T=2 ≈{fmt_f(p_t2[0])},{fmt_f(p_t2[1])},{fmt_f(p_t2[2])}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 305, 152, f'T=.5 ≈{fmt_f(p_t05[0])},{fmt_f(p_t05[1])},{fmt_f(p_t05[2])}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 305, 182, bi(f'equal z → ≈{fmt_f(p_tie[0])}', f'相等分数 → 约 {fmt_f(p_tie[0])}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Temperature changes spread, not factual correctness',
               '温度改变集中度，不证明事实正确'),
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
    sc.change(bi(f'In this worked example on (0, 1, −1) at baseline T = 1, probabilities are ≈ ({fmt_f(p_t1[0])}, {fmt_f(p_t1[1])}, {fmt_f(p_t1[2])}), peaking on class 2.',
                 f'在这个 (0, 1, −1) 示例上，基准温度 T = 1 给出概率约 ({fmt_f(p_t1[0])}, {fmt_f(p_t1[1])}, {fmt_f(p_t1[2])})，第 2 类最高。'), s1)

    # Step 2: Higher temperature T = 2 flattens toward uniform
    sc.change(bi(f'Worked example at T = 2: dividing logits by 2 flattens probabilities toward uniform, to ≈ ({fmt_f(p_t2[0])}, {fmt_f(p_t2[1])}, {fmt_f(p_t2[2])}).',
                 f'示例升温至 T = 2：分数除以 2 使概率趋向均匀，约 ({fmt_f(p_t2[0])}, {fmt_f(p_t2[1])}, {fmt_f(p_t2[2])})。'), {
        't1_0': {'fill': TEAL}, 't1_1': {'fill': TEAL}, 't1_2': {'fill': TEAL},
        'r1': {'fill': TEAL},
        't2_0': {'o': 1, 'fill': YELLOW}, 't2_1': {'o': 1, 'fill': YELLOW}, 't2_2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Lower temperature T = 0.5 sharpens onto top logit
    sc.change(bi(f'Worked example at T = 0.5: dividing by 0.5 concentrates mass on class 2, giving ≈ ({fmt_f(p_t05[0])}, {fmt_f(p_t05[1])}, {fmt_f(p_t05[2])}).',
                 f'示例降温至 T = 0.5：分数除以 0.5 把概率集中到第 2 类，约 ({fmt_f(p_t05[0])}, {fmt_f(p_t05[1])}, {fmt_f(p_t05[2])})。'), {
        't2_0': {'fill': BLUE}, 't2_1': {'fill': BLUE}, 't2_2': {'fill': BLUE},
        'r2': {'fill': BLUE},
        't05_0': {'o': 1, 'fill': YELLOW}, 't05_1': {'o': 1, 'fill': YELLOW}, 't05_2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Ties and factual-correctness caveat
    sc.change(bi(f'Equal logits split equally (≈ {fmt_f(p_tie[0])} each for 3 ties); temperature changes sampling behavior, not factual correctness.',
                 f'完全相同的最大分数会均分概率（三者相等各约 {fmt_f(p_tie[0])}）；温度改变采样行为，不证明事实正确。'), {
        't05_0': {'fill': PURPLE}, 't05_1': {'fill': PURPLE}, 't05_2': {'fill': PURPLE},
        'r3': {'fill': PURPLE},
        'r4': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('shift-invariance-and-ce-gradient', scene_shift_and_gradient),
                 ('temperature-scaling-and-calibration', scene_temperature_scaling)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
