import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('dagger')
NB = int(ns['NB'])
T = int(ns['T'])
M = int(ns['M'])
N = int(ns['N'])
rollout = ns['rollout']
fit_table = ns['fit_table']
run_fn = ns['run']

# Run Part 1 (seed 0, 2000 test episodes) for bc, dagger-I, and dagger-0.5
rows_bc = run_fn('bc', 0, 2000, n_val=500)
rows_dg = run_fn('dagger-I', 0, 2000, n_val=500)
rows_dg05 = run_fn('dagger-0.5', 0, 2000, n_val=500)


def collect_seen_sets(method, data_seed=0):
    sets = []
    c_all, l_all = np.zeros(0, dtype=int), np.zeros(0, dtype=int)
    tbl = None
    for i in range(1, N + 1):
        policy = None if (method == 'bc' or i == 1) else tbl
        beta = 0.0
        _, c, l, _ = rollout(policy, M, T, 100 * data_seed + i, beta=beta)
        c_all = np.concatenate([c_all, c])
        l_all = np.concatenate([l_all, l])
        tbl, seen = fit_table(c_all, l_all)
        sets.append(set(int(x) for x in np.where(seen)[0]))
    return sets


bc_sets = collect_seen_sets('bc', 0)
dg_sets = collect_seen_sets('dagger-I', 0)

s_r1 = dg_sets[0]                   # 14 cells
s_bc_extra = bc_sets[-1] - s_r1     # +8 cells -> 22 total
s_dg_r2 = dg_sets[1] - s_r1         # +21 cells -> 35 total
s_dg_r3 = dg_sets[2] - dg_sets[1]   # +4 cells -> 39 total

n_r1_labels = rows_dg[0][2]         # 500
n_r1_cells = rows_dg[0][3]          # 14
j_r1 = rows_dg[0][5]                # 9.209

n_bc8_labels = rows_bc[-1][2]       # 4000
n_bc8_cells = rows_bc[-1][3]        # 22
j_bc8 = rows_bc[-1][5]              # 0.658

n_dg2_cells = rows_dg[1][3]         # 35
j_dg2 = rows_dg[1][5]               # 1.151

n_dg3_cells = rows_dg[2][3]         # 39
j_dg3 = rows_dg[2][5]               # 0.416
j_dg05_3 = rows_dg05[2][5]          # 0.229

OUT = R / 'public' / 'anim' / 'dagger'


