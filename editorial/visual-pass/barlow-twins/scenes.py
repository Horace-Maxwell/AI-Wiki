import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('barlow-twins')
loss_gradient = ns['loss_gradient']
a, b = ns['views']()

MID_STEP = 40
w = np.array([[1., .3, 0], [.1, 1, .2], [.3, -.1, 1]])
snaps = {}
for step in range(401):
    loss, ga, gb, c = loss_gradient(a @ w, b @ w)
    if step in (0, MID_STEP, 400):
        snaps[step] = dict(loss=loss, c=c.copy(), gnorm=float(np.linalg.norm(ga)))
    if step < 400:
        w = w - 0.1 * (a.T @ ga + b.T @ gb)

const = np.ones((4, 3))
c_loss, c_ga, c_gb, c_corr = loss_gradient(const, const)
snap_const = dict(loss=c_loss, c=c_corr.copy(), gnorm=float(np.linalg.norm(c_ga)))

s0, s40, s400 = snaps[0], snaps[MID_STEP], snaps[400]

OUT = R / 'public' / 'anim' / 'barlow-twins'


def scene_correlation_training_and_trap():
    sc = Scene(bi('Training toward 1s on the diagonal, 0s off it',
                  '训练让对角线趋向 1，其余趋向 0'), h=304)

    # Left side: 3x3 cross-correlation grid (x=22..214, y=42..186)
    sc.text('m-hdr', 118, 28, bi('3×3 cross-correlation', '3×3 交叉相关矩阵'),
            size=13, fill=GREY, weight=700, o=0)

    GX, GY, CW, CH, GAP = 22, 42, 60, 42, 6
    for i in range(3):
        for j in range(3):
            x = GX + j * (CW + GAP)
            y = GY + i * (CH + GAP)
            is_diag = (i == j)
            sc.rect(f'c-{i}-{j}', x, y, CW, CH,
                    fill='#1d334a' if is_diag else '#172136',
                    stroke=TEAL if is_diag else DIM, sw=1.4, rx=5, o=0)
            v = float(s0['c'][i, j])
            sc.text(f'ct-{i}-{j}', x + CW / 2, y + CH / 2 + 5,
                    f'{abs(v) if abs(v) < 0.005 else v:.2f}',
                    size=13, fill=TEAL if is_diag else BLUE, weight=700, o=0)

    # Right side: Stage status + live Loss bar + Gradient norm readout
    RX = 232
    sc.text('st-t', RX + 74, 58, bi('Step 0 (start)', '第 0 步（初始）'),
            size=13, fill=WHITE, weight=700, o=0)

    sc.text('l-lbl', RX, 94, bi('Loss', '损失'), size=13, fill=RED, anchor='start', weight=700, o=0)
    sc.rect('l-tr', RX, 104, 148, 20, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('l-bar', RX, 104, 148, 20, fill=RED, rx=4, o=0)
    sc.text('l-val', RX + 74, 142, f"{s0['loss']:.4f}", size=13, fill=RED, weight=700, o=0)

    sc.text('g-lbl', RX + 74, 174,
            bi(f"Grad norm: {s0['gnorm']:.2f}", f"梯度大小：{s0['gnorm']:.2f}"),
            size=13, fill=PURPLE, weight=700, o=0)

    # Legend below matrix
    sc.text('leg-t', 200, 214,
            bi('Goal: diagonal → 1, off-diagonal → 0', '目标：对角线 → 1，非对角 → 0'),
            size=13, fill=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 244, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 267,
            bi('Training cleans off-diagonals; constant batch stalls',
               '训练消除非对角冗余，但常量批次会让梯度卡在 0'),
            size=13, fill=YELLOW, weight=700, o=0)

    def mat_set(mat, hi_diag=False, hi_off=False, collapsed=False):
        u = {}
        for i in range(3):
            for j in range(3):
                v = float(mat[i, j])
                txt = f'{abs(v) if abs(v) < 0.005 else v:.2f}'
                is_diag = (i == j)
                if collapsed:
                    stroke, col, fill_bg = RED, YELLOW, '#2b1b24'
                elif is_diag:
                    stroke = YELLOW if hi_diag else TEAL
                    col = YELLOW if hi_diag else TEAL
                    fill_bg = '#1d334a'
                else:
                    stroke = YELLOW if hi_off else DIM
                    col = YELLOW if hi_off else BLUE
                    fill_bg = '#172136'
                u[f'c-{i}-{j}'] = {'o': 1, 'stroke': stroke, 'fill': fill_bg}
                u[f'ct-{i}-{j}'] = {'o': 1, 'text': txt, 'fill': col}
        return u

    # Step 1: Step 0 before training
    st1 = mat_set(s0['c'], hi_off=True)
    st1.update({
        'm-hdr': {'o': 1}, 'leg-t': {'o': 1},
        'st-t': {'o': 1, 'fill': YELLOW},
        'l-lbl': {'o': 1}, 'l-tr': {'o': 1}, 'l-bar': {'o': 1, 'width': 148, 'fill': YELLOW},
        'l-val': {'o': 1, 'fill': YELLOW},
        'g-lbl': {'o': 1},
    })
    sc.change(
        bi(f'4 made-up items, each seen twice. The grid compares their 3 features. Error score, called loss: {s0["loss"]:.4f}.',
           f'4 个虚构样本，每个看两次。方格比较它们的 3 个特征。误差分数（损失）：{s0["loss"]:.4f}。'),
        st1,
    )

    # Step 2: Step 40
    st2 = mat_set(s40['c'], hi_diag=True, hi_off=True)
    st2.update({
        'st-t': {'text': bi(f'Step {MID_STEP}', f'第 {MID_STEP} 步'), 'fill': YELLOW},
        'l-bar': {'width': max(3.0, 148 * (s40['loss'] / s0['loss'])), 'fill': YELLOW},
        'l-val': {'text': f"{s40['loss']:.4f}", 'fill': YELLOW},
        'g-lbl': {'text': bi(f"Grad norm: {s40['gnorm']:.2f}", f"梯度大小：{s40['gnorm']:.2f}"), 'fill': PURPLE},
    })
    sc.change(
        bi(f'After {MID_STEP} updates, matching features score near 1, the other cells shrink, and loss drops to {s40["loss"]:.4f}.',
           f'更新 {MID_STEP} 次后，对应特征接近 1，其余格子变小，损失降到 {s40["loss"]:.4f}。'),
        st2,
    )

    # Step 3: Step 400
    st3 = mat_set(s400['c'], hi_diag=True)
    st3.update({
        'st-t': {'text': bi('Step 400 (trained)', '第 400 步（训练后）'), 'fill': YELLOW},
        'l-bar': {'width': max(3.0, 148 * (s400['loss'] / s0['loss'])), 'fill': TEAL},
        'l-val': {'text': f"{s400['loss']:.4f}", 'fill': TEAL},
        'g-lbl': {'text': bi(f"Grad norm: {s400['gnorm']:.2f}", f"梯度大小：{s400['gnorm']:.2f}"), 'fill': PURPLE},
    })
    sc.change(
        bi(f"By step 400, diagonal entries sit near 0.99, off-diagonals near 0, and loss drops to {s400['loss']:.4f}.",
           f"到第 400 步时，对角项接近 0.99，非对角接近 0，损失降到 {s400['loss']:.4f}。"),
        st3,
    )

    # Step 4: Constant-batch trap (all entries 0, loss 3.0, grad 0.0)
    st4 = mat_set(snap_const['c'], collapsed=True)
    st4.update({
        'st-t': {'text': bi('Constant batch!', '常量批次陷阱！'), 'fill': RED},
        'l-bar': {'width': 148, 'fill': RED},
        'l-val': {'text': f"{snap_const['loss']:.1f}", 'fill': RED},
        'g-lbl': {'text': bi(f"Grad norm: {snap_const['gnorm']:.1f}", f"梯度大小：{snap_const['gnorm']:.1f}"), 'fill': YELLOW},
    })
    sc.change(
        bi(f'Now give every item the same numbers. All cells turn 0 and loss jumps to {snap_const["loss"]:.1f}, yet the push to change is 0.',
           f'让所有样本的数字完全相同：格子全变 0，损失跳到 {snap_const["loss"]:.1f}，但让它改变的推力是 0。'),
        st4,
    )

    # Step 5: Takeaway (restore trained view? No, final frame shows the trap or trained — let's keep final frame showing the trained 0.99 vs constant trap? Better: keep constant batch settled to red/grey so final frame matches step 4+5!)
    st5 = mat_set(snap_const['c'], collapsed=False)
    for i in range(3):
        for j in range(3):
            st5[f'c-{i}-{j}'] = {'stroke': RED, 'fill': '#2b1b24'}
            st5[f'ct-{i}-{j}'] = {'fill': RED}
    st5.update({
        'g-lbl': {'fill': RED},
        'take-box': {'o': 1}, 'take-txt': {'o': 1},
    })
    sc.change(
        bi(f'In this small example training gets loss to {s400["loss"]:.4f}. Identical inputs score badly but give nothing to learn from.',
           f'在这个小例子里，训练把损失降到 {s400["loss"]:.4f}。输入全相同时分数很差，却没有可学的方向。'),
        st5,
    )

    return sc


dims = {'correlation-training-and-trap': scene_correlation_training_and_trap().write(OUT, 'correlation-training-and-trap')}
print(json.dumps(dims))
