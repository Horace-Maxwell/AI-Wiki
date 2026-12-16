import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('centralized-training')
STATE_2A = ns['STATE_2A']
STATE_2B = ns['STATE_2B']
PENALTY = ns['PENALTY']
additive_fit = ns['additive_fit']
monotone_orderings = ns['monotone_orderings']

fit_b = additive_fit(STATE_2B)
val_2a = STATE_2A[0][0]                  # 7
true_bb = STATE_2B[1][1]                 # 8
fit_bb = float(fit_b[1][1])              # 6.5
pen_win = PENALTY[0][0]                  # 10
pen_miss = PENALTY[0][2]                 # -30
assert monotone_orderings(STATE_2B) == (True, True)
assert monotone_orderings(PENALTY) == (False, False)

OUT = R / 'public' / 'anim' / 'centralized-training'
dims = {}


def scene_ctde_value_mixing():
    sc = Scene(bi('Why team training needs more than a sum',
                  '团队价值混合：为何不能只把分数相加'), h=260)

    # Left top: Room A box (always 7)
    sc.rect('rm-a', 20, 22, 166, 42, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('tx-a', 103, 48, bi(f'Room A: always {val_2a}', f'房间 A：固定得 {val_2a}'),
            size=13, color=WHITE, weight=700, o=0)

    # Left bottom: Room B 2x2 table [[0, 1], [1, 8]] (transforms to additive fit [[-1.5, 2.5], [2.5, 6.5]] and back)
    sc.text('hdr-b', 103, 88, bi('Room B joint payoffs', '房间 B 联合得分'), size=13, color=GREY, weight=600, o=0)
    cx0, cy0, cw, ch, gap = 24, 98, 76, 54, 6
    for r in range(2):
        for c in range(2):
            x = cx0 + c * (cw + gap)
            y = cy0 + r * (ch + gap)
            sc.rect(f'b-{r}{c}', x, y, cw, ch, fill='#172136', stroke=DIM, sw=1.6, rx=5, o=0)
            sc.text(f'v-{r}{c}', x + cw / 2, y + ch / 2 + 5, str(STATE_2B[r][c]),
                    size=14, color=WHITE, weight=700, o=0)

    # Right column: 3 architecture cards (x=204..384, w=180)
    rx, rw = 204, 180
    cards = [
        ('c1', 't1', 22, bi(f'Sum fit: {fit_bb} < {val_2a} ✗', f'简单相加：{fit_bb} < {val_2a} ✗')),
        ('c2', 't2', 94, bi(f'Monotonic mix: {true_bb} > {val_2a} ✓', f'单调混合：{true_bb} > {val_2a} ✓')),
        ('c3', 't3', 166, bi(f'Order flip ({pen_miss}): limit !', f'顺序反转({pen_miss})：受限 !')),
    ]
    for cid, tid, yy, label in cards:
        sc.rect(cid, rx, yy, rw, 52, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
        sc.text(tid, rx + rw / 2, yy + 31, label, size=13, color=WHITE, weight=600, o=0)

    # Step 1: Room A always pays 7; Room B pays 8 only when both teammates choose B
    sc.change(bi(f'Teammates act using only local views. Room A always pays {val_2a}, while Room B pays {true_bb} only when both choose B.',
                 f'执行时队友各看各的。房间 A 固定得 {val_2a} 分，房间 B 只有两人同时选 B 才得 {true_bb} 分。'), {
        'rm-a': {'o': 1}, 'tx-a': {'o': 1}, 'hdr-b': {'o': 1},
        'b-00': {'o': 1}, 'v-00': {'o': 0.7},
        'b-01': {'o': 1}, 'v-01': {'o': 0.7},
        'b-10': {'o': 1}, 'v-10': {'o': 0.7},
        'b-11': {'o': 1, 'stroke': YELLOW}, 'v-11': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Additive fit pulls (B, B) down from 8 to 6.5 -> team picks Room A (7) by mistake!
    sc.change(bi(f'Fitting Room B as a simple sum of two scores pulls the top cell from {true_bb} down to {fit_bb}, so the team settles for {val_2a}.',
                 f'若只把两人分数简单相加，最高格会被从 {true_bb} 拉低到 {fit_bb}，导致团队退而选择 {val_2a} 分。'), {
        'v-00': {'text': f'{float(fit_b[0][0]):.1f}'},
        'v-01': {'text': f'{float(fit_b[0][1]):.1f}'},
        'v-10': {'text': f'{float(fit_b[1][0]):.1f}'},
        'b-11': {'stroke': RED}, 'v-11': {'text': f'{fit_bb:.1f}', 'fill': YELLOW},
        'rm-a': {'stroke': YELLOW}, 'tx-a': {'fill': YELLOW},
        'c1': {'o': 1, 'stroke': YELLOW}, 't1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Training-only monotonic mixer restores 0, 1, 1, 8 -> picks Room B (8) with decentralized greedy play
    sc.change(bi(f'A training-only monotonic mixer curves the combination to recover {true_bb}, while each agent still acts alone at test time.',
                 f'仅在训练期使用的单调混合器能还原真实的 {true_bb} 分，测试时每人仍可独立选出最优动作。'), {
        'rm-a': {'stroke': DIM}, 'tx-a': {'fill': GREY},
        'c1': {'stroke': RED}, 't1': {'fill': RED},
        'v-00': {'text': str(STATE_2B[0][0])},
        'v-01': {'text': str(STATE_2B[0][1])},
        'v-10': {'text': str(STATE_2B[1][0])},
        'b-11': {'stroke': YELLOW}, 'v-11': {'text': str(true_bb), 'fill': YELLOW},
        'c2': {'o': 1, 'stroke': YELLOW}, 't2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Representational limit when best action flips order depending on partner's simultaneous move (+10 vs -30)
    sc.change(bi(f'Even monotonic mixing fails in a made-up game where a move pays {pen_win} with one partner choice and {pen_miss} with another—order flips.',
                 f'但在一个虚构游戏里，若同一动作随队友选择一会儿得 {pen_win}、一会儿罚 {abs(pen_miss)}，单调混合也无法精确表达。'), {
        'b-11': {'stroke': TEAL}, 'v-11': {'fill': TEAL},
        'c2': {'stroke': TEAL}, 't2': {'fill': TEAL},
        'c3': {'o': 1, 'stroke': YELLOW}, 't3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Centralized training spends simulator state on critics or mixers during learning, leaving deployed policies independent.',
                 '集中训练把模拟器的全局信息留给训练期的评估或混合模块，部署执行时各策略依然独立。'), {
        'c3': {'stroke': PURPLE}, 't3': {'fill': PURPLE},
    })

    return sc


dims['ctde-value-mixing'] = scene_ctde_value_mixing().write(OUT, 'ctde-value-mixing')
print(json.dumps(dims))
