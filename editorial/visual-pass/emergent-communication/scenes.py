import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('emergent-communication')
success = ns['success']
mutual_information = ns['mutual_information']
summarize = ns['summarize']

pooling_sender = [[1, 0, 0], [1, 0, 0], [0, 1, 0]]
pooling_receiver = [[0.5, 0.5, 0], [0, 0, 1], [1 / 3, 1 / 3, 1 / 3]]
permuted = [[0, 1, 0], [0, 0, 1], [1, 0, 0]]
permuted_receiver = [[0, 0, 1], [1, 0, 0], [0, 1, 0]]

s33 = summarize(3, 3)
s32 = summarize(3, 2)

pct_rand = round(100 / 3, 1)                                            # 33.3
pct_full = round(100 * success(permuted, permuted_receiver))            # 100
bits_full = round(mutual_information(permuted), 2)                      # 1.58
n_codes = s33['distinct_one_to_one_codes']                              # 6
pct_pool = round(100 * success(pooling_sender, pooling_receiver), 1)    # 66.7
pct_3x2 = round(100 * s32['mean_success'], 1)                           # 65.6

OUT = R / 'public' / 'anim' / 'emergent-communication'
dims = {}


def scene_arbitrary_and_pooled_codes():
    sc = Scene(bi('Invented signal codes can be private or partial',
                  '自发学出的信号：任意约定与混同上限'), h=256)

    # Left bipartite wiring diagram: 3 States (x=48) -> 3 Symbols (x=176)
    xL, xR = 54, 178
    ys = [56, 126, 196]

    sc.text('hL', xL, 24, bi('State', '状态'), size=13, color=GREY, weight=600, o=0)
    sc.text('hR', xR, 24, bi('Symbol', '符号'), size=13, color=GREY, weight=600, o=0)

    # Three sender wires (drawn BEFORE node badges & away from labels!)
    for i in range(3):
        sc.line(f'w-{i}', xL + 18, ys[i], xR - 18, ys[i], stroke=DIM, width=2.4, o=0)

    for i, yy in enumerate(ys):
        sc.rect(f'st-{i}', xL - 18, yy - 14, 36, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=14, o=0)
        sc.text(f'stl-{i}', xL, yy + 5, f'S{i + 1}', size=13, color=WHITE, weight=700, o=0)

        sc.rect(f'sy-{i}', xR - 18, yy - 14, 36, 28, fill='#172136', stroke=PURPLE, sw=1.8, rx=14, o=0)
        sc.text(f'syl-{i}', xR, yy + 5, f'M{i + 1}', size=13, color=WHITE, weight=700, o=0)

    # Right column: 3 status cards (x=218..384, w=166)
    rx, rw = 218, 166
    cards = [
        ('c1', 't1', 34, bi(f'1-to-1 code: {pct_full}% ✓', f'一一对应：{pct_full}% ✓')),
        ('c2', 't2', 104, bi(f'All {n_codes} permutations', f'出现全部 {n_codes} 种置换')),
        ('c3', 't3', 174, bi(f'2 share M1: ≤{pct_pool:.1f}%', f'两态共用M1：≤{pct_pool:.1f}%')),
    ]
    for cid, tid, yy, label in cards:
        sc.rect(cid, rx, yy, rw, 44, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
        sc.text(tid, rx + rw / 2, yy + 27, label, size=13, color=WHITE, weight=600, o=0)

    # Step 1: Before learning — no code, random guessing succeeds 1/3 (33.3%)
    s1 = {'hL': {'o': 1}, 'hR': {'o': 1}}
    for i in range(3):
        s1[f'st-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'stl-{i}'] = {'o': 1}
        s1[f'sy-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'syl-{i}'] = {'o': 1}
        s1[f'w-{i}'] = {'o': 0.35, 'stroke': DIM}
    sc.change(bi(f'A sender sees one of three states and picks one of three meaningless symbols. Before learning, blind guesses get {pct_rand:.1f}% right.',
                 f'发送者看到三种状态之一，发出三个无意义符号之一；学习前盲猜正确率仅为 {pct_rand:.1f}%。'), s1)

    # Step 2: Reinforcement locks in a 1-to-1 code (S1->M2, S2->M3, S3->M1) -> 100% success, 1.58 bits
    map_a = [1, 2, 0]
    s2 = {'c1': {'o': 1, 'stroke': YELLOW}, 't1': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s2[f'st-{i}'] = {'stroke': BLUE}
        s2[f'sy-{i}'] = {'stroke': PURPLE}
        s2[f'w-{i}'] = {'o': 1, 'y2': ys[map_a[i]], 'stroke': YELLOW}
    sc.change(bi(f'Rewarding matched guesses can grow a one-to-one code; a perfect one scores {pct_full}% and carries {bits_full:.2f} bits.',
                 f'只奖励猜对的回合就可能长出一一对应编码；完美编码成功率 {pct_full}%，携带 {bits_full:.2f} 比特。'), s2)

    # Step 3: Different training seed re-wires to a DIFFERENT 1-to-1 permutation (all 6 permutations occur across 30 seeds!)
    map_b = [2, 0, 1]
    s3 = {'c1': {'stroke': TEAL}, 't1': {'fill': TEAL},
          'c2': {'o': 1, 'stroke': YELLOW}, 't2': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s3[f'w-{i}'] = {'y2': ys[map_b[i]], 'stroke': YELLOW}
    sc.change(bi(f'A new run invents a different wiring: across 30 runs all {n_codes} one-to-one codes appear, so each pair speaks a private code.',
                 f'换一个随机种子会长出另一套连线：30 次运行出现了全部 {n_codes} 种置换，每对搭档说的都是私密黑话。'), s3)

    # Step 4: Partial pooling — S1 and S2 both map to M1, leaving M3 unused -> success capped at 66.7%
    map_pool = [0, 0, 1]
    s4 = {'c2': {'stroke': BLUE}, 't2': {'fill': BLUE},
          'c3': {'o': 1, 'stroke': YELLOW}, 't3': {'o': 1, 'fill': YELLOW},
          'sy-2': {'stroke': DIM}, 'syl-2': {'fill': GREY}}
    for i in range(3):
        s4[f'w-{i}'] = {'y2': ys[map_pool[i]], 'stroke': YELLOW if i < 2 else TEAL}
    sc.change(bi(f'Runs can also get stuck sharing one symbol across two states, capping accuracy at {pct_pool:.1f}% ({pct_3x2:.1f}% when only 2 symbols exist).',
                 f'学习也可能卡在两个状态共用同一符号的混同局面，准确率封顶在 {pct_pool:.1f}%（仅 2 个符号时均值 {pct_3x2:.1f}%）。'), s4)

    # Step 5: Takeaway
    sc.change(bi('High team reward proves coordination, not a shared language: check information, symbol use and new partners too.',
                 '高奖励只证明搭档间达成了默契，不等于学会了通用语言；还须检验信息量与换搭档表现。'), {
        'w-0': {'stroke': RED}, 'w-1': {'stroke': RED},
        'c3': {'stroke': RED}, 't3': {'fill': RED},
    })

    return sc


dims['arbitrary-and-pooled-codes'] = scene_arbitrary_and_pooled_codes().write(OUT, 'arbitrary-and-pooled-codes')
print(json.dumps(dims))
