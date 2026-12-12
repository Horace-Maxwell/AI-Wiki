import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('xgboost')
fit = ns['fit']
predict = ns['predict']
F = ns['F']

model = fit((0, 1, 2, 3), (0, 0, 4, 4))                     # rounds=3, lam=1, gamma=1/2, eta=1/2, base=0
tr = model['trace']
w_opt = [step['audit']['chosen'].right for step in tr]      # [8/3, 16/9, 32/27]
w_app = [model['eta'] * w for w in w_opt]                   # [4/3, 8/9, 16/27]
net_gains = [step['audit']['net_gain'] for step in tr]      # [113/30, 377/270, 833/2430]
half_sses = [step['half_sse'] for step in tr]               # [64/9, 256/81, 1024/729]
r0_unshrunk = tr[0]['audit']['chosen'].score                # -29/3
r0_applied = tr[0]['applied_objective_change']              # -7
r0_root = tr[0]['audit']['root'].score                      # -59/10
final_preds = predict(model, (0, 1, 2, 3))                  # (0, 0, 76/27, 76/27)

tiny_model = fit((0, 1), (-1, 1), rounds=1, lam=0, gamma=F(1, 10), eta=F(1, 100))
tiny = tiny_model['trace'][0]
tiny_unshrunk = tiny['audit']['chosen'].score               # -4/5
tiny_applied = tiny['applied_objective_change']             # 1801/10000
tiny_sse = tiny['half_sse']                                 # 9801/10000
eta_zero = 1.0 - math.sqrt(0.8)                             # ~0.10557

OUT = R / 'public' / 'anim' / 'xgboost'
dims = {}


