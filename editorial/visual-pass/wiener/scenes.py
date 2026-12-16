import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'wiener'
dims = {}


def scene_prediction_vs_control():
    xs_obs = [1, 2, 3, 4]
    ys_obs = [2, 4, 6, 8]
    step_delta = ys_obs[-1] - ys_obs[-2]   # 2
    f_trend = ys_obs[-1] + step_delta      # 10
    f_repeat = ys_obs[-1]                  # 8
    act_cont = 10
    act_turn = 7
    err_tr_cont = abs(act_cont - f_trend)  # 0
    err_rp_cont = abs(act_cont - f_repeat) # 2
    err_tr_turn = abs(act_turn - f_trend)  # 3
    err_rp_turn = abs(act_turn - f_repeat) # 1

    sc = Scene(bi('Predicting a moving target vs. steering it',
                  '预测移动目标与实施反馈控制'), h=250)

    ax = Axes(sc, 'ax', x=44, y=22, w=178, h=150,
              xlim=(0.7, 5.45), ylim=(0, 12.5),
              xticks=[1, 2, 3, 4, 5], yticks=[0, 4, 8, 12],
              xlabel=bi('step', '时刻'),
              ylabel=bi('position', '位置'),
              shown=False)

    # Observed trajectory (steps 1..4: 2, 4, 6, 8)
    sc.polyline('obs-ln', ax.pts(xs_obs, ys_obs), color=YELLOW, sw=2.4, o=0)
    for i, (xv, yv) in enumerate(zip(xs_obs, ys_obs), 1):
        sc.circle(f'o{i}', ax.X(xv), ax.Y(yv), 4.2, fill=YELLOW, o=0)

    # Two step-5 forecast branches from (4, 8)
    sc.line('f-tr', ax.X(4), ax.Y(8), ax.X(5), ax.Y(f_trend),
            color=YELLOW, sw=2.0, dash='4 3', o=0)
    sc.circle('c-tr', ax.X(5), ax.Y(f_trend), 4.6, fill=BG, stroke=YELLOW, sw=2.0, o=0)

    sc.line('f-rp', ax.X(4), ax.Y(8), ax.X(5), ax.Y(f_repeat),
            color=YELLOW, sw=2.0, dash='4 3', o=0)
    sc.circle('c-rp', ax.X(5), ax.Y(f_repeat), 4.6, fill=BG, stroke=YELLOW, sw=2.0, o=0)

    # Actual step-5 reading + vertical error segments
    sc.line('e-tr', ax.X(5.16), ax.Y(f_trend), ax.X(5.16), ax.Y(act_cont),
            color=RED, sw=2.6, o=0)
    sc.line('e-rp', ax.X(5.30), ax.Y(f_repeat), ax.X(5.30), ax.Y(act_cont),
            color=PURPLE, sw=2.6, o=0)
    sc.circle('d-act', ax.X(5), ax.Y(act_cont), 5.5, fill=YELLOW, o=0)

    # Right comparison card
    sc.rect('card', 236, 30, 152, 140, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('t-ch', 312, 54, bi('Step 5 forecasts', '第 5 步预测对比'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('t-r1', 312, 86,
            bi(f'Trend → {f_trend}', f'外推趋势 → {f_trend}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('t-r2', 312, 118,
            bi(f'Repeat → {f_repeat}', f'重复最新 → {f_repeat}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('t-r3', 312, 150,
            bi(f'Actual = {act_cont}', f'实际位置 = {act_cont}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Takeaway
    sc.text('t-end', 200, 236,
            bi('Trend guesses win only while trends continue',
               '趋势延续时，趋势猜法才占优'),
            size=13, color=WHITE, anchor='middle', weight=700, o=0)

    # Step 1: Four observed readings 2, 4, 6, 8
    s1 = ax.show(1)
    s1.update({
        'obs-ln': {'o': 1, 'stroke': YELLOW},
        'o1': {'o': 1, 'fill': YELLOW}, 'o2': {'o': 1, 'fill': YELLOW},
        'o3': {'o': 1, 'fill': YELLOW}, 'o4': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In a made-up tracking task, four equal-step readings rise steadily from {ys_obs[0]} to {ys_obs[1]}, {ys_obs[2]} and {ys_obs[3]}.',
                 f'在一个虚构追踪练习里，前四次等间隔观测依次落在 {ys_obs[0]}、{ys_obs[1]}、{ys_obs[2]} 和 {ys_obs[3]}。'), s1)

    # Step 2: Two competing step-5 forecasts: 10 vs 8
    sc.step(bi(f'Continuing the +{step_delta} step forecasts {f_trend}, while a plain guess just repeats the latest position, {f_repeat}.',
               f'延续 +{step_delta} 趋势会预测下一步到 {f_trend}，而另一个最简单的猜法只重复最新位置 {f_repeat}。'),
            obs__ln={'stroke': BLUE},
            o1={'fill': BLUE}, o2={'fill': BLUE}, o3={'fill': BLUE}, o4={'fill': BLUE},
            f__tr={'o': 1, 'stroke': YELLOW}, c__tr={'o': 1, 'stroke': YELLOW},
            f__rp={'o': 1, 'stroke': YELLOW}, c__rp={'o': 1, 'stroke': YELLOW},
            card={'o': 1}, t__ch={'o': 1},
            t__r1={'o': 1, 'fill': YELLOW},
            t__r2={'o': 1, 'fill': YELLOW})

    # Step 3: Target continues to 10 -> trend error 0, repeat error 2
    sc.step(bi(f'If the target continues to {act_cont}, the trend forecast has error {err_tr_cont} while repeating {f_repeat} misses by {err_rp_cont}.',
               f'若目标继续走到 {act_cont}，外推预测误差为 {err_tr_cont}，而重复 {f_repeat} 的误差为 {err_rp_cont}。'),
            f__tr={'stroke': TEAL}, c__tr={'stroke': TEAL},
            f__rp={'stroke': PURPLE}, c__rp={'stroke': PURPLE},
            d__act={'o': 1, 'fill': YELLOW},
            e__tr={'o': 1}, e__rp={'o': 1, 'stroke': YELLOW},
            t__r1={'fill': YELLOW, 'text': bi(f'✓ Trend {f_trend}: error {err_tr_cont}', f'✓ 外推 {f_trend}：误差 {err_tr_cont}')},
            t__r2={'fill': PURPLE, 'text': bi(f'✕ Repeat {f_repeat}: error {err_rp_cont}', f'✕ 重复 {f_repeat}：误差 {err_rp_cont}')},
            t__r3={'o': 1, 'fill': YELLOW})

    # Step 4: Target turns back to 7 -> repeat error 1 beats trend error 3
    sc.step(bi(f'If the target turns back to {act_turn}, repeating {f_repeat} misses by {err_rp_turn}, beating the trend forecast’s error of {err_tr_turn}.',
               f'但若目标折返到 {act_turn}，重复 {f_repeat} 只差 {err_rp_turn}，反而胜过外推预测的误差 {err_tr_turn}。'),
            d__act={'cy': ax.Y(act_turn), 'fill': YELLOW},
            e__tr={'y2': ax.Y(act_turn), 'stroke': RED},
            e__rp={'y2': ax.Y(act_turn), 'stroke': YELLOW},
            t__r1={'fill': RED, 'text': bi(f'✕ Trend {f_trend}: error {err_tr_turn}', f'✕ 外推 {f_trend}：误差 {err_tr_turn}')},
            t__r2={'fill': YELLOW, 'text': bi(f'✓ Repeat {f_repeat}: error {err_rp_turn}', f'✓ 重复 {f_repeat}：误差 {err_rp_turn}')},
            t__r3={'fill': YELLOW, 'text': bi(f'Actual = {act_turn}', f'实际折返 = {act_turn}')})

    # Step 5: Takeaway (prediction != control)
    sc.step(bi('In these invented cases, a trend guess wins only while the trend continues. A target that turns can beat it.',
               '在这几个虚构的情形里，趋势猜法只有在趋势延续时才占优，目标一折返，就可能输给最简单的猜法。'),
            d__act={'fill': WHITE},
            e__rp={'stroke': TEAL},
            t__r2={'fill': TEAL},
            t__r3={'fill': WHITE},
            t__end={'o': 1})

    return sc


dims['prediction-vs-control'] = scene_prediction_vs_control().write(OUT, 'prediction-vs-control')
print(json.dumps(dims))
