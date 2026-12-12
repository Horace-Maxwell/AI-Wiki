import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('multinomial-logistic')
probabilities_loss = ns['probabilities_loss']
fit = ns['fit']
predict = ns['predict']

# Scene 1 data: scores (2, 0, -1)
scores = (2.0, 0.0, -1.0)
sm_probs, _ = probabilities_loss(scores, 0)
sig_vals = tuple(1.0 / (1.0 + math.exp(-z)) for z in scores)
sig_sum = sum(sig_vals)
renorm_vals = tuple(s / sig_sum for s in sig_vals)
scores_txt = f'({int(scores[0])}, {int(scores[1])}, −{abs(int(scores[2]))})'

# Scene 2 data: article's 6-point 3-class fit
X = ((-1, -1), (-0.8, -1.2), (1, -1), (0.8, -1.2), (0, 1), (0.2, 0.8))
y = (0, 0, 1, 1, 2, 2)
n_classes = 3
n_steps = 400
pen = 0.05
model = fit(X, y, n_classes, steps=n_steps, rate=0.2, penalty=pen)
origin = (0.0, 0.0)
origin_probs = predict(model, [origin])[0][1]
train_preds = tuple(label for label, _ in predict(model, X))
assert train_preds == y
W, b = model['W'], model['bias']

# Triple-tie point where z_0(x) = z_1(x) = z_2(x)
a11, a12, c1 = W[1][0] - W[0][0], W[1][1] - W[0][1], b[0] - b[1]
a21, a22, c2 = W[2][0] - W[0][0], W[2][1] - W[0][1], b[0] - b[2]
det = a11 * a22 - a12 * a21
x_star = (c1 * a22 - a12 * c2) / det
y_star = (a11 * c2 - c1 * a21) / det

OUT = R / 'public' / 'anim' / 'multinomial-logistic'
dims = {}


def ray_end(j, k, other, x0, y0, xlim=(-1.5, 1.5), ylim=(-1.5, 1.5)):
    # Ray along z_j = z_k where z_j > z_other
    dx = -(W[k][1] - W[j][1])
    dy = W[k][0] - W[j][0]
    norm = math.hypot(dx, dy)
    dx, dy = dx / norm, dy / norm
    # Pick direction where (z_j - z_other) increases
    if (W[j][0] - W[other][0]) * dx + (W[j][1] - W[other][1]) * dy < 0:
        dx, dy = -dx, -dy
    ts = []
    if dx > 1e-9:
        ts.append((xlim[1] - x0) / dx)
    elif dx < -1e-9:
        ts.append((xlim[0] - x0) / dx)
    if dy > 1e-9:
        ts.append((ylim[1] - y0) / dy)
    elif dy < -1e-9:
        ts.append((ylim[0] - y0) / dy)
    t = min(v for v in ts if v > 0)
    return x0 + t * dx, y0 + t * dy


