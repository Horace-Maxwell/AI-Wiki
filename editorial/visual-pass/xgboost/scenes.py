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
    sc = Scene(bi('Solved leaf jump vs shrunk step added',
                  '每轮算出的叶跳幅与实际加上的半步'), h=308)

    ax = Axes(sc, 'ax', x=46, y=62, w=186, h=136,
              xlim=(-0.55, 2.55), ylim=(0.0, 3.05),
              xticks=[], yticks=[0.0, 1.0, 2.0, 3.0],
              ylabel=bi('right jump', '右叶修正'), shown=False)

    # Bar legend above plot/card (clear of ax-yl)
    sc.rect('lg-o-b', 146, 34, 10, 10, fill=BLUE, fill_opacity=0.78, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg-o-t', 160, 44, bi('solved w*', '算出的 w*'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg-a-b', 250, 34, 10, 10, fill=TEAL, fill_opacity=0.78, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg-a-t', 264, 44, bi('added ½w*', '实加的 ½w*'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    bw = 17
    y0 = ax.Y(0.0)
    for i in range(3):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y0 + 18, bi(f'rnd {i + 1}', f'第{i + 1}轮'), size=13, color=GREY, weight=700, o=0)

        for j, (val, col, tag) in enumerate(((w_opt[i], BLUE, 'o'), (w_app[i], TEAL, 'a'))):
            bx = cx + (-bw / 2 - 2 if j == 0 else bw / 2 + 2)
            yt = ax.Y(float(val))
            bh = max(2.5, y0 - yt)
            sc.rect(f'b-{i}-{tag}', bx - bw / 2, y0 - bh, bw, bh,
                    fill=col, fill_opacity=0.78, stroke=col, sw=1.3, rx=2, o=0)
        sc.text(f'l-{i}', cx - bw / 2 - 2, ax.Y(float(w_opt[i])) - 7, f'{w_opt[i]}',
                size=13, color=BLUE, weight=700, o=0)

    # Right summary card
    sc.rect('card', 240, 62, 148, 136, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 314, 78, bi('λ=1, fee γ=½, η=½', 'λ=1，叶费 γ=½，η=½'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 314, 100, bi(f'gain: {net_gains[0]}', f'分裂净收益：{net_gains[0]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 314, 121, bi(f'full score: {r0_unshrunk}', f'全步评分：{r0_unshrunk}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2b', 314, 140, bi(f'half-step Δ: {r0_applied}', f'半步总变化：{r0_applied}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 314, 163, bi(f'right sum: {final_preds[2]}', f'右侧累加：{final_preds[2]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 314, 184, bi(f'error: {half_sses[2]}', f'半平方误差：{half_sses[2]}'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('λ damps w* in the leaf; η scales the step after',
               'λ 在算叶权重时阻尼 w*，η 在算完之后再缩短步长'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Round 1 optimal w* = 8/3 vs applied 4/3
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
    sc.change(bi(f'In this four-point example, penalty λ = 1 damps the first right-leaf jump from 4 down to {w_opt[0]}, and half-step shrinkage adds only {w_app[0]}.',
                 f'在这个四点例子里，权重惩罚 λ = 1 把首轮右叶跳幅从 4 压到 {w_opt[0]}，再乘半步学习率后实际只加上 {w_app[0]}。'), s1)

    # Step 2: Unshrunk score -29/3 vs applied objective change -7
    sc.change(bi(f'Splitting beats one leaf by gain {net_gains[0]} (full-step score {r0_unshrunk}), while taking only a half step changes the penalized total by {r0_applied}.',
                 f'这次切分比不切净赚 {net_gains[0]}（全步评分为 {r0_unshrunk}），而实际只走半步后总目标变化是 {r0_applied}。'), {
        'b-0-o': {'stroke': BLUE}, 'b-0-a': {'stroke': TEAL}, 'l-0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'r2': {'o': 1, 'fill': YELLOW}, 'r2b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Rounds 2 & 3 accumulate to 76/27, half SSE = 1024/729
    sc.change(bi(f'Recomputing gaps in rounds two and three adds {w_app[1]} and {w_app[2]}, bringing the right-side prediction to {final_preds[2]} (half squared error {half_sses[2]}).',
                 f'第二、三轮按剩余误差重算，依次再加 {w_app[1]} 和 {w_app[2]}，右侧预测累加到 {final_preds[2]}（半平方误差 {half_sses[2]}）。'), {
        'r2': {'fill': PURPLE}, 'r2b': {'fill': PURPLE},
        'b-1-o': {'o': 1, 'stroke': YELLOW}, 'b-1-a': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'b-2-o': {'o': 1, 'stroke': YELLOW}, 'b-2-a': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, each round stacks a shrunk fix onto earlier predictions—λ damps each leaf solve, while η scales the step afterward.',
                 '在这个小例子里，每轮都在旧预测上叠加缩短后的修正（而非平均独立树）：λ 管叶内求解，η 管事后缩步。'), {
        'b-1-o': {'stroke': BLUE}, 'b-1-a': {'stroke': TEAL}, 'l-1': {'fill': BLUE},
        'b-2-o': {'stroke': BLUE}, 'b-2-a': {'stroke': TEAL}, 'l-2': {'fill': BLUE},
        'r3': {'fill': TEAL}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_shrinkage_penalty_objective_change():
    sc = Scene(bi('A tiny step can raise the penalized total',
                  '步长缩得太小时，带叶费的总目标反而上升'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=196, h=148,
              xlim=(0.0, 1.05), ylim=(-0.92, 0.45),
              xticks=[0.0, 0.25, 0.5, 0.75, 1.0], yticks=[-0.8, -0.4, 0.0, 0.4],
              xlabel=bi('step rate η', '步长比例 η'), ylabel=bi('total Δ', '总目标变化'), shown=False)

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
    sc.rect('card', 250, 50, 138, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 319, 70, bi('2 leaves, fee 1/5', '2 个叶，固定叶费 1/5'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 319, 98, bi(f'η = 1: {tiny_unshrunk}', f'η = 1：{tiny_unshrunk}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 319, 124, bi(f'zero at η ≈ {eta_zero:.3f}', f'η ≈ {eta_zero:.3f} 过零'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 319, 150, bi(f'η = 0.01: +{float(tiny_applied):.4f}', f'η = 0.01：+{float(tiny_applied):.4f}'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r4', 319, 176, bi(f'raw err: 1 → {float(tiny_sse):.2f}', f'纯误差：1 → {float(tiny_sse):.2f}'),
            size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Raw error can fall while penalized total rises',
               '纯预测误差虽然下降，计入固定叶费后总目标可能上升'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Unshrunk score at eta = 1 is -4/5
    s1 = ax.show(1)
    s1.update({
        'zero': {'o': 1}, 'curve': {'o': 1},
        'p-one': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In a made-up two-point split with fee 1/10 per leaf, taking the full step (η = 1) changes the total score by {tiny_unshrunk}, well below 0.',
                 f'在每叶收费 1/10 的两点虚构切分里，走满全步（η = 1）会让总目标变化 {tiny_unshrunk}，明显低于 0。'), s1)

    # Step 2: Fixed leaf charge 1/5 crosses zero at eta ≈ 0.106
    sc.change(bi(f'Shrinking step rate η damps the error drop while the two-leaf fee 1/5 stays full price, crossing above 0 once η drops below {eta_zero:.3f}.',
                 f'把步长比例 η 调小时，误差降幅被打了折，两片叶子的固定叶费 1/5 却照收不误，η 低于 {eta_zero:.3f} 后变化转正（高于 0）。'), {
        'p-one': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'zero': {'stroke': YELLOW},
        'p-cross': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: At eta = 0.01, applied change is +0.1801 while raw error still falls
    sc.change(bi(f'At tiny step η = 0.01, the penalized total rises by +{float(tiny_applied):.4f} even though raw squared error still edges down from 1 to {float(tiny_sse):.4f}.',
                 f'当步长缩到 η = 0.01 时，尽管纯平方误差仍从 1 微降到 {float(tiny_sse):.4f}，计入叶费后的总目标却上升了 +{float(tiny_applied):.4f}。'), {
        'zero': {'stroke': GREY},
        'p-cross': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'p-tiny': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, a helpful tree split after step shrinkage still lowers raw error, yet need not lower the penalized round total.',
                 '在这个小例子里，缩短步长后的树修正虽然能继续压低纯预测误差，却不保证当轮带惩罚的总目标也下降。'), {
        'p-tiny': {'fill': RED}, 'r3': {'fill': RED}, 'r4': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('regularized-stump-rounds', scene_regularized_stump_rounds),
                 ('shrinkage-penalty-objective-change', scene_shrinkage_penalty_objective_change)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
