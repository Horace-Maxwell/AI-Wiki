import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('rrt')
RECTS = ns['RECTS']
LO, HI = float(ns['LO']), float(ns['HI'])
START, GOAL = ns['START'], ns['GOAL']
GOAL_RADIUS = float(ns['GOAL_RADIUS'])
point_free = ns['point_free']
seg_free = ns['seg_free']
segments_free = ns['segments_free']
steer = ns['steer']
sample = ns['sample']
opt_boundary = float(ns['opt'] - GOAL_RADIUS)   # 21.3162
gamma = float(ns['gamma'])                      # 9.6144

# Replay exact seed=1 RRT & RRT* run from Part 3 to extract actual tree & paths
n_iter = 4000
eta = 1.0
goal_bias = 0.05
rng = np.random.default_rng(1)
cap = n_iter + 1
V = np.empty((cap, 2))
par_rrt = np.empty(cap, dtype=int)
c_rrt = np.empty(cap)
par_star = np.empty(cap, dtype=int)
c_star = np.empty(cap)
children = [[] for _ in range(cap)]
V[0] = START
par_rrt[0] = par_star[0] = -1
c_rrt[0] = c_star[0] = 0.0
n = 1
rewires = 0
snaps = {}

for it in range(1, n_iter + 1):
    x_rand = sample(rng, goal_bias)
    d2 = ((V[:n] - x_rand) ** 2).sum(axis=1)
    i_near = int(np.argmin(d2))
    x_new = steer(V[i_near], x_rand, eta)
    if point_free(x_new) and seg_free(V[i_near], x_new):
        par_rrt[n] = i_near
        c_rrt[n] = c_rrt[i_near] + np.hypot(*(x_new - V[i_near]))
        r = min(gamma * np.sqrt(np.log(n) / n), eta) if n > 1 else eta
        dn = np.sqrt(((V[:n] - x_new) ** 2).sum(axis=1))
        near = np.nonzero(dn <= r)[0]
        if near.size:
            free = segments_free(V[near], np.repeat(x_new[None], near.size, 0))
            near, dnear = near[free], dn[near[free]]
        else:
            dnear = dn[near]
        best, cbest = i_near, c_star[i_near] + dn[i_near]
        if near.size:
            k = int(np.argmin(c_star[near] + dnear))
            if c_star[near[k]] + dnear[k] < cbest:
                best, cbest = int(near[k]), float(c_star[near[k]] + dnear[k])
        V[n] = x_new
        par_star[n], c_star[n] = best, cbest
        children[best].append(n)
        for j, dj in zip(near, dnear):
            if cbest + dj < c_star[j] - 1e-12:
                children[par_star[j]].remove(j)
                par_star[j] = n
                children[n].append(j)
                delta = c_star[j] - (cbest + dj)
                stack = [j]
                while stack:
                    u = stack.pop()
                    c_star[u] -= delta
                    stack.extend(children[u])
                rewires += 1
        n += 1
    if it in (1000, 2000, 4000):
        snaps[it] = (n, par_rrt[:n].copy(), c_rrt[:n].copy(),
                     par_star[:n].copy(), c_star[:n].copy(), rewires)


def trace_chain(par, idx):
    pts = []
    cur = int(idx)
    while cur != -1:
        pts.append(V[cur].copy())
        cur = int(par[cur])
    return np.array(pts[::-1])


def resample_poly(pts, m=32):
    diffs = np.diff(pts, axis=0)
    seglens = np.hypot(diffs[:, 0], diffs[:, 1])
    cum = np.concatenate([[0.0], np.cumsum(seglens)])
    s = np.linspace(0.0, cum[-1], m)
    xs = np.interp(s, cum, pts[:, 0])
    ys = np.interp(s, cum, pts[:, 1])
    return np.column_stack([xs, ys])


n_1k = snaps[1000][0]
# Three frontier branches at iter 1000 to show outward Voronoi exploration
idx_front = [
    int(np.argmax(V[:n_1k, 0] + 0.3 * V[:n_1k, 1])),
    int(np.argmax(V[:n_1k, 1] - 0.3 * V[:n_1k, 0])),
    int(np.argmax(V[:n_1k, 0] - 0.5 * V[:n_1k, 1])),
]
branches_1k = [trace_chain(snaps[1000][1], j) for j in idx_front]

