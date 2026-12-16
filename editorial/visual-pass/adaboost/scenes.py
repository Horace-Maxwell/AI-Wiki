import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('adaboost')
fit_adaboost = ns['fit_adaboost']
predict = ns['predict']
stump_output = ns['stump_output']
Q = ns['Q']

rows3 = ((0, -1), (1, 1), (2, -1))
m3 = fit_adaboost(rows3, 3)
rds3 = m3['rounds']
w_stages = [
    (Q(1, 3), Q(1, 3), Q(1, 3)),
    rds3[0]['after'],                                       # (1/4, 1/2, 1/4)
    rds3[1]['after'],                                       # (1/6, 1/3, 1/2)
    rds3[2]['after'],                                       # (1/2, 1/5, 3/10)
]

# Exact vote ratios R_3(x) at x = 0, 1, 2
ratios3 = []
for x, _ in rows3:
    vr = Q(1)
    for st in rds3:
        r = 1 / st['beta']
        vr *= r if stump_output(st['stump'], Q(x)) == 1 else 1 / r
    ratios3.append(vr)                                      # [5/6, 15/2, 3/10]
preds3 = predict(m3, (0, 1, 2))                             # (-1, 1, -1)

# 5-point counterexample from limitations
rows5 = ((0, -1), (1, -1), (2, 1), (3, -1), (4, -1))
m5 = fit_adaboost(rows5, 4)
exp_losses = [1.0]
mistakes = []
for k in range(5):
    sub_m = fit_adaboost(rows5, k)
    ps = predict(sub_m, tuple(x for x, _ in rows5))
    mistakes.append(sum(p != y for p, (_, y) in zip(ps, rows5)))
    if k > 0:
        err = float(m5['rounds'][k - 1]['error'])
        exp_losses.append(exp_losses[-1] * 2.0 * math.sqrt(err * (1.0 - err)))

OUT = R / 'public' / 'anim' / 'adaboost'
dims = {}


