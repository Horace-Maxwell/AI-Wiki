import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('vicreg')
loss_gradient = ns['loss_gradient']
views = ns['views']
train = ns['train']

a, b = views()
w0 = 0.3 * np.array([[1.0, 0.3, 0.0], [0.1, 1.0, 0.2], [0.3, -0.1, 1.0]])
a0, b0 = a @ w0, b @ w0
loss0, _, _, parts0 = loss_gradient(a0, b0)
std0 = np.std(a0, axis=0, ddof=1)

n_steps = 600
w_end, _, (loss_end, _, _, parts_end) = train(n_steps)
a_end, b_end = a @ w_end, b @ w_end
std_end = np.std(a_end, axis=0, ddof=1)

c_const = np.ones((4, 3))
const_loss, c_ga, _, _ = loss_gradient(c_const, c_const)
const_gnorm = float(np.linalg.norm(c_ga))
target_std = 1.0

OUT = R / 'public' / 'anim' / 'vicreg'


def scene_three_pressures():
    sc = Scene(bi('Keeping views agreed and spread out',
                  '让视图既一致又保持分散的三条规则'), h=256)

    cx, cy, u = 100, 122, 40
    bx, bscale, bh = 212, 114.0, 20
    bys = [64, 98, 132]
    tx1 = bx + bscale * target_std
    n_pts = len(a)
    loop = [0, 1, 3, 2, 0]

    def px(v):
        return cx + u * float(v[0])

    def py(v):
        return cy - u * float(v[1])

    # All rects first so no rect ever covers text
    sc.rect('tbox', cx - u, cy - u, 2 * u, 2 * u, fill='none', stroke=GREY, sw=1.3, dash='4 3', rx=2, o=0)
    for j in range(3):
        sc.rect(f'bg-{j}', bx, bys[j], bscale * 1.32, bh, fill='#172136', stroke=DIM, sw=1.0, rx=4, o=0)
    for j in range(3):
        sc.rect(f'bar-{j}', bx, bys[j], bscale * float(std0[j]), bh, fill=BLUE, rx=4, o=0)

    # Left 2D plane elements
    sc.line('ax-h', cx - 56, cy, cx + 56, cy, stroke=DIM, width=1, o=0)
    sc.line('ax-v', cx, cy - 56, cx, cy + 56, stroke=DIM, width=1, o=0)

    q0_pts = [(px(a0[i]), py(a0[i])) for i in loop]
    qe_pts = [(px(a_end[i]), py(a_end[i])) for i in loop]
    sc.polyline('quad', q0_pts, stroke=BLUE, width=1.8, o=0)

    for i in range(n_pts):
        sc.line(f'pl-{i}', px(a0[i]), py(a0[i]), px(b0[i]), py(b0[i]), stroke=RED, width=1.6, o=0)
    for i in range(n_pts):
        sc.circle(f'db-{i}', px(b0[i]), py(b0[i]), 4.8, fill=BG, stroke=PURPLE, sw=1.8, o=0)
    for i in range(n_pts):
        sc.circle(f'da-{i}', px(a0[i]), py(a0[i]), 3.8, fill=BLUE, o=0)

    # Collapsed constant-batch marker at (1, 1)
    sc.circle('dc', cx + u, cy - u, 6.0, fill=RED, o=0)

    # Right target standard-deviation line
    sc.line('tline', tx1, 54, tx1, 162, stroke=GREY, width=1.6, dash='4 3', o=0)

    # 6 short labels, strictly clear of lines, dots and box edges
    sc.text('l-hdr', cx, 32, bi('4 items (2 views)', '4 个样本（双视图）'), size=14, fill=GREY, weight=600, o=0)
    sc.text('l-sub', cx, 206, bi('dashed box: spread 1.0', '虚线框：标准差 1.0'), size=13, fill=GREY, o=0)
    sc.text('r-hdr', 288, 32, bi('3 column spreads', '三列样本标准差'), size=14, fill=GREY, weight=600, o=0)
    sc.text('t-lbl', tx1, 178, f'{target_std:.1f}', size=13, fill=GREY, weight=600, o=0)
    sc.text('r-loss', 288, 206, bi(f'loss {loss0:.2f}', f'总损失 {loss0:.2f}'), size=14, fill=WHITE, weight=700, o=0)
    sc.text('bot', 200, 238,
            bi(f'view gap {parts_end[0]:.3f} · overlap {parts_end[2]:.3f} ✓',
               f'视图差 {parts_end[0]:.3f} · 列协方差 {parts_end[2]:.3f} ✓'),
            size=13, fill=TEAL, weight=600, o=0)

    # Step 1: Shrunk, tilted initial batch
    s1 = {
        'tbox': {'o': 1}, 'ax-h': {'o': 1}, 'ax-v': {'o': 1},
        'l-hdr': {'o': 1}, 'l-sub': {'o': 1},
        'quad': {'o': 1, 'stroke': YELLOW},
        'r-loss': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_pts):
        s1[f'pl-{i}'] = {'o': 1}
        s1[f'db-{i}'] = {'o': 1}
        s1[f'da-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Start with {n_pts} items in two views. Their features sit cramped inside the target box and tilted, giving loss {loss0:.2f}.',
                 f'先看 {n_pts} 个样本的双视图：初始特征挤在目标框内且倾斜相关，总损失为 {loss0:.2f}。'), s1)

    # Step 2: Reveal the 3 column spreads falling short of 1.0
    s2 = {
        'quad': {'stroke': BLUE},
        'r-loss': {'fill': WHITE},
        'r-hdr': {'o': 1, 'fill': YELLOW},
        'tline': {'o': 1},
        't-lbl': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_pts):
        s2[f'da-{i}'] = {'fill': BLUE}
    for j in range(3):
        s2[f'bg-{j}'] = {'o': 1}
        s2[f'bar-{j}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'VICReg checks view agreement, column spread at least {target_std:.1f}, and low overlap; all 3 columns start below {target_std:.1f}.',
                 f'VICReg 同时要求双视图一致、每列标准差至少 {target_std:.1f}、列间少重复；此时 3 列都远低于 {target_std:.1f}。'), s2)

    # Step 3: 600 updates expand, untilt, and align the pairs -> loss 0.16
    s3 = {
        'r-hdr': {'fill': GREY},
        't-lbl': {'fill': GREY},
        'quad': {'points': pts_str(qe_pts), 'stroke': TEAL},
        'r-loss': {'fill': YELLOW, 'text': bi(f'loss {loss_end:.2f} ✓', f'总损失 {loss_end:.2f} ✓')},
        'bot': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_pts):
        s3[f'pl-{i}'] = {
            'x1': px(a_end[i]), 'y1': py(a_end[i]),
            'x2': px(b_end[i]), 'y2': py(b_end[i]),
            'stroke': TEAL,
        }
        s3[f'db-{i}'] = {'cx': px(b_end[i]), 'cy': py(b_end[i])}
        s3[f'da-{i}'] = {'cx': px(a_end[i]), 'cy': py(a_end[i]), 'fill': YELLOW}
    for j in range(3):
        s3[f'bar-{j}'] = {'width': bscale * float(std_end[j]), 'fill': YELLOW}
    sc.change(bi(f'After {n_steps} updates, the {n_pts} pairs align, untilt and expand past {target_std:.1f}; total loss drops to {loss_end:.2f}.',
                 f'经 {n_steps} 次更新，{n_pts} 组配对对齐、去相关并扩展越过 {target_std:.1f}，总损失降到 {loss_end:.2f}。'), s3)

    # Step 4: Constant-batch stationary trap (loss 24.75, gradient 0)
    s4 = {
        'r-loss': {'fill': TEAL},
        'dc': {'o': 1, 'fill': YELLOW},
        'bot': {
            'fill': YELLOW,
            'text': bi(f'all identical: loss {const_loss:.2f}, gradient {const_gnorm:.0f} ✗',
                       f'全部相同：损失 {const_loss:.2f}，梯度 {const_gnorm:.0f} ✗')
        },
    }
    for i in range(n_pts):
        s4[f'da-{i}'] = {'fill': TEAL}
    for j in range(3):
        s4[f'bar-{j}'] = {'fill': TEAL}
    sc.change(bi(f'Caution: if every row starts identical, loss jumps to {const_loss:.2f} yet the gradient is {const_gnorm:.0f}, leaving it stuck.',
                 f'注意边界：若整批完全相同，损失虽高达 {const_loss:.2f}，梯度却恰好为 {const_gnorm:.0f}，无法自行推开。'), s4)

    # Step 5: Takeaway
    s5 = {
        'dc': {'fill': RED},
        'bot': {'fill': RED},
    }
    sc.change(bi('Three penalties pull views together while keeping features spread and distinct—unless the batch is already identical.',
                 '三项损失一边拉近同物双视图，一边撑开各列并减少重复——前提是整批尚未完全坍成同一常数。'), s5)

    return sc


dims = {'variance-invariance-covariance': scene_three_pressures().write(OUT, 'variance-invariance-covariance')}
print(json.dumps(dims))
