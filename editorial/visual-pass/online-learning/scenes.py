import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('online-learning')
hedge = ns['hedge']
horizon_q = ns['horizon_q']

losses = ((0, 1), (1, 0)) * 6
r2_two = hedge(losses[:2], 2, 2)
p1, l1 = r2_two['history'][0]
p2, l2 = r2_two['history'][1]
pair_loss = l1 + l2
lookahead_loss = p2[1]  # applying post-update (2/3, 1/3) to round-1 loss (0, 1) -> 1/3

r2_all = hedge(losses, 2, 2)
q5 = horizon_q(len(losses))
r5_all = hedge(losses, 2, q5)
best_fixed = min(r2_all['expert_losses'])

eta2 = math.log(2 / 1)
bnd2 = math.log(2) / eta2 + eta2 * len(losses) / 8
eta5 = math.log(q5 / (q5 - 1))
bnd5 = math.log(2) / eta5 + eta5 * len(losses) / 8

# Cumulative regret traces for t = 0..12
reg2 = [0.0]
reg5 = [0.0]
for t in range(1, len(losses) + 1):
    reg2.append(float(hedge(losses[:t], 2, 2)['regret']))
    reg5.append(float(hedge(losses[:t], 2, q5)['regret']))

OUT = R / 'public' / 'anim' / 'online-learning'
dims = {}