# Best RRT and RRT* goal paths at 2000 and 4000 iterations
n_2k, pr_2k, cr_2k, ps_2k, cs_2k, rw_2k = snaps[2000]
in_g2 = np.nonzero(np.hypot(V[:n_2k, 0] - GOAL[0], V[:n_2k, 1] - GOAL[1]) <= GOAL_RADIUS)[0]
best_rrt_idx = in_g2[int(np.argmin(cr_2k[in_g2]))]
best_s2k_idx = in_g2[int(np.argmin(cs_2k[in_g2]))]
len_rrt = float(cr_2k[best_rrt_idx])       # 33.3145
ratio_rrt = len_rrt / opt_boundary         # 1.563
len_s2k = float(cs_2k[best_s2k_idx])       # 23.7576
ratio_s2k = len_s2k / opt_boundary         # 1.115

n_4k, _, _, ps_4k, cs_4k, rw_4k = snaps[4000]
in_g4 = np.nonzero(np.hypot(V[:n_4k, 0] - GOAL[0], V[:n_4k, 1] - GOAL[1]) <= GOAL_RADIUS)[0]
best_s4k_idx = in_g4[int(np.argmin(cs_4k[in_g4]))]
len_s4k = float(cs_4k[best_s4k_idx])       # 22.3850
ratio_s4k = len_s4k / opt_boundary         # 1.050

path_rrt = trace_chain(pr_2k, best_rrt_idx)
path_s2k = resample_poly(trace_chain(ps_2k, best_s2k_idx), 34)
path_s4k = resample_poly(trace_chain(ps_4k, best_s4k_idx), 34)

# Exact visibility-graph corner-hugging optimal path to goal disc boundary
d_last = np.array([9.0 - 8.0, 1.0 - 6.0])
g_edge = np.array([9.0, 1.0]) - d_last / np.hypot(*d_last) * GOAL_RADIUS
path_opt = np.array([[1.0, 1.0], [2.0, 7.0], [3.0, 7.0],
                     [5.0, 3.0], [6.0, 3.0], [7.0, 6.0], [8.0, 6.0], g_edge])

OUT = R / 'public' / 'anim' / 'rrt'
dims = {}


