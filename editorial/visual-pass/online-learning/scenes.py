import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('online-learning')
hedge = ns['hedge']
horizon_q = ns['horizon_q']
ORANGE = '#ffa657'

losses = ((0, 1), (1, 0)) * 6
r2_two = hedge(losses[:2], 2, 2)
p1, l1 = r2_two['history'][0]
p2, l2 = r2_two['history'][1]
pair_loss = l1 + l2
lookahead_loss = p2[1]

r2_all = hedge(losses, 2, 2)
q5 = horizon_q(len(losses))
r5_all = hedge(losses, 2, q5)
best_fixed = min(r2_all['expert_losses'])

eta2 = math.log(2 / 1)
bnd2 = math.log(2) / eta2 + eta2 * len(losses) / 8
eta5 = math.log(q5 / (q5 - 1))
bnd5 = math.log(2) / eta5 + eta5 * len(losses) / 8

reg2 = [0.0]
reg5 = [0.0]
for t in range(1, len(losses) + 1):
    reg2.append(float(hedge(losses[:t], 2, 2)['regret']))
    reg5.append(float(hedge(losses[:t], 2, q5)['regret']))

OUT = R / 'public' / 'anim' / 'online-learning'
dims = {}


def scene_pre_update_weights_and_timing():
    sc = Scene(bi('Predict first, score, and only then update',
                  '在线学习时序：先给预测，揭示后再更新'), h=318)

    ax = Axes(sc, 'ax', x=44, y=54, w=186, h=124,
              xlim=(-0.55, 2.55), ylim=(0.0, 0.9),
              xticks=[], yticks=[0, 0.4, 0.8],
              xlabel='', ylabel=bi('round loss', '单轮损失'), shown=False)
    sc.text('xl-t', 137, ax.Y(0) + 46, bi('round / timing check', '轮次 / 时序核查'), size=13, color=GREY, o=0)

    bars = [
        (0, bi('R1', '第 1 轮'), float(l1), f'{l1}', BLUE, 16),
        (1, bi('R2', '第 2 轮'), float(l2), f'{l2}', TEAL, 16),
        (2, bi('peek', '违规偷看'), float(lookahead_loss), f'{lookahead_loss}', ORANGE, 28),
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
    sc.text('ch', 315, 68, bi('Step rate q = 2', '更新步率 q = 2'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 94, bi(f'R1 split ({p1[0]}, {p1[1]})', f'首轮权重 ({p1[0]}, {p1[1]})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 315, 118, bi(f'R2 split ({p2[0]}, {p2[1]})', f'次轮权重 ({p2[0]}, {p2[1]})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 315, 142, bi(f'2-round sum = {pair_loss}', f'两轮总损 = {pair_loss}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 315, 166, bi('If updated early:', '若先更新再记分：'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r5', 315, 188, bi(f'fake loss = {lookahead_loss}', f'虚报损失 = {lookahead_loss}'), size=13, color=ORANGE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Forecast first, reveal answer, then update',
               '先记录预测，再揭示反馈，最后更新权重'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Round 1 predicts (1/2, 1/2), pays 1/2
    s1 = ax.show(1)
    s1.update({
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up two-expert replay, round one forecasts an equal {p1[0]} split before feedback, paying {l1} before weights shift to ({p2[0]}, {p2[1]}).',
                 f'在这个双专家虚构回放里，首轮在见结果前给出对半权重 {p1[0]}，先承担损失 {l1}，随后权重才调为 ({p2[0]}, {p2[1]})。'), s1)

    # Step 2: Round 2 predicts (2/3, 1/3), pays 2/3, pair sum 7/6
    sc.change(bi(f'Round two forecasts with that updated split before feedback flips, paying {l2}; the two-round total is {pair_loss} versus 1 for either fixed expert.',
                 f'次轮用更新后的权重做预测，恰遇损失反转而付出 {l2}；两轮合计 {pair_loss}，而始终押任一专家只损 1。'), {
        'b-0': {'stroke': BLUE}, 'l-0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Look-ahead error
    sc.change(bi(f'Updating round one before scoring it would apply ({p2[0]}, {p2[1]}) to today’s answer and report fake loss {lookahead_loss}—peeking at hidden feedback.',
                 f'若先用当天答案更新权重再给当天算分，就会拿 ({p2[0]}, {p2[1]}) 虚报出 {lookahead_loss} 的低损失——这是偷看未来。'), {
        'b-1': {'stroke': TEAL}, 'l-1': {'fill': TEAL}, 'r2': {'fill': TEAL}, 'r3': {'fill': WHITE},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway & scope
    sc.change(bi('In any online evaluation, keep forecast time, answer arrival, and weight update strictly ordered—only pre-feedback losses count.',
                 '在任何在线评测中，都必须严格区分预测时刻、反馈到达与权重更新，只统计反馈揭示前记录的损失。'), {
        'b-2': {'stroke': ORANGE}, 'l-2': {'fill': ORANGE}, 'r4': {'fill': ORANGE}, 'r5': {'fill': ORANGE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_fixed_rate_vs_horizon_tuned_regret():
    sc = Scene(bi('Extra loss vs best expert: fixed vs tuned',
                  '相对最佳固定专家的额外损失：定步与调参'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=182, h=126,
              xlim=(0, 12.6), ylim=(0.0, 1.52),
              xticks=[0, 4, 8, 12], yticks=[0, 0.5, 1, 1.5],
              xlabel=bi('round t', '轮次 t'), ylabel=bi('extra loss (regret)', '额外损失（遗憾）'), shown=False)

    ts = list(range(len(losses) + 1))
    sc.polyline('c2', ax.pts(ts, reg2), color=ORANGE, sw=2.3, dash='5 3', o=0)
    sc.polyline('c5', ax.pts(ts, reg5), color=TEAL, sw=2.3, o=0)
    sc.circle('p2', ax.X(12), ax.Y(reg2[-1]), 4.5, fill=ORANGE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p5', ax.X(12), ax.Y(reg5[-1]), 4.5, fill=TEAL, stroke=WHITE, sw=1.0, o=0)
    sc.text('l2', ax.X(4.2), ax.Y(1.36), f'q = 2: {r2_all["regret"]}', size=13, color=ORANGE, weight=700, anchor='middle', o=0)
    sc.text('l5', ax.X(9.0), ax.Y(0.08), f'q = {q5}: {r5_all["regret"]}', size=13, color=TEAL, weight=700, anchor='middle', o=0)

    # Right summary card
    sc.rect('card', 236, 48, 156, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 314, 68, bi('12 alternating rounds', '12 轮交替损失'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 314, 94, bi(f'Best fixed = {best_fixed}', f'最佳固定专家 = {best_fixed}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 314, 118, f'q = 2: {r2_all["loss"]} − {best_fixed} = {r2_all["regret"]}', size=13, color=ORANGE, weight=700, o=0)
    sc.text('r3', 314, 142, f'q = {q5}: {r5_all["loss"]} − {best_fixed} = {r5_all["regret"]}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 314, 166, bi(f'Caps: {bnd2:.2f}, {bnd5:.2f}', f'上界: {bnd2:.2f}, {bnd5:.2f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 314, 188, bi('Free switch = 0 (≠)', '自由切换 = 0 (≠)'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Fixed rate grows linearly; gentle rate uses T',
               '固定步率遗憾随 T 线性涨；柔和调参需预知总轮数'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Fixed q = 2 grows linearly
    s1 = ax.show(1)
    s1.update({
        'card': {'o': 1}, 'ch': {'o': 1},
        'c2': {'o': 1, 'stroke': YELLOW}, 'p2': {'o': 1, 'fill': YELLOW}, 'l2': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Over 12 alternating rounds, either fixed expert loses {best_fixed}. Step rate q = 2 adds {r2_all["regret"]} extra loss (regret), growing with the rounds.',
                 f'在 12 轮交替序列上，始终跟随任一固定专家共损 {best_fixed}；激进步率 q = 2 会多付出 {r2_all["regret"]} 的额外损失（遗憾），随轮数线性增长。'), s1)

    # Step 2: Horizon-tuned q = 5 cuts regret to 1/3
    sc.change(bi(f'With the 12-round length known upfront, a gentler q = {q5} trims total loss to {r5_all["loss"]} and extra loss to {r5_all["regret"]}.',
                 f'若事先知道要跑 12 轮，在开局前选更柔和的 q = {q5}，总损失可降到 {r5_all["loss"]}，额外损失缩至 {r5_all["regret"]}。'), {
        'c2': {'stroke': ORANGE}, 'p2': {'fill': ORANGE}, 'l2': {'fill': ORANGE}, 'r1': {'fill': BLUE}, 'r2': {'fill': ORANGE},
        'c5': {'o': 1, 'stroke': YELLOW}, 'p5': {'o': 1, 'fill': YELLOW}, 'l5': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Upper bounds can be loose, switching oracle is different
    sc.change(bi(f'Here the tuned rate’s worst-case cap ({bnd5:.2f}) is looser than the fixed one’s ({bnd2:.2f}). Switching every round (loss 0) is another benchmark.',
                 f'在这段短序列上，调参后步率的理论最坏上界（{bnd5:.2f}）比固定步率的（{bnd2:.2f}）更松。每轮自由切换、损失为 0，则是另一种比较基准。'), {
        'c5': {'stroke': TEAL}, 'p5': {'fill': TEAL}, 'l5': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway & scope
    sc.change(bi('In this constructed sequence, low regret only matches the best fixed expert—not low absolute error if every expert performs poorly.',
                 '在这条构造序列里，低遗憾只代表追上最佳单一固定专家；若所有专家都很差，总体误差依然不会低。'), {
        'r4': {'fill': PURPLE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('pre-update-weights-and-timing', scene_pre_update_weights_and_timing),
                 ('fixed-rate-vs-horizon-tuned-regret', scene_fixed_rate_vs_horizon_tuned_regret)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
