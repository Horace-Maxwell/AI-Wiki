import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('linear-probes')
grid = ns['grid']
features = ns['features']
fit = ns['fit']
predict = ns['predict']
labels = ns['labels']
experiment = ns['experiment']

test_pts = grid([-1.2, -0.6, 0.6, 1.2])
test_y = labels(test_pts)
prod_x = test_pts[:, 0] * test_pts[:, 1]

lam_raw, acc_raw, mse_raw, _ = experiment(False)
lam_exp, acc_exp, mse_exp, _ = experiment(True)

train_pts = grid([-1.0, -0.5, 0.5, 1.0])
n_trials = 100
rng = np.random.default_rng(19)
ctrl_scores = []
for _ in range(n_trials):
    m_ctrl = fit(features(train_pts, True), rng.permutation(labels(train_pts)), 0.01)
    y_ctrl = rng.permutation(labels(test_pts))
    pred_ctrl = np.where(predict(m_ctrl, features(test_pts, True)) >= 0, 1, -1)
    ctrl_scores.append(np.mean(pred_ctrl == y_ctrl))
acc_ctrl = float(np.mean(ctrl_scores))

pct_raw = acc_raw * 100.0
pct_exp = acc_exp * 100.0
pct_ctrl = acc_ctrl * 100.0
n_test = len(test_pts)

OUT = R / 'public' / 'anim' / 'linear-probes'


