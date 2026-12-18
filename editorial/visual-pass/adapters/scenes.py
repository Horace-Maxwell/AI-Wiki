import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('adapters')
forward = ns['forward']
teacher_fn = ns['teacher']
init_fn = ns['initialize']
p_trained, x_train, y_train, history = ns['train']()
demo_res = ns['demo']()

p_init = init_fn()
pred_init, _ = forward(p_init, x_train)

design = np.c_[x_train, np.ones(len(x_train))]
affine_w = np.linalg.lstsq(design, y_train, rcond=None)[0]
pred_aff = design @ affine_w
pred_tr, _ = forward(p_trained, x_train)

loss_init = float(history[0]['loss'])
loss_aff = float(demo_res['affine_training_loss'])
loss_tr = float(history[-1]['loss'])
nonaff = float(demo_res['nonaffinity'])

t_vals = np.linspace(-1.0, 1.0, 13)


def eval_map(pts, mode):
    if mode == 'init':
        out, _ = forward(p_init, pts)
        return out
    if mode == 'aff':
        return np.c_[pts, np.ones(len(pts))] @ affine_w
    out, _ = forward(p_trained, pts)
    return out


OUT = R / 'public' / 'anim' / 'adapters'
dims = {}


def scene_bottleneck_grid_bend():
    sc = Scene(bi('How a narrow detour bends a frozen 2D grid',
                  '窄支路如何弯曲冻结的二维网格'), h=304)

    ax = Axes(sc, 'ax', x=42, y=28, w=188, h=180,
              xlim=(-1.9, 2.2), ylim=(-1.95, 1.35),
              xticks=[-1, 0, 1, 2], yticks=[-1, 0, 1],
              xlabel=bi('coordinate 1', '第一坐标'),
              ylabel=bi('coordinate 2', '第二坐标'),
              shown=False, equal=True)

    # 6 grid lines (3 horizontal b=-1,0,1 and 3 vertical a=-1,0,1)
    line_specs = []
    for idx, b in enumerate([-1.0, 0.0, 1.0]):
        pts = np.c_[t_vals, np.full_like(t_vals, b)]
        lid = f'gh-{idx}'
        p0 = eval_map(pts, 'init')
        sc.polyline(lid, ax.pts(p0[:, 0], p0[:, 1]), color=BLUE, sw=1.8, o=0)
        line_specs.append((lid, pts))
    for idx, a in enumerate([-1.0, 0.0, 1.0]):
        pts = np.c_[np.full_like(t_vals, a), t_vals]
        lid = f'gv-{idx}'
        p0 = eval_map(pts, 'init')
        sc.polyline(lid, ax.pts(p0[:, 0], p0[:, 1]), color=BLUE, sw=1.8, o=0)
        line_specs.append((lid, pts))

    # 9 target open rings (y_train) and 9 moving prediction dots
    for i in range(len(y_train)):
        sc.circle(f'tgt-{i}', ax.X(y_train[i, 0]), ax.Y(y_train[i, 1]), 5.4,
                  fill='none', stroke=TEAL, sw=1.8, o=0)
    for i in range(len(x_train)):
        sc.circle(f'pt-{i}', ax.X(pred_init[i, 0]), ax.Y(pred_init[i, 1]), 3.5,
                  fill=BLUE, o=0)

    # Right summary card
    sc.rect('card', 246, 38, 140, 166, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 60, bi('9-point error', '9 点平均误差'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 88, bi(f'start: {loss_init:.3f}', f'初始: {loss_init:.3f}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 316, 116, bi(f'linear: {loss_aff:.4f}', f'仿射: {loss_aff:.4f}'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r3', 316, 144, bi(f'adapter: {loss_tr:.4f}', f'适配器: {loss_tr:.4f}'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 316, 172, bi(f'gap: {nonaff:.3f}', f'非仿射差: {nonaff:.3f}'),
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 18 + 5,
            bi('A nonlinear detour bends space; one matrix cannot',
               '非线性支路能弯曲网格，单一矩阵无法合并替代'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial identity grid vs curved targets
    s1 = ax.show(1)
    for lid, _ in line_specs:
        s1[lid] = {'o': 0.85, 'stroke': YELLOW}
    for i in range(len(y_train)):
        s1[f'tgt-{i}'] = {'o': 1}
        s1[f'pt-{i}'] = {'o': 1, 'fill': YELLOW}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this synthetic 9-point example, the detour starts at zero, leaving inputs on the square grid (error {loss_init:.3f}).',
                 f'在这个 9 点合成例子里，支路起初输出为零，输入留在原方格上（误差 {loss_init:.3f}）。'), s1)

    # Step 2: Best affine fit keeps straight lines and misses curved targets
    s2 = {'r1': {'fill': BLUE}, 'r2': {'o': 1, 'fill': YELLOW}}
    for lid, pts in line_specs:
        pa = eval_map(pts, 'aff')
        s2[lid] = {'points': pts_str(ax.pts(pa[:, 0], pa[:, 1])), 'stroke': YELLOW}
    for i in range(len(x_train)):
        s2[f'pt-{i}'] = {'cx': ax.X(pred_aff[i, 0]), 'cy': ax.Y(pred_aff[i, 1]), 'fill': YELLOW}
    sc.change(bi(f'The best single matrix plus shift keeps grid lines straight and lands slightly off the teal rings (error {loss_aff:.4f}).',
                 f'最佳单一矩阵加平移只能让网格保持笔直，略微偏离青色圆环目标（误差 {loss_aff:.4f}）。'), s2)

    # Step 3: Trained 7-parameter nonlinear bottleneck bends grid onto all 9 targets
    s3 = {'r2': {'fill': RED}, 'r3': {'o': 1, 'fill': YELLOW}}
    for lid, pts in line_specs:
        pt = eval_map(pts, 'tr')
        s3[lid] = {'points': pts_str(ax.pts(pt[:, 0], pt[:, 1])), 'stroke': YELLOW}
    for i in range(len(x_train)):
        s3[f'pt-{i}'] = {'cx': ax.X(pred_tr[i, 0]), 'cy': ax.Y(pred_tr[i, 1]), 'fill': YELLOW}
    sc.change(bi(f'Adding the trained 1-unit nonlinear detour bends the grid so all 9 dots land inside their targets (error {loss_tr:.4f}).',
                 f'加上训练好的单单元非线性支路后，网格弯曲，9 个点全部落入目标（误差 {loss_tr:.4f}）。'), s3)

    # Step 4: Nonaffinity check
    s4 = {'r3': {'fill': PURPLE}, 'r4': {'o': 1, 'fill': YELLOW}}
    for lid, _ in line_specs:
        s4[lid] = {'stroke': YELLOW if lid == 'gh-1' else PURPLE, 'sw': 2.8 if lid == 'gh-1' else 1.6}
    for i in range(len(x_train)):
        s4[f'pt-{i}'] = {'fill': PURPLE}
    sc.change(bi(f'The lines now curve, which one matrix never does. A four-point check agrees (gap {nonaff:.3f}): this detour cannot fold into one matrix.',
                 f'网格线弯了，单一矩阵做不到。四点检验也确认（差值 {nonaff:.3f}）：这条支路无法并入一个矩阵。'), s4)

    # Step 5: Takeaway
    sc.change(bi('In this small example, a fixed main path plus a narrow nonlinear detour fits curves that one merged matrix cannot.',
                 '在这个小例子里，固定主路径并学习窄非线性支路，能拟合线性合并无法表示的弯曲变化。'), {
        'r4': {'fill': TEAL}, 'gh-1': {'stroke': PURPLE, 'sw': 1.8},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['bottleneck-grid-bend'] = scene_bottleneck_grid_bend().write(OUT, 'bottleneck-grid-bend')
print(json.dumps(dims))
