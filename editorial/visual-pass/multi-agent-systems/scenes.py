import json, math, random, statistics, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('multi-agent-systems')
EDGES = ns['EDGES']
N = ns['N']
NEIGHBOURS = ns['NEIGHBOURS']
conflicts = ns['conflicts']
total_conflicts = ns['total_conflicts']
best_values = ns['best_values']
dsa = ns['dsa']

n_edges = len(EDGES)
mean_10 = round(statistics.mean(dsa(0.1, s)[0] for s in range(300)), 1)
mean_50 = round(statistics.mean(dsa(0.5, s)[0] for s in range(300)), 1)
mean_90 = round(statistics.mean(dsa(0.9, s)[0] for s in range(300)), 1)


def trace_dsa(p, seed):
    rng = random.Random(seed)
    state = [0] * N
    hist = [state[:]]
    for _ in range(50):
        if total_conflicts(state) == 0:
            break
        new = state[:]
        for i in range(N):
            if conflicts(state, i, state[i]) and rng.random() < p:
                choice = rng.choice(best_values(state, i))
                if choice != state[i]:
                    new[i] = choice
        state = new
        hist.append(state[:])
    return hist


# Find a p=0.5 seed whose round-1 state cuts clashes cleanly and finishes within 5 rounds
seed_pick = next(
    s for s in range(300)
    if 3 <= len(trace_dsa(0.5, s)) <= 6 and 4 <= total_conflicts(trace_dsa(0.5, s)[1]) <= 8
)
hist = trace_dsa(0.5, seed_pick)
st_mid = hist[1]
st_end = hist[-1]
mid_c = total_conflicts(st_mid)
assert total_conflicts(st_end) == 0

OUT = R / 'public' / 'anim' / 'multi-agent-systems'
dims = {}