def scene_linear_readout():
    sc = Scene(bi('Testing what a straight line can read',
                  '冻结特征后，直线能读出什么'), h=256)

    cx, cy, u = 98, 124, 36
    bx, bmax, bh = 204, 168.0, 20
    y_b1, y_b2, y_b3 = 66, 118, 170

    def px(v):
        return cx + u * float(v)

    def py(v):
        return cy - u * float(v)

    # All rects first
    for k, yb in enumerate((y_b1, y_b2, y_b3)):
        sc.rect(f'bg-{k}', bx, yb, bmax, bh, fill='#172136', stroke=DIM, sw=1.0, rx=4, o=0)
    sc.rect('bar-0', bx, y_b1, bmax * acc_raw, bh, fill=RED, rx=4, o=0)
    sc.rect('bar-1', bx, y_b2, bmax * acc_exp, bh, fill=TEAL, rx=4, o=0)
    sc.rect('bar-2', bx, y_b3, bmax * acc_ctrl, bh, fill=PURPLE, rx=4, o=0)

    # Coordinate crosshairs & linear decision cut
    sc.line('ax-h', cx - 58, cy, cx + 58, cy, stroke=DIM, width=1.2, o=0)
    sc.line('ax-v', cx, cy - 54, cx, cy + 54, stroke=DIM, width=1.2, o=0)
    sc.line('cut', cx, cy - 58, cx, cy + 58, stroke=YELLOW, width=2.4, dash='4 3', o=0)

    # 16 test points: +1 filled TEAL dots, -1 hollow RED rings
    for i in range(n_test):
        x0, y0 = test_pts[i, 0], test_pts[i, 1]
        if test_y[i] > 0:
            sc.circle(f'pt-{i}', px(x0), py(y0), 3.8, fill=TEAL, o=0)
        else:
            sc.circle(f'pt-{i}', px(x0), py(y0), 4.0, fill=BG, stroke=RED, sw=1.8, o=0)

    # 6 short labels total, strictly clear of left plot [66..182] and bar rects
    sc.text('l-hdr', cx, 32, bi('Frozen features (x₁, x₂)', '冻结特征 (x₁, x₂)'), size=13, fill=GREY, weight=600, o=0)
    sc.text('r-hdr', 288, 32, bi('Test readout accuracy', '测试集读出准确率'), size=14, fill=GREY, weight=600, o=0)
    sc.text('lbl-0', 288, y_b1 - 7,
            bi(f'raw (x₁, x₂): {pct_raw:.0f}% ✗', f'原始特征：{pct_raw:.0f}% ✗'),
            size=13, fill=RED, weight=600, o=0)
    sc.text('lbl-1', 288, y_b2 - 7,
            bi(f'with product: {pct_exp:.0f}% ✓', f'加入乘积：{pct_exp:.0f}% ✓'),
            size=13, fill=TEAL, weight=600, o=0)
    sc.text('lbl-2', 288, y_b3 - 7,
            bi(f'shuffled control: {pct_ctrl:.2f}%', f'打乱标签对照：{pct_ctrl:.2f}%'),
            size=13, fill=PURPLE, weight=600, o=0)
    sc.text('bot', 200, 236,
            bi(f'product probe score error {mse_exp:.3f} vs raw {mse_raw:.2f}',
               f'乘积探针分数误差 {mse_exp:.3f}，原始为 {mse_raw:.2f}'),
            size=13, fill=GREY, weight=600, o=0)

    # Step 1: 16 frozen test points in a four-corner XOR pattern
    s1 = {'ax-h': {'o': 1}, 'ax-v': {'o': 1}, 'l-hdr': {'o': 1, 'fill': YELLOW}}
    for i in range(n_test):
        if test_y[i] > 0:
            s1[f'pt-{i}'] = {'o': 1, 'fill': YELLOW}
        else:
            s1[f'pt-{i}'] = {'o': 1}
    sc.change(bi(f'Freeze {n_test} test points in four corners: matching signs are one class (dots) and opposite signs the other (rings).',
                 f'冻结四个象限的 {n_test} 个测试点：同号为一类（实心点），异号为另一类（圆环）。'), s1)

    # Step 2: Raw (x1, x2) ridge probe gets 50% test accuracy (MSE 1.00)
    s2 = {
        'l-hdr': {'fill': GREY},
        'r-hdr': {'o': 1},
        'cut': {'o': 1, 'stroke': YELLOW},
        'bg-0': {'o': 1}, 'bar-0': {'o': 1, 'fill': YELLOW},
        'lbl-0': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_test):
        if test_y[i] > 0:
            s2[f'pt-{i}'] = {'fill': TEAL}
    sc.change(bi(f'On raw coordinates alone, the ridge linear probe gets {pct_raw:.0f}% test accuracy (error {mse_raw:.2f}): no straight line splits four corners.',
                 f'只用原始坐标时，岭线性探针测试准确率为 {pct_raw:.0f}%（误差 {mse_raw:.2f}）：一条直线分不开四角。'), s2)

    # Step 3: Product coordinate x1 * x2 folds matching signs right and opposite signs left -> 100%
    s3 = {
        'bar-0': {'fill': RED}, 'lbl-0': {'fill': RED},
        'l-hdr': {'fill': YELLOW, 'text': bi('Product axis (x₁·x₂, x₂)', '乘积坐标 (x₁·x₂, x₂)')},
        'cut': {'stroke': YELLOW},
        'bg-1': {'o': 1}, 'bar-1': {'o': 1, 'fill': YELLOW},
        'lbl-1': {'o': 1, 'fill': YELLOW},
        'bot': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_test):
        s3[f'pt-{i}'] = {'cx': px(prod_x[i])}
    sc.change(bi(f'Adding the product coordinate folds matching corners right and opposite corners left: one straight cut reaches {pct_exp:.0f}%.',
                 f'加入两坐标乘积后，同号折向右、异号折向左：同一条直线切分即可达到 {pct_exp:.0f}%。'), s3)

    # Step 4: Shuffled-label control check across 100 trials -> 50.25%
    s4 = {
        'l-hdr': {'fill': TEAL},
        'cut': {'stroke': TEAL},
        'bar-1': {'fill': TEAL}, 'lbl-1': {'fill': TEAL},
        'bot': {'fill': GREY},
        'bg-2': {'o': 1}, 'bar-2': {'o': 1, 'fill': YELLOW},
        'lbl-2': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'As a sanity check, shuffling labels across {n_trials} trials drops accuracy back to {pct_ctrl:.2f}%, near random guessing.',
                 f'作为对照检查，将标签随机打乱 {n_trials} 次后，平均准确率回落到 {pct_ctrl:.2f}%，接近随机猜测。'), s4)

    # Step 5: Takeaway
    sc.change(bi('A frozen probe tests whether a label is linearly readable—not whether it is absent, or whether the model uses it.',
                 '冻结探针只检验信息是否便于线性读出，既不证明信息缺失，也不证明原模型依赖它做决策。'), {
        'bar-2': {'fill': PURPLE},
        'lbl-2': {'fill': PURPLE},
    })

    return sc


dims = {'frozen-linear-readout': scene_linear_readout().write(OUT, 'frozen-linear-readout')}
print(json.dumps(dims))
