import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('thompson-sampling')
d = ns['demo']()

p0_exact = d['posterior_example']['exact_probability_arm0']     # 2/3
p0_samp = d['posterior_example']['sampled_probability_arm0']    # ~0.6635
reg_ts = d['comparisons']['sample']['mean']                     # 11.81
reg_gr = d['comparisons']['mean']['mean']                       # 54.1933

# Two illustrative sample pairs from Beta(2,1) and Beta(1,1)
draw1_a0, draw1_a1 = 0.78, 0.42
draw2_a0, draw2_a1 = 0.35, 0.81

OUT = R / 'public' / 'anim' / 'thompson-sampling'


def scene_sample_beliefs_vs_greedy_mean():
    sc = Scene(bi('Why a barely tried button still gets a turn',
                  '没怎么试过的按钮为何还有机会'), h=304)

    # Top: Axes for Beta(2,1) (blue: 2x) and Beta(1,1) (teal: 1) over [0, 1]
    ax = Axes(sc, 'ax', x=44, y=22, w=332, h=110,
              xlim=(-0.03, 1), ylim=(0, 2.2),
              xticks=[0.0, 0.5, 1.0], yticks=[0, 1, 2],
              xlabel=bi('chance that a press pays', '按一次中奖的概率'),
              ylabel=bi('how believable', '可信程度'), shown=False)

    xs = [i / 20.0 for i in range(21)]
    sc.polyline('c-b21', ax.pts(xs, [2.0 * x for x in xs]), stroke=BLUE, sw=2.4, o=0)
    sc.polyline('c-b11', ax.pts(xs, [1.0 for _ in xs]), stroke=TEAL, sw=2.2, dash='4 3', o=0)

    sc.text('k0', 58, 38, bi('button 1: 1 win', '按钮 1：赢过 1 次'),
            size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.text('k1', 58, 56, bi('button 2: untried', '按钮 2：还没试过'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)

    # Live sample pins on the x-axis (move between Draw 1 and Draw 2!)
    sc.line('p0-l', ax.X(2 / 3), ax.Y(0), ax.X(2 / 3), ax.Y(2 * 2 / 3), stroke=BLUE, sw=2.0, o=0)
    sc.circle('p0-d', ax.X(2 / 3), ax.Y(0), 5, fill=BLUE, o=0)

    sc.line('p1-l', ax.X(0.5), ax.Y(0), ax.X(0.5), ax.Y(1.0), stroke=TEAL, sw=2.0, o=0)
    sc.circle('p1-d', ax.X(0.5), ax.Y(0), 5, fill=TEAL, o=0)

    # Bottom: 800-round regret comparison bars (Thompson 11.8 vs Greedy 54.2)
    BX, BW = 136, 178
    MAX_R = 60.0
    sc.text('r-hdr', 200, 185, bi('Average reward lost (lower is better)', '平均少拿的奖励（越少越好）'),
            size=13, fill=GREY, o=0)
    sc.text('r0-l', 18, 206, bi('Thompson', '汤普森采样'), size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.rect('r0-t', BX, 192, BW, 20, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('r0-b', BX, 192, BW * (reg_ts / MAX_R), 20, fill=TEAL, rx=4, o=0)
    sc.text('r0-v', BX + BW + 10, 207, f'{reg_ts:.1f}', size=13, fill=TEAL, anchor='start', weight=700, o=0)

    sc.text('r1-l', 18, 231, bi('Greedy', '贪心规则'), size=13, fill=RED, anchor='start', weight=700, o=0)
    sc.rect('r1-t', BX, 217, BW, 20, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('r1-b', BX, 217, BW * (reg_gr / MAX_R), 20, fill=RED, rx=4, o=0)
    sc.text('r1-v', BX + BW + 10, 232, f'{reg_gr:.1f}', size=13, fill=RED, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 248, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 271,
            bi('Draws choose; only real rewards teach',
               '抽样负责挑选，只有真实结果才改看法'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Beta(2,1) mean 0.67 vs Beta(1,1) mean 0.50 -> mean-greedy always picks Arm 0
    s1 = ax.show(1)
    s1.update({
        'c-b21': {'o': 1}, 'c-b11': {'o': 1}, 'k0': {'o': 1}, 'k1': {'o': 1},
        'p0-l': {'o': 1, 'stroke': YELLOW}, 'p0-d': {'o': 1, 'fill': YELLOW},
        'p1-l': {'o': 1}, 'p1-d': {'o': 1},
    })
    sc.change(
        bi('Button 1 paid once, so its average guess is 0.67, against 0.50. A greedy rule now keeps picking button 1.',
           '按钮 1 中过一次，平均估计 0.67，另一个是 0.50。贪心规则于是一直选按钮 1。'),
        s1,
    )

    # Step 2: Thompson draw 1 (0.78 vs 0.42) -> Arm 0 wins
    sc.change(
        bi(f'Thompson sampling draws one believable chance for each. Say {draw1_a0:.2f} and {draw1_a1:.2f}: button 1 is picked.',
           f'汤普森采样给每个按钮各抽一个可能的中奖率，比如 {draw1_a0:.2f} 和 {draw1_a1:.2f}：选按钮 1。'),
        {
            'p0-l': {'x1': ax.X(draw1_a0), 'x2': ax.X(draw1_a0), 'y2': ax.Y(2 * draw1_a0), 'stroke': YELLOW},
            'p0-d': {'cx': ax.X(draw1_a0), 'fill': YELLOW},
            'p1-l': {'x1': ax.X(draw1_a1), 'x2': ax.X(draw1_a1), 'y2': ax.Y(1.0), 'stroke': TEAL},
            'p1-d': {'cx': ax.X(draw1_a1), 'fill': TEAL},
        },
    )

    # Step 3: Thompson draw 2 (0.35 vs 0.81) -> Arm 1 wins! Overall arm 0 wins 2/3, arm 1 wins 1/3
    sc.change(
        bi(f'Another draw might give {draw2_a0:.2f} and {draw2_a1:.2f}, so button 2 gets a turn. Here that happens a third of the time.',
           f'另一次可能抽到 {draw2_a0:.2f} 和 {draw2_a1:.2f}，按钮 2 就有机会了。这种情况占三分之一。'),
        {
            'p0-l': {'x1': ax.X(draw2_a0), 'x2': ax.X(draw2_a0), 'y2': ax.Y(2 * draw2_a0), 'stroke': BLUE},
            'p0-d': {'cx': ax.X(draw2_a0), 'fill': BLUE},
            'p1-l': {'x1': ax.X(draw2_a1), 'x2': ax.X(draw2_a1), 'y2': ax.Y(1.0), 'stroke': YELLOW},
            'p1-d': {'cx': ax.X(draw2_a1), 'fill': YELLOW},
        },
    )

    # Step 4: 800-round regret comparison (11.8 vs 54.2 across 30 seeds)
    sc.change(
        bi(f'In a test with 3 buttons and 800 rounds, this lost {reg_ts:.1f} reward on average; the greedy rule lost {reg_gr:.1f}.',
           f'在 3 个按钮、800 轮的模拟里，它平均少拿 {reg_ts:.1f}，贪心规则少拿 {reg_gr:.1f}。'),
        {
            'p1-l': {'stroke': TEAL}, 'p1-d': {'fill': TEAL},
            'r-hdr': {'o': 1}, 'r0-l': {'o': 1}, 'r0-t': {'o': 1}, 'r0-b': {'o': 1, 'fill': YELLOW}, 'r0-v': {'o': 1, 'fill': YELLOW},
            'r1-l': {'o': 1}, 'r1-t': {'o': 1}, 'r1-b': {'o': 1, 'fill': RED}, 'r1-v': {'o': 1, 'fill': RED},
        },
    )

    # Step 5: Takeaway
    sc.change(
        bi('Random draws let doubtful buttons be tried. The beliefs change only when a real reward comes back.',
           '随机抽样让还拿不准的按钮也能被试到；只有真实结果回来，看法才改变。'),
        {
            'r0-b': {'fill': TEAL}, 'r0-v': {'fill': TEAL},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'sample-beliefs-vs-greedy-mean': scene_sample_beliefs_vs_greedy_mean().write(OUT, 'sample-beliefs-vs-greedy-mean')}
print(json.dumps(dims))
