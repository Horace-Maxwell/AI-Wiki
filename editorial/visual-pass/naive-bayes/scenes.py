import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('naive-bayes')
fit_multinomial = ns['fit_multinomial']
predict_multinomial = ns['predict_multinomial']
F = ns['F']

docs = [d.split() for d in ['offer offer now', 'offer free', 'meeting now', 'meeting agenda']]
labels = ['promo', 'promo', 'work', 'work']
model = fit_multinomial(docs, labels, alpha=1)
classes, known, prob, priors = model

V_size = len(known) + 1                                     # 6
p_off_p = prob['promo']['offer']                            # 4/11
p_off_w = prob['work']['offer']                             # 1/10
p_unk_p = prob['promo'][None]                               # 1/11
p_unk_w = prob['work'][None]                                # 1/10

# Exact normalized promo scores for [], ['novel'], ['offer', 'offer']
_, post_empty = predict_multinomial(model, [])
_, post_unk = predict_multinomial(model, ['novel'])
_, post_offer2 = predict_multinomial(model, ['offer', 'offer'])

s_empty = priors['promo']                                   # 1/2
s_unk = (priors['promo'] * p_unk_p) / (priors['promo'] * p_unk_p + priors['work'] * p_unk_w)  # 10/21
lr_offer2 = (p_off_p ** 2) / (p_off_w ** 2)                 # 1600/121
s_offer2 = (priors['promo'] * p_off_p ** 2) / (priors['promo'] * p_off_p ** 2 + priors['work'] * p_off_w ** 2)  # 1600/1721

assert abs(float(s_empty) - post_empty['promo']) < 1e-12
assert abs(float(s_unk) - post_unk['promo']) < 1e-12
assert abs(float(s_offer2) - post_offer2['promo']) < 1e-12

# Duplicated binary signal example from limitations
p1 = F(4, 5)
p0 = F(1, 5)
true_post = p1 / (p1 + p0)                                  # 4/5
naive_post = (p1 ** 2) / (p1 ** 2 + p0 ** 2)                # 16/17

OUT = R / 'public' / 'anim' / 'naive-bayes'
dims = {}