def scene_rrt_frozen_branch_vs_rrtstar():
    sc = Scene(bi('RRT freezes its first path; RRT* rewires it',
                  'RRT 停在首条路；RRT* 不断改短'), h=332)

    ax = Axes(sc, 'ax', x=84, y=28, w=232, h=170,
              xlim=(0, 10), ylim=(0, 10),
              xticks=[0, 5, 10], yticks=[0, 5, 10],
              xlabel='x', ylabel='y', shown=False, equal=True)

    # Three rectangular S-corridor walls
    for wi, (x0, y0, x1, y1) in enumerate(RECTS):
        rx, ry = ax.X(x0), ax.Y(y1)
        rw, rh = ax.X(x1) - ax.X(x0), ax.Y(y0) - ax.Y(y1)
        sc.rect(f'w-{wi}', rx, ry, rw, rh, fill='#2b3448', stroke=GREY, sw=1.2, o=0)

    # Start dot and goal disc (r = 0.5)
    gr_px = ax.X(GOAL_RADIUS) - ax.X(0)
    sc.circle('g-disc', ax.X(float(GOAL[0])), ax.Y(float(GOAL[1])), gr_px,
              fill='none', stroke=TEAL, sw=1.8, o=0)
    sc.circle('p-st', ax.X(float(START[0])), ax.Y(float(START[1])), 4.5, fill=WHITE, o=0)

    # Frontier branches at iter 1000
    for bi_idx, br in enumerate(branches_1k):
        sc.polyline(f'br-{bi_idx}', ax.pts(br[:, 0], br[:, 1]),
                    stroke=BLUE, width=1.8, o=0)

    # Exact corner-hugging optimum reference
    sc.polyline('p-opt', ax.pts(path_opt[:, 0], path_opt[:, 1]),
                stroke=DIM, width=1.6, dash='3 3', o=0)

    # Basic RRT frozen winning path (33.3145)
    sc.polyline('p-rrt', ax.pts(path_rrt[:, 0], path_rrt[:, 1]),
                stroke=RED, width=2.2, o=0)

    # RRT* rewiring path (morphs from 23.7576 at iter 2000 to 22.3850 at iter 4000)
    sc.polyline('p-star', ax.pts(path_s2k[:, 0], path_s2k[:, 1]),
                stroke=TEAL, width=2.6, o=0)

    # Status readout card below axes (completely separate from maze lines)
    sc.rect('card', 12, 236, 376, 34, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    sc.text('st-txt', 200, 258,
            bi(f'Sample 1000: {n_1k} vertices exploring outward',
               f'第 1000 次采样：{n_1k} 个顶点向走廊空旷处铺开'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 282, 376, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 305,
            bi('RRT finds a path fast; RRT* keeps shortening it',
               'RRT 很快找到路；RRT* 不断改短'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Outward Voronoi growth at 1000 samples (451 vertices)
    s1 = ax.show(1)
    s1.update({
        'w-0': {'o': 1}, 'w-1': {'o': 1}, 'w-2': {'o': 1},
        'g-disc': {'o': 1}, 'p-st': {'o': 1},
        'br-0': {'o': 1, 'stroke': YELLOW},
        'br-1': {'o': 1, 'stroke': YELLOW},
        'br-2': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'st-txt': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this run, a tree grows from random points through an S-shaped corridor: {n_1k} branch points by sample 1000.',
                 f'在这个例子里，树从随机点出发穿过 S 形走廊，到第 1000 次采样已有 {n_1k} 个分叉点。'), s1)

    # Step 2: Basic RRT reaches goal by 2000 samples (length 33.3145, 1.563x) and freezes forever
    sc.change(bi(f'By 2000 samples RRT reaches the goal with length {len_rrt:.4f} ({ratio_rrt:.3f}× optimal); from then on that zig-zag stays the best.',
                 f'到 2000 次采样时 RRT 抵达目标，路径长 {len_rrt:.4f}（最优的 {ratio_rrt:.3f} 倍），此后这条折线一直是它的最佳路径。'), {
        'br-0': {'o': 0.25, 'stroke': BLUE},
        'br-1': {'o': 0.25, 'stroke': BLUE},
        'br-2': {'o': 0.25, 'stroke': BLUE},
        'p-rrt': {'o': 1, 'stroke': YELLOW},
        'st-txt': {'text': bi(f'Basic RRT (frozen): {len_rrt:.4f} ({ratio_rrt:.3f}×) ✗',
                              f'基本 RRT（不再缩短）：{len_rrt:.4f}（{ratio_rrt:.3f}×）✗'),
                   'fill': YELLOW},
    })

    # Step 3: On the exact same 2000 samples, RRT* rewires 1150 times -> 23.7576 (1.115x)
    sc.change(bi(f'On the same 2000 samples, RRT* swaps in cheaper links {rw_2k} times, cutting the length to {len_s2k:.4f} ({ratio_s2k:.3f}×).',
                 f'在同一组 2000 个样本上，RRT* 把连接换成更省的 {rw_2k} 次，把路径缩至 {len_s2k:.4f}（{ratio_s2k:.3f} 倍）。'), {
        'p-rrt': {'stroke': RED, 'o': 0.65},
        'p-star': {'o': 1, 'stroke': YELLOW},
        'st-txt': {'text': bi(f'RRT* at 2000: {len_s2k:.4f} ({ratio_s2k:.3f}×, {rw_2k} rewires)',
                              f'2000 步 RRT*：{len_s2k:.4f}（{ratio_s2k:.3f}×，重连 {rw_2k} 次）'),
                   'fill': YELLOW},
    })

    # Step 4: By 4000 samples (2422 rewires), RRT* tightens to 22.3850 (1.050x vs 21.3162 optimum)
    sc.change(bi(f'By 4000 samples ({rw_4k} rewires), RRT* tightens to {len_s4k:.4f}—just {ratio_s4k:.3f}× the corner-hugging optimum.',
                 f'到 4000 次采样（重连 {rw_4k} 次），RRT* 进一步拉直到 {len_s4k:.4f}，仅比贴角最优路径长 {ratio_s4k:.3f} 倍。'), {
        'p-opt': {'o': 1},
        'p-star': {'points': pts_str(ax.pts(path_s4k[:, 0], path_s4k[:, 1])), 'stroke': YELLOW},
        'st-txt': {'text': bi(f'RRT* at 4000: {len_s4k:.4f} ({ratio_s4k:.3f}× vs opt {opt_boundary:.2f}) ✓',
                              f'4000 步 RRT*：{len_s4k:.4f}（{ratio_s4k:.3f}×，最优 {opt_boundary:.2f}）✓'),
                   'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this run, plain RRT finds a path fast but keeps it; RRT* keeps swapping links, so its path keeps getting shorter.',
                 '在这个例子里，基本 RRT 很快找到路但不再改；RRT* 不断换连接，路径越来越短。'), {
        'p-star': {'stroke': TEAL},
        'st-txt': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['rrt-frozen-branch-vs-rrtstar'] = scene_rrt_frozen_branch_vs_rrtstar().write(
    OUT, 'rrt-frozen-branch-vs-rrtstar'
)
print(json.dumps(dims))
