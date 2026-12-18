import json, random, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('contextual-bandits')
info = ns['demo']()
LinUCB = ns['LinUCB']
Bernoulli = ns['Bernoulli']
feat_fn = ns['features']


def snapshot_linucb(steps, seed=0):
    means = [[0.8, 0.3], [0.2, 0.9]]
    contexts = random.Random(seed + 700001)
    envs = [Bernoulli(row, seed + 1009 * c) for c, row in enumerate(means)]
    learner = LinUCB(2, 2)
    for _ in range(steps):
        c = contexts.randrange(2)
        x = feat_fn(c)
        a = learner.select(x)
        learner.observe(a, x, envs[c].pull(a))
    preds = [learner.scores(feat_fn(c), explore=False) for c in range(2)]
    ucbs = [learner.scores(feat_fn(c), explore=True) for c in range(2)]
    bonuses = [[ucbs[c][a] - preds[c][a] for a in range(2)] for c in range(2)]
    return preds, bonuses


p0, b0 = snapshot_linucb(0)
p20, b20 = snapshot_linucb(20)
p2k, b2k = snapshot_linucb(2000)

v_single = float(info['best_context_free_value'])   # 0.60
v_ctx = float(info['context_oracle_value'])         # 0.85

OUT = R / 'public' / 'anim' / 'contextual-bandits'
dims = {}