def scene_pre_update_weights_and_timing():
    sc = Scene(bi('Hedge pre-update timing on (0,1), (1,0)',
                  'Hedge 在 (0,1)、(1,0) 上的更新前时序'), h=318)

    ax = Axes(sc, 'ax', x=44, y=54, w=186, h=124,
              xlim=(-0.55, 2.55), ylim=(0.0, 0.9),
              xticks=[], yticks=[0, 0.4, 0.8],
              xlabel='', ylabel=bi('round loss', '单轮损失'), shown=False)
    sc.text('xl-t', 137, ax.Y(0) + 46, bi('round / audit', '轮次 / 核查'), size=13, color=GREY, o=0)

    bars = [
        (0, bi('R1 valid', '第1轮'), float(l1), f'{l1}', BLUE, 16),
        (1, bi('R2 valid', '第2轮'), float(l2), f'{l2}', TEAL, 16),
        (2, bi('lookahead', '偷看未来'), float(lookahead_loss), f'{lookahead_loss}', RED, 28),
    ]
    for i, lbl, val, txt, col, yoff in bars:
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + yoff, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        sc.rect(f'b-{i}', cx - 15, yv, 30, ax.Y(0) - yv,
                fill=col, fill_opacity=0.80, stroke=col, sw=1.2, rx=2, o=0)
        sc.text(f'l-{i}', cx, yv - 6, txt, size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 238, 48, 154, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 68, bi('q = 2 exact replay', 'q = 2 精确回放'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 94, bi(f'R1 p=({p1[0]},{p1[1]})', f'R1 分布({p1[0]},{p1[1]})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 315, 118, bi(f'R2 p=({p2[0]},{p2[1]})', f'R2 分布({p2[0]},{p2[1]})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 315, 142, bi(f'2-rd sum = {pair_loss}', f'两轮合计 = {pair_loss}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 315, 166, bi(f'Leak: p=({p2[0]},{p2[1]})', f'违规: ({p2[0]},{p2[1]})'), size=13, color=RED, weight=700, o=0)
    sc.text('r5', 315, 188, bi(f'Fake loss = {lookahead_loss}', f'虚报损失 = {lookahead_loss}'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Predict first, reveal feedback, then update',
               '先记录预测，再揭示反馈，最后更新权重'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Round 1 predicts (1/2, 1/2), pays 1/2 (reveal R2 and lookahead ticks with their bars)
    s1 = ax.show(1)
    s1.update({
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Round 1 predicts ({p1[0]}, {p1[1]}) before seeing (0, 1), paying mixture loss {l1}; only afterward do weights update to ({p2[0]}, {p2[1]}).',
                 f'第 1 轮在见到 (0, 1) 前预测 ({p1[0]}, {p1[1]})，付出混合损失 {l1}；收到反馈后权重才更新为 ({p2[0]}, {p2[1]})。'), s1)

    # Step 2: Round 2 predicts (2/3, 1/3), pays 2/3, pair sum 7/6
    sc.change(bi(f'Round 2 uses ({p2[0]}, {p2[1]}) before seeing (1, 0), paying {l2}; each pair costs {pair_loss} while either fixed expert costs 1.',
                 f'第 2 轮在见到 (1, 0) 前用 ({p2[0]}, {p2[1]}) 预测，付出 {l2}；每两轮合计 {pair_loss}，而任一固定专家只损 1。'), {
        'b-0': {'stroke': BLUE}, 'l-0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Look-ahead error (show lookahead tick and bar now)
    sc.change(bi(f'Updating before scoring round 1 would record ({p2[0]}, {p2[1]}) and loss {lookahead_loss} using hidden feedback—look-ahead leakage, not online learning.',
                 f'若先更新再评价第 1 轮，就会用未揭示的信息记下 ({p2[0]}, {p2[1]}) 与损失 {lookahead_loss}——这是偷看未来，不是在线决策。'), {
        'b-1': {'stroke': TEAL}, 'l-1': {'fill': TEAL}, 'r2': {'fill': TEAL}, 'r3': {'fill': WHITE},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Keep prediction time, feedback arrival, and update separate; online evaluation only counts losses recorded before feedback arrives.',
                 '务必把预测时刻、反馈到达与权重更新分开；在线评测只统计反馈到达之前记录下的损失。'), {
        'b-2': {'stroke': RED}, 'l-2': {'fill': RED}, 'r4': {'fill': RED}, 'r5': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_fixed_rate_vs_horizon_tuned_regret():
    sc = Scene(bi('Static regret: fixed q = 2 vs tuned q = 5',
                  '静态遗憾：固定 q = 2 vs 预告调参 q = 5'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=182, h=126,
              xlim=(0, 12.6), ylim=(0.0, 1.52),
              xticks=[0, 4, 8, 12], yticks=[0, 0.5, 1, 1.5],
              xlabel=bi('round t', '轮次 t'), ylabel=bi('regret Rₜ', '静态遗憾 Rₜ'), shown=False)

    ts = list(range(len(losses) + 1))
    sc.polyline('c2', ax.pts(ts, reg2), color=RED, sw=2.3, o=0)
    sc.polyline('c5', ax.pts(ts, reg5), color=TEAL, sw=2.3, o=0)
    sc.circle('p2', ax.X(12), ax.Y(reg2[-1]), 4.5, fill=RED, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p5', ax.X(12), ax.Y(reg5[-1]), 4.5, fill=TEAL, stroke=WHITE, sw=1.0, o=0)
    sc.text('l2', ax.X(4.2), ax.Y(1.36), f'q=2: {r2_all["regret"]}', size=13, color=RED, weight=700, anchor='middle', o=0)
    sc.text('l5', ax.X(9.0), ax.Y(0.08), f'q={q5}: {r5_all["regret"]}', size=13, color=TEAL, weight=700, anchor='middle', o=0)

    # Right summary card
    sc.rect('card', 236, 48, 156, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 314, 68, bi('T = 12 alternating', 'T = 12 轮交替序列'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 314, 94, bi(f'Best fixed = {best_fixed}', f'最佳固定专家 = {best_fixed}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 314, 118, f'q=2: {r2_all["loss"]}−{best_fixed} = {r2_all["regret"]}', size=13, color=RED, weight=700, o=0)
    sc.text('r3', 314, 142, f'q={q5}: {r5_all["loss"]}−{best_fixed} = {r5_all["regret"]}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 314, 166, bi(f'Bounds {bnd2:.2f}, {bnd5:.2f}', f'上界 {bnd2:.2f}, {bnd5:.2f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 314, 188, bi('Switching = 0 (≠)', '自由切换 = 0 (≠)'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Fixed q = 2 gives linear T/12; O(√T) bound (fixed K)',
               '固定 q = 2 遗憾线性 T/12；O(√T) 上界（K 固定）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Fixed q = 2 grows linearly (regret = 7 - 6 = 1 = T/12)
    s1 = ax.show(1)
    s1.update({
        'card': {'o': 1}, 'ch': {'o': 1},
        'c2': {'o': 1, 'stroke': YELLOW}, 'p2': {'o': 1, 'fill': YELLOW}, 'l2': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Over 12 alternating rounds, both fixed experts lose {best_fixed}; fixed q = 2 loses {r2_all["loss"]}, giving static regret {r2_all["regret"]} (= T/12, linear in T).',
                 f'12 轮交替序列中两位固定专家均损 {best_fixed}；固定 q = 2 损失 {r2_all["loss"]}，静态遗憾为 {r2_all["regret"]}（即 T/12，随 T 线性增长）。'), s1)

    # Step 2: Horizon-tuned q = 5 cuts regret to 1/3
    sc.change(bi(f'Choosing q = ceil(√12) + 1 = {q5} before feedback lowers loss to {r5_all["loss"]} and static regret to {r5_all["regret"]} (O(√T) for fixed K).',
                 f'在见反馈前选定 q = ceil(√12) + 1 = {q5}，学习器损失降至 {r5_all["loss"]}，静态遗憾降为 {r5_all["regret"]}（固定 K 下为 O(√T)）。'), {
        'c2': {'stroke': RED}, 'p2': {'fill': RED}, 'l2': {'fill': RED}, 'r1': {'fill': BLUE}, 'r2': {'fill': RED},
        'c5': {'o': 1, 'stroke': YELLOW}, 'p5': {'o': 1, 'fill': YELLOW}, 'l5': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Upper bounds can be loose, and switching oracle (0) is a different comparator
    sc.change(bi(f'On this short sequence q = {q5} has a looser upper bound ({bnd5:.2f} vs {bnd2:.2f}); a switching oracle loses 0, which is not the static benchmark.',
                 f'这条短序列上 q = {q5} 的理论界反而更松（{bnd5:.2f} 对 {bnd2:.2f}）；自由切换比较器损失 0，但不属于静态遗憾基准。'), {
        'c5': {'stroke': TEAL}, 'p5': {'fill': TEAL}, 'l5': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Static regret compares against one fixed expert retrospectively; fixed learning rates do not give an indefinite sublinear-regret guarantee.',
                 '静态遗憾只与整段序列中最佳单一固定专家比较；固定学习率不能提供无限期的次线性遗憾保证。'), {
        'r4': {'fill': PURPLE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('pre-update-weights-and-timing', scene_pre_update_weights_and_timing),
                 ('fixed-rate-vs-horizon-tuned-regret', scene_fixed_rate_vs_horizon_tuned_regret)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
