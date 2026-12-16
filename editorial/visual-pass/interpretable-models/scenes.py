import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('interpretable-models')
np = ns['np']
OUT = R / 'public' / 'anim' / 'interpretable-models'


def scene_sparse_readable_weights():
    w_true = ns['w_true']
    w_d = ns['w_d']
    b_d = ns['b_d']
    w_s = ns['w_s']
    b_s = ns['b_s']
    sigmoid = ns['sigmoid']
    acc = ns['acc']
    knn_predict = ns['knn_predict']

    rng1 = np.random.default_rng(2019)
    p = int(len(w_true))
    Xtr1, Xte1 = rng1.normal(size=(400, p)), rng1.normal(size=(5000, p))
    ytr1 = (rng1.random(400) < sigmoid(Xtr1 @ w_true)).astype(float)
    yte1 = (rng1.random(5000) < sigmoid(Xte1 @ w_true)).astype(float)

    acc_dense = round(float(acc(sigmoid(Xte1 @ w_d + b_d), yte1)), 3) + 0.0
    acc_sparse = round(float(acc(sigmoid(Xte1 @ w_s + b_s), yte1)), 3) + 0.0
    acc_knn = round(float(acc(knn_predict(Xtr1, ytr1, Xte1, 25), yte1)), 3) + 0.0

    nz_dense = int(np.sum(w_d != 0))
    nz_sparse = int(np.sum(w_s != 0))
    n_dropped = nz_dense - nz_sparse
    n_true = int(np.sum(w_true != 0))
    w1_true = round(float(w_true[0]), 2) + 0.0
    w1_sp = round(float(w_s[0]), 2) + 0.0
    w11_sp = round(float(w_s[10]), 2) + 0.0

    sc = Scene(
        bi('Dropping noise makes a model readable', '删去噪声权重让模型清晰可读'),
        h=292,
    )

    ax = Axes(
        sc, 'ax', x=44, y=38, w=336, h=174,
        xlim=(0.3, 20.7), ylim=(-1.35, 1.75),
        xticks=[1, 5, 9, 13, 17], yticks=[-1.0, 0.0, 1.0],
        xlabel=bi('20 candidate features (only 1–3 truly matter)', '20 个候选特征（仅 1–3 真正起作用）'),
        ylabel=bi('Weight', '权重'),
    )
    y_zero = ax.Y(0.0)
    sc.line('zline', 44, y_zero, 380, y_zero, stroke=DIM, sw=1.3, o=0)

    bw = 10.5
    # Ghost outlines of the 3 true weights (1.5, -1.0, 0.8) + 20 morphing model weight bars
    for j in range(3):
        vt = float(w_true[j])
        yt = min(y_zero, ax.Y(vt))
        ht = abs(ax.Y(vt) - y_zero)
        sc.rect(f'gt{j}', ax.X(j + 1) - bw / 2, yt, bw, ht,
                fill='none', stroke=WHITE, sw=1.4, dash='3 2', rx=2, o=0)

    for j in range(p):
        vt = float(w_true[j])
        yt = min(y_zero, ax.Y(vt))
        ht = max(1.0, abs(ax.Y(vt) - y_zero)) if vt != 0 else 0.0
        sc.rect(f'wb{j}', ax.X(j + 1) - bw / 2, yt if vt != 0 else y_zero, bw, ht,
                fill=TEAL if j < 3 else GREY, rx=2, o=0)

    # Bottom scoreboard row (y = 272, clear below xlabel at y = 246)
    sc.text('score', 200, 274,
            bi(f'True signal uses {n_true} of {p} features (x₁, x₂, x₃)',
               f'真实信号仅用到 {p} 个特征中的 {n_true} 个（x₁、x₂、x₃）'),
            size=13, fill=YELLOW, weight='bold', o=0)

    def bar_geom(val):
        if abs(val) < 1e-9:
            return y_zero, 0.0
        yv = ax.Y(float(np.clip(val, -1.32, 1.72)))
        return min(y_zero, yv), max(1.5, abs(yv - y_zero))

    # Step 1: True sparse signal (3 of 20 features)
    s1 = {
        **ax.show(),
        'zline': {'o': 1},
        'score': {'o': 1, 'fill': YELLOW},
    }
    for j in range(3):
        s1[f'wb{j}'] = {'o': 1, 'fill': YELLOW}
        s1[f'gt{j}'] = {'o': 0.5}
    sc.change(
        bi(f'In this synthetic task, only {n_true} of {p} features truly drive the outcome; '
           f'the other 17 are pure noise.',
           f'在该合成任务中，{p} 个特征里只有 {n_true} 个真正决定结果，其余 17 个全是纯噪声。'),
        s1,
    )

    # Step 2: Dense logistic regression uses all 20 weights -> clutter + 0.749 accuracy
    s2 = {
        'score': {
            'text': bi(f'Dense logistic: {nz_dense} weights, test acc {acc_dense:.3f} (25-kNN: {acc_knn:.3f})',
                       f'稠密逻辑回归：{nz_dense} 个权重，测试准确率 {acc_dense:.3f}（25近邻：{acc_knn:.3f}）'),
            'fill': YELLOW,
        },
    }
    for j in range(p):
        yb, hb = bar_geom(float(w_d[j]))
        s2[f'wb{j}'] = {
            'o': 1, 'y': yb, 'height': hb,
            'fill': BLUE if j < 3 else YELLOW,
        }
    sc.change(
        bi(f'Unpenalized logistic regression gives all {nz_dense} features nonzero weights '
           f'(test accuracy {acc_dense:.3f}; 25-nearest-neighbour gets {acc_knn:.3f}).',
           f'无惩罚逻辑回归给全部 {nz_dense} 个特征都赋了非零权重（测试准确率 {acc_dense:.3f}；25近邻为 {acc_knn:.3f}）。'),
        s2,
    )

    # Step 3: L1 penalty drops 16 noisy weights to exact zero -> 4 weights, 0.765 accuracy
    s3 = {
        'score': {
            'text': bi(f'Sparse L1: {nz_sparse} weights, test acc {acc_sparse:.3f} ✓ ({n_dropped} dropped)',
                       f'L1 稀疏模型：仅 {nz_sparse} 个权重，准确率 {acc_sparse:.3f} ✓（删去 {n_dropped} 个）'),
            'fill': YELLOW,
        },
    }
    for j in range(p):
        val = float(w_s[j])
        yb, hb = bar_geom(val)
        s3[f'wb{j}'] = {
            'y': yb, 'height': hb,
            'o': 1 if abs(val) > 1e-9 else 0,
            'fill': YELLOW if abs(val) > 1e-9 else GREY,
        }
    sc.change(
        bi(f'An L1 penalty shrinks {n_dropped} weights to exact zero, leaving {nz_sparse} terms '
           f'you can check by hand and lifting test accuracy to {acc_sparse:.3f}.',
           f'L1 惩罚把 {n_dropped} 个权重压到恰好为零，只留 {nz_sparse} 项可手算核查，测试准确率反而升至 {acc_sparse:.3f}。'),
        s3,
    )

    # Step 4: Caution — readable != causal truth (shrunk x1 +0.84 vs 1.50, spurious x11 +0.10)
    sc.change(
        bi(f'Readable is not causal: x₁ shrinks from {w1_true:.2f} to {w1_sp:.2f}, '
           f'and one noise feature (x₁₁ = +{w11_sp:.2f}) survives.',
           f'可读不等于因果：x₁ 从真值 {w1_true:.2f} 被压缩到 {w1_sp:.2f}，且残留了一个噪声特征（x₁₁ = +{w11_sp:.2f}）。'),
        {
            'wb0': {'fill': TEAL}, 'wb1': {'fill': TEAL}, 'wb2': {'fill': TEAL},
            'gt0': {'o': 1, 'stroke': YELLOW},
            'wb10': {'fill': YELLOW},
            'score': {
                'text': bi(f'Caution: x₁ shrunk ({w1_sp:.2f} vs {w1_true:.2f}); noise x₁₁ = +{w11_sp:.2f}',
                           f'注意：x₁ 被压缩（{w1_sp:.2f} 对比 {w1_true:.2f}）；残留噪声 x₁₁ = +{w11_sp:.2f}'),
                'fill': YELLOW,
            },
        },
    )

    # Step 5: Takeaway
    sc.change(
        bi(f'With {nz_sparse} weights instead of {nz_dense}, a person can audit the whole score '
           f'without losing accuracy in this run ({acc_sparse:.3f} vs {acc_dense:.3f}).',
           f'用 {nz_sparse} 个权重代替 {nz_dense} 个，人眼即可核查全部算式，且在这次运行里不牺牲准确率（{acc_sparse:.3f} 对 {acc_dense:.3f}）。'),
        {
            'gt0': {'o': 0.5, 'stroke': WHITE},
            'wb10': {'fill': PURPLE},
            'score': {
                'text': bi(f'✓ {nz_sparse} readable weights: acc {acc_sparse:.3f} (dense {acc_dense:.3f}, kNN {acc_knn:.3f})',
                           f'✓ {nz_sparse} 个可读权重：准确率 {acc_sparse:.3f}（稠密 {acc_dense:.3f}，近邻 {acc_knn:.3f}）'),
                'fill': TEAL,
            },
        },
    )

    return sc


dims = {'sparse-readable-weights': scene_sparse_readable_weights().write(OUT, 'sparse-readable-weights')}
print(json.dumps(dims))
