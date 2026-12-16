import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('manifold-learning')
isomap = ns['isomap']

points = ((0, 2), (0, 1), (0, 0), (1, 0), (2, 0), (2, 1), (2, 2))
r1_rad, r2_rad, r3_rad, r0_rad = 1, 2, 3, 0.9
rep1 = isomap(points, r1_rad, 1)
rep2 = isomap(points, r2_rad, 1)
rep3 = isomap(points, r3_rad, 2)

e1_set = {(i, j) for i, j, _ in rep1['edges']}
e2_set = {(i, j) for i, j, _ in rep2['edges']}
e2_new = [(i, j, w) for i, j, w in rep2['edges'] if (i, j) not in e1_set]
e3_new = [(i, j, w) for i, j, w in rep3['edges'] if (i, j) not in e2_set]
end_g1 = rep1['graph_distances'][0][-1]
end_g2 = rep2['graph_distances'][0][-1]

# Four-point square cycle at radius 1
sq_pts = ((0, 0), (1, 0), (1, 1), (0, 1))
sq_rad = 1
sq_2d = isomap(sq_pts, sq_rad, 2)
sq_1a = isomap(sq_pts, sq_rad, 1)
sq_rot = (sq_pts[1], sq_pts[2], sq_pts[3], sq_pts[0])
sq_1b = isomap(sq_rot, sq_rad, 1)
d02_a = math.dist(sq_1a['embedding'][0], sq_1a['embedding'][2])
d02_b = math.dist(sq_1b['embedding'][3], sq_1b['embedding'][1])
sq_vals = [0.0 if abs(v) < 1e-12 else v for v in sq_2d['eigenvalues']]
sq_strain = sq_1a['relative_strain']

OUT = R / 'public' / 'anim' / 'manifold-learning'
dims = {}


