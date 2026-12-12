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
    sc = Scene(bi('PSD Gram matrix vs invalid chain similarity',
                  '正半定 Gram 矩阵与非法链式相似度对比'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=186, h=144,
              xlim=(-0.6, 1.6), ylim=(-5.0, 17.5),
              xticks=[], yticks=[-5, 0, 5, 10, 15],
              ylabel='cᵀMc', shown=False)

    # Zero line
    sc.line('zero', ax.X(-0.55), ax.Y(0.0), ax.X(1.55), ax.Y(0.0),
            color=GREY, sw=1.3, dash='4 3', o=0)

    y_zero = ax.Y(0.0)
    bw = 42
    bars = [
        ('b0', 0.0, float(q_valid), BLUE, bi('valid K', '合法 K'), f'{q_valid}'),
        ('b1', 1.0, float(q_bad), RED, bi('chain S', '链式 S'), f'{q_bad}'),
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
    sc.rect('card', 244, 54, 144, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 72, 'c = (1, −2, 1)', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 98, bi(f'cᵀKc = {q_valid} ≥ 0', f'cᵀKc = {q_valid} ≥ 0'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 316, 124, bi(f'S: diag {bad[0][0]}, adj {bad[0][1]}', f'S: 对角 {bad[0][0]}, 邻 {bad[0][1]}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 316, 150, bi(f'ends {bad[0][2]}, 2×2 ≥ 0', f'两端 {bad[0][2]}, 两点 ≥ 0'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 316, 176, bi(f'cᵀSc = {q_bad} < 0', f'cᵀSc = {q_bad} < 0'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('One witness disproves PSD; finite tests ≠ global proof',
               '一个负见证即否定合法性；有限检查不证全局合法'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Valid quadratic Gram matrix -> cᵀKc = 15
    s1 = ax.show(1)
    s1.update({
        'zero': {'o': 1},
        'b0-tk': {'o': 1}, 'b0-xl': {'o': 1}, 'b1-tk': {'o': 1}, 'b1-xl': {'o': 1},
        'b0': {'o': 1, 'stroke': YELLOW}, 'b0-v': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'For quadratic kernel (1+x·z)² on ((0,0),(1,0),(0,1)), c = (1,−2,1) gives cᵀKc = {q_valid} ≥ 0 — the squared feature norm.',
                 f'多项式核 (1+x·z)² 在 ((0,0),(1,0),(0,1)) 上对 c = (1,−2,1) 得 cᵀKc = {q_valid} ≥ 0，即特征空间平方范数。'), s1)

    # Step 2: Chain similarity looks plausible pairwise
    sc.change(bi(f'The 3-point chain similarity S (neighbors {bad[0][1]}, ends {bad[0][2]}) is symmetric with unit diagonal {bad[0][0]} and every 2-point minor ≥ 0.',
                 f'三点链式相似度 S（相邻 {bad[0][1]}、两端 {bad[0][2]}）对称且对角线为 {bad[0][0]}，每个两点主子式都非负。'), {
        'b0': {'stroke': BLUE}, 'b0-v': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Negative quadratic form -6/5
    sc.change(bi(f'Yet cᵀSc = {q_bad} drops below the dashed zero line, ruling out any real inner-product feature map.',
                 f'但 cᵀSc = {q_bad} 落到零虚线下方，排除了任何实内积特征映射。'), {
        'r2': {'fill': PURPLE}, 'r3': {'fill': PURPLE},
        'zero': {'stroke': YELLOW},
        'b1': {'o': 1, 'stroke': YELLOW}, 'b1-v': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('One counterexample disproves kernel validity; testing many sets without finding one does not prove validity over an unlimited domain.',
                 '找到一个反例就能否定核的合法性；在很多集合上没找到反例，并不能证明它在无限定义域上合法。'), {
        'zero': {'stroke': GREY},
        'b1': {'stroke': RED}, 'b1-v': {'fill': RED},
        'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_training_mean_centering():
    sc = Scene(bi('Query scores: raw, centered & self-centering',
                  '查询得分：原始、训练中心化与自我中心化'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=186, h=136,
              xlim=(-0.55, 1.55), ylim=(-18.5, 3.0),
              xticks=[], yticks=[-15, -10, -5, 0],
              ylabel=bi('score', '得分'), shown=False)

    # Legend above plot/card (clear of ax-yl)
    lg = [
        ('lg0', 132, BLUE, bi('raw', '原始')),
        ('lg1', 196, TEAL, bi('train-ctr', '训练中心')),
        ('lg2', 292, RED, bi('self-ctr', '自中心')),
    ]
    for k, lx, col, txt in lg:
        sc.rect(f'{k}-b', lx, 34, 9, 9, fill=col, stroke=col, sw=1.0, rx=2, o=0)
        sc.text(f'{k}-t', lx + 13, 44, txt, size=13, color=col, weight=700, anchor='start', o=0)

    # Zero line
    sc.line('zero', ax.X(-0.5), ax.Y(0.0), ax.X(1.5), ax.Y(0.0),
            color=GREY, sw=1.3, dash='4 3', o=0)

    y_zero = ax.Y(0.0)
    bw = 16
    q_lbls = ['(1,1)', '(2,0)']
    series = [
        ('raw', [float(raw_scores[0]), float(raw_scores[1])], BLUE, -1),
        ('ctr', [float(ctr_scores[0]), float(ctr_scores[1])], TEAL, 0),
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
    sc.rect('card', 244, 58, 144, 140, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 76, bi('q = (1,1), (2,0)', '查询 (1,1), (2,0)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 102, bi(f'raw: {raw_scores[0]}, {raw_scores[1]}', f'原始: {raw_scores[0]}, {raw_scores[1]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 316, 128, bi(f'ctr: {ctr_scores[0]}, {ctr_scores[1]}', f'中心: {ctr_scores[0]}, {ctr_scores[1]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 316, 154, bi(f'tr sums: {ctr_row_sums[0]},{ctr_row_sums[1]},{ctr_row_sums[2]}', f'训练行和: {ctr_row_sums[0]},{ctr_row_sums[1]},{ctr_row_sums[2]}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 316, 180, bi('alone self → 0', '单点自中心 → 0'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Always subtract saved training mean; scores ≠ probs',
               '新查询须减已存训练均值；得分本身不是概率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Raw uncentered scores (-3, -16)
    s1 = ax.show(1)
    s1.update({
        'zero': {'o': 1}, 'lg0-b': {'o': 1}, 'lg0-t': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'raw-0': {'o': 1, 'stroke': YELLOW}, 'raw-1': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Uncentered expansion with α = (1, −2, 1) scores queries (1,1) and (2,0) as {raw_scores[0]} and {raw_scores[1]}.',
                 f'未中心化展开在 α = (1, −2, 1) 下给查询 (1,1) 与 (2,0) 分别打出 {raw_scores[0]} 和 {raw_scores[1]}。'), s1)

    # Step 2: Training-mean centered scores (-2, -15) & row sums (0,0,0)
    sc.change(bi(f'Subtracting the saved training feature mean shifts query scores to {ctr_scores[0]} and {ctr_scores[1]}, and makes centered training rows sum to 0.',
                 f'减去已保存的训练特征均值后，查询得分变为 {ctr_scores[0]} 和 {ctr_scores[1]}，中心化训练矩阵各行之和均为 0。'), {
        'raw-0': {'stroke': BLUE}, 'raw-1': {'stroke': BLUE}, 'r1': {'fill': BLUE},
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'ctr-0': {'o': 1, 'stroke': YELLOW}, 'ctr-1': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Self-centering a lone query collapses it to 0 on the dashed zero line
    sc.change(bi('Centering a lone query around its own mean collapses it to the zero feature vector, forcing its score onto the dashed zero line (0).',
                 '若把单条查询围绕自身均值中心化，它会坍缩为零特征向量，得分被强行推到零虚线（0）上。'), {
        'ctr-0': {'stroke': TEAL}, 'ctr-1': {'stroke': TEAL}, 'r2': {'fill': TEAL}, 'r3': {'fill': PURPLE},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'zero': {'stroke': YELLOW},
        'slf-0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'slf-1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('A single query submitted alone must still use the saved training mean; neither raw nor centered scores are probabilities.',
                 '单独提交的查询也必须沿用已保存的训练均值；原始得分与中心化得分都不是概率。'), {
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
