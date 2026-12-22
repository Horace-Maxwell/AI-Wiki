import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('policy-gradients')
evaluate = ns['evaluate']
trajectories = ns['trajectories']

# Run exact policy-gradient ascent from theta = [0, 0, 0]
lr = 4.0
theta = [0.0, 0.0, 0.0]
snapshots = []
for step in range(26):
    val, grad = evaluate(theta, gamma=0.9)
    probs = [prob for prob, _, _ in trajectories(theta, gamma=0.9)]
    snapshots.append((step, list(theta), float(val), list(grad), probs))
    theta = [t + lr * g for t, g in zip(theta, grad)]

# Pick 5 teaching checkpoints: step 0, 2, 6, 15, 25
picks = [snapshots[0], snapshots[2], snapshots[6], snapshots[15], snapshots[25]]
route_rets = [0.36, 0.00, -0.10, 0.80]
route_names = [
    bi('Left, 0 (+0.36)', '左路 0 (+0.36)'),
    bi('Left, 1 (0.00)', '左路 1 (0.00)'),
    bi('Right, 0 (−0.10)', '右路 0 (−0.10)'),
    bi('Right, 1 (+0.80)', '右路 1 (+0.80)'),
]

OUT = R / 'public' / 'anim' / 'policy-gradients'
dims = {}


def scene_gradient_ascent():
    sc = Scene(bi('Shifting probability toward better routes',
                  '策略梯度如何把概率移向高回报路线'), h=296)

    # Left: 4 horizontal probability bars
    lx = 128
    max_bw = 128
    ys = [52, 92, 132, 172]
    bh = 22

    sc.text('hdr-l', lx + max_bw / 2, 26, bi('Route probability', '各路线概率'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('hdr-r', 336, 26, bi('Expected return', '期望回报'),
            size=13, color=GREY, weight=700, o=0)

    for i in range(4):
        sc.text(f'rn-{i}', lx - 8, ys[i] + 15, route_names[i], size=13, color=WHITE, anchor='end', o=0)
        sc.rect(f'bg-{i}', lx, ys[i], max_bw, bh, fill='#172136', stroke=DIM, sw=1.0, rx=4, o=0)
        sc.rect(f'bar-{i}', lx, ys[i], 2, bh, fill=BLUE, rx=4, o=0)

    # Probability values sit right of the bar tracks, never on a filled bar
    for i in range(4):
        sc.text(f'pv-{i}', lx + max_bw + 8, ys[i] + 15, '0.25', size=13, color=WHITE, anchor='start', weight=700, o=0)

    # Right: vertical Expected Return meter (0 to 0.80)
    mx, my, mw, mh = 314, 52, 44, 142
    sc.rect('m-bg', mx, my, mw, mh, fill='#172136', stroke=DIM, sw=1.2, rx=5, o=0)
    sc.line('m-max', mx - 8, my, mx + mw + 8, my, color=TEAL, sw=1.4, dash='3 3', o=0)
    sc.rect('m-fill', mx, my + mh, mw, 0, fill=TEAL, rx=5, o=0)
    sc.text('m-val', mx + mw / 2, my + mh + 20, '0.27', size=14, color=TEAL, weight=700, o=0)
    sc.text('m-top', mx + mw / 2, my - 8, bi('best 0.80', '最高 0.80'), size=13, color=TEAL, o=0)
    sc.text('st-lbl', 200, 222, bi('Update 0', '第 0 步'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 16, 244, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 244 + 19 + 5,
            bi('Here, updates move chance to better routes',
               '本例中：更新把概率移向更好的路线'),
            size=13, color=YELLOW, weight=700, o=0)

    def frame_for(snap, hl_best=True, final=False):
        step_n, _, val, _, probs = snap
        ch = {}
        for i, p in enumerate(probs):
            col = TEAL if (final and i == 3) else YELLOW if (hl_best and i == 3) else RED if i == 2 else BLUE
            bw_i = max(4, max_bw * p)
            ch[f'bar-{i}'] = {'o': 1, 'width': bw_i, 'fill': col}
            ch[f'pv-{i}'] = {'o': 1, 'text': f'{p:.2f}', 'fill': WHITE}
        fh = max(2, mh * (val / 0.80))
        ch['m-fill'] = {'o': 1, 'y': my + mh - fh, 'height': fh, 'fill': TEAL if final else YELLOW}
        ch['m-val'] = {'o': 1, 'text': f'{val:.2f}', 'fill': TEAL if final else YELLOW}
        ch['st-lbl'] = {'o': 1, 'text': bi(f'Update {step_n}', f'第 {step_n} 步'), 'fill': TEAL if final else YELLOW}
        return ch

    # Step 1: Initial uniform policy
    s1 = {'hdr-l': {'o': 1}, 'hdr-r': {'o': 1}, 'm-bg': {'o': 1}, 'm-max': {'o': 1}, 'm-top': {'o': 1}}
    for i in range(4):
        s1[f'rn-{i}'] = {'o': 1}
        s1[f'bg-{i}'] = {'o': 1}
    s1.update(frame_for(picks[0], hl_best=True))
    # Make all bars yellow on step 1 to highlight uniform start
    for i in range(4):
        s1[f'bar-{i}']['fill'] = YELLOW
    sc.change(bi(f'Made-up game of two choices, so four routes. At first each has chance 0.25 and the average score is {picks[0][2]:.3f}.',
                 f'虚构游戏：连做两次选择，共四条路线。起初每条概率都是 0.25，平均得分 {picks[0][2]:.3f}。'), s1)

    # Step 2: After 2 gradient updates
    s2 = frame_for(picks[1], hl_best=True)
    sc.change(bi(f'Each update nudges the chances toward higher reward. After 2, the best route is at {picks[1][4][3]:.2f}.',
                 f'每次更新都把概率往高回报处推一点。两次之后，最优路线升到 {picks[1][4][3]:.2f}。'), s2)

    # Step 3: After 6 updates
    s3 = frame_for(picks[2], hl_best=True)
    sc.change(bi(f'By update 6, the best route reaches {picks[2][4][3]:.2f} while the losing Right, 0 route shrinks to {picks[2][4][2]:.2f}.',
                 f'到第 6 步，最优路线概率升到 {picks[2][4][3]:.2f}，扣分的右路 0 降到 {picks[2][4][2]:.2f}。'), s3)

    # Step 4: After 15 updates
    s4 = frame_for(picks[3], hl_best=True)
    sc.change(bi(f'By update 15, Right, 1 takes {picks[3][4][3]:.2f} of the probability and expected return climbs to {picks[3][2]:.2f}.',
                 f'到第 15 步，右路 1 占据 {picks[3][4][3]:.2f} 的概率，期望回报升至 {picks[3][2]:.2f}。'), s4)

    # Step 5: After 25 updates + Takeaway
    s5 = frame_for(picks[4], hl_best=False, final=True)
    s5.update({'tbar': {'o': 1}, 'ttxt': {'o': 1}})
    sc.change(bi(f'In this small run, 25 updates push most of the chance onto the best route; the average score reaches {picks[4][2]:.2f}.',
                 f'在这个小例子里，25 次更新把大部分概率推到最优路线，平均得分达到 {picks[4][2]:.2f}。'), s5)

    return sc


dims['gradient-ascent'] = scene_gradient_ascent().write(OUT, 'gradient-ascent')
print(json.dumps(dims))
