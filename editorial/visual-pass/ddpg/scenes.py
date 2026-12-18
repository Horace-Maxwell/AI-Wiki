import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ddpg')
res = ns['train'](seed=0)
value = ns['value']
action_gradient = ns['action_gradient']
policy = ns['policy']

critic0 = res['critic'][0]
actor0 = res['actor'][0]
x_probe = 0.8
a_init = 0.0
q_init = value(critic0, x_probe, a_init)
g_init = action_gradient(critic0, x_probe, a_init)

a_final = policy(actor0, x_probe)
q_final = value(critic0, x_probe, a_final)
g_final = action_gradient(critic0, x_probe, a_final)

ret_init = res['initial']
ret_final = res['final']
ret_opt = res['optimum']

OUT = R / 'public' / 'anim' / 'ddpg'
dims = {}


def scene_actor_climbs_critic_slope():
    sc = Scene(bi('How the actor climbs the critic slope',
                  '演员如何沿着评论家的斜率调旋钮'), h=298)

    ax = Axes(sc, 'ax', x=48, y=38, w=328, h=140,
              xlim=(-1.0, 1.0), ylim=(0.0, 2.2),
              xticks=[-1.0, -0.5, 0.0, 0.5, 1.0], yticks=[0.0, 1.0, 2.0],
              xlabel=bi('continuous action a (at x = 0.8)', '连续动作 a（位置 x = 0.8）'),
              ylabel=bi('critic Q', '评论家打分 Q'), shown=False)

    # Learned critic curve over a in [-1, 1]
    xs = [-1.0 + 2.0 * i / 40 for i in range(41)]
    qs = [value(critic0, x_probe, a) for a in xs]
    sc.polyline('q-curve', ax.pts(xs, qs), color=PURPLE, sw=2.4, o=0)

    # Tangent arrow at a = 0 pointing right along the slope
    da = 0.34
    sc.arrow('slope-arr', ax.X(a_init), ax.Y(q_init),
             ax.X(a_init + da), ax.Y(q_init + g_init * da),
             color=YELLOW, sw=2.4, o=0)
    sc.text('slope-lbl', ax.X(a_init + da) + 6, ax.Y(q_init + g_init * da) - 6,
            bi(f'slope +{g_init:.2f}', f'斜率 +{g_init:.2f}'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Vertical drop line from actor dot to x-axis
    sc.line('drop', ax.X(a_init), ax.Y(q_init), ax.X(a_init), ax.Y(0.0),
            color=YELLOW, sw=1.4, dash='3 3', o=0)

    # Actor's action dot on the critic curve (moves from a=0 to a_final)
    sc.circle('dot', ax.X(a_init), ax.Y(q_init), 6.0, fill=YELLOW, o=0)

    # Status readout row below axes
    sc.text('act-lbl', 24, 228,
            bi(f'action a = {a_init:.2f}', f'动作 a = {a_init:.2f}'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)
    sc.text('ret-lbl', 376, 228,
            bi(f'grid return {ret_init:.3f} / {ret_opt:.1f}', f'平均回报 {ret_init:.3f} / {ret_opt:.1f}'),
            size=13, color=GREY, anchor='end', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('The actor follows the critic slope to tune the dial',
               '演员沿着评论家的动作斜率调整连续旋钮'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Untrained actor outputs a = 0.0
    s1 = ax.show(1)
    s1.update({
        'dot': {'o': 1, 'cy': ax.Y(0.0), 'fill': YELLOW},
        'act-lbl': {'o': 1, 'fill': YELLOW},
        'ret-lbl': {'o': 1},
    })
    sc.change(bi(f'In this original two-step task, the untrained actor starts with dial a = {a_init:.1f} and return {ret_init:.3f}.',
                 f'在这个原创的两步小任务里，未训练演员初始输出旋钮 a = {a_init:.1f}，平均回报为 {ret_init:.3f}。'), s1)

    # Step 2: Critic scores all continuous actions at x = 0.8
    sc.change(bi(f'The trained critic scores every dial setting at position {x_probe:.1f}, forming a smooth curve across actions.',
                 f'训练后的评论家给位置 {x_probe:.1f} 处的每个动作打分，形成一条光滑的价值曲线。'), {
        'q-curve': {'o': 1, 'stroke': YELLOW},
        'dot': {'cy': ax.Y(q_init), 'fill': BLUE},
        'drop': {'o': 1, 'stroke': GREY},
        'act-lbl': {'fill': BLUE},
    })

    # Step 3: Critic's action slope at a=0 is +0.78, pushing the dial right
    sc.change(bi(f'At a = {a_init:.1f}, the critic slope is +{g_init:.2f}, telling the actor to turn the dial to the right.',
                 f'在 a = {a_init:.1f} 处评论家斜率为 +{g_init:.2f}，提示演员把旋钮向右调大。'), {
        'q-curve': {'stroke': PURPLE},
        'slope-arr': {'o': 1},
        'slope-lbl': {'o': 1},
        'dot': {'fill': YELLOW},
        'drop': {'stroke': YELLOW},
    })

    # Step 4: Trained actor moves up the curve to a = 0.40, return reaches 1.900
    sc.change(bi(f'Following that slope moves the dial to a = {a_final:.2f} near the peak, lifting return to {ret_final:.3f}.',
                 f'沿斜率更新后，旋钮移到峰值附近的 a = {a_final:.2f}，平均回报升至 {ret_final:.3f}。'), {
        'slope-arr': {'o': 0},
        'slope-lbl': {'o': 0},
        'dot': {'cx': ax.X(a_final), 'cy': ax.Y(q_final), 'fill': YELLOW},
        'drop': {'x1': ax.X(a_final), 'y1': ax.Y(q_final), 'x2': ax.X(a_final), 'stroke': YELLOW},
        'act-lbl': {'text': bi(f'action a = {a_final:.2f}', f'动作 a = {a_final:.2f}'), 'fill': YELLOW},
        'ret-lbl': {'text': bi(f'grid return {ret_final:.3f} / {ret_opt:.1f}', f'平均回报 {ret_final:.3f} / {ret_opt:.1f}'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, the actor adjusts a continuous dial by climbing the critic slope, so slope errors would mislead it.',
                 '在这个小例子里，演员沿着评论家的斜率调节连续旋钮；因此斜率出错也会带偏动作。'), {
        'dot': {'fill': TEAL},
        'drop': {'stroke': TEAL},
        'act-lbl': {'fill': TEAL},
        'ret-lbl': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['actor-climbs-critic-slope'] = scene_actor_climbs_critic_slope().write(OUT, 'actor-climbs-critic-slope')
print(json.dumps(dims))