def scene_softmax_vs_one_vs_rest():
    sc = Scene(bi(f'Softmax vs separate sigmoids on {scores_txt}',
                  f'分数 {scores_txt} 下的 softmax 与独立 sigmoid'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 1.08),
              xticks=[], yticks=[0.0, 0.5, 1.0],
              xlabel='',
              ylabel=bi('value', '数值'), shown=False)
    sc.text('xl-t', 214, ax.Y(0) + 36, bi('class k', '类别 k'), size=13, color=GREY, o=0)

    for i in range(3):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, bi(f'Class {i}', f'类别 {i}'), size=13, color=GREY, o=0)

        y_s = ax.Y(sm_probs[i])
        sc.rect(f'bs-{i}', cx - 42, y_s, 20, ax.Y(0) - y_s,
                fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.text(f'ls-{i}', cx - 32, y_s - 6, f'{sm_probs[i]:.2f}', size=13, color=BLUE, weight=700, o=0)

        y_g = ax.Y(sig_vals[i])
        sc.rect(f'bg-{i}', cx - 10, y_g, 20, ax.Y(0) - y_g,
                fill=RED, fill_opacity=0.72, stroke=RED, sw=1.2, rx=2, o=0)
        sc.text(f'lg-{i}', cx, y_g - 6, f'{sig_vals[i]:.2f}', size=13, color=RED, weight=700, o=0)

        y_r = ax.Y(renorm_vals[i])
        sc.rect(f'br-{i}', cx + 22, y_r, 20, ax.Y(0) - y_r,
                fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.text(f'lr-{i}', cx + 32, y_r - 6, f'{renorm_vals[i]:.2f}', size=13, color=TEAL, weight=700, o=0)

    # Legend cleanly spaced with anchor='start'
    sc.rect('lg1', 84, 39, 10, 10, fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 98, 48, bi('softmax', 'softmax 概率'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 196, 39, 10, 10, fill=RED, fill_opacity=0.72, stroke=RED, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 210, 48, bi('sigmoids', '独立 sigmoid'), size=13, color=RED, anchor='start', o=0)
    sc.rect('lg3', 306, 39, 10, 10, fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg3t', 320, 48, bi('renorm', '再归一化'), size=13, color=TEAL, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'Sum: softmax = 1.00, sigmoids = {sig_sum:.4f}',
               f'总和：softmax = 1.00，独立 sigmoid = {sig_sum:.4f}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Renormalizing sigmoids ≠ joint categorical likelihood',
               '把独立 sigmoid 再归一化 ≠ 联合分类似然'),
            size=13, color=GREY, o=0)

    # Step 1: Softmax bars
    s1 = ax.show(1)
    s1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bs-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'ls-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'On scores {scores_txt}, softmax gives ({sm_probs[0]:.4f}, {sm_probs[1]:.4f}, {sm_probs[2]:.4f}) via one shared denominator summing to 1.',
                 f'对分数 {scores_txt}，softmax 通过共享分母得到 ({sm_probs[0]:.4f}, {sm_probs[1]:.4f}, {sm_probs[2]:.4f})，总和为 1。'), s1)

    # Step 2: Separate sigmoids sum to 1.6497
    s2 = {'lg2': {'o': 1}, 'lg2t': {'o': 1}, 'bar': {'o': 1}, 'bt1': {'o': 1}}
    for i in range(3):
        s2[f'bs-{i}'] = {'stroke': BLUE}
        s2[f'ls-{i}'] = {'fill': BLUE}
        s2[f'bg-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'lg-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Three separate sigmoids give ({sig_vals[0]:.4f}, {sig_vals[1]:.4f}, {sig_vals[2]:.4f}), summing to {sig_sum:.4f} instead of 1.',
                 f'三个独立 sigmoid 得到 ({sig_vals[0]:.4f}, {sig_vals[1]:.4f}, {sig_vals[2]:.4f})，总和约 {sig_sum:.4f} 而非 1。'), s2)

    # Step 3: Renormalized sigmoids differ
    s3 = {'lg3': {'o': 1}, 'lg3t': {'o': 1}, 'bt1': {'fill': GREY}}
    for i in range(3):
        s3[f'bg-{i}'] = {'stroke': RED}
        s3[f'lg-{i}'] = {'fill': RED}
        s3[f'br-{i}'] = {'o': 1, 'stroke': YELLOW}
        s3[f'lr-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Renormalizing those sigmoids produces ({renorm_vals[0]:.4f}, {renorm_vals[1]:.4f}, {renorm_vals[2]:.4f}), a different vector from softmax.',
                 f'将独立 sigmoid 再归一化得到 ({renorm_vals[0]:.4f}, {renorm_vals[1]:.4f}, {renorm_vals[2]:.4f})，与 softmax 向量不同。'), s3)

    # Step 4: Scope caveat
    s4 = {'bt2': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s4[f'br-{i}'] = {'stroke': TEAL}
        s4[f'lr-{i}'] = {'fill': TEAL}
    sc.change(bi('This compares the transformations numerically on fixed scores, not trained classifiers; renormalizing sigmoids is not a joint categorical likelihood.',
                 '这里只对固定分数做数值变换对比，不比较训练系统的准确率；把独立 sigmoid 再归一化不是联合分类似然。'), s4)

    return sc


def scene_three_class_fit_and_origin():
    sc = Scene(bi('Three-class fit and origin probabilities',
                  '三类别拟合边界与原点处的概率向量'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=156, h=152,
              xlim=(-1.5, 1.5), ylim=(-1.5, 1.5),
              xticks=[-1, 0, 1], yticks=[-1, 0, 1],
              xlabel='x₁', ylabel='x₂', shown=False)

    # Pairwise boundary rays from triple-tie point (x_star, y_star)
    for key, j, k, oth in [('b01', 0, 1, 2), ('b02', 0, 2, 1), ('b12', 1, 2, 0)]:
        ex, ey = ray_end(j, k, oth, x_star, y_star)
        sc.line(key, ax.X(x_star), ax.Y(y_star), ax.X(ex), ax.Y(ey),
                color=GREY, sw=1.6, dash='4 3', o=0)

    # Training points by class
    cols = [BLUE, TEAL, PURPLE]
    for idx, ((x1, x2), cls) in enumerate(zip(X, y)):
        sc.circle(f'pt-{idx}', ax.X(x1), ax.Y(x2), r=4.6, fill=cols[cls], stroke=cols[cls], o=0)

    # Class region labels in clear space
    sc.text('cl-0', ax.X(-1.05), ax.Y(-0.45), 'c=0', size=13, color=BLUE, weight=700, o=0)
    sc.text('cl-1', ax.X(1.05), ax.Y(-0.45), 'c=1', size=13, color=TEAL, weight=700, o=0)
    sc.text('cl-2', ax.X(-0.90), ax.Y(1.05), 'c=2', size=13, color=PURPLE, weight=700, o=0)

    # Query origin (0, 0)
    sc.circle('orig', ax.X(0.0), ax.Y(0.0), r=5.0, fill=YELLOW, stroke=WHITE, sw=1.3, o=0)

    # Right summary card
    sc.rect('card', 216, 50, 170, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 301, 70, bi(f'{n_steps} steps (λ={pen:g})', f'{n_steps} 步（λ={pen:g}）'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 301, 95, f'loss = {model["loss"]:.4f}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 301, 118, f'‖∇‖ = {model["gradient_norm"]:.1e}', size=13, color=GREY, weight=700, o=0)
    sc.text('r3', 301, 144, bi('p(0,0):', '原点 (0,0) 概率：'), size=13, color=YELLOW, weight=700, o=0)
    sc.text('r4', 301, 167, f'({origin_probs[0]:.3f}, {origin_probs[1]:.3f},',
            size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 301, 188, f'{origin_probs[2]:.3f})', size=13, color=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('6-point demo: train fit ≠ generalization or calibration',
               '六点演示：训练正确 ≠ 泛化或校准保证'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Six training points in three classes
    s1 = ax.show(1)
    for idx in range(len(X)):
        s1[f'pt-{idx}'] = {'o': 1, 'stroke': YELLOW}
    s1.update({'cl-0': {'o': 1}, 'cl-1': {'o': 1}, 'cl-2': {'o': 1}})
    sc.change(bi(f'Six authored training points span {n_classes} mutually exclusive classes in two dimensionless features.',
                 f'六个构造训练点分布于两个无量纲特征平面上的 {n_classes} 个互斥类别。'), s1)

    # Step 2: Linear decision boundaries & finite optimization state
    s2 = {'b01': {'o': 1, 'stroke': YELLOW}, 'b02': {'o': 1, 'stroke': YELLOW}, 'b12': {'o': 1, 'stroke': YELLOW},
          'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}}
    for idx, cls in enumerate(y):
        s2[f'pt-{idx}'] = {'stroke': cols[cls]}
    sc.change(bi(f'After {n_steps} steps, pairwise linear boundaries separate all {len(X)} points: loss ≈ {model["loss"]:.4f} with nonzero ‖∇‖ ≈ {model["gradient_norm"]:.1e}.',
                 f'经 {n_steps} 步迭代后，成对直线边界分开全部 {len(X)} 点：损失约 {model["loss"]:.4f}，非零梯度范数约 {model["gradient_norm"]:.1e}。'), s2)

    # Step 3: Origin prediction is a probability vector
    sc.change(bi(f'At origin (0, 0), softmax outputs ({origin_probs[0]:.3f}, {origin_probs[1]:.3f}, {origin_probs[2]:.3f}) — a probability vector, not certainty for class 2.',
                 f'在原点 (0, 0) 处，softmax 输出 ({origin_probs[0]:.3f}, {origin_probs[1]:.3f}, {origin_probs[2]:.3f})，这是概率向量而非类别 2 确定无疑。'), {
        'b01': {'stroke': GREY}, 'b02': {'stroke': GREY}, 'b12': {'stroke': GREY},
        'r1': {'fill': WHITE}, 'r2': {'fill': GREY},
        'orig': {'o': 1}, 'r3': {'o': 1}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Scope & calibration caveat
    sc.change(bi('Correct training labels do not demonstrate generalization or calibration, and a fixed step count is not an exact convergence certificate.',
                 '训练集标签全部正确不能证明泛化或校准；固定步数也不构成精确收敛证明。'), {
        'orig': {'fill': GREY, 'stroke': WHITE}, 'r3': {'fill': GREY},
        'r4': {'fill': WHITE}, 'r5': {'fill': WHITE},
        'ch': {'fill': YELLOW}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('softmax-vs-one-vs-rest', scene_softmax_vs_one_vs_rest),
                 ('three-class-fit-and-origin', scene_three_class_fit_and_origin)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
