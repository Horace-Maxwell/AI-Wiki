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
try:
    isomap(points, r0_rad, 1)
    r0_disc = False
except ValueError:
    r0_disc = True

e1_set = {(i, j) for i, j, _ in rep1['edges']}
e2_set = {(i, j) for i, j, _ in rep2['edges']}
e2_new = [(i, j, w) for i, j, w in rep2['edges'] if (i, j) not in e1_set]
e3_new = [(i, j, w) for i, j, w in rep3['edges'] if (i, j) not in e2_set]
end_g1 = rep1['graph_distances'][0][-1]
end_y1 = math.dist(rep1['embedding'][0], rep1['embedding'][-1])
end_g2 = rep2['graph_distances'][0][-1]
end_y2 = math.dist(rep2['embedding'][0], rep2['embedding'][-1])
lam1_top = rep1['eigenvalues'][0]

# Four-point square cycle at radius 1
sq_pts = ((0, 0), (1, 0), (1, 1), (0, 1))
sq_rad = 1
sq_2d = isomap(sq_pts, sq_rad, 2)
sq_1a = isomap(sq_pts, sq_rad, 1)
sq_rot = (sq_pts[1], sq_pts[2], sq_pts[3], sq_pts[0])
sq_1b = isomap(sq_rot, sq_rad, 1)
# Original points 0 and 2 correspond to indices (0, 2) in sq_1a and (3, 1) in sq_1b
d02_a = math.dist(sq_1a['embedding'][0], sq_1a['embedding'][2])
d02_b = math.dist(sq_1b['embedding'][3], sq_1b['embedding'][1])
sq_vals = [0.0 if abs(v) < 1e-12 else v for v in sq_2d['eigenvalues']]
sq_strain = sq_1a['relative_strain']

OUT = R / 'public' / 'anim' / 'manifold-learning'
dims = {}


