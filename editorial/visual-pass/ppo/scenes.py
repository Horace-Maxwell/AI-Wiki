import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ppo')
sigmoid = ns['sigmoid']
clipped_term = ns['clipped_term']
objective_gradient = ns['objective_gradient']
update = ns['update']

eps = 0.2
cap_r = round(1.0 + eps, 2)
row = ((1, -math.log(2.0), 1.0),)

p0 = sigmoid(0.0)
r0 = 1.0
_, g0 = objective_gradient(0.0, row, eps)

lr_mod = 1.0
_, rep_mod = update(0.0, row, epochs=1, lr=lr_mod, epsilon=eps)
r_mod = float(rep_mod['max_ratio'])

lr_big = 10.0
th_big, rep_big = update(0.0, row, epochs=10, lr=lr_big, epsilon=eps)
r_big = float(rep_big['max_ratio'])
_, g_big = objective_gradient(th_big, row, eps)

OUT = R / 'public' / 'anim' / 'ppo'
dims = {}


def scene_flat_roof_overshoot():
    sc = Scene(bi('Why a flat roof cannot trap a big step',
                  '剪平目标曲线为何拦不住大步越界'), h=274)

    ax = Axes(sc, 'ax', x=48, y=34, w=188, h=144,
              xlim=(0.6, 2.15), ylim=(0.55, 2.15),
              xticks=[0.8, 1.2, 1.6, 2.0], yticks=[0.8, 1.2, 1.6, 2.0],
              xlabel=bi('new / old chance', '新旧概率比'),
              ylabel=bi('score', '代理得分'), shown=False)

    raw_pts = ax.pts([0.65, cap_r, 2.08], [0.65, cap_r, 2.08])
    clip_pts = ax.pts([0.65, cap_r, 2.08], [0.65, cap_r, clipped_term(2.08, 1.0, eps)])

    sc.polyline('c-raw', raw_pts, color=GREY, sw=1.6, dash='3 3', o=0)
    sc.polyline('c-clip', clip_pts, color=BLUE, sw=2.6, o=0)
    sc.line('v-cap', ax.X(cap_r), ax.Y(0.55), ax.X(cap_r), ax.Y(2.05),
            stroke=PURPLE, width=1.5, dash='3 3', o=0)

    sc.circle('p-start', ax.X(r0), ax.Y(r0), 4.8, fill=BLUE, o=0)
    sc.circle('p-move', ax.X(r0), ax.Y(r0), 5.2, fill=RED, o=0)
    sc.arrow('jmp-arr', ax.X(r0), ax.Y(1.48), ax.X(r_big), ax.Y(1.48),
             color=RED, width=2, o=0)

    # Right summary card
    sc.rect('card', 248, 34, 138, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 56,
            bi(f'ceiling: {cap_r}', f'剪平上限：{cap_r}'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('r1', 317, 84,
            bi(f'start: ratio {fmt(r0)}', f'起点：比值 {fmt(r0)}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 317, 112,
            bi(f'step {fmt(lr_mod)}: {r_mod:.2f}', f'步长 {fmt(lr_mod)}：{r_mod:.2f}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 317, 140,
            bi(f'step {fmt(lr_big)}: {r_big:.2f}', f'步长 {fmt(lr_big)}：{r_big:.2f}'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r4', 317, 166,
            bi(f'roof slope = {fmt(g_big)}', f'平顶斜率 = {fmt(g_big)}'),
            size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 230, 364, 34, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('bt', 200, 252,
            bi('PPO flattens the score roof, not the new chance',
               'PPO 剪平的是代理得分平顶，并未锁住新概率本身'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Clipped reward curve flattens above 1.2
    s1 = ax.show(1)
    s1.update({
        'c-raw': {'o': 1},
        'c-clip': {'o': 1, 'stroke': YELLOW},
        'v-cap': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up good-action case, PPO flattens the score curve above ratio {cap_r} (1 + {eps}) so extra increases earn no more credit.',
                 f'在这个好动作虚构例子里，PPO 把比值 {cap_r}（1 + {eps}）以上的得分剪平，不再奖励继续放大。'), s1)

    # Step 2: Starting point at ratio 1 has upward slope 0.5
    sc.change(bi(f'The policy starts at old chance {p0} (ratio {fmt(r0)}): here it still sits on the upward ramp with slope {g0}, before the flat roof.',
                 f'策略从旧概率 {p0}（比值 {fmt(r0)}）起步：此时它还在斜率为 {g0} 的上坡段，尚未进入平顶区。'), {
        'c-clip': {'stroke': BLUE}, 'v-cap': {'stroke': PURPLE}, 'ch': {'fill': PURPLE},
        'p-start': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Step size 1 nudges past 1.2 to 1.24
    sc.change(bi(f'Even a step size of {fmt(lr_mod)} nudges the ratio to {r_mod:.2f}, already slightly past the {cap_r} corner.',
                 f'即便步长取 {fmt(lr_mod)}，更新后比值也来到 {r_mod:.2f}，已经微微越过 {cap_r} 的拐点。'), {
        'p-start': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'p-move': {'o': 1, 'cx': ax.X(r_mod), 'cy': ax.Y(cap_r), 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Step size 10 launches to 1.99, stranded on slope-0 roof
    sc.change(bi(f'With step size {fmt(lr_big)}, one jump shoots to ratio {r_big:.2f}—well past {cap_r}—and stays there because the flat roof has slope {fmt(g_big)}.',
                 f'若步长放大到 {fmt(lr_big)}，一步就会冲到比值 {r_big:.2f}（远超 {cap_r}），且因平顶斜率为 {fmt(g_big)} 而留在原处。'), {
        'r2': {'fill': TEAL},
        'p-move': {'cx': ax.X(r_big), 'cy': ax.Y(cap_r), 'fill': YELLOW},
        'jmp-arr': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'In this small one-step example, clipping bends the score curve at {cap_r}; it does not lock the updated policy inside a box.',
                 f'在这个单步小例子里，剪切只是在 {cap_r} 处折平得分曲线，并不会把更新后的策略锁在区间里。'), {
        'p-move': {'fill': RED}, 'jmp-arr': {'stroke': RED},
        'r3': {'fill': RED}, 'r4': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('flat-roof-overshoot', scene_flat_roof_overshoot)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
