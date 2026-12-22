import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('test-time-compute')
d = ns['demo']()

probs = d['probabilities']                         # [0.8, 0.6, 0.2, 0.05]
allocs = {a['name']: a for a in d['allocations']}
u_cnt, u_val = allocs['uniform']['counts'], allocs['uniform']['expected_correct']
o_cnt, o_val = allocs['known_probabilities']['counts'], allocs['known_probabilities']['expected_correct']
w_cnt, w_val = allocs['reversed_estimates']['counts'], allocs['reversed_estimates']['expected_correct']
p_cnt, p_val = allocs['four_unit_probe']['counts'], allocs['four_unit_probe']['expected_correct']

OUT = R / 'public' / 'anim' / 'test-time-compute'


def scene_budget_allocation_vs_probe_cost():
    sc = Scene(bi('Which question deserves the extra tries?',
                  '多出来的尝试次数该给哪道题？'), h=304)

    # Top: 4 vertical sample-count bars for Q1..Q4 (max 6 samples)
    sc.text('hdr', 200, 22,
            bi('12 tries shared by 4 questions (% = success per try)', '4 道题分 12 次尝试（百分数为单次答对率）'),
            size=13, fill=GREY, weight=700, o=0)

    BASE_Y = 148
    MAX_H = 88.0   # 6 samples -> 88px
    XS = [68, 156, 244, 332]
    BW = 48
    q_lbls = [f'{p*100:g}%' for p in probs]

    sc.line('base', 28, BASE_Y, 372, BASE_Y, stroke=GREY, sw=1.4, o=0)
    for i, cx in enumerate(XS):
        h = MAX_H * (u_cnt[i] / 6.0)
        sc.rect(f'b-{i}', cx - BW / 2, BASE_Y - h, BW, h, fill=BLUE, rx=4, o=0)
        sc.text(f'v-{i}', cx, BASE_Y - h - 7, str(u_cnt[i]), size=13, fill=BLUE, weight=700, o=0)
        sc.text(f'q-{i}', cx, BASE_Y + 18, q_lbls[i], size=13, fill=WHITE, weight=700, o=0)

    # Middle: Expected solved count meter (out of 4.0)
    BX, BAR_W, BY = 126, 186, 188
    sc.text('m-lbl', 18, BY + 16, bi('Avg. solved', '平均解出'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.rect('m-tr', BX, BY, BAR_W, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('m-bar', BX, BY, BAR_W * (u_val / 4.0), 22, fill=TEAL, rx=4, o=0)
    sc.text('m-val', BX + BAR_W + 10, BY + 16, f'{u_val:.2f}',
            size=13, fill=TEAL, anchor='start', weight=700, o=0)

    sc.text('probe', 200, 42, bi('4 of the 12 went into finding out', '12 次中有 4 次花在摸底上'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 246, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 269,
            bi('Here the 20% question earns the most tries',
               '本例中 20% 那道题分到的次数最多'),
            size=13, fill=YELLOW, weight=700, o=0)

    def set_alloc(cnts, val, bar_cols, meter_col):
        u = {
            'm-bar': {'o': 1, 'width': BAR_W * (val / 4.0), 'fill': meter_col},
            'm-val': {'o': 1, 'text': f'{val:.2f}', 'fill': meter_col},
        }
        for i in range(4):
            h = MAX_H * (cnts[i] / 6.0)
            u[f'b-{i}'] = {'o': 1, 'y': BASE_Y - h, 'height': h, 'fill': bar_cols[i]}
            u[f'v-{i}'] = {'o': 1, 'y': BASE_Y - h - 7, 'text': str(cnts[i]), 'fill': bar_cols[i]}
        return u

    # Step 1: Uniform (3, 3, 3, 3) -> 2.56
    s1 = {'hdr': {'o': 1}, 'base': {'o': 1}, 'm-lbl': {'o': 1}, 'm-tr': {'o': 1}}
    for i in range(4):
        s1[f'q-{i}'] = {'o': 1}
    s1.update(set_alloc(u_cnt, u_val, [YELLOW] * 4, YELLOW))
    sc.change(
        bi(f'Made-up example with a perfect answer checker: 3 tries per question solve {u_val:.2f} questions on average.',
           f'虚构例子，并假设验答完全准确：每题试 3 次，平均能解出 {u_val:.2f} 道。'),
        s1,
    )

    # Step 2: Optimal known-probability allocation (2, 3, 6, 1) -> 2.68!
    s2 = set_alloc(o_cnt, o_val, [BLUE, BLUE, YELLOW, PURPLE], YELLOW)
    sc.change(
        bi(f'Knowing the chances, the best split gives the 20% question 6 tries and the hardest just 1: {o_val:.2f}.',
           f'已知答对率时，最好的分法是给 20% 的题 6 次、最难的题 1 次：{o_val:.2f}。'),
        s2,
    )

    # Step 3: Reversed estimates (1, 6, 3, 2) -> drops to 2.38!
    s3 = set_alloc(w_cnt, w_val, [RED, YELLOW, RED, RED], RED)
    sc.change(
        bi(f'Guess the chances backwards and tries go to the wrong questions: {w_val:.2f}, worse than equal shares.',
           f'如果把答对率估反，次数就给错了题：只有 {w_val:.2f}，还不如平均分。'),
        s3,
    )

    # Step 4: Four-unit probe leaves 8 units (2, 2, 3, 1) -> drops to 2.34!
    s4 = set_alloc(p_cnt, p_val, [TEAL, TEAL, YELLOW, TEAL], YELLOW)
    s4['probe'] = {'o': 1}
    sc.change(
        bi(f'If finding out the chances costs 4 tries, only 8 are left for solving: {p_val:.2f}.',
           f'如果摸清难度要花掉 4 次，只剩 8 次用来解题：{p_val:.2f}。'),
        s4,
    )

    # Step 5: Takeaway
    s5 = set_alloc(o_cnt, o_val, [BLUE, BLUE, TEAL, PURPLE], TEAL)
    s5.update({'probe': {'o': 0}, 'take-box': {'o': 1}, 'take-txt': {'o': 1}})
    sc.change(
        bi('In this example, extra tries pay off most on a fairly hard question, and finding that out has a price too.',
           '在这个例子里，多给次数最划算的是偏难的那道题，而摸清难度本身也要付代价。'),
        s5,
    )

    return sc


dims = {'budget-allocation-vs-probe-cost': scene_budget_allocation_vs_probe_cost().write(OUT, 'budget-allocation-vs-probe-cost')}
print(json.dumps(dims))
