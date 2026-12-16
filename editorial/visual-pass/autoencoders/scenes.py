import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('autoencoders')
x_data = ns['data']()
a0 = np.array([0.4, 0.1])
b0 = np.array([0.2, 0.3])
loss0 = ns['loss_grad'](x_data, a0, b0)[0]
rec0 = np.outer(x_data @ a0, b0)

n_steps = 1200
a_tr, b_tr, start_loss, end_loss = ns['train'](n_steps)
rec_tr = np.outer(x_data @ a_tr, b_tr)
scale_ratio = 10

held = np.array([[1.0, -1.0]])
held_rec = np.outer(held @ a_tr, b_tr)[0]
held_err = float(np.linalg.norm(held_rec - held[0]) ** 2)
hx0, hx1 = int(round(held[0, 0])), int(round(held[0, 1]))

OUT = R / 'public' / 'anim' / 'autoencoders'
dims = {}


def scene_linear_bottleneck_projection():
    sc = Scene(bi('What a narrow code keeps and drops',
                  '单数字瓶颈保留了什么又丢掉了什么'), h=258)

    # Equal aspect ratio required for 2D vectors and perpendicular projection
    ax = Axes(sc, 'ax', x=48, y=14, w=196, h=196,
              xlim=(-2.4, 2.4), ylim=(-2.4, 2.4),
              xticks=[-2, -1, 0, 1, 2], yticks=[-2, -1, 0, 1, 2],
              xlabel='x₁', equal=True, shown=False)

    # Decoder span line (starts along b0 = (0.2, 0.3), rotates to b_tr ~ (0.70, 0.70))
    def span_end(vec, lim=2.25):
        u = vec / float(np.linalg.norm(vec))
        t = lim / float(np.max(np.abs(u)))
        return (-t * float(u[0]), -t * float(u[1])), (t * float(u[0]), t * float(u[1]))

    p0_a, p0_b = span_end(b0)
    pt_a, pt_b = span_end(b_tr)
    sc.line('dec-line', ax.X(p0_a[0]), ax.Y(p0_a[1]), ax.X(p0_b[0]), ax.Y(p0_b[1]),
            stroke=PURPLE, width=2.0, o=0)

    # Reconstruction residual segments and reconstructed points
    for i in range(len(x_data)):
        sc.line(f'res-{i}', ax.X(x_data[i, 0]), ax.Y(x_data[i, 1]),
                ax.X(rec0[i, 0]), ax.Y(rec0[i, 1]), stroke=GREY, width=1.2, dash='2 2', o=0)
        sc.circle(f' in-{i}'.strip(), ax.X(x_data[i, 0]), ax.Y(x_data[i, 1]), 4.0, fill=BLUE, o=0)
        sc.circle(f'rc-{i}', ax.X(rec0[i, 0]), ax.Y(rec0[i, 1]), 3.8, fill=TEAL, o=0)

    # Unseen orthogonal point (1, -1) and its collapse onto the bottleneck line near (0, 0)
    sc.line('h-seg', ax.X(held[0, 0]), ax.Y(held[0, 1]),
            ax.X(held_rec[0]), ax.Y(held_rec[1]), stroke=RED, width=2.0, dash='4 3', o=0)
    sc.circle('h-in', ax.X(held[0, 0]), ax.Y(held[0, 1]), 4.6, fill=RED, o=0)
    sc.circle('h-rc', ax.X(held_rec[0]), ax.Y(held_rec[1]), 4.2, fill=RED, o=0)

    # Labels placed directly beside the diagonal line tip and the (1, -1) point
    sc.text('yl', ax.x - 24, ax.y + 10, 'x₂', size=13, color=GREY, o=0)
    sc.text('lbl-loss', 252, 34,
            bi(f'loss = {loss0:.2f}', f'损失 = {loss0:.2f}'),
            size=13, color=PURPLE, anchor='start', weight=700, o=0)
    sc.text('lbl-scale', 252, 56,
            bi(f'code ×{scale_ratio}: same fit', f'编码 ×{scale_ratio}：重建不变'),
            size=13, color=GREY, anchor='start', weight=600, o=0)
    sc.text('lbl-held', 252, 153,
            bi(f'({hx0}, {hx1}) err {held_err:.2f} ×', f'({hx0}, {hx1}) 误差 {held_err:.2f} ×'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Step 1: Six 2D training points
    s1 = ax.show(1)
    s1['yl'] = {'o': 1}
    for i in range(len(x_data)):
        s1[f'in-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Made-up example: six 2D points lie mainly along one diagonal, with two tiny ones slightly off it.',
                 '虚构例子：六个二维点主要沿对角线分布，另有两个小点略偏离对角线。'), s1)

    # Step 2: Untrained 1-number bottleneck projects onto tilted decoder line (loss 1.29)
    s2 = {
        'dec-line': {'o': 1, 'stroke': YELLOW},
        'lbl-loss': {'o': 1, 'fill': YELLOW},
    }
    for i in range(len(x_data)):
        s2[f'in-{i}'] = {'fill': BLUE}
        s2[f'res-{i}'] = {'o': 1}
        s2[f'rc-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Squeezing each point to one number places every output on one line; before training, loss is {loss0:.2f}.',
                 f'把每个点压缩成一个数会让重建落在同一条直线上；训练前损失为 {loss0:.2f}。'), s2)

    # Step 3: Training rotates the line onto x2 = x1 (loss 0.013), invariant to 10x code rescaling
    s3 = {
        'dec-line': {'x1': ax.X(pt_a[0]), 'y1': ax.Y(pt_a[1]),
                     'x2': ax.X(pt_b[0]), 'y2': ax.Y(pt_b[1]), 'stroke': YELLOW},
        'lbl-loss': {'fill': YELLOW, 'text': bi(f'loss = {end_loss:.3f} ✓', f'损失 = {end_loss:.3f} ✓')},
        'lbl-scale': {'o': 1},
    }
    for i in range(len(x_data)):
        s3[f'res-{i}'] = {'x2': ax.X(rec_tr[i, 0]), 'y2': ax.Y(rec_tr[i, 1])}
        s3[f'rc-{i}'] = {'cx': ax.X(rec_tr[i, 0]), 'cy': ax.Y(rec_tr[i, 1]), 'fill': YELLOW}
    sc.change(bi(f'After {n_steps} updates, the line swings onto the main diagonal (loss {end_loss:.3f}); scaling the code by {scale_ratio} and the decoder back changes nothing.',
                 f'训练 {n_steps} 步后直线转到主对角线（损失 {end_loss:.3f}）；编码放大 {scale_ratio} 倍并反向缩放解码后结果不变。'), s3)

    # Step 4: Unseen orthogonal point (1, -1) collapses near (0, 0) with squared error 2.00
    s4 = {
        'dec-line': {'stroke': TEAL},
        'lbl-loss': {'fill': TEAL},
        'h-seg': {'o': 1, 'stroke': YELLOW},
        'h-in': {'o': 1, 'fill': YELLOW},
        'h-rc': {'o': 1, 'fill': YELLOW},
        'lbl-held': {'o': 1, 'fill': YELLOW},
    }
    for i in range(len(x_data)):
        s4[f'rc-{i}'] = {'fill': TEAL}
    sc.change(bi(f'A new point ({hx0}, {hx1}) perpendicular to that line collapses near zero with squared error {held_err:.2f}.',
                 f'与该直线垂直的新点 ({hx0}, {hx1}) 被投影到原点附近，平方重建误差达 {held_err:.2f}。'), s4)

    # Step 5: Final takeaway frame
    sc.change(bi('A narrow bottleneck keeps strong directions and drops perpendicular ones, without fixing one unique scale for the code.',
                 '窄瓶颈会保留主要方向并舍弃垂直方向，但本身并不能唯一确定编码的数值尺度。'), {
        'h-seg': {'stroke': RED},
        'h-in': {'fill': RED},
        'h-rc': {'fill': RED},
        'lbl-held': {'fill': RED},
    })

    return sc


dims['linear-bottleneck-projection'] = scene_linear_bottleneck_projection().write(OUT, 'linear-bottleneck-projection')
print(json.dumps(dims))