def scene_context_exploration():
    sc = Scene(bi("How bonuses find each situation's best action",
                  '探索奖励如何帮不同情境找到最佳动作'), h=298)

    bon_init = b0[0][0]
    u20 = [[p20[c][a] + b20[c][a] for a in range(2)] for c in range(2)]
    m0_a0, m1_a1 = p2k[0][0], p2k[1][1]
    m0_a1, m1_a0 = p2k[0][1], p2k[1][0]
    n_early, n_full = 20, int(info['horizon'])
    vs, vc = v_single, v_ctx

    # Top round banner
    sc.rect('rbg', 52, 10, 296, 26, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('rtx', 200, 28,
            bi('Round 0: estimated mean + bonus', '第 0 轮：均值估计 + 探索奖励'),
            size=13, fill=WHITE, weight=700, o=0)

    # Two context panels: Context 0 (x=20..188), Context 1 (x=212..380)
    sc.text('ch-0', 104, 54, bi('Situation 0', '情境 0'), size=13, fill=GREY, weight=700, o=0)
    sc.text('ch-1', 296, 54, bi('Situation 1', '情境 1'), size=13, fill=GREY, weight=700, o=0)

    yb, h_scale, bw = 202, 108.0, 36  # 1.25 * 108 = 135 px (top ~67)
    sc.line('base-0', 28, yb, 180, yb, stroke=GREY, width=1.5, o=0)
    sc.line('base-1', 220, yb, 372, yb, stroke=GREY, width=1.5, o=0)

    xs = [[72, 136], [264, 328]]
    for c in range(2):
        for a in range(2):
            cx = xs[c][a]
            hm = max(2.0, p0[c][a] * h_scale)
            hb = max(1.0, b0[c][a] * h_scale)
            # Mean bar on bottom, bonus bar stacked on top
            sc.rect(f'm-{c}{a}', cx - bw / 2, yb - hm, bw, hm, fill=BLUE, rx=3, o=0)
            sc.rect(f'b-{c}{a}', cx - bw / 2, yb - hm - hb, bw, hb,
                    fill=PURPLE, stroke=WHITE, sw=1.0, rx=3, o=0)
            tot = p0[c][a] + b0[c][a]
            sc.text(f'v-{c}{a}', cx, yb - hm - hb - 7, f'{tot:.2f}',
                    size=13, fill=PURPLE, weight=700, o=0)
            sc.text(f'l-{c}{a}', cx, yb + 19,
                    bi(f'act {a}', f'动作 {a}'), size=13, fill=WHITE, o=0)

    # Bottom comparison strip (y = 236..288): single fixed action (0.60) vs by-situation (0.85)
    bx0, b_max = 152, 170.0
    sc.text('cmp-l0', 18, 254, bi('one button', '单一按钮'), size=13, fill=GREY, anchor='start', weight=600, o=0)
    sc.rect('cmp-b0', bx0, 240, vs * b_max, 18, fill=BLUE, rx=3, o=0)
    sc.text('cmp-v0', bx0 + vs * b_max + 8, 254, f'{vs:.2f}', size=13, fill=BLUE, anchor='start', weight=700, o=0)

    sc.text('cmp-l1', 18, 280, bi('by situation', '按情境选'), size=13, fill=WHITE, anchor='start', weight=600, o=0)
    sc.rect('cmp-b1', bx0, 266, vc * b_max, 18, fill=TEAL, rx=3, o=0)
    sc.text('cmp-v1', bx0 + vc * b_max + 8, 280, f'{vc:.2f} ✓', size=13, fill=TEAL, anchor='start', weight=700, o=0)

    # Step 1: Round 0 — 0 mean + 1.00 bonus everywhere
    s1 = {'rbg': {'o': 1}, 'rtx': {'o': 1},
          'ch-0': {'o': 1}, 'ch-1': {'o': 1},
          'base-0': {'o': 1}, 'base-1': {'o': 1}}
    for c in range(2):
        for a in range(2):
            s1[f'm-{c}{a}'] = {'o': 1}
            s1[f'b-{c}{a}'] = {'o': 1, 'fill': YELLOW}
            s1[f'v-{c}{a}'] = {'o': 1, 'fill': YELLOW}
            s1[f'l-{c}{a}'] = {'o': 1}
    sc.change(bi(f'In this made-up experiment, round 0 starts every action at 0 estimated reward plus a {bon_init:.2f} uncertainty bonus.',
                 f'在这个虚构实验里，第 0 轮每个动作的奖励估计都从 0 起步，顶部叠着 {bon_init:.2f} 的不确定性探索奖励。'), s1)

    # Step 2: Round 20 — bonuses shrink as pulls accumulate
    s2 = {
        'rbg': {'stroke': YELLOW},
        'rtx': {'text': bi(f'After {n_early} rounds: bonuses shrink', f'第 {n_early} 轮：探索奖励随尝试收缩'), 'fill': YELLOW},
    }
    for c in range(2):
        for a in range(2):
            hm = max(2.0, p20[c][a] * h_scale)
            hb = max(2.0, b20[c][a] * h_scale)
            s2[f'm-{c}{a}'] = {'y': yb - hm, 'height': hm, 'fill': BLUE}
            s2[f'b-{c}{a}'] = {'y': yb - hm - hb, 'height': hb, 'fill': YELLOW}
            s2[f'v-{c}{a}'] = {'y': yb - hm - hb - 7, 'text': f'{u20[c][a]:.2f}', 'fill': YELLOW}
    sc.change(bi(f'Over {n_early} rounds, each trial updates only the chosen action: solid reward estimates rise while yellow bonuses shrink.',
                 f'经过 {n_early} 轮尝试，每次只更新被选中的动作：下方的奖励估计升高，顶部的黄色探索奖励收缩。'), s2)

    # Step 3: Round 2000 — opposite winners (action 0 in context 0, action 1 in context 1)
    s3 = {
        'rbg': {'stroke': DIM},
        'rtx': {'text': bi(f'After {n_full} rounds: opposite winners', f'第 {n_full} 轮：两情境选出相反动作'), 'fill': WHITE},
    }
    winners = {(0, 0), (1, 1)}
    for c in range(2):
        for a in range(2):
            hm = max(2.0, p2k[c][a] * h_scale)
            hb = max(2.0, b2k[c][a] * h_scale)
            win = (c, a) in winners
            s3[f'm-{c}{a}'] = {'y': yb - hm, 'height': hm, 'fill': YELLOW if win else BLUE}
            s3[f'b-{c}{a}'] = {'y': yb - hm - hb, 'height': hb, 'fill': PURPLE}
            lbl = f'{p2k[c][a]:.2f} ✓' if win else f'{p2k[c][a]:.2f}'
            s3[f'v-{c}{a}'] = {'y': yb - hm - hb - 7, 'text': lbl, 'fill': YELLOW if win else GREY}
    sc.change(bi(f'By {n_full} rounds, bonuses are tiny: the first situation picks its first action ({m0_a0:.2f}), and the second picks its second ({m1_a1:.2f}).',
                 f'到 {n_full} 轮时，探索项已很小：前一种情境锁定首个动作（{m0_a0:.2f}），后一种情境锁定第二个动作（{m1_a1:.2f}）。'), s3)

    # Step 4: Context policy 0.85 beats best fixed button 0.60
    sc.change(bi(f'Always pressing the best single button averages {vs:.2f}, whereas switching actions by situation reaches {vc:.2f}.',
                 f'始终按最好的单一按钮平均只得 {vs:.2f}，而按情境切换动作能达到 {vc:.2f}。'), {
        'm-00': {'fill': TEAL}, 'v-00': {'fill': TEAL},
        'm-11': {'fill': TEAL}, 'v-11': {'fill': TEAL},
        'cmp-l0': {'o': 1}, 'cmp-b0': {'o': 1}, 'cmp-v0': {'o': 1},
        'cmp-l1': {'o': 1, 'fill': YELLOW},
        'cmp-b1': {'o': 1, 'fill': YELLOW},
        'cmp-v1': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'In this small run, shrinking exploration bonuses uncover each situation\'s best move, lifting average reward from {vs:.2f} to {vc:.2f}.',
                 f'在这个小例子里，逐渐收缩的探索奖励帮每种情境找到最佳动作，把平均回报从 {vs:.2f} 提升到 {vc:.2f}。'), {
        'cmp-l1': {'fill': WHITE},
        'cmp-b1': {'fill': TEAL},
        'cmp-v1': {'fill': TEAL},
    })

    return sc


dims['context-exploration'] = scene_context_exploration().write(OUT, 'context-exploration')
print(json.dumps(dims))
