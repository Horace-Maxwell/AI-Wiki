import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('quantization-aware-training')
np = ns['np']
x0 = float(ns['x0'])    # 0.3
eps = float(ns['eps'])  # 1e-4
true_slope = abs(float((np.round(x0 + eps) - np.round(x0 - eps)) / (2 * eps))) + 0.0  # 0.0
ste_slope = 1
jump_v = 0.5

acc = ns['accuracy']
p, Xte, yte, results = ns['p'], ns['Xte'], ns['yte'], ns['results']
pq2, s_mse2 = results[2]
ptq2_pct = round(100.0 * float(acc(p, Xte, yte, 2, s_mse2)), 1)   # 42.4
qat2_pct = round(100.0 * float(acc(pq2, Xte, yte, 2, pq2['s'])), 1)  # 76.2

OUT = R / 'public' / 'anim' / 'quantization-aware-training'
dims = {}


def scene_ste_staircase():
    sc = Scene(bi('Passing learning signals through rounding',
                  '让学习信号穿过平坦的取整台阶'), h=244)

    ax = Axes(sc, 'ax', x=52, y=24, w=296, h=172,
              xlim=(-1.7, 1.7), ylim=(-1.35, 1.35),
              xticks=[-1, 0, 1], yticks=[-1, 0, 1],
              xlabel=bi('float weight', '浮点权重'),
              ylabel=bi('rounded', '取整后'),
              shown=False, equal=True)

    # Forward staircase: -1, 0, +1
    sc.line('st-neg', ax.X(-1.6), ax.Y(-1), ax.X(-0.5), ax.Y(-1), color=BLUE, sw=2.6, o=0)
    sc.line('st-j1', ax.X(-0.5), ax.Y(-1), ax.X(-0.5), ax.Y(0), color=BLUE, sw=1.2, dash='3 3', o=0)
    sc.line('st-mid', ax.X(-0.5), ax.Y(0), ax.X(0.5), ax.Y(0), color=BLUE, sw=2.6, o=0)
    sc.line('st-j2', ax.X(0.5), ax.Y(0), ax.X(0.5), ax.Y(1), color=BLUE, sw=1.2, dash='3 3', o=0)
    sc.line('st-pos', ax.X(0.5), ax.Y(1), ax.X(1.6), ax.Y(1), color=BLUE, sw=2.6, o=0)

    # Flat slope=0 tangent highlight around x0 = 0.3
    sc.line('flat-seg', ax.X(0.05), ax.Y(0), ax.X(0.55), ax.Y(0), color=RED, sw=3.4, o=0)
    sc.text('flat-lbl', ax.X(1.62), ax.Y(-0.68),
            bi(f'flat: slope = {true_slope:.1f}', f'台阶平：斜率 = {true_slope:.1f}'),
            size=13, color=RED, anchor='end', weight=700, o=0)

    # Backward STE ramp: slope 1 inside [-1, 1], flat outside
    sc.polyline('ste-ramp', ax.pts([-1.6, -1.0, 1.0, 1.6], [-1.0, -1.0, 1.0, 1.0]),
                color=TEAL, sw=2.4, dash='5 3', o=0)
    sc.text('ste-lbl', ax.X(-1.62), ax.Y(0.75),
            bi(f'STE: slope = {ste_slope}', f'直通：斜率 = {ste_slope}'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Stored float dot (on y=0) and active rounded dot (on staircase)
    v_after = 0.72
    sc.line('w-link', ax.X(x0), ax.Y(0), ax.X(x0), ax.Y(0), color=PURPLE, sw=1.5, dash='3 2', o=0)
    sc.circle('w-flt', ax.X(x0), ax.Y(0), 4.5, fill=PURPLE, o=0)
    sc.circle('w-rnd', ax.X(x0), ax.Y(0), 5.5, fill=BLUE, o=0)

    # Step 1: Forward pass snaps float weight 0.3 onto flat step 0
    s1 = ax.show(1)
    s1.update({
        'st-neg': {'o': 1}, 'st-j1': {'o': 1}, 'st-mid': {'o': 1}, 'st-j2': {'o': 1}, 'st-pos': {'o': 1},
        'w-flt': {'o': 1},
        'w-rnd': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'During training, each forward pass snaps a float weight onto a flat rounding staircase—for example, {x0} rounds to 0.',
                 f'训练的每次前向计算都会把浮点权重吸附到平坦的取整台阶上——例如 {x0} 被取整为 0。'), s1)

    # Step 2: True slope is 0.0 -> weight is stuck
    sc.change(bi(f'Because each step is flat, the true slope at {x0} is {true_slope:.1f}: backward error signals vanish, and the weight cannot move.',
                 f'因为台阶是平的，{x0} 处的真实斜率为 {true_slope:.1f}：反向误差信号归零，权重一动不动。'), {
        'w-rnd': {'fill': BLUE},
        'flat-seg': {'o': 1, 'stroke': YELLOW},
        'flat-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: STE ramp replaces staircase on the backward pass
    sc.change(bi(f'The straight-through estimator uses a slope-{ste_slope} ramp inside ±1 (and 0 outside) on the backward pass so updates get through.',
                 f'直通估计器在反向传播时改用 ±1 内斜率为 {ste_slope}（范围外为 0）的斜坡，让更新信号穿过去。'), {
        'flat-seg': {'stroke': RED},
        'flat-lbl': {'fill': RED},
        'ste-ramp': {'o': 1, 'stroke': YELLOW},
        'ste-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Float updates accumulate past 0.5, jumping rounded value from 0 to 1
    sc.change(bi(f'Small updates now build up in the stored float weight until it crosses {jump_v}, jumping its rounded value from 0 to 1.',
                 f'微小的更新在浮点权重里不断累积，跨过 {jump_v} 后，前向取整值就从 0 跳到 1。'), {
        'ste-ramp': {'stroke': TEAL},
        'ste-lbl': {'fill': TEAL},
        'w-flt': {'cx': ax.X(v_after), 'fill': YELLOW},
        'w-rnd': {'cx': ax.X(v_after), 'cy': ax.Y(1), 'fill': YELLOW},
        'w-link': {'o': 1, 'x1': ax.X(v_after), 'x2': ax.X(v_after), 'y2': ax.Y(1), 'stroke': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'Practising with rounded weights lets low-bit models adapt—raising two-bit test accuracy in the toy network from {ptq2_pct:.1f}% to {qat2_pct:.1f}%.',
                 f'训练时先拿取整后的权重练习能让低位模型适应误差，把玩具网络二比特测试准确率从 {ptq2_pct:.1f}% 提到 {qat2_pct:.1f}%。'), {
        'w-flt': {'fill': PURPLE},
        'w-rnd': {'fill': TEAL},
        'w-link': {'stroke': PURPLE},
    })

    return sc


dims['ste-staircase'] = scene_ste_staircase().write(OUT, 'ste-staircase')
print(json.dumps(dims))
