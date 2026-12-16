import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('neural-tangent-kernel')
value_jacobian = ns['value_jacobian']
initial = ns['initial']
train_fn = ns['train']

steps_n = 20
rate_val = 0.2
theta0, x_pts, y_pts = initial()
n_params = len(theta0)
n_ex = len(x_pts)

f0, j0 = value_jacobian(theta0, x_pts)
k0 = j0 @ j0.T
k0_norm = float(np.linalg.norm(k0))

linear_end, kernel_end, nonlinear_end, _, kt_end, trace = train_fn(steps_n, rate_val)

# Trace kernel relative drift across all 20 steps
theta_cur = theta0.copy()
drifts = [0.0]
for _ in range(steps_n):
    nl_val, jac_cur = value_jacobian(theta_cur, x_pts)
    theta_cur = theta_cur - rate_val * jac_cur.T @ (nl_val - y_pts) / n_ex
    _, jac_next = value_jacobian(theta_cur, x_pts)
    kt_cur = jac_next @ jac_next.T
    drifts.append(float(np.linalg.norm(kt_cur - k0) / k0_norm))

drift_end = drifts[-1]   # 0.370353272
lin_p0, lin_p1, lin_p2 = [float(v) for v in linear_end]

xs_dense = np.linspace(-1.12, 1.12, 16)
f0_dense, _ = value_jacobian(theta0, xs_dense)
fnl_dense, _ = value_jacobian(theta_cur, xs_dense)

OUT = R / 'public' / 'anim' / 'neural-tangent-kernel'