def scene_u_walkway_radius_and_shortcuts():
    sc = Scene(bi('U-walkway: radius 1 vs radius 2 shortcuts',
                  'U 形步道：半径 1 路径与半径 2 跨空隙捷径'), h=308)

    ax = Axes(sc, 'ax', x=64, y=54, w=144, h=144,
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
    sc.rect('card', 244, 54, 146, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 72, bi(f'{len(points)}-pt U walkway', f'{len(points)} 点 U 形步道'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 98, bi(f'r={r1_rad}: {len(rep1["edges"])} edges, d={end_g1:.0f}',
                               f'r={r1_rad}: {len(rep1["edges"])} 边, 距 {end_g1:.0f}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 317, 124, bi(f'r={r2_rad}: {len(rep2["edges"])} edges, d={end_g2:.0f}',
                               f'r={r2_rad}: {len(rep2["edges"])} 边, 距 {end_g2:.0f}'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r3', 317, 150, bi(f'neg={rep2["negative_eigenvalues"]}, RMSE={rep2["distance_rmse"]:.3f}',
                               f'负谱 {rep2["negative_eigenvalues"]}, RMSE {rep2["distance_rmse"]:.3f}'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r4', 317, 176, bi(f'r={r0_rad}: disconnected', f'r={r0_rad}: 图不连通'),
            size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Small eigen residual ≠ right radius; check shortcuts',
               '特征残差很小不代表半径选对；须检查邻域捷径'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Radius 1 path (6 edges, endpoint graph & embedding distance = 6, λ1 = 28)
    s1 = ax.show(1)
    for idx in range(len(rep1['edges'])):
        s1[f'pe-{idx}'] = {'o': 1, 'stroke': YELLOW}
    for i in range(len(points)):
        s1[f'pt-{i}'] = {'o': 1, 'stroke': YELLOW if i in (0, 6) else BG, 'sw': 1.6 if i in (0, 6) else 1.0}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'At radius {r1_rad}, {len(rep1["edges"])} edges trace one path: endpoint graph and 1D distances both equal {end_g1:.0f} (λ₁ = {lam1_top:.0f}, strain {rep1["relative_strain"]:.1f}).',
                 f'半径 {r1_rad} 仅有 {len(rep1["edges"])} 条边连成单路径：端点图与一维距离同为 {end_g1:.0f}（λ₁ = {lam1_top:.0f}，strain {rep1["relative_strain"]:.1f}）。'), s1)

    # Step 2: Radius 2 adds 7 shortcut edges -> 13 total, endpoint graph distance drops to 2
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
    sc.change(bi(f'At radius {r2_rad}, {len(rep2["edges"])} edges bridge the gap (endpoint graph {end_g2:.0f}, 1D {end_y2:.3f}), causing {rep2["negative_eigenvalues"]} negative eigenvalues and RMSE {rep2["distance_rmse"]:.3f}.',
                 f'半径 {r2_rad} 增至 {len(rep2["edges"])} 边跨空隙相连（端点图距 {end_g2:.0f}，一维 {end_y2:.3f}），出现 {rep2["negative_eigenvalues"]} 个负特征值与 RMSE {rep2["distance_rmse"]:.3f}。'), s2)

    # Step 3: Radius 3 complete graph (21 edges) vs radius 0.9 disconnected
    s3 = {
        'r2': {'fill': RED}, 'r3': {'fill': RED},
        'r4': {'o': 1, 'fill': YELLOW},
    }
    for idx, (i, j, _) in enumerate(e2_new):
        s3[f'sc-{idx}'] = {'stroke': RED if (i == 0 and j == 6) else PURPLE}
    for idx in range(len(e3_new)):
        s3[f'e3-{idx}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'At radius {r3_rad}, all {len(rep3["edges"])} edges connect (shortcuts recolored, remaining edges added; 2D recovers the plane); at radius {r0_rad}, the graph disconnects.',
                 f'半径 {r3_rad} 补齐至全部 {len(rep3["edges"])} 边（捷径已重新着色，二维恢复平面）；半径 {r0_rad} 图不连通并停止。'), s3)

    # Step 4: Takeaway
    s4 = {'r4': {'fill': PURPLE}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for idx in range(len(e3_new)):
        s4[f'e3-{idx}'] = {'stroke': DIM}
    sc.change(bi('Isomap optimizes the centered Gram matrix of the chosen graph; a tiny eigenpair residual cannot detect a wrong neighborhood shortcut.',
                 'Isomap 只优化所选邻域图的中心化 Gram 矩阵；特征对残差极小也无法发现错误的捷径。'), s4)

    return sc


def scene_square_cycle_repeated_spectrum():
    sc = Scene(bi('Square cycle: splitting repeated eigenvalue 2',
                  '四点方环：在并列特征值 2 处截断一维'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=180, h=144,
              xlim=(-0.6, 3.6), ylim=(-1.4, 2.55),
              xticks=[], yticks=[-1, 0, 1, 2],
              ylabel=bi('eigenvalue λ', '特征值 λ'), shown=False)

    sc.line('zero', ax.X(-0.55), ax.Y(0.0), ax.X(3.55), ax.Y(0.0),
            color=GREY, sw=1.3, dash='4 3', o=0)

    y_zero = ax.Y(0.0)
    bw = 26
    cols = [BLUE, TEAL, GREY, RED]
    for i, (lv, col) in enumerate(zip(sq_vals, cols)):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(-1.4), cx, ax.Y(-1.4) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(-1.4) + 18, f'λ{i + 1}', size=13, color=GREY, weight=700, o=0)
        if abs(lv) < 1e-12:
            sc.circle(f'b-{i}', cx, y_zero, 4.2, fill=GREY, stroke=GREY, sw=1.2, o=0)
        else:
            yv = ax.Y(lv)
            top = min(y_zero, yv)
            bh = max(4.0, abs(y_zero - yv))
            sc.rect(f'b-{i}', cx - bw / 2, top, bw, bh,
                    fill=col, fill_opacity=0.78, stroke=col, sw=1.4, rx=2, o=0)

    # Vertical dashed cut line between λ1 and λ2 showing 1D split
    sc.line('cut', ax.X(0.5), ax.Y(-1.25), ax.X(0.5), ax.Y(2.4),
            color=YELLOW, sw=1.6, dash='4 3', o=0)

    # Right summary card
    sc.rect('card', 236, 54, 158, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 72, bi(f'{len(sq_pts)}-pt square (r={sq_rad})', f'{len(sq_pts)} 点方环 (r={sq_rad})'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 98, f'λ=({sq_vals[0]:.0f},{sq_vals[1]:.0f},{sq_vals[2]:.0f},{str(int(round(sq_vals[3]))).replace("-", "−")})',
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 315, 124, bi(f'orig 1D d(0,2)={d02_a:.0f}', f'原序 d(0,2)={d02_a:.0f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 315, 150, bi(f'reordered d(0,2)={d02_b:.0f}', f'重排 d(0,2)={d02_b:.0f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 315, 176, bi(f'strain ≈ {sq_strain:.4f}', f'相对 strain ≈ {sq_strain:.4f}'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Splitting a tied block can change the subspace',
               '在重复特征值处截断可能改变保留子空间'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Spectrum (2, 2, 0, -1); 2D keeps the full positive block
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'b-{i}'] = {'o': 1, 'stroke': YELLOW if i < 2 else cols[i]}
    s1.update({'zero': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'The {len(sq_pts)}-point square cycle at radius {sq_rad} has Gram eigenvalues ({sq_vals[0]:.0f}, {sq_vals[1]:.0f}, {sq_vals[2]:.0f}, {str(int(round(sq_vals[3]))).replace("-", "−")}); 2D keeps the full positive block.',
                 f'半径 {sq_rad} 的 {len(sq_pts)} 点方环 Gram 特征值为 ({sq_vals[0]:.0f}, {sq_vals[1]:.0f}, {sq_vals[2]:.0f}, {str(int(round(sq_vals[3]))).replace("-", "−")})；保留二维会收进整个正谱块。'), s1)

    # Step 2: 1D splits the tied (2, 2) block -> original order puts 0 and 2 distance 2 apart
    sc.change(bi(f'Keeping 1D splits the repeated λ = {sq_vals[0]:.0f} block; in the listed order, original points 0 and 2 sit {d02_a:.0f} units apart.',
                 f'只保留一维会切开并列的 λ = {sq_vals[0]:.0f} 块；按原顺序输入时，记录 0 与 2 相距 {d02_a:.0f}。'), {
        'b-0': {'stroke': BLUE}, 'b-1': {'stroke': TEAL}, 'r1': {'fill': BLUE},
        'cut': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Cyclic reorder (1,2,3,0) can make that same distance 0, same strain sqrt(5)/3
    sc.change(bi(f'Cyclically reordering rows as (1,2,3,0) can make that same distance {d02_b:.0f}, yet both 1D fits share relative strain √5/3 (≈ {sq_strain:.4f}).',
                 f'将行循环重排为 (1,2,3,0) 后，同一对点距离可能变为 {d02_b:.0f}，但两个一维解的相对 strain 同为 √5/3（≈ {sq_strain:.4f}）。'), {
        'cut': {'stroke': PURPLE}, 'r2': {'fill': TEAL},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Unlike a sign flip within a fixed subspace, splitting a repeated eigenvalue block can yield different pairwise distances at equal strain.',
                 '与固定子空间内的镜像翻转不同，切开并列特征值块，可能在相同 strain 下产生不同的两两距离。'), {
        'r3': {'fill': PURPLE}, 'r4': {'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('u-walkway-radius-and-shortcuts', scene_u_walkway_radius_and_shortcuts),
                 ('square-cycle-repeated-spectrum', scene_square_cycle_repeated_spectrum)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
