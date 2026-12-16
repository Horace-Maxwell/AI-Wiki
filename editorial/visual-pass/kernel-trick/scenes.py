import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('kernel-trick')
kernel_matrix = ns['kernel_matrix']
quadratic_form = ns['quadratic_form']
make_expansion = ns['make_expansion']
query_kernel = ns['query_kernel']
scores = ns['scores']
tempting_similarity = ns['tempting_similarity']
F = ns['F']

training = ((0, 0), (1, 0), (0, 1))
alpha = (1, -2, 1)
queries = ((1, 1), (2, 0))

gram = kernel_matrix(training, training)
q_valid = quadratic_form(gram, alpha)                           # 15
chain = ((0, 0), (1, 0), (2, 0))
bad = kernel_matrix(chain, chain, tempting_similarity)
q_bad = quadratic_form(bad, alpha)                              # -6/5

model = make_expansion(training, alpha)
centered = make_expansion(training, alpha, center=True)
raw_scores = scores(model, queries)                             # (-3, -16)
ctr_scores = scores(centered, queries)                          # (-2, -15)
ctr_row_sums = tuple(sum(row) for row in query_kernel(centered, training))  # (0, 0, 0)

OUT = R / 'public' / 'anim' / 'kernel-trick'
dims = {}


def scene_psd_gram_vs_invalid_similarity():
    sc = Scene(bi('When a similarity table fails as a kernel',
                  '并非任何相似度表都能充当合法核函数'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=182, h=144,
              xlim=(-0.6, 1.6), ylim=(-5.0, 17.5),
              xticks=[], yticks=[-5, 0, 5, 10, 15],
              ylabel=bi('squared length', '组合平方长度'), shown=False)

    # Zero line
    sc.line('zero', ax.X(-0.55), ax.Y(0.0), ax.X(1.55), ax.Y(0.0),
            color=GREY, sw=1.3, dash='4 3', o=0)

    y_zero = ax.Y(0.0)
    bw = 42
    bars = [
        ('b0', 0.0, float(q_valid), BLUE, bi('valid kernel', '合法多项式核'), f'{q_valid}'),
        ('b1', 1.0, float(q_bad), RED, bi('chain table', '链式相似度表'), f'{q_bad}'),
    ]
    for k, xv, val, col, lbl, vtxt in bars:
        cx = ax.X(xv)
        sc.line(f'{k}-tk', cx, ax.Y(-5.0), cx, ax.Y(-5.0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'{k}-xl', cx, ax.Y(-5.0) + 18, lbl, size=13, color=GREY, weight=700, o=0)
        yv = ax.Y(val)
        top = min(y_zero, yv)
        bh = max(4.0, abs(y_zero - yv))
        sc.rect(k, cx - bw / 2, top, bw, bh, fill=col, fill_opacity=0.78, stroke=col, sw=1.5, rx=3, o=0)
        ly = top - 8 if val >= 0 else top + bh + 15
        sc.text(f'{k}-v', cx, ly, vtxt, size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 240, 54, 148, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 314, 72, bi('Weights (1, −2, 1)', '组合权重 (1, −2, 1)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 314, 98, bi(f'valid K: {q_valid} ≥ 0', f'合法核 K: {q_valid} ≥ 0'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 314, 124, bi(f'self {bad[0][0]}, next {bad[0][1]}', f'自身 {bad[0][0]}, 相邻 {bad[0][1]}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 314, 150, bi(f'ends {bad[0][2]}, pairs OK', f'两端 {bad[0][2]}，两两合法'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 314, 176, bi(f'3-way: {q_bad} < 0', f'三点合算: {q_bad} < 0'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('One negative score breaks a kernel; tests ≠ proof',
               '只要出现一次负值就不是合法核；有限测试不等于证明'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Valid quadratic Gram matrix -> 15
    s1 = ax.show(1)
    s1.update({
        'zero': {'o': 1},
        'b0-tk': {'o': 1}, 'b0-xl': {'o': 1}, 'b1-tk': {'o': 1}, 'b1-xl': {'o': 1},
        'b0': {'o': 1, 'stroke': YELLOW}, 'b0-v': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up three-point check with weights (1, −2, 1), a true dot-product kernel gives {q_valid}—a squared feature length cannot be negative.',
                 f'在这个三点虚构检验里，用权重 (1, −2, 1) 组合真正的内积核得 {q_valid}——特征向量的平方长度绝不会是负数。'), s1)

    # Step 2: Chain similarity looks plausible pairwise
    sc.change(bi(f'Now try a made-up chain similarity: each point matches itself ({bad[0][0]}), neighbors score {bad[0][1]}, ends score {bad[0][2]}, and every two-point pair passes.',
                 f'再试一张链式相似度表：自身为 {bad[0][0]}、相邻为 {bad[0][1]}、两端为 {bad[0][2]}，单看任意两个点都毫无破绽。'), {
        'b0': {'stroke': BLUE}, 'b0-v': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Negative quadratic form -6/5
    sc.change(bi(f'Yet combining all three points at once yields {q_bad}—below zero, proving no real feature space can produce these similarities.',
                 f'但把三个点放在一起合算却得出 {q_bad}（小于零），证明不存在任何实特征空间能产生这组相似度。'), {
        'r2': {'fill': PURPLE}, 'r3': {'fill': PURPLE},
        'zero': {'stroke': YELLOW},
        'b1': {'o': 1, 'stroke': YELLOW}, 'b1-v': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, one negative combination disproves a kernel, while passing finite spot checks never proves a rule works everywhere.',
                 '在这个小例子里，找到一个负组合就能推翻核函数；反过来，有限次抽查没出错并不能证明它处处合法。'), {
        'zero': {'stroke': GREY},
        'b1': {'stroke': RED}, 'b1-v': {'fill': RED},
        'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_training_mean_centering():
    sc = Scene(bi('Center new points with the training average',
                  '新样本必须按保存的训练均值中心化'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=182, h=136,
              xlim=(-0.55, 1.55), ylim=(-18.5, 3.0),
              xticks=[], yticks=[-15, -10, -5, 0],
              ylabel=bi('score', '得分'), shown=False)

    # Legend above plot/card
    lg = [
        ('lg0', 112, BLUE, bi('raw', '未中心化')),
        ('lg1', 194, PURPLE, bi('train avg', '训练均值')),
        ('lg2', 298, RED, bi('own avg', '自身均值')),
    ]
    for k, lx, col, txt in lg:
        sc.rect(f'{k}-b', lx, 34, 9, 9, fill=col, stroke=col, sw=1.0, rx=2, o=0)
        sc.text(f'{k}-t', lx + 13, 44, txt, size=13, color=col, weight=700, anchor='start', o=0)

    # Zero line
    sc.line('zero', ax.X(-0.5), ax.Y(0.0), ax.X(1.5), ax.Y(0.0),
            color=GREY, sw=1.3, dash='4 3', o=0)

    y_zero = ax.Y(0.0)
    bw = 16
    q_lbls = ['(1, 1)', '(2, 0)']
    series = [
        ('raw', [float(raw_scores[0]), float(raw_scores[1])], BLUE, -1),
        ('ctr', [float(ctr_scores[0]), float(ctr_scores[1])], PURPLE, 0),
        ('slf', [0.0, 0.0], RED, 1),
    ]
    for qi, ql in enumerate(q_lbls):
        cx = ax.X(qi)
        sc.line(f'xtk-{qi}', cx, ax.Y(-18.5), cx, ax.Y(-18.5) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{qi}', cx, ax.Y(-18.5) + 18, ql, size=13, color=GREY, weight=700, o=0)
        for tag, vals, col, off in series:
            bx = cx + off * (bw + 3)
            v = vals[qi]
            if v == 0.0:
                sc.circle(f'{tag}-{qi}', bx, y_zero, 4.5, fill=col, stroke=col, sw=1.3, o=0)
            else:
                yv = ax.Y(v)
                sc.rect(f'{tag}-{qi}', bx - bw / 2, y_zero, bw, max(3.0, yv - y_zero),
                        fill=col, fill_opacity=0.78, stroke=col, sw=1.3, rx=2, o=0)

    # Right summary card
    sc.rect('card', 240, 58, 148, 140, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 314, 76, bi('Queries (1,1), (2,0)', '新查询 (1,1), (2,0)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 314, 102, bi(f'raw: {raw_scores[0]}, {raw_scores[1]}', f'未中心: {raw_scores[0]}, {raw_scores[1]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 314, 128, bi(f'train avg: {ctr_scores[0]}, {ctr_scores[1]}', f'训练均值: {ctr_scores[0]}, {ctr_scores[1]}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 314, 154, bi(f'row sums: {ctr_row_sums[0]}, {ctr_row_sums[1]}, {ctr_row_sums[2]}', f'训练行和: {ctr_row_sums[0]}, {ctr_row_sums[1]}, {ctr_row_sums[2]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 314, 180, bi('lone own avg → 0', '单点减自身 → 0'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Reuse the saved training mean; scores are not chances',
               '单独查询也要减已存训练均值；算出的得分不是概率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Raw uncentered scores (-3, -16)
    s1 = ax.show(1)
    s1.update({
        'zero': {'o': 1}, 'lg0-b': {'o': 1}, 'lg0-t': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'raw-0': {'o': 1, 'stroke': YELLOW}, 'raw-1': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In our made-up three-point model, scoring the two new queries without centering gives {raw_scores[0]} and {raw_scores[1]}.',
                 f'在这个三点虚构模型里，不做中心化时，两个新查询点的得分分别是 {raw_scores[0]} 和 {raw_scores[1]}。'), s1)

    # Step 2: Training-mean centered scores (-2, -15) & row sums (0,0,0)
    sc.change(bi(f'Subtracting the saved training feature average shifts those scores to {ctr_scores[0]} and {ctr_scores[1]}, while centered training rows add up to 0.',
                 f'减去预先保存的训练特征均值后，两个新点得分移到 {ctr_scores[0]} 和 {ctr_scores[1]}，且训练矩阵每行之和都为 0。'), {
        'raw-0': {'stroke': BLUE}, 'raw-1': {'stroke': BLUE}, 'r1': {'fill': BLUE},
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'ctr-0': {'o': 1, 'stroke': YELLOW}, 'ctr-1': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Self-centering a lone query collapses it to 0
    sc.change(bi('If you instead center a lone query around itself, you subtract the point from itself—collapsing every lone query score to 0.',
                 '若把单独送来的查询围绕它自己做中心化，相当于自己减自己，任何单点得分都会归零（0）。'), {
        'ctr-0': {'stroke': PURPLE}, 'ctr-1': {'stroke': PURPLE}, 'r2': {'fill': PURPLE}, 'r3': {'fill': TEAL},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'zero': {'stroke': YELLOW},
        'slf-0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'slf-1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, even a lone query must reuse the saved training average, and kernel scores are matching values, not probabilities.',
                 '在这个小例子里，哪怕只测一个点也必须沿用已存训练均值；算出的核得分只是匹配值，不是概率。'), {
        'zero': {'stroke': GREY},
        'slf-0': {'fill': RED, 'stroke': RED}, 'slf-1': {'fill': RED, 'stroke': RED},
        'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('psd-gram-vs-invalid-similarity', scene_psd_gram_vs_invalid_similarity),
                 ('training-mean-centering', scene_training_mean_centering)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