def scene_frozen_kernel_and_drift():
    sc = Scene(bi('Turning weight updates into a coupling matrix',
                  '把权重更新变成样本间的耦合矩阵'), h=248)

    # Left panel: 3 example predictions at x = -1, 0, 1
    sc.text('hdr-l', 114, 20, bi('predictions at 3 inputs', '3 个输入处的预测'),
            size=13, fill=BLUE, weight=700, o=0)
    ax1 = Axes(sc, 'ax1', x=44, y=38, w=140, h=154,
               xlim=(-1.2, 1.2), ylim=(-1.2, 1.2),
               xticks=[-1, 0, 1], yticks=[-1, 0, 1],
               xlabel='x', shown=False)

    sc.path('curve-0',
            'M ' + ' L '.join(f'{ax1.X(float(x)):.2f},{ax1.Y(float(y)):.2f}' for x, y in zip(xs_dense, f0_dense)),
            stroke=DIM, width=1.6, dash='3 3', o=0)
    sc.path('curve-nl',
            'M ' + ' L '.join(f'{ax1.X(float(x)):.2f},{ax1.Y(float(y)):.2f}' for x, y in zip(xs_dense, fnl_dense)),
            stroke=PURPLE, width=2.0, o=0)

    for i in range(n_ex):
        xi, yi = float(x_pts[i]), float(y_pts[i])
        sc.circle(f'targ-{i}', ax1.X(xi), ax1.Y(yi), 6.4,
                  fill='none', stroke=GREY, stroke_width=1.5, stroke_dasharray='2 2', o=0)
        sc.circle(f'p0-{i}', ax1.X(xi), ax1.Y(float(f0[i])), 4.0, fill=YELLOW, o=0)
        sc.circle(f'plin-{i}', ax1.X(xi), ax1.Y(float(linear_end[i])), 5.5,
                  fill='none', stroke=BLUE, stroke_width=2.0, o=0)
        sc.circle(f'pker-{i}', ax1.X(xi), ax1.Y(float(kernel_end[i])), 3.2, fill=TEAL, o=0)
        sc.circle(f'pnl-{i}', ax1.X(xi), ax1.Y(float(nonlinear_end[i])), 4.2, fill=PURPLE, o=0)

    # Right panel: Kernel relative drift over 20 steps
    sc.text('hdr-r', 306, 20, bi('coupling matrix drift', '耦合矩阵相对漂移'),
            size=13, fill=PURPLE, weight=700, o=0)
    ax2 = Axes(sc, 'ax2', x=236, y=38, w=140, h=154,
               xlim=(0, 20), ylim=(0, 0.44),
               xticks=[0, 10, 20], yticks=[0, 0.2, 0.4],
               xlabel=bi('step', '更新步数'), shown=False)

    sc.line('drift-frozen', ax2.X(0), ax2.Y(0), ax2.X(steps_n), ax2.Y(0),
            stroke=TEAL, width=2.6, o=0)
    sc.text('lbl-frozen', 372, 180, bi('frozen: 0', '固定核：0'),
            size=13, fill=TEAL, anchor='end', weight=700, o=0)

    sc.polyline('drift-nl', [(ax2.X(t), ax2.Y(d)) for t, d in enumerate(drifts)],
                stroke=PURPLE, width=2.5, o=0)
    sc.circle('drift-dot', ax2.X(steps_n), ax2.Y(drift_end), 4.8, fill=PURPLE, o=0)
    sc.text('lbl-drift', 246, 56,
            bi(f'real net: {drift_end:.2f}', f'真实网络：{drift_end:.2f}'),
            size=13, fill=PURPLE, anchor='start', weight=700, o=0)

    # Step 1: 6-weight network initial predictions vs 3 target rings
    s1 = ax1.show(1)
    s1.update({'hdr-l': {'o': 1}, 'curve-0': {'o': 1}})
    for i in range(n_ex):
        s1[f'targ-{i}'] = {'o': 1}
        s1[f'p0-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'A {n_params}-weight network starts away from the three dashed target rings at inputs −1, 0 and 1.',
                 f'含 {n_params} 个权重的网络在输入 −1、0、1 处的初始预测离三个虚线目标圆圈还较远。'), s1)

    # Step 2: Freeze initial slopes -> 20 linearized weight updates
    s2 = {}
    for i in range(n_ex):
        s2[f'p0-{i}'] = {'fill': DIM}
        s2[f'plin-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Freezing each weight\'s starting slope, {steps_n} updates move the three predictions to {lin_p0:.2f}, {lin_p1:.2f} and {lin_p2:.2f}.',
                 f'若把每个权重的初始斜率固定不动，{steps_n} 步更新将三处预测移到 {lin_p0:.2f}、{lin_p1:.2f} 和 {lin_p2:.2f}。'), s2)

    # Step 3: 3x3 example coupling matrix K0 lands on the exact same predictions up to rounding
    s3 = ax2.show(1)
    s3.update({
        'hdr-r': {'o': 1},
        'drift-frozen': {'o': 1, 'stroke': YELLOW},
        'lbl-frozen': {'o': 1, 'fill': YELLOW},
    })
    for i in range(n_ex):
        s3[f'plin-{i}'] = {'stroke': BLUE}
        s3[f'pker-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Updating predictions directly with the {n_ex}-by-{n_ex} example coupling matrix lands in the same rings, up to rounding.',
                 f'改用 {n_ex} 乘 {n_ex} 的样本耦合矩阵直接更新预测，在舍入范围内落在同一圆环中心。'), s3)

    # Step 4: Real nonlinear network drifts by 0.37 over 20 steps
    s4 = {
        'drift-frozen': {'stroke': TEAL}, 'lbl-frozen': {'fill': TEAL},
        'curve-nl': {'o': 1, 'stroke': YELLOW},
        'drift-nl': {'o': 1, 'stroke': YELLOW},
        'drift-dot': {'o': 1, 'fill': YELLOW},
        'lbl-drift': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_ex):
        s4[f'pker-{i}'] = {'fill': TEAL}
        s4[f'pnl-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In the real curved network, slopes change as weights move: its coupling matrix drifts by {drift_end:.2f} over {steps_n} steps.',
                 f'在真实非线性网络中，斜率随权重改变：{steps_n} 步内耦合矩阵相对漂移了 {drift_end:.2f}。'), s4)

    # Step 5: Takeaway
    s5 = {
        'curve-nl': {'stroke': PURPLE},
        'drift-nl': {'stroke': PURPLE},
        'drift-dot': {'fill': PURPLE},
        'lbl-drift': {'fill': PURPLE},
    }
    for i in range(n_ex):
        s5[f'pnl-{i}'] = {'fill': PURPLE}
    sc.change(bi('The initial tangent kernel predicts frozen-slope training, while finite networks can drift away as their slopes change.',
                 '初始切线核能刻画固定斜率下的训练，而有限网络会随内部斜率改变而偏离常核近似。'), s5)

    return sc


dims = {'frozen-kernel-and-drift': scene_frozen_kernel_and_drift().write(OUT, 'frozen-kernel-and-drift')}
print(json.dumps(dims))