def scene_learner_state_aggregation():
    sc = Scene(bi('Labelling where the learner actually drifts',
                  '在学习者真正偏离的地方收集标签'), h=256)

    # Left panel: 20x20 lane state grid showing covered cells
    gx, gy, gw, gh = 22, 42, 156, 148
    cw, ch = gw / NB, gh / NB

    sc.text('grid-hdr', gx + gw / 2, 24,
            bi('Labelled state cells', '已标注的状态格子'),
            size=13, color=GREY, weight=700, o=0)
    sc.rect('grid-bg', gx, gy, gw, gh, fill='#151f33', stroke=DIM, sw=1.2, rx=4, o=0)

    def draw_cells(cset, prefix, color):
        ids = []
        for idx in sorted(cset):
            iy, iv = idx // NB, idx % NB
            cx = gx + iy * cw + 0.5
            cy = gy + (NB - 1 - iv) * ch + 0.5
            cid = f'{prefix}-{idx}'
            sc.rect(cid, cx, cy, cw - 1.0, ch - 1.0, fill=color, rx=1.2, o=0)
            ids.append(cid)
        return ids

    ids_r1 = draw_cells(s_r1, 'r1', BLUE)
    ids_bc = draw_cells(s_bc_extra, 'bc', RED)
    ids_dg2 = draw_cells(s_dg_r2, 'dg2', TEAL)
    ids_dg3 = draw_cells(s_dg_r3, 'dg3', TEAL)

    sc.text('bc-cov', gx + gw / 2, gy + gh + 20,
            bi(f'BC: {n_bc8_cells} cells (✗)', f'行为克隆：{n_bc8_cells} 格 (✗)'),
            size=13, color=RED, weight=700, o=0)
    sc.text('dg-cov', gx + gw / 2, gy + gh + 41,
            bi(f'DAgger: {n_dg3_cells} cells (✓)', f'DAgger：{n_dg3_cells} 格 (✓)'),
            size=13, color=TEAL, weight=700, o=0)

    # Right panel: test crash-steps across rounds 1..8
    ax = Axes(sc, 'ax', x=228, y=42, w=148, h=148,
              xlim=(0.7, 8.3), ylim=(0, 10),
              xticks=[2, 4, 6, 8], yticks=[0, 5, 10],
              xlabel=bi('round', '训练轮次'),
              ylabel=bi('crash steps', '撞车步数'), shown=False)

    iters = [r[0] for r in rows_bc]
    bc_js = [r[5] for r in rows_bc]
    dg_js = [r[5] for r in rows_dg]

    sc.polyline('bc-line', ax.pts(iters, bc_js), stroke=RED, width=2.2, dash='4 3', o=0)
    sc.polyline('dg-line', ax.pts(iters, dg_js), stroke=TEAL, width=2.4, o=0)

    sc.circle('p-r1', ax.X(1), ax.Y(j_r1), 4.6, fill=BLUE, o=0)
    sc.circle('p-bc8', ax.X(8), ax.Y(j_bc8), 4.2, fill=RED, o=0)
    sc.circle('p-dg2', ax.X(2), ax.Y(j_dg2), 4.4, fill=TEAL, o=0)
    sc.circle('p-dg8', ax.X(8), ax.Y(j_dg3), 4.4, fill=TEAL, o=0)

    sc.text('lbl-bc8', ax.X(7.6), ax.Y(j_bc8) - 12,
            bi(f'BC {j_bc8:.2f}', f'克隆 {j_bc8:.2f}'),
            size=13, color=RED, anchor='end', weight=700, o=0)
    sc.text('lbl-dg8', ax.X(7.6), ax.Y(j_dg3) - 29,
            bi(f'DAgger {j_dg3:.2f}', f'纠偏聚合 {j_dg3:.2f}'),
            size=13, color=TEAL, anchor='end', weight=700, o=0)

    # Step 1: Shared round 1 (500 expert labels, 14 cells, 9.21 crash steps)
    s1 = ax.show(1)
    s1.update({
        'grid-hdr': {'o': 1}, 'grid-bg': {'o': 1},
        'p-r1': {'o': 1, 'fill': YELLOW},
    })
    for cid in ids_r1:
        s1[cid] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Made-up lane example, round 1: the expert labels {n_r1_labels} situations in {n_r1_cells} center cells. The learner then crashes for {j_r1:.2f} steps per trip.',
                 f'虚构车道例子，第 1 轮：专家给中心 {n_r1_cells} 个格子里的 {n_r1_labels} 个情形打了标签。学习者每趟仍有 {j_r1:.2f} 步处于撞车状态。'), s1)

    # Step 2: BC adds expert-only runs through round 8 -> 22 cells, plateaus at 0.658
    s2 = {cid: {'fill': BLUE} for cid in ids_r1}
    for cid in ids_bc:
        s2[cid] = {'o': 1, 'fill': YELLOW}
    s2.update({
        'p-r1': {'fill': BLUE},
        'bc-line': {'o': 1, 'stroke': YELLOW},
        'p-bc8': {'o': 1, 'fill': YELLOW},
        'bc-cov': {'o': 1, 'fill': YELLOW},
        'lbl-bc8': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Having the expert drive more only reaches {n_bc8_cells} cells by round {N} ({n_bc8_labels} labels). Crash steps stay at {j_bc8:.3f}.',
                 f'继续只让专家开，到第 {N} 轮（{n_bc8_labels} 个标签）也只覆盖 {n_bc8_cells} 个格子。撞车步数停在 {j_bc8:.3f}。'), s2)

    # Step 3: DAgger round 2 lets learner drive -> reaches 35 cells, 1.151 crash steps
    s3 = {cid: {'o': 0.25, 'fill': RED} for cid in ids_bc}
    for cid in ids_dg2:
        s3[cid] = {'o': 1, 'fill': YELLOW}
    s3.update({
        'bc-line': {'stroke': RED}, 'p-bc8': {'fill': RED},
        'bc-cov': {'fill': RED}, 'lbl-bc8': {'fill': RED},
        'p-dg2': {'o': 1, 'fill': YELLOW},
        'dg-cov': {'o': 1, 'fill': YELLOW,
                   'text': bi(f'DAgger: {n_dg2_cells} cells (✓)', f'DAgger：{n_dg2_cells} 格 (✓)')},
    })
    sc.change(bi(f'In round 2 the learner drives and the expert labels its drifted spots. Coverage grows to {n_dg2_cells} cells; crash steps fall to {j_dg2:.3f}.',
                 f'第 2 轮由学习者开车，专家给它偏离的地方打标签。覆盖增加到 {n_dg2_cells} 格，撞车步数降到 {j_dg2:.3f}。'), s3)

    # Step 4: By round 3..8, DAgger covers 39 cells and cuts crash steps to 0.416 (0.229 with fading beta)
    s4 = {cid: {'fill': TEAL} for cid in ids_dg2}
    for cid in ids_dg3:
        s4[cid] = {'o': 1, 'fill': YELLOW}
    s4.update({
        'p-dg2': {'fill': TEAL},
        'dg-line': {'o': 1, 'stroke': YELLOW},
        'p-dg8': {'o': 1, 'fill': YELLOW},
        'dg-cov': {'fill': YELLOW,
                   'text': bi(f'DAgger: {n_dg3_cells} cells (✓)', f'DAgger：{n_dg3_cells} 格 (✓)')},
        'lbl-dg8': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'By round 3 the labels cover {n_dg3_cells} cells and crash steps drop to {j_dg3:.3f} ({j_dg05_3:.3f} if the expert\'s share fades gradually).',
                 f'到第 3 轮，标签覆盖 {n_dg3_cells} 个格子，撞车步数降到 {j_dg3:.3f}（如果专家的参与逐步减少，则是 {j_dg05_3:.3f}）。'), s4)

    # Step 5: Takeaway
    s5 = {cid: {'fill': TEAL} for cid in ids_dg3}
    s5.update({
        'dg-line': {'stroke': TEAL},
        'p-dg8': {'fill': TEAL},
        'dg-cov': {'fill': TEAL},
        'lbl-dg8': {'fill': TEAL},
    })
    sc.change(bi("In this small run, labelling the learner's own drifts beats the same number of labels from expert-only drives.",
                 '在这个小例子里，给学习者自己的偏离处打标签，比同样数量、只来自专家驾驶的标签更有效。'), s5)

    return sc


dims = {'learner-state-aggregation': scene_learner_state_aggregation().write(OUT, 'learner-state-aggregation')}
print(json.dumps(dims))
