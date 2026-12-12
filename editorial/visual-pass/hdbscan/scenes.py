import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('hdbscan')
hdbscan_1d = ns['hdbscan_1d']

stops = (0, 1, 2, 10, 12, 14, 30)
ms, mcs = 2, 3
model = hdbscan_1d(stops, ms, mcs)
c0, c1, c2 = model['clusters'][0], model['clusters'][1], model['clusters'][2]
cut_d0, cut_d1 = model['levels'][0][0], model['levels'][1][0]       # 16, 8
c0_out_lam = c0['exits'][-1][1]                                     # 1/16
c0_end_lam = c0['exits'][0][1]                                      # 1/8
c1_birth, c1_exit = c1['birth'], c1['exits'][0][1]                  # 1/8, 1
c2_birth, c2_exit = c2['birth'], c2['exits'][0][1]                  # 1/8, 1/2

g1_en = ', '.join(map(str, stops[:3]))
g1_zh = '、'.join(map(str, stops[:3]))
g2_en = ', '.join(map(str, stops[3:6]))
g2_zh = '、'.join(map(str, stops[3:6]))
g1_rng = f'{stops[0]}–{stops[2]}'
g2_rng = f'{stops[3]}–{stops[5]}'
lbl_str = '(' + ','.join(str(x).replace('-', '−') for x in model['labels']) + ')'

tied_pts = (0, 1, 2, 3)
tied_ms, tied_mcs = 1, 2
tied = hdbscan_1d(tied_pts, tied_ms, tied_mcs)
tied_w = tied['levels'][0][0]                                       # 1
tied_lbl = str(tied['labels'][0]).replace('-', '−')                 # −1

OUT = R / 'public' / 'anim' / 'hdbscan'
dims = {}


