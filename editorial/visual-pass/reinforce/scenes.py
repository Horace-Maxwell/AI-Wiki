import json, sys
sys.path.insert(0, '/Users/horacedong/Desktop/Github/AI-Wiki-interactive/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('reinforce')
bgm = ns['bernoulli_gradient_moments']

p = 0.8
bs = [0.0, 0.2, 0.5, 0.8]
rows = []
for b in bs:
    m = bgm(p, b)
    g0 = (-p) * (-b)         # action 0 (prob 0.2)
    g1 = (1.0 - p) * (1.0 - b)  # action 1 (prob 0.8)
    rows.append((b, g0, g1, m['mean'], m['variance']))

OUT = R / 'public' / 'anim' / 'reinforce'
dims = {}


def scene_baseline_variance():
    sc = Scene(bi('A subtracted number can calm or add noise',
                  '减掉一个数，信号更稳还是更乱'), h=298)

    # Number line [-0.05, 0.72] for the two possible gradient outcomes g(a=0), g(a=1)
    lx, rx, ny = 36, 364, 96
    lo_x, hi_x = -0.05, 0.72
    def X(v):
        return lx + (v - lo_x) / (hi_x - lo_x) * (rx - lx)

    sc.text('b-hdr', 200, 24, bi('Baseline b = 0.0', '基线 b = 0.0'),
            size=14, color=YELLOW, weight=700, o=0)

    sc.line('axis', lx, ny, rx, ny, color=GREY, sw=1.5, o=0)
    for t in (0.0, 0.2, 0.4, 0.6):
        sc.line(f'tk-{int(t*10)}', X(t), ny - 6, X(t), ny + 6, color=GREY, sw=1.4, o=0)
        sc.text(f'tl-{int(t*10)}', X(t), ny + 24, f'{t:.1f}', size=13, color=GREY, o=0)

    # Fixed vertical line at mean = 0.16
    mean_v = rows[0][3]
    sc.line('m-ln', X(mean_v), ny - 26, X(mean_v), ny + 12, color=TEAL, sw=2.0, dash='3 3', o=0)
    sc.text('m-lbl', X(mean_v), ny - 32, bi(f'mean {mean_v:.2f}', f'均值 {mean_v:.2f}'),
            size=13, color=TEAL, weight=700, o=0)

    # Connecting spread bar between g0 and g1
    sc.line('spread', X(rows[0][1]), ny, X(rows[0][2]), ny, color=YELLOW, sw=4.0, o=0)
    sc.circle('dot0', X(rows[0][1]), ny, 6.0, fill=RED, o=0)
    sc.circle('dot1', X(rows[0][2]), ny, 6.0, fill=BLUE, o=0)

    # Two readout cards below (y=144..214)
    sc.rect('c1', 28, 144, 162, 68, fill='#172136', stroke=DIM, sw=1.2, rx=8, o=0)
    sc.text('c1-h', 109, 166, bi('Signal: action 0 / 1', '信号：动作 0 / 1'), size=13, color=GREY, weight=700, o=0)
    sc.text('c1-v', 109, 196, f'{rows[0][1]:.2f} / {rows[0][2]:.2f}',
            size=13, color=WHITE, weight=700, o=0)

    sc.rect('c2', 210, 144, 162, 68, fill='#172136', stroke=DIM, sw=1.2, rx=8, o=0)
    sc.text('c2-h', 291, 166, bi('Variance (spread)', '方差（波动）'), size=13, color=GREY, weight=700, o=0)
    sc.text('c2-v', 291, 196, f'{rows[0][4]:.4f}', size=15, color=YELLOW, weight=700, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 244, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 244 + 19 + 5,
            bi('Same average 0.16, very different spread',
               '平均都是 0.16，波动却大不相同'),
            size=13, color=YELLOW, weight=700, o=0)

    def frame(idx, tag_en, tag_zh, final=False):
        b, g0, g1, mean, var = rows[idx]
        col = RED if (final and idx == 3) else TEAL if idx == 1 else YELLOW
        return {
            'b-hdr': {'o': 1, 'text': bi(tag_en, tag_zh), 'fill': col},
            'spread': {'o': 1, 'x1': X(g0), 'x2': X(g1), 'stroke': col},
            'dot0': {'o': 1, 'cx': X(g0), 'fill': RED if final else YELLOW},
            'dot1': {'o': 1, 'cx': X(g1), 'fill': BLUE},
            'c1-v': {'o': 1, 'text': f'{g0:.2f} / {g1:.2f}', 'fill': WHITE},
            'c2-v': {'o': 1, 'text': f'{var:.4f}', 'fill': col},
        }

    # Step 1: b = 0.0
    s1 = {'axis': {'o': 1}, 'm-ln': {'o': 1}, 'm-lbl': {'o': 1},
          'c1': {'o': 1}, 'c1-h': {'o': 1}, 'c2': {'o': 1}, 'c2-h': {'o': 1}}
    for t in (0, 2, 4, 6):
        s1[f'tk-{t}'] = {'o': 1}
        s1[f'tl-{t}'] = {'o': 1}
    s1.update(frame(0, 'Zero baseline: b = 0.0', '零基线：b = 0.0'))
    sc.change(bi(f'Two actions: one earns a reward and is picked 80% of the time. The learning signal is {rows[0][1]:.2f} or {rows[0][2]:.2f}.',
                 f'两个动作，其中有奖励的那个 80% 的时候被选中。学习信号是 {rows[0][1]:.2f} 或 {rows[0][2]:.2f}。'), s1)

    # Step 2: b = 0.2 -> optimal! Both outcomes meet at 0.16, variance = 0!
    s2 = frame(1, 'Best here: b = 0.2', '本例最优：b = 0.2')
    s2['dot0']['fill'] = YELLOW
    s2['dot1']['fill'] = YELLOW
    sc.change(bi(f'Subtract 0.2 (a baseline) from the reward first: both actions now give {mean_v:.2f}, so the signal never jumps.',
                 f'先从奖励里减去 0.2（叫基线）：两个动作都给出 {mean_v:.2f}，信号不再跳动。'), s2)

    # Step 3: b = 0.5 -> dots cross and spread apart
    sc.change(bi(f'Subtract 0.5 instead: they split to {rows[2][1]:.2f} and {rows[2][2]:.2f}. The average is unchanged, but the spread grows.',
                 f'改减 0.5：两者分开为 {rows[2][1]:.2f} 和 {rows[2][2]:.2f}。平均没变，波动变大。'),
              frame(2, 'Higher baseline: b = 0.5', '更高基线：b = 0.5'))

    # Step 4: b = 0.8 (value baseline!) -> 9x variance of b = 0!
    sc.change(bi(f'Subtract 0.8, the average reward: {rows[3][1]:.2f} or {rows[3][2]:.2f}. The spread is now nine times that of subtracting nothing.',
                 f'减去平均奖励 0.8：变成 {rows[3][1]:.2f} 或 {rows[3][2]:.2f}，方差是什么都不减时的九倍。'),
              frame(3, 'Average reward: b = 0.8', '平均奖励：b = 0.8'))

    # Step 5: Takeaway
    s5 = frame(3, 'b = 0.8: 9× the variance of b = 0', 'b = 0.8：方差是 b = 0 的 9 倍', final=True)
    s5.update({'tbar': {'o': 1}, 'ttxt': {'o': 1}})
    sc.change(bi(f'Here no baseline changes the average signal, yet subtracting the average reward is noisier than subtracting nothing.',
                 f'在这个例子里，基线都不改变平均信号，但减平均奖励反而比什么都不减波动更大。'), s5)

    return sc


dims['baseline-variance'] = scene_baseline_variance().write(OUT, 'baseline-variance')
print(json.dumps(dims))