def scene_u_walkway_radius_and_shortcuts():
    sc = Scene(bi('How neighbor radius creates shortcuts',
                  '邻域半径过大如何造出捷径'), h=308)

    ax = Axes(sc, 'ax', x=60, y=54, w=144, h=144,
              xlim=(-0.45, 2.45), ylim=(-0.45, 2.45),
              xticks=[0, 1, 2], yticks=[0, 1, 2],
              xlabel='x₁', ylabel='x₂', shown=False)

    # Remaining complete-graph edges added at radius 3
    for idx, (i, j, w) in enumerate(e3_new):
        sc.line(f'e3-{idx}', ax.X(points[i][0]), ax.Y(points[i][1]),
                ax.X(points[j][0]), ax.Y(points[j][1]),
                color=DIM, sw=1.1, dash='2 3', o=0)

    # Shortcut edges added at radius 2 (draw behind path edges)
    for idx, (i, j, w) in enumerate(e2_new):
        is_top = (i == 0 and j == 6)
        sc.line(f'sc-{idx}', ax.X(points[i][0]), ax.Y(points[i][1]),
                ax.X(points[j][0]), ax.Y(points[j][1]),
                color=RED if is_top else PURPLE, sw=2.2 if is_top else 1.4,
                dash='4 3', o=0)

    # Radius-1 path edges
    for idx, (i, j, w) in enumerate(rep1['edges']):
        sc.line(f'pe-{idx}', ax.X(points[i][0]), ax.Y(points[i][1]),
                ax.X(points[j][0]), ax.Y(points[j][1]),
                color=BLUE, sw=2.4, o=0)

    # 7 walkway points
    for i, (px, py) in enumerate(points):
        is_end = i in (0, 6)
        sc.circle(f'pt-{i}', ax.X(px), ax.Y(py), 5.0 if is_end else 4.2,
                  fill=TEAL if is_end else BLUE, stroke=BG, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 230, 54, 162, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 72, bi(f'{len(points)}-point U walkway', f'{len(points)} 点 U 形步道'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 98, bi(f'r = {r1_rad}: {len(rep1["edges"])} edges → {end_g1:.0f}',
                              f'半径 {r1_rad}：{len(rep1["edges"])} 边，端距 {end_g1:.0f}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 311, 124, bi(f'r = {r2_rad}: {len(rep2["edges"])} edges → {end_g2:.0f}',
                              f'半径 {r2_rad}：{len(rep2["edges"])} 边，端距 {end_g2:.0f}'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r3', 311, 150, bi(f'1D fit err ≈ {rep2["distance_rmse"]:.3f}',
                              f'一维误差 ≈ {rep2["distance_rmse"]:.3f}'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r4', 311, 176, bi(f'r = {r0_rad}: broken path', f'半径 {r0_rad}：路径断开'),
            size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Clean math cannot fix a shortcut graph',
               '后续计算再准，也救不了连错捷径的图'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Radius 1 path (6 edges, endpoint route length = 6)
    s1 = ax.show(1)
    for idx in range(len(rep1['edges'])):
        s1[f'pe-{idx}'] = {'o': 1, 'stroke': YELLOW}
    for i in range(len(points)):
        s1[f'pt-{i}'] = {'o': 1, 'stroke': YELLOW if i in (0, 6) else BG, 'sw': 1.6 if i in (0, 6) else 1.0}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'On this made-up U-shaped path, neighbor radius {r1_rad} links only adjacent dots ({len(rep1["edges"])} edges), so walking end to end takes {end_g1:.0f} units.',
                 f'在这条虚构的 U 形步道上，邻域半径 {r1_rad} 只连相邻点（共 {len(rep1["edges"])} 条边），沿路从一端走到另一端距离为 {end_g1:.0f}。'), s1)

    # Step 2: Radius 2 adds cross-gap shortcuts -> 13 edges, endpoint graph distance drops to 2
    s2 = {
        'r1': {'fill': BLUE},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    }
    for idx in range(len(rep1['edges'])):
        s2[f'pe-{idx}'] = {'stroke': BLUE}
    for i in range(len(points)):
        s2[f'pt-{i}'] = {'stroke': BG, 'sw': 1.0}
    for idx in range(len(e2_new)):
        s2[f'sc-{idx}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Widening the radius to {r2_rad} adds cross-gap shortcuts ({len(rep2["edges"])} edges), collapsing end-to-end route length to {end_g2:.0f} with line-fit error ≈ {rep2["distance_rmse"]:.3f}.',
                 f'把半径放宽到 {r2_rad} 会跨过空隙连出 {len(rep2["edges"])} 条边，使两端图上距离骤降为 {end_g2:.0f}，摊成直线时距离误差约 {rep2["distance_rmse"]:.3f}。'), s2)

    # Step 3: Radius 3 complete graph (21 edges) vs radius 0.9 disconnected
    s3 = {
        'r2': {'fill': RED}, 'r3': {'fill': RED},
        'r4': {'o': 1, 'fill': YELLOW},
    }
    for idx, (i, j, _) in enumerate(e2_new):
        s3[f'sc-{idx}'] = {'stroke': RED if (i == 0 and j == 6) else PURPLE}
    for idx in range(len(e3_new)):
        s3[f'e3-{idx}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'At radius {r3_rad}, all {len(rep3["edges"])} pairs connect directly (no unfolding); shrinking it to {r0_rad} breaks the path apart completely.',
                 f'半径 {r3_rad} 时全部 {len(rep3["edges"])} 对点直连，不再展开弯道；而缩到 {r0_rad} 时路径断开，程序直接报错停止。'), s3)

    # Step 4: Takeaway
    s4 = {'r4': {'fill': PURPLE}, 'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW}}
    for idx in range(len(e3_new)):
        s4[f'e3-{idx}'] = {'stroke': DIM}
    sc.change(bi('In this small example, solving the chosen graph accurately cannot detect or fix a wrong cross-gap shortcut.',
                 '在这个小例子里，后续矩阵求解再精确，也无法自动发现或修正邻域图里连错的跨空隙捷径。'), s4)

    return sc


def scene_square_cycle_repeated_spectrum():
    sc = Scene(bi('Splitting a tie gives different maps',
                  '切开并列方向会得到不同的地图'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=176, h=144,
              xlim=(-0.6, 3.6), ylim=(-1.4, 2.55),
              xticks=[], yticks=[-1, 0, 1, 2],
              ylabel=bi('direction score', '方向强度'), shown=False)

    sc.line('zero', ax.X(-0.55), ax.Y(0.0), ax.X(3.55), ax.Y(0.0),
            color=GREY, sw=1.3, dash='4 3', o=0)

    y_zero = ax.Y(0.0)
    bw = 26
    cols = [BLUE, TEAL, GREY, RED]
    for i, (lv, col) in enumerate(zip(sq_vals, cols)):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(-1.4), cx, ax.Y(-1.4) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(-1.4) + 18, f'#{i + 1}', size=13, color=GREY, weight=700, o=0)
        if abs(lv) < 1e-12:
            sc.circle(f'b-{i}', cx, y_zero, 4.2, fill=GREY, stroke=GREY, sw=1.2, o=0)
        else:
            yv = ax.Y(lv)
            top = min(y_zero, yv)
            bh = max(4.0, abs(y_zero - yv))
            sc.rect(f'b-{i}', cx - bw / 2, top, bw, bh,
                    fill=col, fill_opacity=0.78, stroke=col, sw=1.4, rx=2, o=0)

    # Vertical dashed cut line between #1 and #2 showing 1D split
    sc.line('cut', ax.X(0.5), ax.Y(-1.25), ax.X(0.5), ax.Y(2.4),
            color=YELLOW, sw=1.6, dash='4 3', o=0)

    # Right summary card
    sc.rect('card', 232, 54, 160, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 72, bi(f'{len(sq_pts)}-corner square loop', f'半径 {sq_rad} 的 {len(sq_pts)} 点方环'), size=13, color=GREY, weight=700, o=0)
    neg_str = str(int(round(sq_vals[3]))).replace('-', '−')
    sc.text('r1', 312, 98, bi(f'scores: {sq_vals[0]:.0f}, {sq_vals[1]:.0f}, {sq_vals[2]:.0f}, {neg_str}',
                              f'强度: {sq_vals[0]:.0f}, {sq_vals[1]:.0f}, {sq_vals[2]:.0f}, {neg_str}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 312, 124, bi(f'order A gap: {d02_a:.0f}', f'原顺序对角距: {d02_a:.0f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 312, 150, bi(f'order B gap: {d02_b:.0f}', f'换序后对角距: {d02_b:.0f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 312, 176, bi(f'both err ≈ {sq_strain:.4f}', f'两者误差均 ≈ {sq_strain:.4f}'), size=13, color=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Cutting a tie makes 1D distances nonunique',
               '切开并列强度时，一维点距并不唯一'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Four-corner square loop has tied top scores (2, 2, 0, −1)
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'b-{i}'] = {'o': 1, 'stroke': YELLOW if i < 2 else cols[i]}
    s1.update({'zero': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'On a made-up four-corner square loop, direction strengths are {sq_vals[0]:.0f}, {sq_vals[1]:.0f}, {sq_vals[2]:.0f}, {neg_str}; keeping two coordinates retains both tied top bars.',
                 f'在这个虚构的四点方环上，四个方向强度依次为 {sq_vals[0]:.0f}、{sq_vals[1]:.0f}、{sq_vals[2]:.0f}、{neg_str}；保留二维会完整收进前两个并列方向。'), s1)

    # Step 2: Keeping 1 coordinate splits the tied 2s -> order A gap = 2
    sc.change(bi(f'Keeping one coordinate cuts right through the tied {sq_vals[0]:.0f}s; in the original row order, opposite corners land {d02_a:.0f} units apart.',
                 f'只保留一维会从两个并列的 {sq_vals[0]:.0f} 中间切开；按原始顺序输入时，一对对角点在一维直线上相距 {d02_a:.0f}。'), {
        'b-0': {'stroke': BLUE}, 'b-1': {'stroke': TEAL}, 'r1': {'fill': BLUE},
        'cut': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Rotating row order can make that same opposite-corner gap 0 at equal mismatch
    sc.change(bi(f'Rotating the input row order can place those same opposite corners {d02_b:.0f} apart, yet both line fits have equal mismatch ≈ {sq_strain:.4f}.',
                 f'把输入行顺序循环轮换后，同一对对角点距离可变成 {d02_b:.0f}，但两种直线图的相对误差同为约 {sq_strain:.4f}。'), {
        'cut': {'stroke': PURPLE}, 'r2': {'fill': TEAL},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, splitting tied directions changes which slice is kept, giving different distances at equal fit error.',
                 '在这个小例子里，切开并列方向会改变所保留的方向切片，在相同误差下给出不同的点对距离。'), {
        'r3': {'fill': PURPLE}, 'r4': {'fill': WHITE},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('u-walkway-radius-and-shortcuts', scene_u_walkway_radius_and_shortcuts),
                 ('square-cycle-repeated-spectrum', scene_square_cycle_repeated_spectrum)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
