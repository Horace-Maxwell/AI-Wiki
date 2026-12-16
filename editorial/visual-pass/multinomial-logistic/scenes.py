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
    dx = -(W[k][1] - W[j][1])
    dy = W[k][0] - W[j][0]
    norm = math.hypot(dx, dy)
    dx, dy = dx / norm, dy / norm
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
    sc = Scene(bi(f'Joint softmax vs sigmoids on {scores_txt}',
                  f'分数 {scores_txt}：联合与独立概率'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 1.08),
              xticks=[], yticks=[0.0, 0.5, 1.0],
              xlabel='',
              ylabel=bi('output', '输出值'), shown=False)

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
                fill=PURPLE, fill_opacity=0.72, stroke=PURPLE, sw=1.2, rx=2, o=0)
        sc.text(f'lg-{i}', cx, y_g - 6, f'{sig_vals[i]:.2f}', size=13, color=PURPLE, weight=700, o=0)

        y_r = ax.Y(renorm_vals[i])
        sc.rect(f'br-{i}', cx + 22, y_r, 20, ax.Y(0) - y_r,
                fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.text(f'lr-{i}', cx + 32, y_r - 6, f'{renorm_vals[i]:.2f}', size=13, color=TEAL, weight=700, o=0)

    # Legend clear of ylabel
    sc.rect('lg1', 106, 39, 10, 10, fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 120, 48, bi('joint', '联合概率'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 186, 39, 10, 10, fill=PURPLE, fill_opacity=0.72, stroke=PURPLE, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 200, 48, bi('separate', '独立曲线'), size=13, color=PURPLE, anchor='start', o=0)
    sc.rect('lg3', 284, 39, 10, 10, fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg3t', 298, 48, bi('rescaled', '事后重缩放'), size=13, color=TEAL, anchor='start', o=0)

    sc.rect('bar', 16, 232, 368, 56, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 254,
            bi(f'Totals: joint = 1.00, separate = {sig_sum:.4f}',
               f'总和：联合概率 = 1.00，独立曲线 = {sig_sum:.4f}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 276,
            bi('Rescaling 3 separate scores ≠ 1 joint fit',
               '事后把三数除总和 ≠ 联合多类训练'),
            size=13, color=GREY, o=0)

    # Step 1: Joint softmax bars
    s1 = ax.show(1)
    s1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bs-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'ls-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this made-up three-class example with scores {scores_txt}, joint softmax shares one denominator so the three chances add to 1.',
                 f'在这个三类别虚构例子里，对分数 {scores_txt}，联合 softmax 共用一个分母，使三类概率之和恰好为 1。'), s1)

    # Step 2: Separate sigmoids sum to 1.6497
    s2 = {'lg2': {'o': 1}, 'lg2t': {'o': 1}, 'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s2[f'bs-{i}'] = {'stroke': BLUE}
        s2[f'ls-{i}'] = {'fill': BLUE}
        s2[f'bg-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'lg-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Running each score through its own S-curve gives ({sig_vals[0]:.2f}, {sig_vals[1]:.2f}, {sig_vals[2]:.2f}), which adds up to {sig_sum:.4f} instead of one.',
                 f'若把每个分数单独放进各自的 S 形曲线，会得到 ({sig_vals[0]:.2f}, {sig_vals[1]:.2f}, {sig_vals[2]:.2f})，总和高达 {sig_sum:.4f} 而非一。'), s2)

    # Step 3: Rescaled sigmoids still differ
    s3 = {'lg3': {'o': 1}, 'lg3t': {'o': 1}, 'bt1': {'fill': WHITE}}
    for i in range(3):
        s3[f'bg-{i}'] = {'stroke': PURPLE}
        s3[f'lg-{i}'] = {'fill': PURPLE}
        s3[f'br-{i}'] = {'o': 1, 'stroke': YELLOW}
        s3[f'lr-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Dividing those separate outputs by their sum gives ({renorm_vals[0]:.2f}, {renorm_vals[1]:.2f}, {renorm_vals[2]:.2f}), still far from joint softmax ({sm_probs[0]:.2f} on the top class).',
                 f'即使事后除以总和重缩放，也只得到 ({renorm_vals[0]:.2f}, {renorm_vals[1]:.2f}, {renorm_vals[2]:.2f})，仍与联合概率（首类 {sm_probs[0]:.2f}）明显不同。'), s3)

    # Step 4: Takeaway & scope caveat
    s4 = {'bt1': {'fill': YELLOW}, 'bt2': {'o': 1}}
    for i in range(3):
        s4[f'br-{i}'] = {'stroke': TEAL}
        s4[f'lr-{i}'] = {'fill': TEAL}
    sc.change(bi('In this fixed-score example, rescaling independent binary curves does not match joint softmax, and this is not a contest of trained models.',
                 '在这个固定分数小例子里，事后重缩放独立二元曲线并不等于联合多类概率，这也不是已训练模型的竞赛。'), s4)

    return sc


def scene_three_class_fit_and_origin():
    sc = Scene(bi('Three-class boundaries and origin odds',
                  '三类别直线边界与原点的混合概率'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=156, h=152,
              xlim=(-1.5, 1.5), ylim=(-1.5, 1.5),
              xticks=[-1, 0, 1], yticks=[-1, 0, 1],
              xlabel='x₁', ylabel='x₂', shown=False)

    for key, j, k, oth in [('b01', 0, 1, 2), ('b02', 0, 2, 1), ('b12', 1, 2, 0)]:
        ex, ey = ray_end(j, k, oth, x_star, y_star)
        sc.line(key, ax.X(x_star), ax.Y(y_star), ax.X(ex), ax.Y(ey),
                color=GREY, sw=1.6, dash='4 3', o=0)

    cols = [BLUE, TEAL, PURPLE]
    for idx, ((x1, x2), cls) in enumerate(zip(X, y)):
        sc.circle(f'pt-{idx}', ax.X(x1), ax.Y(x2), r=4.6, fill=cols[cls], stroke=cols[cls], o=0)

    sc.text('cl-0', ax.X(-0.95), ax.Y(-0.45), bi('class 0', '类别 0'), size=13, color=BLUE, weight=700, o=0)
    sc.text('cl-1', ax.X(0.95), ax.Y(-0.45), bi('class 1', '类别 1'), size=13, color=TEAL, weight=700, o=0)
    sc.text('cl-2', ax.X(-0.80), ax.Y(1.08), bi('class 2', '类别 2'), size=13, color=PURPLE, weight=700, o=0)

    sc.circle('orig', ax.X(0.0), ax.Y(0.0), r=5.0, fill=WHITE, stroke=WHITE, sw=1.3, o=0)

    # Right summary card
    sc.rect('card', 216, 50, 170, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 301, 70, bi(f'{n_steps} steps (λ = {pen:g})', f'{n_steps} 步（λ = {pen:g}）'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 301, 95, bi(f'loss = {model["loss"]:.4f}', f'损失 = {model["loss"]:.4f}'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 301, 118, bi(f'leftover slope = {model["gradient_norm"]:.1e}', f'剩余斜率 = {model["gradient_norm"]:.1e}'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r3', 301, 144, bi('At origin (0, 0):', '原点 (0, 0) 概率：'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 301, 167, f'({origin_probs[0]:.3f}, {origin_probs[1]:.3f},',
            size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 301, 188, f'{origin_probs[2]:.3f})', size=13, color=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('6-point fit ≠ new-data accuracy or true odds',
               '六点拟合全对 ≠ 新数据泛化或概率已校准'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Six training points in three classes
    s1 = ax.show(1)
    for idx in range(len(X)):
        s1[f'pt-{idx}'] = {'o': 1, 'stroke': YELLOW}
    s1.update({'cl-0': {'o': 1}, 'cl-1': {'o': 1}, 'cl-2': {'o': 1}})
    sc.change(bi(f'In this made-up two-feature dataset, {len(X)} training points fall into {n_classes} separate classes.',
                 f'在这个二维特征虚构数据集里，{len(X)} 个训练点分属 {n_classes} 个互斥类别。'), s1)

    # Step 2: Straight decision boundaries & finite optimization state
    s2 = {'b01': {'o': 1, 'stroke': YELLOW}, 'b02': {'o': 1, 'stroke': YELLOW}, 'b12': {'o': 1, 'stroke': YELLOW},
          'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}}
    for idx, cls in enumerate(y):
        s2[f'pt-{idx}'] = {'stroke': cols[cls]}
    sc.change(bi(f'After {n_steps} steps, straight lines separate all six points (loss {model["loss"]:.4f}). The leftover slope {model["gradient_norm"]:.1e} is tiny but not exactly zero.',
                 f'经 {n_steps} 步更新，直线边界分开了全部六个点（损失 {model["loss"]:.4f}）。剩下的斜率 {model["gradient_norm"]:.1e} 很小但不为零：训练并没有精确收敛。'), s2)

    # Step 3: Origin prediction is an uncertain probability split
    sc.change(bi(f'At the center origin, the model outputs chances ({origin_probs[0]:.3f}, {origin_probs[1]:.3f}, {origin_probs[2]:.3f})—a split vote, not certainty for the top class.',
                 f'在正中心原点处，模型给出三类概率 ({origin_probs[0]:.3f}, {origin_probs[1]:.3f}, {origin_probs[2]:.3f})——只是倾向最高一类，并非十拿九稳。'), {
        'b01': {'stroke': GREY}, 'b02': {'stroke': GREY}, 'b12': {'stroke': GREY},
        'r1': {'fill': WHITE}, 'r2': {'fill': GREY},
        'orig': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Scope & calibration caveat
    sc.change(bi('In this tiny six-point example, fitting every training label proves neither accuracy on new data nor that its chances are reliable.',
                 '在这个六点小例子里，训练集全部判对既不能证明新数据上的泛化能力，也不代表输出的概率可靠。'), {
        'orig': {'fill': WHITE, 'stroke': WHITE}, 'r3': {'fill': GREY},
        'r4': {'fill': WHITE}, 'r5': {'fill': WHITE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('softmax-vs-one-vs-rest', scene_softmax_vs_one_vs_rest),
                 ('three-class-fit-and-origin', scene_three_class_fit_and_origin)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