def scene_condensed_tree_and_stability():
    sc = Scene(bi('Condensed branches & stability along λ = 1/d',
                  '沿逆距离 λ = 1/d 的凝聚分支与稳定性'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=186, h=144,
              xlim=(0.0, 1.08), ylim=(-0.6, 2.6),
              xticks=[0.0, 0.25, 0.5, 0.75, 1.0], yticks=[],
              xlabel='λ = 1/d', shown=False)

    # Dashed vertical split line at lambda = 1/8
    sc.line('split', ax.X(float(c0_end_lam)), ax.Y(-0.55), ax.X(float(c0_end_lam)), ax.Y(2.55),
            color=GREY, sw=1.3, dash='4 3', o=0)

    # Y labels for the 3 branches
    ylbls = [
        ('yl0', 2.0, bi('root', '根簇'), PURPLE),
        ('yl1', 1.0, bi('br 1', '分支1'), BLUE),
        ('yl2', 0.0, bi('br 2', '分支2'), TEAL),
    ]
    for k, yv, txt, col in ylbls:
        sc.text(k, 42, ax.Y(yv) + 4, txt, size=13, color=col, weight=700, anchor='end', o=0)

    # Horizontal bars for branch lifespans
    bh = 18
    sc.rect('b0a', ax.X(0.0), ax.Y(2.0) - bh / 2, max(4.0, ax.X(float(c0_out_lam)) - ax.X(0.0)), bh,
            fill=PURPLE, fill_opacity=0.78, stroke=PURPLE, sw=1.3, rx=2, o=0)
    sc.rect('b0b', ax.X(float(c0_out_lam)), ax.Y(2.0) - bh / 2 + 2,
            max(4.0, ax.X(float(c0_end_lam)) - ax.X(float(c0_out_lam))), bh - 4,
            fill=PURPLE, fill_opacity=0.58, stroke=PURPLE, sw=1.3, rx=2, o=0)
    sc.rect('b1', ax.X(float(c1_birth)), ax.Y(1.0) - bh / 2,
            ax.X(float(c1_exit)) - ax.X(float(c1_birth)), bh,
            fill=BLUE, fill_opacity=0.78, stroke=BLUE, sw=1.3, rx=2, o=0)
    sc.rect('b2', ax.X(float(c2_birth)), ax.Y(0.0) - bh / 2,
            ax.X(float(c2_exit)) - ax.X(float(c2_birth)), bh,
            fill=TEAL, fill_opacity=0.78, stroke=TEAL, sw=1.3, rx=2, o=0)

    # Right summary card
    sc.rect('card', 244, 52, 146, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 69, f'ms={ms}, mcs={mcs}', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 92, bi(f'root: S = {c0["stability"]}', f'根簇: S = {c0["stability"]}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 317, 115, bi(f'br 1: S = {c1["stability"]}', f'分支 1: S = {c1["stability"]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 317, 138, bi(f'br 2: S = {c2["stability"]}', f'分支 2: S = {c2["stability"]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 317, 161, bi(f'total: {model["score"]}', f'总分: {model["score"]}'), size=13, color=YELLOW, weight=700, o=0)
    sc.text('r5', 317, 184, lbl_str, size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Selected branches span different scales; no single cut',
               '选中分支可跨越不同尺度，无需单一全局切割阈值'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Root loses stop 30 at d=16 (lam=1/16) and splits at d=8 (lam=1/8)
    s1 = ax.show(1)
    s1.update({
        'split': {'o': 1, 'stroke': YELLOW},
        'yl0': {'o': 1}, 'yl1': {'o': 1}, 'yl2': {'o': 1},
        'b0a': {'o': 1, 'stroke': YELLOW}, 'b0b': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'At d = {cut_d0} (λ = {c0_out_lam}), stop {stops[-1]} falls out; the remaining six hold root identity until d = {cut_d1} (λ = {c0_end_lam}), giving root stability {c0["stability"]}.',
                 f'在 d = {cut_d0}（λ = {c0_out_lam}）处位置 {stops[-1]} 脱落，其余六点延续根簇至 d = {cut_d1}（λ = {c0_end_lam}），根稳定性为 {c0["stability"]}。'), s1)

    # Step 2: Branch 1 (rows 0,1,2) born at 1/8, exits at 1 -> stability 21/8
    sc.change(bi(f'Branch 1 (stops {g1_en}) is born at λ = {c1_birth} and persists to λ = {c1_exit}, scoring stability {c1["stability"]}.',
                 f'分支 1（位置 {g1_zh}）在 λ = {c1_birth} 出生并持续至 λ = {c1_exit}，稳定性为 {c1["stability"]}。'), {
        'split': {'stroke': GREY}, 'b0a': {'stroke': PURPLE}, 'b0b': {'stroke': PURPLE}, 'r1': {'fill': PURPLE},
        'b1': {'o': 1, 'stroke': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Branch 2 (rows 3,4,5) born at 1/8, exits at 1/2 -> stability 9/8
    sc.change(bi(f'Branch 2 (stops {g2_en}) is also born at λ = {c2_birth} but exits earlier at λ = {c2_exit}, scoring stability {c2["stability"]}.',
                 f'分支 2（位置 {g2_zh}）同在 λ = {c2_birth} 出生，在 λ = {c2_exit} 离开，稳定性为 {c2["stability"]}。'), {
        'b1': {'stroke': BLUE}, 'r2': {'fill': BLUE},
        'b2': {'o': 1, 'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Selected branches (1, 2), total 15/4, labels, and takeaway
    sc.change(bi(f'EOM selects branches {model["selected"]} (total {model["score"]}, labels {model["labels"]}); stability is persistence, not a probability.',
                 f'EOM 选中分支 {model["selected"]}（总分 {model["score"]}，标签 {model["labels"]}）；稳定性是持久度而非概率。'), {
        'r3': {'fill': TEAL},
        'b1': {'stroke': YELLOW}, 'b2': {'stroke': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_core_distances_and_tied_chain():
    sc = Scene(bi(f'Core distances (ms={ms}) & tied-edge chain',
                  f'核心距离（ms={ms}）与并列边权四点链'), h=338)

    ax = Axes(sc, 'ax', x=48, y=50, w=186, h=134,
              xlim=(-0.6, 6.6), ylim=(0.0, 18.0),
              xticks=[], yticks=[0, 4, 8, 12, 16],
              ylabel=bi('core dist', '核心距离'), shown=False)

    y0 = ax.Y(0.0)
    bw = 16
    bar_cols = [BLUE, BLUE, BLUE, TEAL, TEAL, TEAL, RED]
    for i, (pos, cv, col) in enumerate(zip(stops, model['core'], bar_cols)):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y0 + 18, str(pos), size=13, color=GREY, weight=700, o=0)
        yt = ax.Y(float(cv))
        bh = max(4.0, y0 - yt)
        sc.rect(f'b-{i}', cx - bw / 2, y0 - bh, bw, bh,
                fill=col, fill_opacity=0.78, stroke=col, sw=1.3, rx=2, o=0)

    # Separate strip below axes for equally spaced tied chain (0, 1, 2, 3)
    sc.rect('strip', 20, 214, 366, 46, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    ch_xs = [48 + k * 42 for k in range(len(tied_pts))]
    ch_y = 246
    for k in range(len(tied_pts) - 1):
        sc.line(f'che-{k}', ch_xs[k] + 5, ch_y, ch_xs[k + 1] - 5, ch_y,
                color=PURPLE, sw=1.8, dash='3 2', o=0)
    for k, pt in enumerate(tied_pts):
        sc.circle(f'chp-{k}', ch_xs[k], ch_y, 4.5, fill=PURPLE, stroke=BG, sw=1.0, o=0)
        sc.text(f'chl-{k}', ch_xs[k], ch_y - 11, str(pt), size=13, color=PURPLE, weight=700, o=0)
    sc.text('cht', 292, 242,
            bi(f'tied w={tied_w} cut', f'并列 w={tied_w} 同切'),
            size=13, color=PURPLE, weight=700, o=0)

    # Right summary card
    sc.rect('card', 244, 50, 146, 134, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 68, bi(f'self-incl ms={ms}', f'计入自身 ms={ms}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 92, bi(f'{g1_rng}: core = {model["core"][0]}', f'{g1_rng}: 核心 {model["core"][0]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 317, 116, bi(f'{g2_rng}: core = {model["core"][3]}', f'{g2_rng}: 核心 {model["core"][3]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 317, 140, bi(f'stop {stops[6]}: core = {model["core"][6]}', f'位置 {stops[6]}: 核心 {model["core"][6]}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 317, 164, bi(f'tied w={tied_w} → all {tied_lbl}', f'并列 w={tied_w} → 全 {tied_lbl}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 270, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 270 + 19 + 5,
            bi('Mutual reachability raises sparse links; ties cut together',
               '互达距离抬高稀疏边权；并列边须同时切分'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Dense stops and sparser stops
    s1 = ax.show(1)
    for i in range(len(stops)):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    for i in range(6):
        s1[f'b-{i}'] = {'o': 1, 'stroke': YELLOW}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'With self-inclusive min_samples = {ms}, stops ({g1_en}) have core distance {model["core"][0]} and stops ({g2_en}) have core distance {model["core"][3]}.',
                 f'计入自身的 min_samples = {ms} 时，位置 ({g1_en}) 核心距离为 {model["core"][0]}，({g2_en}) 核心距离为 {model["core"][3]}。'), s1)

    # Step 2: Isolated stop 30 has core distance 16
    sc.change(bi(f'Isolated stop {stops[6]} has core distance {model["core"][6]}, raising every mutual-reachability edge touching it to at least {model["core"][6]}.',
                 f'孤立位置 {stops[6]} 的核心距离为 {model["core"][6]}，使与其相连的每条互达边权都不低于 {model["core"][6]}。'), {
        'b-0': {'stroke': BLUE}, 'b-1': {'stroke': BLUE}, 'b-2': {'stroke': BLUE},
        'b-3': {'stroke': TEAL}, 'b-4': {'stroke': TEAL}, 'b-5': {'stroke': TEAL},
        'r1': {'fill': BLUE}, 'r2': {'fill': TEAL},
        'b-6': {'o': 1, 'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Equally spaced tied chain (0,1,2,3) -> all -1
    s3 = {
        'b-6': {'stroke': RED}, 'r3': {'fill': RED},
        'r4': {'o': 1, 'fill': YELLOW},
        'strip': {'o': 1},
        'cht': {'o': 1, 'fill': YELLOW},
    }
    for k in range(len(tied_pts) - 1):
        s3[f'che-{k}'] = {'o': 1, 'stroke': YELLOW}
    for k in range(len(tied_pts)):
        s3[f'chp-{k}'] = {'o': 1, 'fill': YELLOW}
        s3[f'chl-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'On the equally spaced chain {tied_pts} (ms={tied_ms}, mcs={tied_mcs}), all three MST edges tie at {tied_w} and are removed together, yielding {tied["labels"]}.',
                 f'等间距链 {tied_pts}（ms={tied_ms}, mcs={tied_mcs}）三条 MST 边全为 {tied_w}，同时删除后得全噪声 {tied["labels"]}。'), s3)

    # Step 4: Takeaway
    s4 = {
        'r4': {'fill': PURPLE},
        'cht': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    }
    for k in range(len(tied_pts) - 1):
        s4[f'che-{k}'] = {'stroke': PURPLE}
    for k in range(len(tied_pts)):
        s4[f'chp-{k}'] = {'fill': PURPLE}
        s4[f'chl-{k}'] = {'fill': PURPLE}
    sc.change(bi('A point with a large core distance cannot form a link cheaper than it; cutting equal MST weights together prevents order-dependent artificial branches.',
                 '核心距离大的点无法形成比该距离更便宜的连接；同时切分并列边权可避免依赖边序的伪分支。'), s4)

    return sc


for name, fn in [('condensed-tree-and-stability', scene_condensed_tree_and_stability),
                 ('core-distances-and-tied-chain', scene_core_distances_and_tied_chain)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
