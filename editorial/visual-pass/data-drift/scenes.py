import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
from animkit import *
import numpy as np

TOPIC = 'data-drift'


def build(out_dir):
    ns = article_ns(TOPIC)
    xr = ns['xr']
    w = ns['w']
    ks_stat = ns['ks_stat']

    # Advance a fresh seed-2019 generator past Parts 1-5 to reproduce Part 6's exact draws
    rng = np.random.default_rng(2019)
    for _ in [0.0, 0.1, 0.2, 0.5]:
        for n in [50, 200, 1000, 5000]:
            for _ in range(300):
                rng.normal(0, 1, n)
                rng.normal(0, 1, n)
    rng.normal(0, 1, 200000)
    rng.normal(0.02, 1, 200000)
    p_ref = [0.4, 0.3, 0.2, 0.1]
    for n in [200, 1000, 5000]:
        for _ in range(300):
            rng.multinomial(n, p_ref)
            rng.multinomial(n, p_ref)
        for _ in range(300):
            rng.multinomial(n, p_ref)
            rng.multinomial(n, p_ref)
    labels400 = np.array([1.0] * 200 + [0.0] * 200)
    for rho in [0.0, 0.6]:
        cov = np.array([[1, rho], [rho, 1]])
        for _ in range(100):
            rng.normal(0, 1, (200, 2))
            rng.multivariate_normal([0, 0], cov, 200)
            for _ in range(100):
                rng.permutation(labels400)
    rng.normal(0, 1, 5000)
    for n in [100, 1000, 100000]:
        for _ in range(100):
            rng.normal(0, 1, n)
    for delta in [0.1, 0.25, 0.5]:
        rng.normal(delta, 1, 100000)
    for _ in [0, 5]:
        for _ in range(200):
            for _ in range(50):
                rng.normal(0, 1, 500)
                rng.normal(0, 1, 500)

    def sample_p6(n, m1, m2):
        x = np.column_stack([rng.normal(m1, 1, n), rng.normal(m2, 1, n)])
        p = 1 / (1 + np.exp(-8 * x[:, 0])) / (1 + np.exp(-8 * (1.5 - x[:, 0])))
        return x, (rng.uniform(0, 1, n) < p).astype(float)

    xr_chk, _ = sample_p6(20000, 0.0, 0.0)
    assert np.allclose(xr_chk, xr), 'RNG stream diverged from article Part 6'

    x_ref, y_ref = sample_p6(20000, 0.0, 0.0)
    acc_ref = float(np.mean(((np.c_[np.ones(len(x_ref)), x_ref] @ w) > 0) == (y_ref == 1)))

    x_s2, y_s2 = sample_p6(20000, 0.0, 2.0)
    ks_x2 = float(ks_stat(xr[:, 1], x_s2[:, 1]))
    acc_x2 = float(np.mean(((np.c_[np.ones(len(x_s2)), x_s2] @ w) > 0) == (y_s2 == 1)))

    x_s1, y_s1 = sample_p6(20000, 0.5, 0.0)
    ks_x1 = float(ks_stat(xr[:, 0], x_s1[:, 0]))
    acc_x1 = float(np.mean(((np.c_[np.ones(len(x_s1)), x_s1] @ w) > 0) == (y_s1 == 1)))

    assert abs(acc_x1 - float(ns['acc'])) < 1e-12
    cut_x = float(-w[0] / w[1])

    sc = Scene(bi('Drift size does not equal model harm', '漂移幅度大未必伤模型，小漂移反而致命'), h=256)
    ax = Axes(sc, 'ax', x=44, y=26, w=192, h=188, xlim=(-2, 3.5), ylim=(-2, 4),
              xticks=[-2, 0, 2], yticks=[-2, 0, 2, 4],
              xlabel=bi('key feature x_1', '关键特征 x_1'),
              ylabel=bi('unused x_2', '无关特征 x_2'), equal=True)

    # Regions in (x_1, x_2)
    sc.rect('band-pos', ax.X(0), ax.Y(4), ax.X(1.5) - ax.X(0), ax.Y(-2) - ax.Y(4),
            fill=TEAL, rx=0, fill_opacity=0.14, o=0)
    sc.line('ln-0', ax.X(0), ax.Y(-2), ax.X(0), ax.Y(4), stroke=TEAL, width=1.2, dash='3 3', o=0)
    sc.line('ln-15', ax.X(1.5), ax.Y(-2), ax.X(1.5), ax.Y(4), stroke=TEAL, width=1.2, dash='3 3', o=0)

    sc.rect('band-err', ax.X(1.5), ax.Y(4), ax.X(3.5) - ax.X(1.5), ax.Y(-2) - ax.Y(4),
            fill=RED, rx=0, fill_opacity=0.14, o=0)
    sc.line('ln-cut', ax.X(cut_x), ax.Y(-2), ax.X(cut_x), ax.Y(4), stroke=YELLOW, width=2.2, o=0)

    # Pick 24 representative points from xr that fit nicely even after +2 on x_2 or +0.5 on x_1
    mask = (xr[:, 0] > -1.5) & (xr[:, 0] < 2.2) & (xr[:, 1] > -1.5) & (xr[:, 1] < 1.6)
    cand = xr[mask]
    # Ensure a clear subset lands in [1.05, 2.0] so +0.5 pushes several points across 1.5
    idx_normal = np.where((cand[:, 0] <= 1.05))[0][:16]
    idx_edge = np.where((cand[:, 0] > 1.05) & (cand[:, 0] < 1.85) & (cand[:, 1] < 0.8))[0][:8]
    pts = np.vstack([cand[idx_normal], cand[idx_edge]])

    for i, (px, py) in enumerate(pts):
        sc.circle(f'p0-{i}', ax.X(px), ax.Y(py), 2.8, fill=BLUE, o=0)
        sc.circle(f'p2-{i}', ax.X(px), ax.Y(py + 2.0), 2.8, fill=YELLOW, o=0)
        sc.circle(f'p1-{i}', ax.X(px + 0.5), ax.Y(py), 3.0, fill=YELLOW if px + 0.5 > 1.5 else BLUE, o=0)

    sc.arrow('arr-up', ax.X(-0.7), ax.Y(0.1), ax.X(-0.7), ax.Y(1.95), stroke=YELLOW, width=2.2, o=0)
    sc.arrow('arr-rt', ax.X(0.75), ax.Y(-1.2), ax.X(1.95), ax.Y(-1.2), stroke=YELLOW, width=2.2, o=0)

    # Side callout cards (x = 246..392, w = 146, cx = 319)
    cx, cw = 319, 146
    sc.rect('c-x2', cx - cw / 2, 28, cw, 54, fill=BG, stroke=YELLOW, stroke_width=1.6, rx=6, o=0)
    sc.text('c-x2-1', cx, 49, bi(f'x_2 +2: KS {ks_x2:.3f}', f'x_2 +2: KS {ks_x2:.3f}'),
            size=13, fill=YELLOW, weight='600', o=0)
    sc.text('c-x2-2', cx, 69, bi(f'acc {acc_x2:.3f} ✓ safe', f'准确率 {acc_x2:.3f} ✓ 无害'),
            size=13, fill=WHITE, o=0)

    sc.rect('c-ref', cx - cw / 2, 94, cw, 54, fill=BG, stroke=YELLOW, stroke_width=1.6, rx=6, o=0)
    sc.text('c-ref-1', cx, 115, bi('Reference cloud', '初始参照数据'),
            size=13, fill=YELLOW, weight='600', o=0)
    sc.text('c-ref-2', cx, 135, bi('0 < x_1 < 1.5 is +', '0 < x_1 < 1.5 为正类'),
            size=13, fill=WHITE, o=0)

    sc.rect('c-x1', cx - cw / 2, 160, cw, 54, fill=BG, stroke=YELLOW, stroke_width=1.6, rx=6, o=0)
    sc.text('c-x1-1', cx, 181, bi(f'x_1 +0.5: KS {ks_x1:.3f}', f'x_1 +0.5: KS {ks_x1:.3f}'),
            size=13, fill=YELLOW, weight='600', o=0)
    sc.text('c-x1-2', cx, 201, bi(f'acc {acc_x1:.3f} ✗ hurts', f'准确率 {acc_x1:.3f} ✗ 受损'),
            size=13, fill=WHITE, o=0)

    # Step 1: Reference cloud & true positive vertical band
    s1 = ax.show(1)
    s1.update({
        'band-pos': {'o': 1},
        'ln-0': {'o': 1, 'stroke': YELLOW},
        'ln-15': {'o': 1, 'stroke': YELLOW},
        'c-ref': {'o': 1, 'stroke': YELLOW},
        'c-ref-1': {'o': 1, 'fill': YELLOW},
        'c-ref-2': {'o': 1},
    })
    for i in range(len(pts)):
        s1[f'p0-{i}'] = {'o': 0.85}
    sc.change(bi(
        'True positives sit in the vertical band where x_1 lies between 0 and 1.5; feature x_2 does not affect the label.',
        '真实正类集中在 x_1 位于 0 到 1.5 之间的竖直带内；特征 x_2 对标签没有任何影响。'
    ), s1)

    # Step 2: Linear model cut at ~0.3 and blind zone past 1.5
    sc.step(bi(
        f'A linear model learns one cut near {cut_x:.1f}, scoring {acc_ref:.3f} accuracy on reference data since few points sit past 1.5.',
        f'线性模型只在 {cut_x:.1f} 附近学到一道切线；因超过 1.5 的点很少，参照数据准确率为 {acc_ref:.3f}。'
    ),
        ln__0={'stroke': TEAL},
        ln__15={'stroke': RED},
        band__err={'o': 1},
        ln__cut={'o': 1, 'stroke': YELLOW},
        c__ref={'stroke': BLUE},
        c__ref__1={'fill': BLUE},
        c__ref__2={'text': bi(f'acc {acc_ref:.3f} (cut {cut_x:.1f})', f'准确率 {acc_ref:.3f} (切 {cut_x:.1f})'), 'fill': YELLOW},
    )

    # Step 3: Strong drift in unused x_2 (+2.0 sd, KS 0.685 -> acc 0.821)
    s3 = {
        'ln-cut': {'stroke': PURPLE},
        'c-ref-2': {'fill': WHITE},
        'arr-up': {'o': 1, 'stroke': YELLOW},
        'c-x2': {'o': 1, 'stroke': YELLOW},
        'c-x2-1': {'o': 1, 'fill': YELLOW},
        'c-x2-2': {'o': 1},
    }
    for i in range(len(pts)):
        s3[f'p0-{i}'] = {'o': 0.25}
        s3[f'p2-{i}'] = {'o': 0.9, 'fill': YELLOW}
    sc.change(bi(
        f'Shifting unused feature up by 2 standard deviations gives huge KS drift, {ks_x2:.3f}, yet accuracy stays {acc_x2:.3f}.',
        f'把无关特征上移 2 个标准差会产生高达 {ks_x2:.3f} 的 KS 漂移，但数据平行于切线移动，准确率仍有 {acc_x2:.3f}。'
    ), s3)

    # Step 4: Weak drift in key x_1 (+0.5 sd, KS 0.197 -> acc 0.731)
    s4 = {
        'arr-up': {'stroke': TEAL, 'o': 0.55},
        'c-x2': {'stroke': TEAL},
        'c-x2-1': {'fill': TEAL},
        'c-x2-2': {'fill': TEAL},
        'arr-rt': {'o': 1, 'stroke': YELLOW},
        'c-x1': {'o': 1, 'stroke': YELLOW},
        'c-x1-1': {'o': 1, 'fill': YELLOW},
        'c-x1-2': {'o': 1},
    }
    for i, (px, _) in enumerate(pts):
        s4[f'p2-{i}'] = {'o': 0.28, 'fill': TEAL}
        s4[f'p1-{i}'] = {'o': 0.95, 'fill': YELLOW if px + 0.5 > 1.5 else BLUE}
    sc.change(bi(
        f'Shifting the key feature right by 0.5 gives smaller KS drift, {ks_x1:.3f}, but pushes data past 1.5: accuracy falls to {acc_x1:.3f}.',
        f'把关键特征右移 0.5 仅产生 {ks_x1:.3f} 的 KS 漂移，却把数据推过 1.5 的误判区，准确率跌至 {acc_x1:.3f}。'
    ), s4)

    # Step 5: Takeaway comparison
    s5 = {
        'arr-up': {'o': 0.9},
        'arr-rt': {'stroke': RED},
        'c-x1': {'stroke': RED},
        'c-x1-1': {'fill': RED},
        'c-x1-2': {'fill': RED},
    }
    for i, (px, _) in enumerate(pts):
        s5[f'p2-{i}'] = {'o': 0.55}
        if px + 0.5 > 1.5:
            s5[f'p1-{i}'] = {'fill': RED}
    sc.change(bi(
        'A drift test measures input change, not harm. Harm depends on whether new data move into regions where the model is wrong.',
        '漂移检验只度量输入变了多少，不代表伤害大小；真正的伤害取决于新数据是否移入模型的误判区。'
    ), s5)

    sc.write(out_dir, 'drift-size-vs-harm')


if __name__ == '__main__':
    build(Path(__file__).resolve().parents[3] / 'public' / 'anim' / TOPIC)