def scene_smoothed_word_counts_and_score():
    sc = Scene(bi('Smoothed multinomial scores (|V|=6, α=1)',
                  '平滑多项朴素贝叶斯的 promo 分数（|V|=6, α=1）'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(-0.55, 2.55), ylim=(0.0, 1.08),
              xticks=[], yticks=[0.0, 0.25, 0.5, 0.75, 1.0],
              ylabel='P(promo)', shown=False)

    # 0.5 equal-prior reference line
    sc.line('mid', ax.X(-0.5), ax.Y(0.5), ax.X(2.5), ax.Y(0.5),
            color=GREY, sw=1.3, dash='4 3', o=0)

    items = [
        ('e', bi('empty', '空查询'), s_empty, BLUE),
        ('u', bi('unknown', '未知词'), s_unk, PURPLE),
        ('o', bi('offer ×2', '两次 offer'), s_offer2, TEAL),
    ]
    bw = 34
    y0 = ax.Y(0.0)
    for i, (key, lbl, frac, col) in enumerate(items):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y0 + 18, lbl, size=13, color=GREY, weight=700, o=0)
        yt = ax.Y(float(frac))
        bh = max(2.5, y0 - yt)
        sc.rect(f'b-{key}', cx - bw / 2, y0 - bh, bw, bh,
                fill=col, fill_opacity=0.75, stroke=col, sw=1.3, rx=3, o=0)
        sc.text(f'l-{key}', cx, y0 - bh - 7, f'{float(frac):.3f}',
                size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, f'|V|={V_size}, α=1', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, bi(f'empty: {s_empty}', f'空: {s_empty}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 322, 124, bi(f'unknown: {s_unk}', f'未知词: {s_unk}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 322, 150, f'LR: {lr_offer2}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 322, 176, bi(f'score: {s_offer2}', f'分数: {s_offer2}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Conditional on fitted parameters, not measured accuracy',
               '该分数以拟合参数为条件，不是实测准确率保证'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Empty query -> class prior 1/2
    s1 = ax.show(1)
    s1.update({
        'mid': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-e': {'o': 1, 'stroke': YELLOW}, 'l-e': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With |V| = {V_size} (5 observed words + None) and α = 1, an empty query returns the class prior {s_empty} ({float(s_empty):.3f}).',
                 f'在 |V| = {V_size}（5 个已知词加未知桶 None）、α = 1 下，空查询返回类别先验 {s_empty}（{float(s_empty):.3f}）。'), s1)

    # Step 2: Unknown word 'novel' -> None bucket (1/11 vs 1/10) -> 10/21
    sc.change(bi(f'One unknown word maps to None ({p_unk_p} vs {p_unk_w}), giving promo score {s_unk} ({float(s_unk):.3f}) without expanding V.',
                 f'单个未知词映射到 None 桶（{p_unk_p} 对 {p_unk_w}），promo 分数为 {s_unk}（{float(s_unk):.3f}），词表不变。'), {
        'b-e': {'stroke': BLUE}, 'l-e': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'b-u': {'o': 1, 'stroke': YELLOW}, 'l-u': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 'offer offer' -> (4/11)^2 vs (1/10)^2 -> LR 1600/121, score 1600/1721
    sc.change(bi(f'Token offer has smoothed probabilities {p_off_p} vs {p_off_w}: two occurrences give LR = {lr_offer2} and score {s_offer2} (≈ {float(s_offer2):.4f}).',
                 f'词元 offer 平滑概率为 {p_off_p} 对 {p_off_w}：出现两次得似然比 {lr_offer2}，归一化分数 {s_offer2}（约 {float(s_offer2):.4f}）。'), {
        'b-u': {'stroke': PURPLE}, 'l-u': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'b-o': {'o': 1, 'stroke': YELLOW}, 'l-o': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('That normalized score is conditional on fitted model parameters, not a measured guarantee that 92.97% of predictions are right.',
                 '归一化分数以拟合后的模型参数为条件，不是经过实测的“92.97% 预测正确”保证。'), {
        'b-o': {'stroke': TEAL}, 'l-o': {'fill': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_duplicated_evidence_overconfidence():
    sc = Scene(bi('Duplicated signal X₁ = X₂ = S: true vs naive',
                  '复制信号 X₁ = X₂ = S：真实后验与朴素后验'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(-0.5, 1.5), ylim=(0.0, 1.08),
              xticks=[], yticks=[0.0, 0.25, 0.5, 0.75, 1.0],
              ylabel='P(C=1|1,1)', shown=False)

    # Decision threshold 0.5
    sc.line('thr', ax.X(-0.45), ax.Y(0.5), ax.X(1.45), ax.Y(0.5),
            color=GREY, sw=1.3, dash='4 3', o=0)

    bars = [
        ('tr', bi('True', '真实后验'), true_post, TEAL),
        ('nv', bi('Naive', '朴素后验'), naive_post, RED),
    ]
    bw = 46
    y0 = ax.Y(0.0)
    for i, (key, lbl, frac, col) in enumerate(bars):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y0 + 18, lbl, size=13, color=GREY, weight=700, o=0)
        yt = ax.Y(float(frac))
        bh = max(2.5, y0 - yt)
        sc.rect(f'b-{key}', cx - bw / 2, y0 - bh, bw, bh,
                fill=col, fill_opacity=0.75, stroke=col, sw=1.3, rx=3, o=0)
        sc.text(f'l-{key}', cx, y0 - bh - 7, f'{frac} ({float(frac):.3f})',
                size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, 'X₁ = X₂ = S', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, f'P(1|C=1)={float(p1):g}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 322, 124, bi(f'true: {true_post}', f'真实: {true_post}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 322, 150, bi(f'naive: {naive_post}', f'朴素: {naive_post}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 322, 176, bi('pick: C = 1', '判别: C = 1'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Same pick, extreme score; smoothing ≠ dependence fix',
               '判别不变但概率极端；平滑无法自动修复依赖错配'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: True posterior 4/5
    s1 = ax.show(1)
    s1.update({
        'thr': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'b-tr': {'o': 1, 'stroke': YELLOW}, 'l-tr': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With equal priors and P(S=1|C=1) = {float(p1):g}, P(S=1|C=0) = {float(p0):g}, duplicating S as X₁ = X₂ = S keeps the true posterior at {true_post}.',
                 f'两类等先验、P(S=1|C=1) = {float(p1):g} 且 P(S=1|C=0) = {float(p0):g} 时，复制信号为 X₁ = X₂ = S，真实后验仍为 {true_post}。'), s1)

    # Step 2: Naive posterior 16/17
    sc.change(bi(f'Treating the two identical copies as independent squares both likelihoods (0.8² vs 0.2²), inflating the score to {naive_post} (≈ {float(naive_post):.3f}).',
                 f'若错误当作独立特征，两项似然各自平方（0.8² 对 0.2²），朴素后验被推高至 {naive_post}（约 {float(naive_post):.3f}）。'), {
        'b-tr': {'stroke': TEAL}, 'l-tr': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'b-nv': {'o': 1, 'stroke': YELLOW}, 'l-nv': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Both exceed 0.5 -> same class decision
    sc.change(bi('Both probabilities sit above the 0.5 threshold and choose C = 1, illustrating that classification quality and probability estimation are separate.',
                 '两个概率都高于 0.5 阈值并判为 C = 1，说明分类质量与概率估计是两回事。'), {
        'b-nv': {'stroke': RED}, 'l-nv': {'fill': RED}, 'r3': {'fill': RED},
        'thr': {'stroke': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('This is one explicit failure model, not a claim that every naive Bayes model is always overconfident; smoothing cannot automatically fix wrong dependence.',
                 '这是一个明确的失败模型，不表示所有朴素贝叶斯都必然过度自信；平滑无法自动修复错误的依赖假设。'), {
        'thr': {'stroke': GREY}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('smoothed-word-counts-and-score', scene_smoothed_word_counts_and_score),
                 ('duplicated-evidence-overconfidence', scene_duplicated_evidence_overconfidence)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
