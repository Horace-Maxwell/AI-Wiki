import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('multi-agent-rl')
PENALTY = ns['PENALTY']
pennies_iql = ns['pennies_iql']
coordination_iql = ns['coordination_iql']

rows, switches, worst_pure, worst_mixed = pennies_iql()
pen_out = coordination_iql(PENALTY)
n_safe = pen_out['SS']          # 20
r_safe = PENALTY[1][1]          # 2
r_best = PENALTY[0][0]          # 10

xs = [r[0] / 1000.0 for r in rows]          # 2, 4, ..., 20 (thousand steps)
freq_centered = [2 * r[1] - 1.0 for r in rows]  # near 0.0 (-0.018 .. +0.018)
q_heads = [r[4] for r in rows]              # swings +0.321 .. -0.348

OUT = R / 'public' / 'anim' / 'multi-agent-rl'
dims = {}


def scene_moving_target_learners():
    sc = Scene(bi('Calm averages hide chasing and timid traps',
                  '平稳均值背后：相互追逐与保守陷阱'), h=264)

    # Left chart: Matching pennies over 20k steps (x in thousands: 0..20, y in [-0.5, 0.5])
    ax = Axes(sc, 'ax', x=48, y=22, w=182, h=156,
              xlim=(0, 20), ylim=(-0.5, 0.5),
              xticks=[0, 10, 20], yticks=[-0.5, 0, 0.5],
              xlabel=bi('Thousand steps', '千步'),
              shown=False)

    sc.line('z-ln', ax.X(0), ax.Y(0), ax.X(20), ax.Y(0), stroke=DIM, width=1.2, dash='3 3', o=0)
    sc.polyline('c-freq', ax.pts(xs, freq_centered), color=BLUE, sw=2.4, o=0)
    sc.polyline('c-qh', ax.pts(xs, q_heads), color=YELLOW, sw=2.4, o=0)

    # Right column: 3 compact cards (x=242..386, w=144)
    rx, rw = 242, 144
    sc.rect('c1', rx, 22, rw, 44, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
    sc.text('t1', rx + rw / 2, 49, bi(f'Flips: {switches}x', f'策略反转：{switches}次'),
            size=13, color=WHITE, weight=600, o=0)

    sc.rect('c2', rx, 82, rw, 54, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
    sc.text('t2a', rx + rw / 2, 105, bi(f'Greedy floor: {worst_pure} ✗', f'单招保底：{worst_pure} ✗'),
            size=13, color=WHITE, weight=600, o=0)
    sc.text('t2b', rx + rw / 2, 126, bi(f'50-50 mix: {int(worst_mixed)} ✓', f'五五混合：{int(worst_mixed)} ✓'),
            size=13, color=TEAL, weight=600, o=0)

    sc.rect('c3', rx, 152, rw, 54, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
    sc.text('t3a', rx + rw / 2, 175, bi(f'Team trap: {n_safe}/20', f'合作陷阱：{n_safe}/20'),
            size=13, color=WHITE, weight=600, o=0)
    sc.text('t3b', rx + rw / 2, 196, bi(f'Score {r_safe} vs {r_best}', f'仅得 {r_safe}（最优 {r_best}）'),
            size=13, color=WHITE, weight=600, o=0)

    # Step 1: Window average play rate hugs 0 (50% heads)
    s1 = ax.show(1)
    s1.update({'z-ln': {'o': 1}, 'c-freq': {'o': 1, 'stroke': YELLOW}})
    sc.change(bi('In this synthetic run of matching pennies, both learners play heads about half the time, so the line looks settled.',
                 '在这个合成的猜硬币例子里，两个学习者出正面的比例都在一半左右（0 线附近），看上去很稳定。'), s1)

    # Step 2: Actual learned value Q(Heads) swings wildly, flipping greedy action 1,125 times
    sc.change(bi(f'Underneath, the learner\'s value for heads swings up and down, flipping its preferred move {switches} times as both chase each other.',
                 f'实则内部对正面的估值剧烈上下摇摆，在相互追逐中把首选动作反转了 {switches} 次。'), {
        'c-freq': {'stroke': BLUE},
        'c-qh': {'o': 1, 'stroke': YELLOW},
        'c1': {'o': 1, 'stroke': YELLOW}, 't1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Stopping on a deterministic greedy policy gives worst case -1 vs 0 for a true 50-50 minimax mix
    sc.change(bi(f'Freezing that single preferred move leaves a worst case of {worst_pure}, whereas a true 50-50 random policy guarantees {int(worst_mixed)}.',
                 f'停在任一时刻的单一首选招式上最坏每轮输 {abs(worst_pure)} 分，而真正的五五随机策略可保底得 {int(worst_mixed)}。'), {
        'c-qh': {'stroke': PURPLE},
        'c1': {'stroke': PURPLE}, 't1': {'fill': PURPLE},
        'c2': {'o': 1, 'stroke': YELLOW}, 't2a': {'o': 1, 'fill': YELLOW}, 't2b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Even cooperative teammates steer each other into safe payoff 2 instead of 10 (20/20 seeds)
    sc.change(bi(f'In a synthetic team game with shared reward, all {n_safe} runs settled on the safe move worth {r_safe}, not the best {r_best}.',
                 f'在一个合成的合作博弈里，奖励共享，但 {n_safe} 次训练全都停在只得 {r_safe} 分的稳妥动作上，没有去拿最优的 {r_best} 分。'), {
        'c2': {'stroke': DIM}, 't2a': {'fill': RED}, 't2b': {'fill': TEAL},
        'c3': {'o': 1, 'stroke': YELLOW}, 't3a': {'o': 1, 'fill': YELLOW}, 't3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('When other agents also learn, the target keeps moving. In these toy games, each learner on its own neither settled nor teamed up well.',
                 '当其他智能体也在学习，目标就一直在动。在这些小游戏里，各自独立学习既没稳定下来，也没配合好。'), {
        'c3': {'stroke': RED}, 't3a': {'fill': RED}, 't3b': {'fill': RED},
    })

    return sc


dims['moving-target-learners'] = scene_moving_target_learners().write(OUT, 'moving-target-learners')
print(json.dumps(dims))