def scene_petersen_symmetry_breaking():
    sc = Scene(bi('Why agents collide when all move at once',
                  '局部决策的智能体为何怕同时行动'), h=264)

    # Left arena: Petersen graph (outer pentagon 0..4, inner star 5..9)
    cx0, cy0 = 104, 132
    r_out, r_in = 80, 38
    pos = {}
    for i in range(5):
        ang = math.radians(-90 + i * 72)
        pos[i] = (cx0 + r_out * math.cos(ang), cy0 + r_out * math.sin(ang))
        pos[5 + i] = (cx0 + r_in * math.cos(ang), cy0 + r_in * math.sin(ang))

    # Draw 15 edges BEFORE 10 circles
    for idx, (a, b) in enumerate(EDGES):
        sc.line(f'e-{idx}', pos[a][0], pos[a][1], pos[b][0], pos[b][1], stroke=RED, width=2.2, o=0)

    chan_col = {0: BLUE, 1: PURPLE, 2: TEAL}
    for i in range(N):
        sc.circle(f'nd-{i}', pos[i][0], pos[i][1], 8.5, fill=BLUE, stroke='#0f1626', sw=1.5, o=0)

    # Right side top: Live clash status card (x=208..384, w=176)
    rx, rw = 208, 176
    sc.rect('c-box', rx, 20, rw, 42, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('c-txt', rx + rw / 2, 46,
            bi(f'Clashes: {n_edges} / {n_edges} ✗', f'信道冲突：{n_edges} / {n_edges} ✗'),
            size=13, color=YELLOW, weight=700, o=0)

    # Right side bottom: Mean rounds by move probability across 300 seeds
    sc.text('r-hdr', rx, 92, bi('Average rounds to solve:', '平均收敛轮数：'),
            size=13, color=GREY, anchor='start', o=0)
    bx = 278
    scale = 2.6  # 25 rounds -> 65 px
    bars = [
        ('10', 110, '10%', mean_10),
        ('50', 152, '50%', mean_50),
        ('90', 194, '90%', mean_90),
    ]
    for key, yy, plbl, val in bars:
        sc.text(f'bl-{key}', bx - 8, yy + 15, plbl, size=13, color=WHITE, anchor='end', o=0)
        sc.rect(f'bb-{key}', bx, yy, val * scale, 20, fill=YELLOW, rx=3, o=0)
        sc.text(f'bv-{key}', bx + val * scale + 6, yy + 15, f'{val:.1f}',
                size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Step 1: All 10 sensors start on channel 0 -> all 15 edges clash
    s1 = {'c-box': {'o': 1, 'stroke': YELLOW}, 'c-txt': {'o': 1, 'fill': YELLOW}}
    for idx in range(n_edges):
        s1[f'e-{idx}'] = {'o': 1, 'stroke': RED}
    for i in range(N):
        s1[f'nd-{i}'] = {'o': 1, 'fill': BLUE}
    sc.change(bi(f'Toy example: ten sensors each see only 3 neighbors and need distinct channels. Starting on one channel creates {n_edges} clashes.',
                 f'玩具例子：十个传感器各只看到 3 个邻居，需选不同信道。从同一信道出发会产生 {n_edges} 处冲突。'), s1)

    # Step 2: Synchronous greedy (all 10 switch together to channel 1) -> still 15 clashes forever!
    s2 = {'c-box': {'stroke': YELLOW},
          'c-txt': {'fill': YELLOW, 'text': bi(f'All jump: {n_edges} / {n_edges} ✗', f'同时切换：{n_edges} / {n_edges} ✗')}}
    for i in range(N):
        s2[f'nd-{i}'] = {'fill': YELLOW}
    sc.change(bi(f'If every clashing sensor switches at the same moment, all {N} jump to the same new channel—keeping all {n_edges} clashes.',
                 f'若所有冲突节点同时切换，{N} 个节点会齐刷刷跳到同一新信道，{n_edges} 处冲突一个不少。'), s2)

    # Step 3: 50% move probability — round 1 moves only a subset, cutting clashes from 15 to mid_c
    s3 = {'c-box': {'stroke': YELLOW},
          'c-txt': {'fill': YELLOW, 'text': bi(f'Clashes: {mid_c} / {n_edges}', f'信道冲突：{mid_c} / {n_edges}')}}
    for i in range(N):
        moved = st_mid[i] != 0
        s3[f'nd-{i}'] = {'fill': YELLOW if moved else BLUE}
    for idx, (a, b) in enumerate(EDGES):
        s3[f'e-{idx}'] = {'stroke': RED if st_mid[a] == st_mid[b] else DIM}
    sc.change(bi(f'Letting each sensor move with 50% chance breaks the lockstep. In one run, only some switch and clashes fall from {n_edges} to {mid_c}.',
                 f'让每个冲突节点只按 50% 概率行动可打破同步。在一次运行里，只有部分节点先改，冲突从 {n_edges} 降到 {mid_c}。'), s3)

    # Step 4: Converges to 0 clashes (7.1 rounds average at 50%)
    s4 = {'c-box': {'stroke': YELLOW},
          'c-txt': {'fill': YELLOW, 'text': bi(f'Clashes: 0 / {n_edges} ✓', f'信道冲突：0 / {n_edges} ✓')},
          'r-hdr': {'o': 1},
          'bl-50': {'o': 1, 'fill': YELLOW}, 'bb-50': {'o': 1, 'fill': YELLOW}, 'bv-50': {'o': 1, 'fill': YELLOW}}
    for i in range(N):
        s4[f'nd-{i}'] = {'fill': chan_col[st_end[i]]}
    for idx in range(n_edges):
        s4[f'e-{idx}'] = {'stroke': DIM}
    sc.change(bi(f'Within a few more turns all {n_edges} links clear to 0 clashes, averaging {mean_50:.1f} rounds at a 50% move rate.',
                 f'再过几轮，{n_edges} 条连线全部降至 0 冲突；按 50% 概率行动平均仅需 {mean_50:.1f} 轮。'), s4)

    # Step 5: Trade-off with 10% (24.6 rounds) vs 90% (12.2 rounds)
    sc.change(bi(f'Moving only 10% of the time drags out to {mean_10:.1f} rounds, while moving 90% brings collisions back ({mean_90:.1f} rounds).',
                 f'只按 10% 行动会拖慢到 {mean_10:.1f} 轮；按 90% 行动又会重新扎堆碰撞（{mean_90:.1f} 轮）。'), {
        'c-box': {'stroke': TEAL}, 'c-txt': {'fill': TEAL},
        'bl-50': {'fill': WHITE}, 'bb-50': {'fill': TEAL}, 'bv-50': {'fill': TEAL},
        'bl-10': {'o': 1, 'fill': YELLOW}, 'bb-10': {'o': 1, 'fill': YELLOW}, 'bv-10': {'o': 1, 'fill': YELLOW},
        'bl-90': {'o': 1, 'fill': YELLOW}, 'bb-90': {'o': 1, 'fill': YELLOW}, 'bv-90': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi('Without a central view, sensible local moves can still collide; coordination needs a way to break symmetry.',
                 '没有全局视角时，各自合理的局部动作也会撞车；多智能体协调必须打破同步对称。'), {
        'bl-10': {'fill': WHITE}, 'bb-10': {'fill': BLUE}, 'bv-10': {'fill': BLUE},
        'bl-90': {'fill': WHITE}, 'bb-90': {'fill': RED}, 'bv-90': {'fill': RED},
    })

    return sc


dims['petersen-symmetry-breaking'] = scene_petersen_symmetry_breaking().write(OUT, 'petersen-symmetry-breaking')
print(json.dumps(dims))
