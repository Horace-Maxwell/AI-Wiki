import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('contrastive-learning')
X = ns['X']
POS, NEG = ns['POS'], ns['NEG']
n_a, n_b = abs(float(X[0, 1])), abs(float(X[2, 1]))

w0 = np.diag([0.5, 1.0])
start_loss, _, z0 = ns['objective'](w0)

w_tr = w0.copy()
n_steps = 500
for _ in range(n_steps):
    w_tr -= 0.05 * ns['objective'](w_tr)[1]
end_loss, _, z_tr = ns['objective'](w_tr)

pos_d2 = float(np.sum((z_tr[POS[0][0]] - z_tr[POS[0][1]]) ** 2))
neg_d2 = float(np.sum((z_tr[NEG[0][0]] - z_tr[NEG[0][1]]) ** 2))

col_loss, col_g, _ = ns['objective'](np.zeros((2, 2)))
col_grad = float(np.linalg.norm(col_g))

OUT = R / 'public' / 'anim' / 'contrastive-learning'
dims = {}


def scene_pair_forces_and_collapse():
    sc = Scene(bi('How pair rules pull views and erase noise',
                  '正负配对如何拉近同源并抹掉干扰'), h=256)

    ax = Axes(sc, 'ax', x=48, y=30, w=328, h=178,
              xlim=(-1.6, 1.6), ylim=(-0.85, 0.85),
              xticks=[-1.0, 0.0, 1.0], yticks=[-0.5, 0.0, 0.5],
              xlabel=bi('feature 1 (kept)', '特征 1（保留区分）'),
              equal=True, shown=False)

    # Faint initial ghost circles so final frame shows where the noisy views started
    for i in range(4):
        sc.circle(f'gh-{i}', ax.X(z0[i, 0]), ax.Y(z0[i, 1]), 3.5,
                  fill='none', stroke=DIM, stroke_width=1.2, o=0)

    # Positive pair links (0-1 and 2-3) and negative pair links (0-2 and 1-3)
    for k, (i, j) in enumerate(POS):
        sc.line(f'pos-{k}', ax.X(z0[i, 0]), ax.Y(z0[i, 1]),
                ax.X(z0[j, 0]), ax.Y(z0[j, 1]), stroke=TEAL, width=2.4, o=0)
    for k, (i, j) in enumerate(NEG):
        sc.line(f'neg-{k}', ax.X(z0[i, 0]), ax.Y(z0[i, 1]),
                ax.X(z0[j, 0]), ax.Y(z0[j, 1]), stroke=PURPLE, width=1.8, dash='5 3', o=0)

    # Four active view points and collapsed zero-weight trap at origin
    for i in range(4):
        col = BLUE if i < 2 else TEAL
        sc.circle(f'pt-{i}', ax.X(z0[i, 0]), ax.Y(z0[i, 1]), 4.8, fill=col, o=0)
    sc.circle('col-pt', ax.X(0.0), ax.Y(0.0), 5.2, fill=RED, o=0)

    # Labels placed above/below the data band (|y| <= 0.40) so no line or dot ever touches text
    sc.text('y-hdr', ax.x, ax.y - 8, bi('feature 2 (noise)', '特征 2（干扰）'),
            size=13, color=GREY, anchor='start', weight=600, o=0)
    sc.text('lbl-top', ax.X(0.0), ax.Y(0.68),
            bi(f'loss = {start_loss:.2f}', f'损失 = {start_loss:.2f}'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('lbl-col', ax.X(0.0), ax.Y(-0.68),
            bi(f'zero weights ×: loss {col_loss:.2f}, grad {col_grad:.0f}',
               f'全零权重坍塌 ×：损失 {col_loss:.2f}，梯度 {col_grad:.0f}'),
            size=13, color=RED, weight=700, o=0)

    # Step 1: Four noisy views in 2D feature space
    s1 = ax.show(1)
    s1.update({'y-hdr': {'o': 1}, 'lbl-top': {'o': 1, 'fill': YELLOW}})
    for i in range(4):
        s1[f'gh-{i}'] = {'o': 1}
        s1[f'pt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Two objects each have two noisy views: vertical offsets (±{n_a:.1f} and ±{n_b:.1f}) start with pair loss {start_loss:.2f}.',
                 f'两个对象各有两份带噪视图：纵向偏差（±{n_a:.1f} 与 ±{n_b:.1f}）下初始损失为 {start_loss:.2f}。'), s1)

    # Step 2: Declare positive pull pairs and negative push pairs
    s2 = {
        'lbl-top': {'fill': WHITE, 'text': bi('solid = pull · dashed = push', '实线 = 拉近 · 虚线 = 推远')},
        'pos-0': {'o': 1, 'stroke': YELLOW}, 'pos-1': {'o': 1, 'stroke': YELLOW},
        'neg-0': {'o': 1, 'stroke': YELLOW}, 'neg-1': {'o': 1, 'stroke': YELLOW},
    }
    for i in range(4):
        s2[f'pt-{i}'] = {'fill': BLUE if i < 2 else TEAL}
    sc.change(bi('Positive links pull same-object views together; negative links push views of different objects apart.',
                 '正样本连线把同一对象的视图拉近，负样本连线把不同对象的视图推远。'), s2)

    # Step 3: 500 updates crush vertical noise and widen horizontal separation (d^2 = 6.95)
    s3 = {
        'lbl-top': {'fill': YELLOW,
                    'text': bi(f'loss = {end_loss:.2f} · rival d² = {neg_d2:.2f} ✓',
                               f'损失 = {end_loss:.2f} · 异类距离平方 = {neg_d2:.2f} ✓')},
    }
    for k, (i, j) in enumerate(POS):
        s3[f'pos-{k}'] = {'x1': ax.X(z_tr[i, 0]), 'y1': ax.Y(z_tr[i, 1]),
                          'x2': ax.X(z_tr[j, 0]), 'y2': ax.Y(z_tr[j, 1]), 'stroke': TEAL}
    for k, (i, j) in enumerate(NEG):
        s3[f'neg-{k}'] = {'x1': ax.X(z_tr[i, 0]), 'y1': ax.Y(z_tr[i, 1]),
                          'x2': ax.X(z_tr[j, 0]), 'y2': ax.Y(z_tr[j, 1]), 'stroke': PURPLE}
    for i in range(4):
        s3[f'pt-{i}'] = {'cx': ax.X(z_tr[i, 0]), 'cy': ax.Y(z_tr[i, 1]), 'fill': YELLOW}
    sc.change(bi(f'After {n_steps} steps, partner views merge ({pos_d2:.2f} gap), rivals separate to squared distance {neg_d2:.2f}, and vertical noise vanishes.',
                 f'训练 {n_steps} 步后，同对象视图重合（间距 {pos_d2:.2f}），异对象平方距离拉到 {neg_d2:.2f}，纵向差异被抹平。'), s3)

    # Step 4: Collapsed stationary point at W = 0 (origin)
    s4 = {
        'lbl-top': {'fill': TEAL},
        'col-pt': {'o': 1, 'fill': YELLOW},
        'lbl-col': {'o': 1, 'fill': YELLOW},
    }
    for i in range(4):
        s4[f'pt-{i}'] = {'fill': TEAL}
    sc.change(bi(f'Warning: if all weights start at zero, every point collapses to the origin with bad loss {col_loss:.2f} and {col_grad:.0f} gradient.',
                 f'注意：若权重全为零，所有点都坍塌在原点，损失高达 {col_loss:.2f} 但梯度为 {col_grad:.0f}，无法逃离。'), s4)

    # Step 5: Final takeaway frame
    sc.change(bi('Pair rules decide what survives: differences inside positive pairs get erased, and making collapse costly does not guarantee escape.',
                 '配对规则决定保留什么：正对内部的差异会被抹去；让坍塌高损也不等于训练一定能逃离它。'), {
        'col-pt': {'fill': RED},
        'lbl-col': {'fill': RED},
    })

    return sc


dims['pair-forces-and-collapse'] = scene_pair_forces_and_collapse().write(OUT, 'pair-forces-and-collapse')
print(json.dumps(dims))
