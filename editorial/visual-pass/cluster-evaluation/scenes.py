import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('cluster-evaluation')
silhouette = ns['silhouette']
evaluate = ns['evaluate']

xs = (0, 1, 10, 11)
semantic = (0, 1, 0, 1)
geometric = (0, 0, 1, 1)

rep_geo = evaluate(xs, geometric, semantic)
rep_sem = evaluate(xs, semantic, semantic)
geo_s, geo_ari = rep_geo['silhouette']['mean'], rep_geo['ari']['score']   # 359/399, -1/2
sem_s, sem_ari = rep_sem['silhouette']['mean'], rep_sem['ari']['score']   # -9/20, 1
row0 = silhouette(xs, geometric)['rows'][0]                               # (1, 21/2, 19/21)
geo_pairs = rep_geo['ari']                                                # H=0, P=2, Q=2, T=6, E=2/3

ext_x = xs + (100,)
ext_p = geometric + (-1,)
ext_r = semantic + (2,)
rep_keep = evaluate(ext_x, ext_p, ext_r, False)
rep_excl = evaluate(ext_x, ext_p, ext_r, True)
none_p = (-1, -1)
rep_none = evaluate((0, 1), none_p, (0, 1), True)

n_xs = len(xs)
xs_compact = ','.join(map(str, xs))
extra_x = ext_x[-1]
noise_lbl = str(ext_p[-1]).replace('-', '−')
none_lbl = str(none_p[0]).replace('-', '−')

OUT = R / 'public' / 'anim' / 'cluster-evaluation'
dims = {}


