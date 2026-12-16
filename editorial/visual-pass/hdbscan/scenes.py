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
    sc = Scene(bi('Choosing branches across scale levels',
                  '跨不同紧密尺度挑选持久分支'), h=308)

    ax = Axes(sc, 'ax', x=54, y=54, w=178, h=144,
              xlim=(0.0, 1.08), ylim=(-0.6, 2.6),
              xticks=[0.0, 0.25, 0.5, 0.75, 1.0], yticks=[],
              xlabel=bi('tightness (1 / distance)', '紧密度（1 / 距离）'), shown=False)

    # Dashed vertical split line at lambda = 1/8
    sc.line('split', ax.X(float(c0_end_lam)), ax.Y(-0.55), ax.X(float(c0_end_lam)), ax.Y(2.55),
            color=GREY, sw=1.3, dash='4 3', o=0)

    # Y labels for the 3 branches
    ylbls = [
        ('yl0', 2.0, bi('root', '根簇'), PURPLE),
        ('yl1', 1.0, bi('grp 1', '分支1'), BLUE),
        ('yl2', 0.0, bi('grp 2', '分支2'), TEAL),
    ]
    for k, yv, txt, col in ylbls:
        sc.text(k, 48, ax.Y(yv) + 4, txt, size=13, color=col, weight=700, anchor='end', o=0)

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
    sc.rect('card', 240, 52, 152, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 69, bi(f'nearest {ms}, group ≥ {mcs}', f'近邻数 {ms}，最小簇 {mcs}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 92, bi(f'root score: {c0["stability"]}', f'根簇持久分：{c0["stability"]}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 316, 115, bi(f'group 1: {c1["stability"]}', f'分支 1 得分：{c1["stability"]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 316, 138, bi(f'group 2: {c2["stability"]}', f'分支 2 得分：{c2["stability"]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 316, 161, bi(f'chosen sum: {model["score"]}', f'选中总分：{model["score"]}'), size=13, color=YELLOW, weight=700, o=0)
    sc.text('r5', 316, 184, bi('labels ' + lbl_str, '标签 ' + lbl_str), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Chosen groups live at different scales; no single cut',
               '选中的分支可跨越不同尺度，无需单一全局切割'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Root loses stop 30 at lam=1/16 and splits at lam=1/8
    s1 = ax.show(1)
    s1.update({
        'split': {'o': 1, 'stroke': YELLOW},
        'yl0': {'o': 1}, 'yl1': {'o': 1}, 'yl2': {'o': 1},
        'b0a': {'o': 1, 'stroke': YELLOW}, 'b0b': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Made-up example: along tightness (inverse distance), far stop {stops[-1]} drops out at {c0_out_lam}, and the root splits at {c0_end_lam} with score {c0["stability"]}.',
                 f'虚构例子：沿紧密度（距离倒数）推进，远处位置 {stops[-1]} 在 {c0_out_lam} 脱落，根簇到 {c0_end_lam} 分裂，持久分为 {c0["stability"]}。'), s1)

    # Step 2: Group 1 born at 1/8, exits at 1 -> stability 21/8
    sc.change(bi(f'Group one (the three tight stops near zero) is born at {c1_birth} and holds together until {c1_exit}, earning persistence score {c1["stability"]}.',
                 f'第一分支（靠近零点的三个紧凑位置）在 {c1_birth} 出生并一直维持到 {c1_exit}，持久度得分为 {c1["stability"]}。'), {
        'split': {'stroke': GREY}, 'b0a': {'stroke': PURPLE}, 'b0b': {'stroke': PURPLE}, 'r1': {'fill': PURPLE},
        'b1': {'o': 1, 'stroke': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Group 2 born at 1/8, exits at 1/2 -> stability 9/8
    sc.change(bi(f'Group two (the looser middle trio) is also born at {c2_birth} and breaks apart earlier at {c2_exit}, earning persistence score {c2["stability"]}.',
                 f'第二分支（中间较分散的三点）同样在 {c2_birth} 出生，在 {c2_exit} 提前解散，持久度得分为 {c2["stability"]}。'), {
        'b1': {'stroke': BLUE}, 'r2': {'fill': BLUE},
        'b2': {'o': 1, 'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Selected branches (1, 2), total 15/4, labels, and takeaway
    sc.change(bi(f'Tree selection picks both groups (total {model["score"]}) and leaves stop {stops[-1]} unassigned; persistence measures scale lifespan, not probability.',
                 f'选簇规则同时挑出这两个分支（总分 {model["score"]}）、位置 {stops[-1]} 标为未分配；持久分衡量尺度跨度，而非正确概率。'), {
        'r3': {'fill': TEAL},
        'b1': {'stroke': BLUE}, 'b2': {'stroke': TEAL},
        'r4': {'o': 1}, 'r5': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_core_distances_and_tied_chain():
    sc = Scene(bi('Crowding penalties and tied-link cuts',
                  '局部稀疏惩罚与并列连接的同时切分'), h=338)

    ax = Axes(sc, 'ax', x=48, y=50, w=184, h=134,
              xlim=(-0.6, 6.6), ylim=(0.0, 18.0),
              xticks=[], yticks=[0, 4, 8, 12, 16],
              ylabel=bi('core gap', '核心距离'), shown=False)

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
    sc.rect('strip', 16, 214, 368, 46, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    ch_xs = [44 + k * 40 for k in range(len(tied_pts))]
    ch_y = 246
    for k in range(len(tied_pts) - 1):
        sc.line(f'che-{k}', ch_xs[k] + 5, ch_y, ch_xs[k + 1] - 5, ch_y,
                color=PURPLE, sw=1.8, dash='3 2', o=0)
    for k, pt in enumerate(tied_pts):
        sc.circle(f'chp-{k}', ch_xs[k], ch_y, 4.5, fill=PURPLE, stroke=BG, sw=1.0, o=0)
        sc.text(f'chl-{k}', ch_xs[k], ch_y - 11, str(pt), size=13, color=PURPLE, weight=700, o=0)
    sc.text('cht', 284, 242,
            bi(f'tied gap {tied_w}: cut all', f'距离并列为 {tied_w}：同时断开'),
            size=13, color=PURPLE, weight=700, o=0)

    # Right summary card
    sc.rect('card', 240, 50, 152, 134, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 68, bi('2nd nearest, self in', f'含自身的第 {ms} 近邻'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 92, bi(f'stops {g1_rng}: gap {model["core"][0]}', f'位置 {g1_rng}：距离 {model["core"][0]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 316, 116, bi(f'stops {g2_rng}: gap {model["core"][3]}', f'位置 {g2_rng}：距离 {model["core"][3]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 316, 140, bi(f'stop {stops[6]}: gap {model["core"][6]}', f'位置 {stops[6]}：距离 {model["core"][6]}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 316, 164, bi(f'tied chain → all {tied_lbl}', f'并列四点链 → 全 {tied_lbl}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 270, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 270 + 19 + 5,
            bi('Sparse points cost more; tied links cut at once',
               '稀疏点抬高连接代价；并列边权须同时切分'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Dense stops and sparser stops
    s1 = ax.show(1)
    for i in range(len(stops)):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    for i in range(6):
        s1[f'b-{i}'] = {'o': 1, 'stroke': YELLOW}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Counting each stop itself, the distance to the nearest other neighbor is {model["core"][0]} for the tight trio and {model["core"][3]} for the middle trio.',
                 f'把点自身算作第一近邻、取第二近邻距离时，紧凑三点的核心距离为 {model["core"][0]}，中间三点为 {model["core"][3]}。'), s1)

    # Step 2: Isolated stop 30 has core distance 16
    sc.change(bi(f'Lonely stop {stops[6]} sits {model["core"][6]} units from its nearest neighbor, forcing every link touching it to cost at least {model["core"][6]}.',
                 f'孤立位置 {stops[6]} 离最近邻足有 {model["core"][6]}，这迫使所有连向它的互达边代价都至少抬高到 {model["core"][6]}。'), {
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
    sc.change(bi(f'On an evenly spaced four-stop chain with gap {tied_w}, the three links tie and break together: no cluster forms, every point is {tied_lbl}.',
                 f'在间距皆为 {tied_w} 的等距四点链上，三条连接并列、同时断开，没有合格的簇，四点全标为 {tied_lbl}。'), s3)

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
    sc.change(bi('In this small pipeline, sparse points cannot form cheap links, and cutting tied weights together avoids order-dependent fake groups.',
                 '在这个小流程里，稀疏点无法建立廉价连接，同时切分并列边权则能避免因任意边顺序造出伪分支。'), s4)

    return sc


for name, fn in [('condensed-tree-and-stability', scene_condensed_tree_and_stability),
                 ('core-distances-and-tied-chain', scene_core_distances_and_tied_chain)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
