import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('naive-bayes')
fit_multinomial = ns['fit_multinomial']
predict_multinomial = ns['predict_multinomial']
F = ns['F']
ORANGE = '#ffa657'

docs = [d.split() for d in ['offer offer now', 'offer free', 'meeting now', 'meeting agenda']]
labels = ['promo', 'promo', 'work', 'work']
model = fit_multinomial(docs, labels, alpha=1)
classes, known, prob, priors = model

V_size = len(known) + 1                                     # 6
p_off_p = prob['promo']['offer']                            # 4/11
p_off_w = prob['work']['offer']                             # 1/10
p_unk_p = prob['promo'][None]                               # 1/11
p_unk_w = prob['work'][None]                                # 1/10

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

p1 = F(4, 5)
p0 = F(1, 5)
true_post = p1 / (p1 + p0)                                  # 4/5
naive_post = (p1 ** 2) / (p1 ** 2 + p0 ** 2)                # 16/17

OUT = R / 'public' / 'anim' / 'naive-bayes'
dims = {}


def scene_smoothed_word_counts_and_score():
    sc = Scene(bi('Word-count scores on 4 toy messages',
                  '四条短消息上的词频平滑分类分数'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(-0.55, 2.55), ylim=(0.0, 1.08),
              xticks=[], yticks=[0.0, 0.25, 0.5, 0.75, 1.0],
              ylabel=bi('promo score', '促销类分数'), shown=False)

    sc.line('mid', ax.X(-0.5), ax.Y(0.5), ax.X(2.5), ax.Y(0.5),
            color=GREY, sw=1.3, dash='4 3', o=0)

    items = [
        ('e', bi('empty', '空消息'), s_empty, BLUE),
        ('u', bi('new word', '陌生词'), s_unk, PURPLE),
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
    sc.text('ch', 322, 70, bi(f'{V_size} buckets (+1)', f'{V_size} 个词桶 (+1)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, bi(f'empty: {s_empty}', f'空消息: {s_empty}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 322, 124, bi(f'new: {s_unk}', f'陌生词: {s_unk}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 322, 150, bi(f'odds ×: {lr_offer2}', f'倍率: {lr_offer2}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 322, 176, bi(f'score: {s_offer2}', f'得分: {s_offer2}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Model score ≠ proven 92.97% real accuracy',
               '模型内部归一化得分 ≠ 实测 92.97% 准确率'),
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
    sc.change(bi(f'Four made-up messages, {V_size} word slots, each count raised by 1 so no word gets zero chance. An empty message stays at the starting {s_empty} split.',
                 f'四条虚构消息，{V_size} 个词桶，每个计数加 1，免得任何词的概率为零。空消息就停在起始的对半分 {s_empty}。'), s1)

    # Step 2: Unseen word -> unknown bucket (1/11 vs 1/10) -> 10/21
    sc.change(bi(f'An unseen word goes in the unknown-word slot ({p_unk_p} in promo, {p_unk_w} in work), nudging the promo score to {s_unk} ({float(s_unk):.3f}).',
                 f'陌生新词会落入专门的未知词桶（促销类 {p_unk_p}，工作类 {p_unk_w}），在不扩充词表的前提下把促销分数微调到 {s_unk}（{float(s_unk):.3f}）。'), {
        'b-e': {'stroke': BLUE}, 'l-e': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'b-u': {'o': 1, 'stroke': YELLOW}, 'l-u': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 'offer offer' -> (4/11)^2 vs (1/10)^2 -> odds ratio 1600/121, score 1600/1721
    sc.change(bi(f'The word offer has smoothed rates {p_off_p} in promo, {p_off_w} in work; seeing it twice lifts the promo score to {s_offer2}.',
                 f'词 offer 的平滑占比在促销类是 {p_off_p}，在工作类是 {p_off_w}；连出现两次，促销分数升至 {s_offer2}。'), {
        'b-u': {'stroke': PURPLE}, 'l-u': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'b-o': {'o': 1, 'stroke': YELLOW}, 'l-o': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway & scope
    sc.change(bi('In this tiny four-message example, 0.930 is a score under the fitted word-independence rule, not a measured guarantee of 92.97% accuracy.',
                 '在这个四条消息的小例子里，0.930 只是独立词频假设下的模型内部得分，并非实测有 92.97% 预测正确的保证。'), {
        'b-o': {'stroke': TEAL}, 'l-o': {'fill': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_duplicated_evidence_overconfidence():
    sc = Scene(bi('Copied feature X₁ = X₂: double-counting',
                  '复制同一特征 X₁ = X₂ 时的重复计分'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(-0.5, 1.5), ylim=(0.0, 1.08),
              xticks=[], yticks=[0.0, 0.25, 0.5, 0.75, 1.0],
              ylabel=bi('class 1 chance', '类别 1 概率'), shown=False)

    sc.line('thr', ax.X(-0.45), ax.Y(0.5), ax.X(1.45), ax.Y(0.5),
            color=GREY, sw=1.3, dash='4 3', o=0)

    bars = [
        ('tr', bi('True odds', '真实概率'), true_post, TEAL),
        ('nv', bi('Naive rule', '朴素乘积'), naive_post, ORANGE),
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
    sc.text('ch', 322, 70, bi('Copied clue S', '复制同一线索 S'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, bi(f'clue rate: {float(p1):g}', f'线索率: {float(p1):g}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 322, 124, bi(f'true: {true_post}', f'真实: {true_post}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 322, 150, bi(f'naive: {naive_post}', f'朴素: {naive_post}'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r4', 322, 176, bi('both pick class 1', '都判为类别 1'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Same label, inflated odds; smoothing ≠ link fix',
               '判别标签未变但概率虚高；平滑修不好依赖错配'),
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
    sc.change(bi(f'Made-up test: two equally likely classes, clue S shows up at rates {float(p1):g} vs {float(p0):g}. Copying S into two features keeps the true chance at {true_post}.',
                 f'虚构的测试：两类等可能，线索 S 在两类中的出现率为 {float(p1):g} 对 {float(p0):g}。把 S 复制成两个特征，真实概率仍是 {true_post}。'), s1)

    # Step 2: Naive posterior 16/17
    sc.change(bi(f'Naive Bayes treats the twin copies as separate clues and squares both rates (0.8² vs 0.2²), inflating the score to {naive_post} ({float(naive_post):.3f}).',
                 f'朴素贝叶斯把两份拷贝当成独立线索而各自平方（0.8² 对 0.2²），把预测概率虚推到 {naive_post}（{float(naive_post):.3f}）。'), {
        'b-tr': {'stroke': TEAL}, 'l-tr': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'b-nv': {'o': 1, 'stroke': YELLOW}, 'l-nv': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Both exceed 0.5 -> same class decision
    sc.change(bi('Both scores sit above the 0.5 cutoff and pick class one. Choosing the label and estimating the true chance are separate matters.',
                 '两个分数都高于 0.5 分界线并选出同一类别，说明判对标签与算准真实概率是两件不同的事。'), {
        'b-nv': {'stroke': ORANGE}, 'l-nv': {'fill': ORANGE}, 'r3': {'fill': ORANGE},
        'thr': {'stroke': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway & scope
    sc.change(bi('This is one constructed failure case, not a rule that naive Bayes is always overconfident. Smoothing does not fix copied clues by itself.',
                 '这只是一个专门构造的失真例子，并非所有朴素贝叶斯都会过度自信；平滑本身也不能自动修复重复线索。'), {
        'thr': {'stroke': GREY}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('smoothed-word-counts-and-score', scene_smoothed_word_counts_and_score),
                 ('duplicated-evidence-overconfidence', scene_duplicated_evidence_overconfidence)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