def scene_silhouette_vs_ari_disagreement():
    sc = Scene(bi('Same four points: two opposite verdicts',
                  '同样的四个点：两类指标给出相反结论'), h=336)

    ax = Axes(sc, 'ax', x=48, y=60, w=182, h=130,
              xlim=(-0.6, 1.6), ylim=(-0.75, 1.25),
              xticks=[], yticks=[-0.5, 0.0, 0.5, 1.0],
              ylabel=bi('score', '分数'), shown=False)

    # Legend above plot/card (clear of ax-yl)
    sc.rect('lg0-b', 148, 34, 9, 9, fill=BLUE, stroke=BLUE, sw=1.0, rx=2, o=0)
    sc.text('lg0-t', 161, 44, bi('silhouette', '轮廓系数'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg1-b', 256, 34, 9, 9, fill=TEAL, stroke=TEAL, sw=1.0, rx=2, o=0)
    sc.text('lg1-t', 269, 44, bi('ARI', 'ARI 指数'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.line('zero', ax.X(-0.55), ax.Y(0.0), ax.X(1.55), ax.Y(0.0),
            color=GREY, sw=1.3, dash='4 3', o=0)

    y_zero = ax.Y(0.0)
    bw = 26
    groups = [
        (0, bi('by distance', '按距离分组'), float(geo_s), float(geo_ari)),
        (1, bi('by category', '按参考类别'), float(sem_s), float(sem_ari)),
    ]
    for g, glbl, sv, av in groups:
        cx = ax.X(g)
        sc.line(f'xtk-{g}', cx, ax.Y(-0.75), cx, ax.Y(-0.75) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{g}', cx, ax.Y(-0.75) + 18, glbl, size=13, color=GREY, weight=700, o=0)
        for j, (val, col) in enumerate([(sv, BLUE), (av, TEAL)]):
            bx = cx + (j - 0.5) * (bw + 6)
            yv = ax.Y(val)
            top = min(y_zero, yv)
            bh = max(4.0, abs(y_zero - yv))
            sc.rect(f'b-{g}-{j}', bx - bw / 2, top, bw, bh,
                    fill=col, fill_opacity=0.78, stroke=col, sw=1.4, rx=2, o=0)

    # Right summary card
    geo_ari_s = str(geo_ari).replace('-', '−')
    sem_s_s = str(sem_s).replace('-', '−')
    sem_sf = f'{float(sem_s):.2f}'.replace('-', '−')
    sc.rect('card', 238, 60, 152, 130, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 314, 78, bi('S = silhouette', 'S = 轮廓系数'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 314, 102, bi(f'distance S: {geo_s}', f'按距离 S: {geo_s}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 314, 126, bi(f'distance ARI: {geo_ari_s}', f'按距离 ARI: {geo_ari_s}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 314, 150, bi(f'category S: {sem_s_s}', f'按类别 S: {sem_s_s}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 314, 174, bi(f'category ARI: {sem_ari}', f'按类别 ARI: {sem_ari}'), size=13, color=TEAL, weight=700, o=0)

    # Stage strip below axes: 4-point number line (left) + row-0 silhouette & ARI pair stats (right)
    sc.rect('strip', 14, 218, 372, 46, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    # 4 points computed from xs on one linear scale (22 px/unit) with marked axis break (skipping 7 units)
    x0_px, step_px, break_skip = 34.0, 22.0, 7.0
    nl_px = [x0_px + (xv - (break_skip if xv > 5 else 0.0)) * step_px for xv in xs]
    bx_mid = (nl_px[1] + nl_px[2]) / 2.0
    sc.line('nl-ax1', nl_px[0] - 6, 248, bx_mid - 4, 248, color=GREY, sw=1.3, o=0)
    sc.line('nl-ax2', bx_mid + 4, 248, nl_px[-1] + 8, 248, color=GREY, sw=1.3, o=0)
    sc.line('nl-bk1', bx_mid - 6, 253, bx_mid - 1, 243, color=GREY, sw=1.4, o=0)
    sc.line('nl-bk2', bx_mid + 1, 253, bx_mid + 6, 243, color=GREY, sw=1.4, o=0)
    for i, (xv, px) in enumerate(zip(xs, nl_px)):
        col = BLUE if semantic[i] == 0 else TEAL
        sc.circle(f'nlp-{i}', px, 248, 4.2, fill=col, stroke=BG, sw=1.0, o=0)
        sc.text(f'nlt-{i}', px, 236, str(xv), size=13, color=col, weight=700, o=0)
    # Step-1 row 0 metrics & Step-2 ARI pair counts on right side of strip
    sc.text('st1', 278, 236, bi(f'mate {row0[0]}, other group {row0[1]}',
                                f'同组 {row0[0]}，另一组 {row0[1]}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('st2', 278, 256,
            bi(f'shared pairs {geo_pairs["shared"]}, by luck {geo_pairs["expected_shared"]}', f'共同点对 {geo_pairs["shared"]}，碰巧期望 {geo_pairs["expected_shared"]}'),
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 274, 372, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 274 + 19 + 5,
            bi('Internal distance vs external reference: inspect both',
               '内部距离结构与外部参考对照回答不同问题，须分开看'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Geometric grouping has high silhouette 359/399 (row 0: a=1, b=21/2, s=19/21)
    s1 = ax.show(1)
    s1.update({
        'zero': {'o': 1}, 'lg0-b': {'o': 1}, 'lg0-t': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'b-0-0': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
        'strip': {'o': 1}, 'st1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In made-up data, silhouette (how tidy groups are by distance) rates the two low and two high points at about {float(geo_s):.2f}.',
                 f'在虚构的数据里，轮廓系数（按距离看分组有多整齐）给两个小点、两个大点的分组约 {float(geo_s):.2f} 分。'), s1)

    # Step 2: Geometric grouping has ARI = -1/2 against alternating reference; show 4 points + H, P, Q, E
    s2 = {
        'b-0-0': {'stroke': BLUE}, 'r1': {'fill': BLUE}, 'st1': {'fill': BLUE},
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'b-0-1': {'o': 1, 'stroke': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
        'nl-ax1': {'o': 1, 'stroke': YELLOW}, 'nl-ax2': {'o': 1, 'stroke': YELLOW},
        'nl-bk1': {'o': 1, 'stroke': YELLOW}, 'nl-bk2': {'o': 1, 'stroke': YELLOW},
        'st2': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_xs):
        s2[f'nlp-{i}'] = {'o': 1, 'stroke': YELLOW, 'sw': 1.6}
        s2[f'nlt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'But the true categories alternate A, B, A, B. Against them, ARI, a luck-corrected match score, is only {geo_ari_s}.',
                 f'可是真实类别是 A、B、A、B 交替出现。对照它，ARI（扣除碰巧一致后的匹配分）只有 {geo_ari_s}。'), s2)

    # Step 3: Semantic grouping has ARI = 1 but negative silhouette -9/20
    s3 = {
        'b-0-1': {'stroke': TEAL}, 'r2': {'fill': RED},
        'nl-ax1': {'stroke': GREY}, 'nl-ax2': {'stroke': GREY},
        'nl-bk1': {'stroke': GREY}, 'nl-bk2': {'stroke': GREY},
        'st2': {'fill': TEAL},
        'b-1-0': {'o': 1, 'stroke': YELLOW}, 'b-1-1': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_xs):
        col = BLUE if semantic[i] == 0 else TEAL
        s3[f'nlp-{i}'] = {'stroke': BG, 'sw': 1.0}
        s3[f'nlt-{i}'] = {'fill': col}
    sc.change(bi(f'Grouping directly by those alternating labels scores ARI = {sem_ari}, yet wide within-group gaps drop its silhouette to {sem_s_s} ({sem_sf}).',
                 f'反过来直接按参考类别分组，ARI 达到满分 {sem_ari}，但同组内部相隔太远，轮廓系数跌至 {sem_s_s}（{sem_sf}）。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Neither number is broken: silhouette judges distance compactness, while ARI judges pair agreement with a chosen reference.',
                 '两个指标都没算错：轮廓系数看几何距离是否紧致分明，ARI 则看与给定参考划分的点对是否一致。'), {
        'b-1-0': {'stroke': BLUE}, 'b-1-1': {'stroke': TEAL},
        'r3': {'fill': RED}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_noise_exclusion_and_coverage():
    sc = Scene(bi(f'Dropping noise at x = {extra_x}: score vs share',
                  f'剔除 x = {extra_x} 噪声点：分数与覆盖率'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=180, h=136,
              xlim=(-0.6, 2.6), ylim=(-0.65, 1.20),
              xticks=[], yticks=[-0.5, 0.0, 0.5, 1.0],
              ylabel=bi('value', '数值'), shown=False)

    # Legend above plot/card (clear of ax-yl)
    lg = [
        ('lg0', 112, PURPLE, bi('coverage', '覆盖率')),
        ('lg1', 202, BLUE, bi('silhouette', '轮廓系数')),
        ('lg2', 298, TEAL, bi('ARI', 'ARI 指数')),
    ]
    for k, lx, col, txt in lg:
        sc.rect(f'{k}-b', lx, 34, 9, 9, fill=col, stroke=col, sw=1.0, rx=2, o=0)
        sc.text(f'{k}-t', lx + 13, 44, txt, size=13, color=col, weight=700, anchor='start', o=0)

    sc.line('zero', ax.X(-0.55), ax.Y(0.0), ax.X(2.55), ax.Y(0.0),
            color=GREY, sw=1.3, dash='4 3', o=0)

    y_zero = ax.Y(0.0)
    bw = 13
    cases = [
        (0, bi(f'keep {noise_lbl}', '保留'), [float(rep_keep['coverage']), float(rep_keep['silhouette']['mean']), float(rep_keep['ari']['score'])]),
        (1, bi(f'drop {noise_lbl}', '剔除'), [float(rep_excl['coverage']), float(rep_excl['silhouette']['mean']), float(rep_excl['ari']['score'])]),
        (2, bi('drop all', '全剔'), [float(rep_none['coverage'])]),
    ]
    cols3 = [PURPLE, BLUE, TEAL]
    for g, glbl, vals in cases:
        cx = ax.X(g)
        sc.line(f'xtk-{g}', cx, ax.Y(-0.65), cx, ax.Y(-0.65) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{g}', cx, ax.Y(-0.65) + 18, glbl, size=13, color=GREY, weight=700, o=0)
        m = len(vals)
        for j, v in enumerate(vals):
            off = j - (m - 1) / 2.0
            bx = cx + off * (bw + 2)
            col = cols3[j]
            if v == 0.0:
                sc.circle(f'b-{g}-{j}', bx, y_zero, 4.5, fill=RED, stroke=RED, sw=1.3, o=0)
            else:
                yv = ax.Y(v)
                top = min(y_zero, yv)
                bh = max(4.0, abs(y_zero - yv))
                sc.rect(f'b-{g}-{j}', bx - bw / 2, top, bw, bh,
                        fill=col, fill_opacity=0.78, stroke=col, sw=1.3, rx=2, o=0)

    # Right summary card
    keep_ari_s = str(rep_keep['ari']['score']).replace('-', '−')
    excl_ari_s = str(rep_excl['ari']['score']).replace('-', '−')
    sc.rect('card', 236, 62, 154, 136, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 313, 80, bi('S = silhouette', 'S = 轮廓系数'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 313, 105, bi(f'coverage {rep_keep["coverage"]}, S ≈ {float(rep_keep["silhouette"]["mean"]):.2f}',
                               f'覆盖率 {rep_keep["coverage"]}, S ≈ {float(rep_keep["silhouette"]["mean"]):.2f}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 313, 130, bi(f'coverage {rep_excl["coverage"]}, S ≈ {float(rep_excl["silhouette"]["mean"]):.2f}',
                               f'覆盖率 {rep_excl["coverage"]}, S ≈ {float(rep_excl["silhouette"]["mean"]):.2f}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 313, 155, bi(f'ARI: {keep_ari_s} → {excl_ari_s}', f'ARI 分: {keep_ari_s} → {excl_ari_s}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 313, 180, bi(f'coverage {rep_none["coverage"]}, no score', f'覆盖率 {rep_none["coverage"]}，无分数'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 246, 372, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Always pair kept-only scores with data coverage',
               '保留集上的条件分数必须连同数据覆盖率一起报告'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Keep -1 as singleton -> coverage 1, S=1436/1995, ARI=-1/4
    s1 = ax.show(1)
    for k, _, _, _ in lg:
        s1[f'{k}-b'] = {'o': 1}
        s1[f'{k}-t'] = {'o': 1}
    for g in range(3):
        s1[f'xtk-{g}'] = {'o': 1}
        s1[f'xtl-{g}'] = {'o': 1}
    s1.update({
        'zero': {'o': 1},
        'b-0-0': {'o': 1, 'stroke': YELLOW}, 'b-0-1': {'o': 1, 'stroke': YELLOW}, 'b-0-2': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'A far-off point (x = {extra_x}) is tagged noise. Keeping it, all rows are scored (coverage {rep_keep["coverage"]}): silhouette about {float(rep_keep["silhouette"]["mean"]):.2f}, ARI {keep_ari_s}.',
                 f'远处一个点（x = {extra_x}）被标为噪声。留着它，所有行都参与评分（覆盖率 {rep_keep["coverage"]}）：轮廓系数约 {float(rep_keep["silhouette"]["mean"]):.2f}，ARI {keep_ari_s}。'), s1)

    # Step 2: Exclude -1 -> silhouette rises to 359/399, ARI drops to -1/2, coverage drops to 4/5
    sc.change(bi(f'Drop the noise-tagged row: silhouette rises to {rep_excl["silhouette"]["mean"]} and ARI becomes {excl_ari_s}, but only {rep_excl["coverage"]} of the rows are scored.',
                 f'去掉标为噪声的行：轮廓系数升到 {rep_excl["silhouette"]["mean"]}，ARI 变为 {excl_ari_s}，但只有 {rep_excl["coverage"]} 的行参与评分。'), {
        'b-0-0': {'stroke': PURPLE}, 'b-0-1': {'stroke': BLUE}, 'b-0-2': {'stroke': TEAL}, 'r1': {'fill': BLUE},
        'b-1-0': {'o': 1, 'stroke': YELLOW}, 'b-1-1': {'o': 1, 'stroke': YELLOW}, 'b-1-2': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: All rejected -> coverage 0, silhouette None, ARI None
    sc.change(bi(f'If every row is tagged noise and dropped, coverage is {rep_none["coverage"]} and both scores are undefined, not a fake zero.',
                 f'若所有记录都被标为噪声并剔除，覆盖率掉到 {rep_none["coverage"]}，两项指标均无定义，不能编造一个零分。'), {
        'b-1-0': {'stroke': PURPLE}, 'b-1-1': {'stroke': BLUE}, 'b-1-2': {'stroke': TEAL},
        'r2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'zero': {'stroke': YELLOW},
        'b-2-0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Filtering out hard records changes which population is scored; always report the share of kept data alongside the score.',
                 '筛掉难分的记录就改变了被评估的数据范围；报告条件分数时必须同时报告保留数据的覆盖率。'), {
        'zero': {'stroke': GREY}, 'b-2-0': {'fill': RED, 'stroke': RED}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('silhouette-vs-ari-disagreement', scene_silhouette_vs_ari_disagreement),
                 ('noise-exclusion-and-coverage', scene_noise_exclusion_and_coverage)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