def scene_regularized_stump_rounds():
    sc = Scene(bi('XGBoost right-leaf weights w* vs applied ηw*',
                  'XGBoost 三轮右叶最优权重 w* 与缩减步长 ηw*'), h=308)

    ax = Axes(sc, 'ax', x=46, y=62, w=190, h=136,
              xlim=(-0.55, 2.55), ylim=(0.0, 3.05),
              xticks=[], yticks=[0.0, 1.0, 2.0, 3.0],
              ylabel=bi('right leaf', '右叶权重'), shown=False)

    # Bar legend above plot/card (clear of ax-yl)
    sc.rect('lg-o-b', 180, 34, 10, 10, fill=BLUE, fill_opacity=0.78, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg-o-t', 194, 44, 'w*', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg-a-b', 246, 34, 10, 10, fill=TEAL, fill_opacity=0.78, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg-a-t', 260, 44, 'ηw*', size=13, color=TEAL, weight=700, anchor='start', o=0)

    bw = 17
    y0 = ax.Y(0.0)
    for i in range(3):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y0 + 18, f'r{i}', size=13, color=GREY, weight=700, o=0)

        # Left bar: w* (BLUE), Right bar: eta*w* (TEAL)
        for j, (val, col, tag) in enumerate(((w_opt[i], BLUE, 'o'), (w_app[i], TEAL, 'a'))):
            bx = cx + (-bw / 2 - 2 if j == 0 else bw / 2 + 2)
            yt = ax.Y(float(val))
            bh = max(2.5, y0 - yt)
            sc.rect(f'b-{i}-{tag}', bx - bw / 2, y0 - bh, bw, bh,
                    fill=col, fill_opacity=0.78, stroke=col, sw=1.3, rx=2, o=0)
        sc.text(f'l-{i}', cx - bw / 2 - 2, ax.Y(float(w_opt[i])) - 7, f'{w_opt[i]}',
                size=13, color=BLUE, weight=700, o=0)

    # Right summary card
    sc.rect('card', 246, 62, 142, 136, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 78, 'λ=1, γ=1/2, η=1/2', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 100, bi(f'r0 gain: {net_gains[0]}', f'r0 增益: {net_gains[0]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 317, 121, bi(f'root: {r0_root}', f'根分: {r0_root}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2b', 317, 140, f'Q*={r0_unshrunk}, Δ={r0_applied}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 317, 163, bi(f'pred R: {final_preds[2]}', f'右预测: {final_preds[2]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 317, 184, bi(f'½SSE: {half_sses[2]}', f'半SSE: {half_sses[2]}'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('λ shrinks w* inside leaf; η scales afterward',
               'λ 在叶内收缩权重 w*；η 在求解之后再做步长缩减'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Round 0 optimal w* = 8/3 vs applied 4/3
    s1 = ax.show(1)
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({
        'lg-o-b': {'o': 1}, 'lg-o-t': {'o': 1}, 'lg-a-b': {'o': 1}, 'lg-a-t': {'o': 1},
        'b-0-o': {'o': 1, 'stroke': YELLOW}, 'b-0-a': {'o': 1, 'stroke': YELLOW},
        'l-0': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Round 0 has right-leaf G=−8, H=2: λ=1 gives w* = {w_opt[0]} (not 4), η=1/2 applies {w_app[0]}, and net gain is {net_gains[0]}.',
                 f'第 0 轮右叶 G=−8、H=2：λ=1 得最优权重 {w_opt[0]}（非 4），η=1/2 实际加 {w_app[0]}，净增益 {net_gains[0]}。'), s1)

    # Step 2: Unshrunk score -29/3 vs applied objective change -7
    sc.change(bi(f'Round 0 unshrunk split score is {r0_unshrunk} (vs root {r0_root}), whereas the applied regularized objective change after η=1/2 is {r0_applied}.',
                 f'第 0 轮未缩减分裂评分为 {r0_unshrunk}（根为 {r0_root}），而乘以 η=1/2 后的实际正则目标变化是 {r0_applied}。'), {
        'b-0-o': {'stroke': BLUE}, 'b-0-a': {'stroke': TEAL}, 'l-0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'r2': {'o': 1, 'fill': YELLOW}, 'r2b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Rounds 1 & 2 accumulate to 76/27, half SSE = 1024/729
    sc.change(bi(f'Recomputing gradients gives w* = {w_opt[1]}, {w_opt[2]} (applied {w_app[1]}, {w_app[2]}), accumulating right predictions to {final_preds[2]} (½SSE = {half_sses[2]}).',
                 f'重算梯度得后续权重 {w_opt[1]}、{w_opt[2]}（实加 {w_app[1]}、{w_app[2]}），右叶累积预测达 {final_preds[2]}（半 SSE = {half_sses[2]}）。'), {
        'r2': {'fill': PURPLE}, 'r2b': {'fill': PURPLE},
        'b-1-o': {'o': 1, 'stroke': YELLOW}, 'b-1-a': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'b-2-o': {'o': 1, 'stroke': YELLOW}, 'b-2-a': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Each round adds a shrunk correction to prior predictions rather than averaging independent trees; λ and η play distinct roles.',
                 '每轮是在既有预测上累加缩减修正，而非平均独立树；正则 λ 与学习率 η 作用不同。'), {
        'b-1-o': {'stroke': BLUE}, 'b-1-a': {'stroke': TEAL}, 'l-1': {'fill': BLUE},
        'b-2-o': {'stroke': BLUE}, 'b-2-a': {'stroke': TEAL}, 'l-2': {'fill': BLUE},
        'r3': {'fill': TEAL}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_shrinkage_penalty_objective_change():
    sc = Scene(bi('Applied Δobj Q(ηw*) = 0.2 − 2(η − η²/2)',
                  '实际目标变化 Q(ηw*) = 0.2 − 2(η − η²/2)'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(0.0, 1.05), ylim=(-0.92, 0.45),
              xticks=[0.0, 0.25, 0.5, 0.75, 1.0], yticks=[-0.8, -0.4, 0.0, 0.4],
              xlabel='η', ylabel='Q(ηw*)', shown=False)

    # Zero line
    sc.line('zero', ax.X(0.0), ax.Y(0.0), ax.X(1.03), ax.Y(0.0),
            color=GREY, sw=1.3, dash='4 3', o=0)

    etas = [i / 50.0 for i in range(51)]
    qs = [0.2 - 2.0 * (e - 0.5 * e * e) for e in etas]
    sc.polyline('curve', ax.pts(etas, qs), color=BLUE, sw=2.3, o=0)

    sc.circle('p-one', ax.X(1.0), ax.Y(float(tiny_unshrunk)), 4.8, fill=TEAL, o=0)
    sc.circle('p-cross', ax.X(eta_zero), ax.Y(0.0), 4.6, fill=PURPLE, o=0)
    sc.circle('p-tiny', ax.X(0.01), ax.Y(float(tiny_applied)), 5.0, fill=RED, o=0)

    # Right summary card
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, 'y=(−1,1), γ=1/10', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, f'η=1: Q*={tiny_unshrunk}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 322, 124, f'Q=0: η≈{eta_zero:.3f}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 322, 150, f'η=.01: +{float(tiny_applied):.4f}', size=13, color=RED, weight=700, o=0)
    sc.text('r4', 322, 176, bi(f'½SSE: 1→{float(tiny_sse):.4f}', f'半SSE: 1→{float(tiny_sse):.4f}'), size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Negative unshrunk Q* ≠ guaranteed Δobj < 0 after η',
               '未缩减评分 Q* 为负，不保证缩减后正则目标也下降'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Unshrunk score at eta = 1 is -4/5
    s1 = ax.show(1)
    s1.update({
        'zero': {'o': 1}, 'curve': {'o': 1},
        'p-one': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'For y=(−1, 1), λ=0, γ=1/10 (T=2), the unshrunk split score at η = 1 is Q* = {tiny_unshrunk} ({float(tiny_unshrunk):.2f}), well below zero.',
                 f'目标 (−1, 1)、λ=0、γ=1/10（2 叶）时，η = 1 的未缩减分裂评分为 Q* = {tiny_unshrunk}（{float(tiny_unshrunk):.2f}），远低于零。'), s1)

    # Step 2: Fixed leaf charge γT = 1/5 crosses zero at η ≈ 0.106
    sc.change(bi(f'Shrinking η keeps the leaf charge γT = 1/5 fixed while damping the loss reduction; below η ≈ {eta_zero:.3f}, Q(ηw*) crosses the dashed zero line and turns positive.',
                 f'缩小 η 时叶惩罚 γT = 1/5 不变，损失降幅却被缩减；当 η < {eta_zero:.3f} 时，Q(ηw*) 跨过零虚线变为正值。'), {
        'p-one': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'zero': {'stroke': YELLOW},
        'p-cross': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: At eta = 1/100, applied change is +1801/10000 while raw half SSE still falls
    sc.change(bi(f'At η = 1/100, applied objective change is +{tiny_applied} (+{float(tiny_applied):.4f}), even though raw half SSE still falls from 1 to {float(tiny_sse):.4f}.',
                 f'η = 1/100 时实际正则目标变化为 +{tiny_applied}（+{float(tiny_applied):.4f}），尽管原始半 SSE 仍从 1 降至 {float(tiny_sse):.4f}。'), {
        'zero': {'stroke': GREY},
        'p-cross': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'p-tiny': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Do not conflate lowering raw squared error with lowering the regularized fixed-round objective after shrinkage.',
                 '不要把“降低原始平方误差”与“缩减后固定轮数正则目标下降”混为一谈。'), {
        'p-tiny': {'fill': RED}, 'r3': {'fill': RED}, 'r4': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('regularized-stump-rounds', scene_regularized_stump_rounds),
                 ('shrinkage-penalty-objective-change', scene_shrinkage_penalty_objective_change)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
