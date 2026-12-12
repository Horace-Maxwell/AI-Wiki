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
    sc = Scene(bi(f'Same {n_xs} records: silhouette vs ARI verdicts',
                  f'同一批 {n_xs} 条记录：轮廓系数与 ARI 的结论'), h=336)

    ax = Axes(sc, 'ax', x=48, y=60, w=186, h=130,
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
        (0, bi('geometric', '几何分组'), float(geo_s), float(geo_ari)),
        (1, bi('semantic', '语义分组'), float(sem_s), float(sem_ari)),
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
    sc.rect('card', 244, 60, 146, 130, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 78, f'x=({xs_compact})', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 102, bi(f'geo S = {geo_s}', f'几何 S = {geo_s}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 317, 126, bi(f'geo ARI = {geo_ari}', f'几何 ARI = {geo_ari}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 317, 150, bi(f'sem S = {sem_s}', f'语义 S = {sem_s}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 317, 174, bi(f'sem ARI = {sem_ari}', f'语义 ARI = {sem_ari}'), size=13, color=TEAL, weight=700, o=0)

    # Stage strip below axes: 4-point number line (left) + row-0 silhouette & ARI pair stats (right)
    sc.rect('strip', 20, 218, 366, 46, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    # 4 points computed from xs on one linear scale (22 px/unit) with marked axis break (skipping 7 units)
    x0_px, step_px, break_skip = 38.0, 22.0, 7.0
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
    sc.text('st1', 280, 236, f'r0: a={row0[0]}, b={row0[1]}, s={row0[2]}',
            size=13, color=BLUE, weight=700, o=0)
    sc.text('st2', 280, 256,
            f'H={geo_pairs["shared"]}, P=Q={geo_pairs["first_pairs"]}, E={geo_pairs["expected_shared"]}',
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 274, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 274 + 19 + 5,
            bi('Internal geometry vs external reference: inspect both',
               '内部几何结构与外部参考对照不同，两者须分开解读'),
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
    sc.change(bi(f'For geometric grouping {geometric} on {xs}, record 0 has a = {row0[0]}, b = {row0[1]}, s = {row0[2]}, and mean silhouette = {geo_s} (≈ {float(geo_s):.2f}).',
                 f'几何分组 {geometric}：记录 0 的 a={row0[0]}、b={row0[1]}、s={row0[2]}，平均轮廓 {geo_s}（≈ {float(geo_s):.2f}）。'), s1)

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
    sc.change(bi(f'Against alternating reference {semantic}, geometric pairs have H={geo_pairs["shared"]}, P=Q={geo_pairs["first_pairs"]}, E={geo_pairs["expected_shared"]}, giving ARI = {geo_ari}.',
                 f'对照交替参考 {semantic}，几何分组 H={geo_pairs["shared"]}、P=Q={geo_pairs["first_pairs"]}、E={geo_pairs["expected_shared"]}，ARI 为 {geo_ari}。'), s2)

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
    sc.change(bi(f'Grouping by the reference itself gives ARI = {sem_ari}, yet wide within-group distances drop its silhouette to {sem_s} (= {float(sem_s):.2f}).',
                 f'按参考类别分组使 ARI 达到 {sem_ari}，但同组内部距离很大，轮廓分数降至 {sem_s}（{float(sem_s):.2f}）。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Neither metric is wrong: silhouette measures distance separation, while ARI measures chance-adjusted pair agreement with a specified reference.',
                 '两个分数都没算错：轮廓系数度量距离分隔，ARI 度量与指定参考经随机调整后的点对一致性。'), {
        'b-1-0': {'stroke': BLUE}, 'b-1-1': {'stroke': TEAL},
        'r3': {'fill': RED}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_noise_exclusion_and_coverage():
    sc = Scene(bi(f'Noise policy at x = {extra_x}: score vs coverage',
                  f'x = {extra_x} 噪声剔除策略：分数与覆盖率权衡'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=186, h=136,
              xlim=(-0.6, 2.6), ylim=(-0.65, 1.20),
              xticks=[], yticks=[-0.5, 0.0, 0.5, 1.0],
              ylabel=bi('value', '数值'), shown=False)

    # Legend above plot/card (clear of ax-yl)
    lg = [
        ('lg0', 124, PURPLE, bi('coverage', '覆盖率')),
        ('lg1', 216, BLUE, bi('silh', '轮廓')),
        ('lg2', 284, TEAL, bi('ARI', 'ARI 指数')),
    ]
    for k, lx, col, txt in lg:
        sc.rect(f'{k}-b', lx, 34, 9, 9, fill=col, stroke=col, sw=1.0, rx=2, o=0)
        sc.text(f'{k}-t', lx + 13, 44, txt, size=13, color=col, weight=700, anchor='start', o=0)

    sc.line('zero', ax.X(-0.55), ax.Y(0.0), ax.X(2.55), ax.Y(0.0),
            color=GREY, sw=1.3, dash='4 3', o=0)

    y_zero = ax.Y(0.0)
    bw = 13
    cases = [
        (0, bi('keep', '保留'), [float(rep_keep['coverage']), float(rep_keep['silhouette']['mean']), float(rep_keep['ari']['score'])]),
        (1, bi('excl', '剔除'), [float(rep_excl['coverage']), float(rep_excl['silhouette']['mean']), float(rep_excl['ari']['score'])]),
        (2, bi(f'all {none_lbl}', '全拒'), [float(rep_none['coverage'])]),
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
    sc.rect('card', 244, 62, 146, 136, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 80, bi(f'extra x={extra_x} ({noise_lbl})', f'增 x={extra_x} ({noise_lbl})'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 105, bi(f'keep: cov {rep_keep["coverage"]}, S≈{float(rep_keep["silhouette"]["mean"]):.2f}',
                               f'保留: 覆盖 {rep_keep["coverage"]}, S≈{float(rep_keep["silhouette"]["mean"]):.2f}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 317, 130, bi(f'excl: cov {rep_excl["coverage"]}, S≈{float(rep_excl["silhouette"]["mean"]):.2f}',
                               f'剔除: 覆盖 {rep_excl["coverage"]}, S≈{float(rep_excl["silhouette"]["mean"]):.2f}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 317, 155, bi(f'ARI: {rep_keep["ari"]["score"]} → {rep_excl["ari"]["score"]}', f'ARI 分: {rep_keep["ari"]["score"]} → {rep_excl["ari"]["score"]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 317, 180, bi(f'all {none_lbl}: cov {rep_none["coverage"]}, None', f'全拒: 覆盖 {rep_none["coverage"]}, None'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Always pair retained-only scores with coverage',
               '保留集上的条件分数必须与覆盖率一同报告'),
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
    sc.change(bi(f'Keeping x = {extra_x} (predicted {noise_lbl}) as a singleton gives coverage {rep_keep["coverage"]}, silhouette {rep_keep["silhouette"]["mean"]} (≈ {float(rep_keep["silhouette"]["mean"]):.2f}), and ARI {rep_keep["ari"]["score"]}.',
                 f'将 x = {extra_x}（预测 {noise_lbl}）保留为单例簇时，覆盖率 {rep_keep["coverage"]}，轮廓 {rep_keep["silhouette"]["mean"]}（≈ {float(rep_keep["silhouette"]["mean"]):.2f}），ARI {rep_keep["ari"]["score"]}。'), s1)

    # Step 2: Exclude -1 -> silhouette rises to 359/399, ARI drops to -1/2, coverage drops to 4/5
    sc.change(bi(f'With exclude_noise=True, silhouette rises to {rep_excl["silhouette"]["mean"]} and ARI shifts to {rep_excl["ari"]["score"]}, but coverage drops to {rep_excl["coverage"]}.',
                 f'设 exclude_noise=True 后，轮廓升至 {rep_excl["silhouette"]["mean"]}、ARI 变为 {rep_excl["ari"]["score"]}，但覆盖率降至 {rep_excl["coverage"]}。'), {
        'b-0-0': {'stroke': PURPLE}, 'b-0-1': {'stroke': BLUE}, 'b-0-2': {'stroke': TEAL}, 'r1': {'fill': BLUE},
        'b-1-0': {'o': 1, 'stroke': YELLOW}, 'b-1-1': {'o': 1, 'stroke': YELLOW}, 'b-1-2': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: All rejected -> coverage 0, silhouette None, ARI None
    sc.change(bi(f'If every row is predicted {none_lbl} and excluded, coverage is {rep_none["coverage"]} on the zero line and both metrics return None rather than a fabricated zero.',
                 f'若全部行预测为 {none_lbl} 并剔除，覆盖率落在零线（{rep_none["coverage"]}），两项指标返回 None 而非编造零分。'), {
        'b-1-0': {'stroke': PURPLE}, 'b-1-1': {'stroke': BLUE}, 'b-1-2': {'stroke': TEAL},
        'r2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'zero': {'stroke': YELLOW},
        'b-2-0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Changing which rows are kept changes the evaluated population; always report coverage and the exact noise policy alongside conditional scores.',
                 '改变保留行就改变了被评估人群；条件分数必须与覆盖率和噪声规则一同报告。'), {
        'zero': {'stroke': GREY}, 'b-2-0': {'fill': RED, 'stroke': RED}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('silhouette-vs-ari-disagreement', scene_silhouette_vs_ari_disagreement),
                 ('noise-exclusion-and-coverage', scene_noise_exclusion_and_coverage)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
