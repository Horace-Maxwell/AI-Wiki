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
    sc = Scene(bi('AdaBoost sample weights & exact vote ratios',
                  'AdaBoost 样本权重演化与精确投票比值'), h=308)

    ax = Axes(sc, 'ax', x=46, y=62, w=200, h=136,
              xlim=(-0.55, 3.55), ylim=(0.0, 0.60),
              xticks=[], yticks=[0.0, 0.25, 0.5],
              ylabel=bi('weight D_t', '样本权重 D_t'), shown=False)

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

    stage_lbls = [bi('init', '初始'), 'r1', 'r2', 'r3']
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
    sc.rect('card', 256, 62, 132, 136, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 80, bi('3 rounds (ε, β)', '三轮 ε 与 β'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 105, f'r1: ε={rds3[0]["error"]} β={rds3[0]["beta"]}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 322, 130, f'r2: ε={rds3[1]["error"]} β={rds3[1]["beta"]}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 322, 155, f'r3: ε={rds3[2]["error"]} β={rds3[2]["beta"]}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 322, 180, f'R: {ratios3[0]}, {ratios3[1]}, {ratios3[2]}', size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Sample weights ≠ vote coefficients; ratio ≠ odds',
               '样本权重不同于投票系数；投票比值不是后验赔率'),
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
    sc.change(bi(f'Round 1 picks constant −1 (ε={rds3[0]["error"]}, β={rds3[0]["beta"]}), missing x=1 and lifting its weight from 1/3 to 1/2 (dashed line).',
                 f'第 1 轮选常数 −1（ε={rds3[0]["error"]}，β={rds3[0]["beta"]}），分错 x=1 并将其权重从 1/3 升至 1/2（虚线）。'), s1)

    # Step 2: round 2 misses x=2 -> weight(x=2) = 1/2
    sc.change(bi(f'Round 2 splits at 1/2 (ε={rds3[1]["error"]}, β={rds3[1]["beta"]}), now missing x=2 and lifting its weight to 1/2 (1/6, 1/3, 1/2).',
                 f'第 2 轮在 1/2 划分（ε={rds3[1]["error"]}，β={rds3[1]["beta"]}），分错 x=2 并将其权重升至 1/2（1/6, 1/3, 1/2）。'), {
        'half': {'stroke': GREY},
        'b-1-1': {'stroke': TEAL}, 'r1': {'fill': TEAL},
        'b-2-0': {'o': 1}, 'b-2-1': {'o': 1}, 'b-2-2': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: round 3 misses x=0 -> weight(x=0) = 1/2
    sc.change(bi(f'Round 3 splits at 3/2 (ε={rds3[2]["error"]}, β={rds3[2]["beta"]}), missing x=0 and lifting its weight to 1/2 (1/2, 1/5, 3/10).',
                 f'第 3 轮在 3/2 划分（ε={rds3[2]["error"]}，β={rds3[2]["beta"]}），分错 x=0 并将其权重升至 1/2（1/2, 1/5, 3/10）。'), {
        'b-2-2': {'stroke': PURPLE}, 'r2': {'fill': PURPLE},
        'b-3-0': {'o': 1, 'stroke': YELLOW}, 'b-3-1': {'o': 1}, 'b-3-2': {'o': 1},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Vote ratios & takeaway
    sc.change(bi(f'Exact vote ratios R₃ = ({ratios3[0]}, {ratios3[1]}, {ratios3[2]}) compare against 1 to predict {preds3}: transformed scores, not posterior odds.',
                 f'三轮精确投票比值 ({ratios3[0]}, {ratios3[1]}, {ratios3[2]}) 与 1 比较得预测 {preds3}；这是变换得分，非后验赔率。'), {
        'b-3-0': {'stroke': BLUE}, 'r3': {'fill': BLUE},
        'r4': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_exp_loss_vs_zero_one_mistakes():
    sc = Scene(bi('5-point example: exp loss vs 0–1 errors',
                  '五点反例：指数损失下降与 0–1 错误数反弹'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(-0.3, 4.3), ylim=(0.0, 1.12),
              xticks=[0, 1, 2, 3, 4], yticks=[0.0, 0.5, 1.0],
              xlabel=bi('round t', '轮数 t'),
              ylabel=bi('exp loss L(F_t)', '指数损失 L(F_t)'), shown=False)

    sc.polyline('seg-02', ax.pts([0, 1, 2], exp_losses[:3]), color=BLUE, sw=2.3, o=0)
    sc.polyline('seg-23', ax.pts([2, 3], exp_losses[2:4]), color=BLUE, sw=2.3, o=0)
    sc.polyline('seg-34', ax.pts([3, 4], exp_losses[3:5]), color=BLUE, sw=2.3, o=0)
    pt_cols = [GREY, BLUE, BLUE, TEAL, RED]
    for t, (lv, col) in enumerate(zip(exp_losses, pt_cols)):
        sc.circle(f'p-{t}', ax.X(t), ax.Y(lv), 4.8, fill=col, o=0)

    # Right summary card
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, bi('5 pts: L & errors', '5 点：损失与错误数'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, bi(f't=0: {exp_losses[0]:.2f} ({mistakes[0]} err)', f't=0: {exp_losses[0]:.2f} ({mistakes[0]}错)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 322, 124, bi(f't=2: {exp_losses[2]:.2f} ({mistakes[2]} err)', f't=2: {exp_losses[2]:.2f} ({mistakes[2]}错)'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 322, 150, bi(f't=3: {exp_losses[3]:.2f} ({mistakes[3]} err)', f't=3: {exp_losses[3]:.2f} ({mistakes[3]}错)'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 322, 176, bi(f't=4: {exp_losses[4]:.2f} ({mistakes[4]} err)', f't=4: {exp_losses[4]:.2f} ({mistakes[4]}错)'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Falling exp loss does not force 0–1 errors monotone',
               '指数替代损失下降，不保证 0–1 训练错误数单调下降'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: t=0..2
    s1 = ax.show(1)
    s1.update({
        'seg-02': {'o': 1, 'stroke': YELLOW},
        'p-0': {'o': 1}, 'p-1': {'o': 1}, 'p-2': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On the 5-point dataset ((0,-1),(1,-1),(2,+1),(3,-1),(4,-1)), exponential loss falls from {exp_losses[0]:.2f} to {exp_losses[2]:.2f} by round 2 ({mistakes[2]} mistake).',
                 f'五点 ((0,−1),(1,−1),(2,+1),(3,−1),(4,−1)) 上，指数损失从 {exp_losses[0]:.2f} 降至 t=2 的 {exp_losses[2]:.2f}（{mistakes[2]} 错）。'), s1)

    # Step 2: t=3 -> 0 mistakes
    sc.change(bi(f'At round 3, exponential loss drops to {exp_losses[3]:.2f} and the ensemble reaches {mistakes[3]} training mistakes.',
                 f'到第 3 轮，指数损失继续降至 {exp_losses[3]:.2f}，集成训练错误数降到 {mistakes[3]}。'), {
        'seg-02': {'stroke': BLUE}, 'p-2': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'seg-23': {'o': 1, 'stroke': YELLOW}, 'p-3': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: t=4 -> L drops further, mistakes jump back to 1
    sc.change(bi(f'At round 4, exponential loss still decreases to {exp_losses[4]:.2f}, yet 0–1 training mistakes jump back from {mistakes[3]} to {mistakes[4]}.',
                 f'到第 4 轮，指数损失进一步降至 {exp_losses[4]:.2f}，但 0–1 训练错误数却从 {mistakes[3]} 反弹回 {mistakes[4]}。'), {
        'seg-23': {'stroke': BLUE}, 'p-3': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'seg-34': {'o': 1, 'stroke': YELLOW}, 'p-4': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('The surrogate rewards score magnitudes as well as signs; this counterexample reflects the given learner and tie rules, not a general round-4 rule.',
                 '替代损失同时看得分大小与符号；该反例针对指定学习器与并列规则，不能推广为“第 4 轮通常变差”。'), {
        'seg-34': {'stroke': BLUE}, 'p-4': {'fill': RED}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('sample-weights-and-vote-ratios', scene_sample_weights_and_vote_ratios),
                 ('exp-loss-vs-zero-one-mistakes', scene_exp_loss_vs_zero_one_mistakes)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
