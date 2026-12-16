import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
from animkit import *
import numpy as np

TOPIC = 'concept-drift'


def build(out_dir):
    ns = article_ns(TOPIC)
    fit = ns['fit']
    predict = ns['predict']
    ks_pvalue = ns['ks_pvalue']
    CONCEPTS = ns['CONCEPTS']
    NOISE = ns['NOISE']

    # Reproduce Part 1's exact seed-2014 draws and verify against ns['base']
    rng1 = np.random.default_rng(2014)

    def stream1(kind, n=4000, t0=2000):
        x = rng1.normal(0, 1, (n, 2))
        flip = rng1.uniform(0, 1, n) < NOISE
        t = np.arange(n)
        a, b = np.array(CONCEPTS['A']), np.array(CONCEPTS['B'])
        w = np.tile(a, (n, 1)) if kind == 'none' else np.where((t >= t0)[:, None], b, a)
        y = (np.sum(x * w, axis=1) > 0).astype(float)
        return x, np.where(flip, 1 - y, y)

    base1 = fit(*stream1('none', n=2000))
    assert np.allclose(base1, ns['base']), 'Part 1 model diverged from article'
    xp, yp = stream1('sudden')
    err_p1 = (predict(base1, xp) != yp).astype(float)
    _, p_ks1 = ks_pvalue(xp[1000:2000, 0], xp[2000:3000, 0])
    _, p_ks2 = ks_pvalue(xp[1000:2000, 1], xp[2000:3000, 1])
    err_before = float(err_p1[:2000].mean())
    err_after = float(err_p1[2000:].mean())

    # Part 3 DDM error on segment B (1500..3000) directly from ns
    e_ddm = np.asarray(ns['run_ddm'](), dtype=float)
    err_ddm_b = float(e_ddm[1500:3000].mean())
    ddm_delay = 60  # printed in Part 2 sudden DDM row

    sc = Scene(bi('Rule rotates while inputs look identical', '输入分布不变，真实规律却悄然旋转'), h=254)
    ax = Axes(sc, 'ax', x=44, y=26, w=186, h=186, xlim=(-2.5, 2.5), ylim=(-2.5, 2.5),
              xticks=[-2, 0, 2], yticks=[-2, 0, 2],
              xlabel=bi('feature x_1', '特征 x_1'),
              ylabel=bi('feature x_2', '特征 x_2'), equal=True)

    # Select 32 clean points across all 4 wedges, well away from both diagonals
    rad = np.hypot(xp[:, 0], xp[:, 1])
    clear = (rad < 2.15) & (rad > 0.35) & (np.abs(xp[:, 0] + xp[:, 1]) > 0.32) & (np.abs(xp[:, 0] - xp[:, 1]) > 0.32)
    cand = xp[clear]
    pts = []
    for s_sum in (1, -1):
        for s_dif in (1, -1):
            m = ((cand[:, 0] + cand[:, 1]) * s_sum > 0) & ((cand[:, 0] - cand[:, 1]) * s_dif > 0)
            pts.append(cand[m][:8])
    pts = np.vstack(pts)

    for i, (px, py) in enumerate(pts):
        ya = (px + py) > 0
        yb = (px - py) > 0
        sc.circle(f'pt-{i}', ax.X(px), ax.Y(py), 3.2, fill=TEAL if ya else BLUE, o=0)

    # Concept A diagonal (x_1 + x_2 = 0) and Concept B / retrained diagonal (x_1 - x_2 = 0)
    sc.line('ln-a', ax.X(-2.25), ax.Y(2.25), ax.X(2.25), ax.Y(-2.25), stroke=YELLOW, width=2.3, o=0)
    sc.line('ln-b', ax.X(-2.25), ax.Y(-2.25), ax.X(2.25), ax.Y(2.25), stroke=YELLOW, width=2.0, dash='4 3', o=0)
    sc.line('ln-fit', ax.X(-2.25), ax.Y(2.25), ax.X(2.25), ax.Y(-2.25), stroke=PURPLE, width=2.4, o=0)

    # Right-hand status cards (x = 242..392, w = 150, cx = 317)
    cx, cw = 317, 150
    sc.rect('c1', cx - cw / 2, 28, cw, 52, fill=BG, stroke=YELLOW, stroke_width=1.6, rx=6, o=0)
    sc.text('c1-1', cx, 49, bi('Rule A: x_1 + x_2 > 0', '规律 A: x_1 + x_2 > 0'),
            size=13, fill=YELLOW, weight='600', o=0)
    sc.text('c1-2', cx, 68, bi(f'error {err_before:.3f} ✓', f'错误率 {err_before:.3f} ✓'),
            size=13, fill=WHITE, o=0)

    sc.rect('c2', cx - cw / 2, 94, cw, 52, fill=BG, stroke=YELLOW, stroke_width=1.6, rx=6, o=0)
    sc.text('c2-1', cx, 115, bi(f'Input KS: p = {p_ks1:.2f}', f'输入 KS: p = {p_ks1:.2f}'),
            size=13, fill=YELLOW, weight='600', o=0)
    sc.text('c2-2', cx, 134, bi('inputs unchanged', '输入分布毫无变化'),
            size=13, fill=WHITE, o=0)

    sc.rect('c3', cx - cw / 2, 160, cw, 54, fill=BG, stroke=YELLOW, stroke_width=1.6, rx=6, o=0)
    sc.text('c3-1', cx, 181, bi('Rule B: x_1 - x_2 > 0', '规律 B: x_1 - x_2 > 0'),
            size=13, fill=YELLOW, weight='600', o=0)
    sc.text('c3-2', cx, 201, bi(f'static err {err_after:.3f} ✗', f'旧模型 {err_after:.3f} ✗'),
            size=13, fill=WHITE, o=0)

    # Step 1: Concept A
    s1 = ax.show(1)
    s1.update({
        'ln-a': {'o': 1, 'stroke': YELLOW},
        'c1': {'o': 1, 'stroke': YELLOW},
        'c1-1': {'o': 1, 'fill': YELLOW},
        'c1-2': {'o': 1},
    })
    for i in range(len(pts)):
        s1[f'pt-{i}'] = {'o': 0.9}
    sc.change(bi(
        f'Before step 2000, a diagonal split separates positives from negatives cleanly: the trained model makes {err_before:.3f} error.',
        f'在第 2000 步之前，对角分界线清晰分开正负样本，训练好的模型错误率仅为 {err_before:.3f}。'
    ), s1)

    # Step 2: Inputs checked after step 2000 -> KS finds nothing
    sc.step(bi(
        f'After step 2000, the input cloud looks identical: two-sample KS tests give p-values {p_ks1:.2f} and {p_ks2:.2f}, raising no alarm.',
        f'第 2000 步之后，输入点云分布丝毫未变：KS 检验的 p 值为 {p_ks1:.2f} 和 {p_ks2:.2f}，输入监控毫无察觉。'
    ),
        ln__a={'o': 0},
        ln__fit={'o': 1, 'stroke': PURPLE},
        c1={'stroke': TEAL},
        c1__1={'fill': TEAL},
        c2={'o': 1, 'stroke': YELLOW},
        c2__1={'o': 1, 'fill': YELLOW},
        c2__2={'o': 1},
    )

    # Step 3: True rule rotated to B -> half the points flip labels, static error jumps to 0.508
    s3 = {
        'c2': {'stroke': GREY},
        'c2-1': {'fill': GREY},
        'c2-2': {'fill': GREY},
        'ln-b': {'o': 1, 'stroke': YELLOW},
        'c3': {'o': 1, 'stroke': YELLOW},
        'c3-1': {'o': 1, 'fill': YELLOW},
        'c3-2': {'o': 1, 'fill': RED},
    }
    for i, (px, py) in enumerate(pts):
        ya = (px + py) > 0
        yb = (px - py) > 0
        if ya != yb:
            s3[f'pt-{i}'] = {'fill': YELLOW, 'r': 3.8}
    sc.change(bi(
        f'Yet the true rule turned a quarter turn. Half the points flip labels while the old model stays put, jumping to {err_after:.3f} error.',
        f'然而真实分界规律转了四分之一圈：一半样本翻转标签，旧模型原地不动，错误率从 {err_before:.3f} 飙升至 {err_after:.3f}。'
    ), s3)

    # Step 4: DDM catches error spike on labels and retrains boundary -> error drops to 0.100
    s4 = {
        'ln-a': {'o': 0.45, 'stroke': GREY, 'dash': '3 3'},
        'ln-b': {'o': 0},
        'ln-fit': {'x1': ax.X(-2.25), 'y1': ax.Y(-2.25), 'x2': ax.X(2.25), 'y2': ax.Y(2.25), 'stroke': YELLOW},
        'c3': {'stroke': YELLOW},
        'c3-1': {'text': bi('DDM alarm → retrain', 'DDM 告警 → 重训'), 'fill': YELLOW},
        'c3-2': {'text': bi(f'new error {err_ddm_b:.3f} ✓', f'重训错误率 {err_ddm_b:.3f} ✓'), 'fill': YELLOW},
    }
    for i, (px, py) in enumerate(pts):
        yb = (px - py) > 0
        s4[f'pt-{i}'] = {'fill': TEAL if yb else BLUE, 'r': 3.2}
    sc.change(bi(
        f'Watching label errors catches what inputs missed: DDM flags the spike in {ddm_delay} examples and retrains, cutting error to {err_ddm_b:.3f}.',
        f'监视标签错误抓住了输入漏掉的漂移：DDM 平均 {ddm_delay} 个样本就报警并重训分界线，把错误率压回 {err_ddm_b:.3f}。'
    ), s4)

    # Step 5: Takeaway
    sc.step(bi(
        'Concept drift changes the rule linking inputs to labels. Input tests stay blind here; adapting requires labels to retire stale data.',
        '概念漂移改变的是输入到标签的规律：输入检验对此完全失明，必须依靠标签淘汰过时的旧数据。'
    ),
        ln__fit={'stroke': TEAL},
        c3={'stroke': TEAL},
        c3__1={'fill': TEAL},
        c3__2={'fill': TEAL},
    )

    sc.write(out_dir, 'boundary-rotates-inputs-fixed')


if __name__ == '__main__':
    build(Path(__file__).resolve().parents[3] / 'public' / 'anim' / TOPIC)