def scene_sample_weights_and_vote_ratios():
    sc = Scene(bi('Raising missed items to half the weight',
                  '每次把分错的点抬到一半权重'), h=308)

    ax = Axes(sc, 'ax', x=46, y=62, w=198, h=136,
              xlim=(-0.55, 3.55), ylim=(0.0, 0.60),
              xticks=[], yticks=[0.0, 0.25, 0.5],
              ylabel=bi('item weight', '样本权重'), shown=False)

    # Clear swatch legend above plot and card (clear of ax-yl)
    lg_items = [
        ('lg0', 152, BLUE, bi('x=0', '点 x=0')),
        ('lg1', 226, TEAL, bi('x=1', '点 x=1')),
        ('lg2', 300, PURPLE, bi('x=2', '点 x=2')),
    ]
    for k, lx, col, txt in lg_items:
        sc.rect(f'{k}-b', lx, 34, 10, 10, fill=col, stroke=col, sw=1.0, rx=2, o=0)
        sc.text(f'{k}-t', lx + 14, 44, txt, size=13, color=col, weight=700, anchor='start', o=0)

    # 0.5 dashed line (every round's mistake set sums to 1/2)
    sc.line('half', ax.X(-0.5), ax.Y(0.5), ax.X(3.5), ax.Y(0.5),
            color=GREY, sw=1.2, dash='4 3', o=0)

    stage_lbls = [bi('start', '开始'), bi('turn 1', '第1轮'), bi('turn 2', '第2轮'), bi('turn 3', '第3轮')]
    pt_cols = [BLUE, TEAL, PURPLE]
    bw = 10
    y0 = ax.Y(0.0)
    for g, (lbl, ws) in enumerate(zip(stage_lbls, w_stages)):
        cx = ax.X(g)
        sc.line(f'xtk-{g}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{g}', cx, y0 + 18, lbl, size=13, color=GREY, weight=700, o=0)
        for j, (w, col) in enumerate(zip(ws, pt_cols)):
            bx = cx + (j - 1) * (bw + 2)
            yt = ax.Y(float(w))
            bh = max(2.0, y0 - yt)
            sc.rect(f'b-{g}-{j}', bx - bw / 2, y0 - bh, bw, bh,
                    fill=col, fill_opacity=0.78, stroke=col, sw=1.2, rx=2, o=0)

    # Right summary card
    sc.rect('card', 252, 62, 140, 136, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 80, bi('Error each turn', '每轮的错率'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 105, bi(f'Turn 1: {rds3[0]["error"]}', f'第1轮：{rds3[0]["error"]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 322, 130, bi(f'Turn 2: {rds3[1]["error"]}', f'第2轮：{rds3[1]["error"]}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 322, 155, bi(f'Turn 3: {rds3[2]["error"]}', f'第3轮：{rds3[2]["error"]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 322, 180, bi(f'Vote {ratios3[0]}, {ratios3[1]}, {ratios3[2]}', f'比值：{ratios3[0]}, {ratios3[1]}, {ratios3[2]}'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Item weights guide fitting; vote ratios are not odds',
               '样本权重只管下一轮训练；投票比值不是概率赔率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: init + round 1 misses x=1 -> weight(x=1) = 1/2
    s1 = ax.show(1)
    for k, _, _, _ in lg_items:
        s1[f'{k}-b'] = {'o': 1}
        s1[f'{k}-t'] = {'o': 1}
    for g in range(4):
        s1[f'xtk-{g}'] = {'o': 1}
        s1[f'xtl-{g}'] = {'o': 1}
    for j in range(3):
        s1[f'b-0-{j}'] = {'o': 1}
        s1[f'b-1-{j}'] = {'o': 1}
    s1['b-1-1'] = {'o': 1, 'stroke': YELLOW}
    s1.update({'half': {'o': 1, 'stroke': YELLOW}, 'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this small three-point example, the first rule guesses −1 everywhere (error {rds3[0]["error"]}), missing x = 1 and lifting its weight to 1/2.',
                 f'在这个三点小例子里，首个规则全猜 −1（错率 {rds3[0]["error"]}），分错 x = 1 并把它的权重抬到 1/2。'), s1)

    # Step 2: round 2 misses x=2 -> weight(x=2) = 1/2
    sc.change(bi(f'The second rule splits at 1/2 (error {rds3[1]["error"]}); it fixes the middle point, misses x = 2, and lifts that point to weight 1/2.',
                 f'第二个规则在 1/2 处切分（错率 {rds3[1]["error"]}），救回中间点却分错 x = 2，把该点权重抬到 1/2。'), {
        'half': {'stroke': GREY},
        'b-1-1': {'stroke': TEAL}, 'r1': {'fill': TEAL},
        'b-2-0': {'o': 1}, 'b-2-1': {'o': 1}, 'b-2-2': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: round 3 misses x=0 -> weight(x=0) = 1/2
    sc.change(bi(f'The third rule splits at 3/2 (error {rds3[2]["error"]}); now x = 0 is the lone mistake, so its weight rises to 1/2 while the other two shrink.',
                 f'第三个规则在 3/2 处切分（错率 {rds3[2]["error"]}），这次只分错 x = 0，它的权重升到 1/2，其余权重缩小。'), {
        'b-2-2': {'stroke': PURPLE}, 'r2': {'fill': PURPLE},
        'b-3-0': {'o': 1, 'stroke': YELLOW}, 'b-3-1': {'o': 1}, 'b-3-2': {'o': 1},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Vote ratios & takeaway
    sc.change(bi(f'For the three points, the combined vote scores are {ratios3[0]}, {ratios3[1]} and {ratios3[2]}. Above one means +1, so all labels are right; not odds.',
                 f'三个点的合并投票得分是 {ratios3[0]}、{ratios3[1]}、{ratios3[2]}。大于一判为 +1，三个标签都对；这不是赔率。'), {
        'b-3-0': {'stroke': BLUE}, 'r3': {'fill': BLUE},
        'r4': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_exp_loss_vs_zero_one_mistakes():
    sc = Scene(bi('Smooth loss can drop while mistakes bounce',
                  '平滑损失在降，错题数却可能反弹'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=198, h=148,
              xlim=(-0.3, 4.3), ylim=(0.0, 1.12),
              xticks=[0, 1, 2, 3, 4], yticks=[0.0, 0.5, 1.0],
              xlabel=bi('round', '轮次'),
              ylabel=bi('smooth loss', '平滑损失'), shown=False)

    sc.polyline('seg-02', ax.pts([0, 1, 2], exp_losses[:3]), color=BLUE, sw=2.3, o=0)
    sc.polyline('seg-23', ax.pts([2, 3], exp_losses[2:4]), color=BLUE, sw=2.3, o=0)
    sc.polyline('seg-34', ax.pts([3, 4], exp_losses[3:5]), color=BLUE, sw=2.3, o=0)
    pt_cols = [GREY, BLUE, BLUE, TEAL, RED]
    for t, (lv, col) in enumerate(zip(exp_losses, pt_cols)):
        sc.circle(f'p-{t}', ax.X(t), ax.Y(lv), 4.8, fill=col, o=0)

    # Right summary card
    sc.rect('card', 252, 50, 140, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, bi('Loss & wrong count', '平滑损失与错题数'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, bi(f'0: {exp_losses[0]:.2f} ({mistakes[0]} wrong)', f'第0轮：{exp_losses[0]:.2f}（错 {mistakes[0]}）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 322, 124, bi(f'2: {exp_losses[2]:.2f} ({mistakes[2]} wrong)', f'第2轮：{exp_losses[2]:.2f}（错 {mistakes[2]}）'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 322, 150, bi(f'3: {exp_losses[3]:.2f} ({mistakes[3]} wrong)', f'第3轮：{exp_losses[3]:.2f}（错 {mistakes[3]}）'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 322, 176, bi(f'4: {exp_losses[4]:.2f} ({mistakes[4]} wrong)', f'第4轮：{exp_losses[4]:.2f}（错 {mistakes[4]}）'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Smooth loss tracks score size, so wrong count can rise',
               '平滑损失还看得分大小，因此错题数未必单调减少'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: t=0..2
    s1 = ax.show(1)
    s1.update({
        'seg-02': {'o': 1, 'stroke': YELLOW},
        'p-0': {'o': 1}, 'p-1': {'o': 1}, 'p-2': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On this small five-point dataset, AdaBoost lowers its smooth (exponential) loss from {exp_losses[0]:.2f} to {exp_losses[2]:.2f} by round 2 ({mistakes[2]} mistake).',
                 f'在这个五点小数据上，AdaBoost 把平滑（指数）损失从 {exp_losses[0]:.2f} 降到第 2 轮的 {exp_losses[2]:.2f}（错 {mistakes[2]} 个）。'), s1)

    # Step 2: t=3 -> 0 mistakes
    sc.change(bi(f'By round 3, the smooth loss drops further to {exp_losses[3]:.2f}, and the combined rules make {mistakes[3]} mistakes on the training points.',
                 f'到第 3 轮，平滑损失继续降到 {exp_losses[3]:.2f}，组合模型在训练点上的错题数降为 {mistakes[3]}。'), {
        'seg-02': {'stroke': BLUE}, 'p-2': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'seg-23': {'o': 1, 'stroke': YELLOW}, 'p-3': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: t=4 -> L drops further, mistakes jump back to 1
    sc.change(bi(f'At round 4, the smooth loss still falls to {exp_losses[4]:.2f}, yet the actual mistake count jumps back up from {mistakes[3]} to {mistakes[4]}.',
                 f'到第 4 轮，平滑损失仍继续降到 {exp_losses[4]:.2f}，实际错题数却从 {mistakes[3]} 反弹回 {mistakes[4]}。'), {
        'seg-23': {'stroke': BLUE}, 'p-3': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'seg-34': {'o': 1, 'stroke': YELLOW}, 'p-4': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Because the smooth loss rewards bigger scores on some points, one point can flip wrong in this small run without raising total loss.',
                 '因为平滑损失也奖励更大的得分，在这个小例子里个别点翻错时，总损失仍可下降。'), {
        'seg-34': {'stroke': BLUE}, 'p-4': {'fill': RED}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('sample-weights-and-vote-ratios', scene_sample_weights_and_vote_ratios),
                 ('exp-loss-vs-zero-one-mistakes', scene_exp_loss_vs_zero_one_mistakes)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
