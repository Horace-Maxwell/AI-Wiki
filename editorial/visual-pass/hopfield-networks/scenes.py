"""Stepped animations for the hopfield-networks article (follows ANIMATION-STANDARD.md)."""
import contextlib, io, json, re, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *  # noqa: E402

mdx = (R / 'src/content/articles/en/hopfield-networks.mdx').read_text(encoding='utf-8')
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(re.search(r'```python\n(.*?)```', mdx, re.S).group(1), ns)
np = ns['np']
OUT = R / 'public' / 'anim' / 'hopfield-networks'


# ---------------------------------------------------------------------------------------------
# Scene 1: Energy descent & bit-by-bit recall on the article's N=100, P=5 demo (seed 0)
# ---------------------------------------------------------------------------------------------
def energy_descent_recall():
    hebb, energy = ns['hebb'], ns['energy']
    rng = np.random.default_rng(0)
    N = 100
    X = rng.choice([-1.0, 1.0], size=(5, N))
    Wm = hebb(X)
    target = X[0].copy()
    s = target.copy()
    flip = rng.choice(N, 20, replace=False)
    s[flip] *= -1

    # Capture states and energies at every single-unit update (exact demo from article)
    snaps = {0: s.copy()}
    energies = [float(energy(Wm, s))]
    step_idx = 0
    for _ in range(5):
        for i in rng.permutation(N):
            s[i] = 1.0 if Wm[i] @ s >= 0 else -1.0
            step_idx += 1
            energies.append(float(energy(Wm, s)))
            if step_idx in (50, 100, 500):
                snaps[step_idx] = s.copy()

    rises = sum(b > a + 1e-12 for a, b in zip(energies, energies[1:]))
    ov = {k: float(target @ snaps[k] / N) for k in (0, 50, 100, 500)}
    en = {k: energies[k] for k in (0, 50, 100, 500)}

    sc = Scene(bi('Asynchronous updates lower energy until recall settles',
                  '逐个更新压低能量，直到回忆稳定下来'), h=245)

    # Left: 10x10 grid of the 100 units (x=20..148, y=28..156)
    sc.text('grid-lbl', 84, 20, bi('100 units (10×10)', '100 个单元（10×10）'),
            size=13, fill=GREY, o=0)
    cell, gap = 11, 2
    gx0, gy0 = 20, 28
    for idx in range(N):
        r, c = divmod(idx, 10)
        sc.rect(f'u{idx}', gx0 + c * (cell + gap), gy0 + r * (cell + gap),
                cell, cell, fill=TEAL, rx=2, o=0)

    # Right: Energy curve over 500 single-unit updates (sampled every 10 updates -> 51 pts)
    ax = Axes(sc, 'ax', x=196, y=34, w=182, h=124, xlim=(0, 500), ylim=(-54, -10),
              xlabel=bi('Single-unit updates', '单单元更新次数'),
              ylabel=bi('Energy E', '能量 E'),
              xticks=[0, 250, 500], yticks=[-50, -30, -10])
    sample_xs = list(range(0, 501, 10))

    def curve_pts(upto):
        # points past the current update collapse onto the current point, so the curve never shows the future
        return ax.pts([min(t, upto) for t in sample_xs], [energies[min(t, upto)] for t in sample_xs])

    sc.polyline('ecurve', curve_pts(0), stroke=BLUE, width=2.5, o=0)
    sc.circle('edot', ax.X(0), ax.Y(en[0]), 4.5, fill=YELLOW, o=0)
    sc.text('elbl', ax.X(0) + 8, ax.Y(en[0]) + 4, f'{en[0]:.2f}',
            size=13, fill=YELLOW, anchor='start', weight=650, o=0)

    sc.text('de-lbl', ax.X(300), ax.Y(-22), 'ΔE ≤ 0', size=15, fill=YELLOW, weight=700, o=0)

    # Bottom status line
    sc.text('foot', W / 2, 232, '', size=13, fill=WHITE, o=0)

    def grid_colors(state_vec, prev_vec=None):
        ch = {}
        for idx in range(N):
            ok = (state_vec[idx] == target[idx])
            if not ok:
                col = RED
            elif prev_vec is not None and prev_vec[idx] != target[idx]:
                col = YELLOW  # just repaired in this step
            else:
                col = TEAL
            ch[f'u{idx}'] = {'fill': col, 'o': 1}
        return ch

    # Step 1: clean stored pattern 0
    s1 = {'grid-lbl': {'o': 1}, 'foot': {'o': 1, 'text': bi('Stored pattern 0 (N = 100, P = 5)', '已存模式 0（N = 100，P = 5）')}}
    s1.update(grid_colors(target))
    sc.change(bi('Start with one stored pattern of N = 100 ±1 units (P = 5 stored in the demo).',
                 '先看演示中 P = 5 个已存模式里的模式 0（共 N = 100 个 ±1 单元）。'), s1)

    # Step 2: flip 20 bits to make the cue
    s2 = ax.show(1)
    s2.update(grid_colors(snaps[0]))
    s2['ecurve'] = {'o': 1, 'points': pts_str(curve_pts(0)), 'stroke': RED}
    s2['edot'] = {'o': 1, 'cx': ax.X(0), 'cy': ax.Y(en[0]), 'fill': RED}
    s2['elbl'] = {'o': 1, 'x': ax.X(0) + 8, 'y': ax.Y(en[0]) - 8, 'fill': RED, 'text': f'{en[0]:.2f}'}
    s2['foot'] = {'text': bi(f'Cue (20 bits flipped): overlap {ov[0]:.2f}, energy {en[0]:.2f}',
                             f'翻转 20 位线索：重叠度 {ov[0]:.2f}，能量 {en[0]:.2f}')}
    sc.change(bi(f'Flip 20 of 100 bits to build a damaged cue: overlap drops to {ov[0]:.2f}, energy is {en[0]:.2f}.',
                 f'翻转 20 位制造受损线索：重叠度跌至 {ov[0]:.2f}，能量为 {en[0]:.2f}。'), s2)

    # Step 3: after 50 single-unit updates (half of sweep 1)
    s3 = grid_colors(snaps[50], prev_vec=snaps[0])
    s3['ecurve'] = {'points': pts_str(curve_pts(50)), 'stroke': YELLOW}
    s3['edot'] = {'cx': ax.X(50), 'cy': ax.Y(en[50]), 'fill': YELLOW}
    s3['elbl'] = {'x': ax.X(50) + 8, 'y': ax.Y(en[50]) - 8, 'fill': YELLOW, 'text': f'{en[50]:.2f}'}
    s3['foot'] = {'text': bi(f'After 50 updates: overlap {ov[50]:.2f}, energy {en[50]:.2f}',
                             f'50 次更新后：重叠度 {ov[50]:.2f}，能量 {en[50]:.2f}')}
    sc.change(bi(f'After 50 single-unit updates, repaired bits turn yellow, overlap rises to {ov[50]:.2f}, and E falls.',
                 f'50 次单单元更新后，刚修好的位变黄，重叠度升至 {ov[50]:.2f}，能量持续下降。'), s3)

    # Step 4: after 100 updates (1 full sweep)
    s4 = grid_colors(snaps[100], prev_vec=snaps[50])
    s4['ecurve'] = {'points': pts_str(curve_pts(100)), 'stroke': TEAL}
    s4['edot'] = {'cx': ax.X(100), 'cy': ax.Y(en[100]), 'fill': TEAL}
    s4['elbl'] = {'x': ax.X(100) + 8, 'y': ax.Y(en[100]) - 6, 'fill': TEAL, 'text': f'{en[100]:.2f}'}
    s4['foot'] = {'text': bi(f'After 100 updates (1 sweep): overlap {ov[100]:.2f}, energy {en[100]:.2f}',
                             f'100 次更新（1 轮）后：重叠度 {ov[100]:.2f}，能量 {en[100]:.2f}')}
    sc.change(bi(f'After 1 sweep (100 updates), overlap reaches {ov[100]:.2f} and energy drops to {en[100]:.2f}.',
                 f'完成 1 轮（100 次更新）后，重叠度达 {ov[100]:.2f}，能量降至 {en[100]:.2f}。'), s4)

    # Step 5: after 500 updates (5 sweeps)
    s5 = grid_colors(snaps[500])
    s5['ecurve'] = {'points': pts_str(curve_pts(500)), 'stroke': TEAL}
    s5['edot'] = {'cx': ax.X(500), 'cy': ax.Y(en[500]), 'fill': TEAL}
    s5['elbl'] = {'x': ax.X(500) - 8, 'y': ax.Y(en[500]) - 8, 'anchor': 'end', 'fill': TEAL, 'text': f'{en[500]:.2f}'}
    s5['foot'] = {'text': bi(f'Overlap {ov[0]:.2f} → {ov[500]:.2f}  |  {rises} of 500 updates raised E',
                             f'重叠度 {ov[0]:.2f} → {ov[500]:.2f}  |  500 次中 {rises} 次抬高 E')}
    sc.change(bi(f'Across all 500 updates, {rises} raised energy; recall settles cleanly at E = {en[500]:.2f}.',
                 f'全部 500 次更新中 {rises} 次抬高能量；网络稳停在能量 E = {en[500]:.2f}。'), s5)

    # Step 6: takeaway
    sc.change(bi('With symmetric weights and zero diagonal, no asynchronous update raises E (ΔE ≤ 0); with finitely many states, recall must stop at a local minimum.',
                 '权重对称且对角线为 0 时，异步更新从不抬高能量（ΔE ≤ 0）；状态有限，回忆必停在局部极小。'),
              {'foot': {'fill': TEAL}, 'de-lbl': {'o': 1}})
    return sc


# ---------------------------------------------------------------------------------------------
# Scene 2: Modern continuous Hopfield update — turning beta from 0.01 to 1.00 at P/d = 0.50
# ---------------------------------------------------------------------------------------------
def modern_softmax_beta():
    Xm, q, softmax = ns['Xm'], ns['q'], ns['softmax']
    d, P = Xm.shape
    classical_ov = float(ns['Sc'][:, 0] @ Xm[:, 0] / d)

    betas = (0.01, 0.05, 0.10, 1.00)
    weights, cosines = {}, {}
    for b in betas:
        p = softmax(b * Xm.T @ q)
        new = Xm @ p
        weights[b] = [float(v) for v in p[:12]]   # pattern 0 + first 11 other stored patterns
        cosines[b] = float(new @ Xm[:, 0] / (np.linalg.norm(new) * np.linalg.norm(Xm[:, 0])))

    sc = Scene(bi('Higher β sharpens one-step recall past classical overload',
                  '增大 β 让单步回忆突破经典过载'), h=272)

    # Top: softmax weights on pattern 0 and 11 other patterns (bars)
    ax = Axes(sc, 'ax', x=48, y=30, w=330, h=116, xlim=(-0.6, 11.6), ylim=(0, 1.05),
              ylabel=bi('Softmax weight', 'Softmax 权重'),
              xlabel=bi('Stored pattern (first 12 of 50)', '已存模式（前 12 个，共 50 个）'),
              xticks=[0, 5, 10], yticks=[0, 0.5, 1])
    bw = 18
    base_y = ax.Y(0)
    for j in range(12):
        sc.rect(f'w{j}', ax.X(j) - bw / 2, base_y, bw, 0,
                fill=YELLOW if j == 0 else PURPLE, rx=2, o=0)
    sc.text('w0-lbl', ax.X(0) + 14, base_y - 6, '', size=13, fill=YELLOW, anchor='start', weight=650, o=0)
    sc.text('beta-lbl', 376, 44, '', size=14, fill=YELLOW, anchor='end', weight=650, o=0)

    # Bottom: cosine / overlap gauge (0..1) comparing modern one-step vs classical 0.56
    gx, gw, gy = 48, 330, 210
    GX = lambda v: gx + v * gw
    sc.text('g-lbl', gx, gy - 8, bi('Alignment to pattern 0 (0 to 1)', '与模式 0 的对齐度（0 到 1）'),
            size=13, fill=GREY, anchor='start', o=0)
    sc.rect('g-bg', gx, gy, gw, 16, fill='#182238', rx=4, stroke=DIM, stroke_width=1, o=0)
    sc.rect('g-bar', gx, gy, 0, 16, fill=BLUE, rx=4, o=0)
    sc.text('g-val', gx + 4, gy + 13, '', size=13, fill=WHITE, anchor='start', weight=650, o=0)
    # Classical failure marker at 0.56
    sc.line('cl-ln', GX(classical_ov), gy - 4, GX(classical_ov), gy + 20, stroke=RED, width=2.5, o=0)
    sc.text('cl-lbl', GX(classical_ov), gy + 35,
            bi(f'Classical fails: {classical_ov:.2f}', f'经典失效：{classical_ov:.2f}'),
            size=13, fill=RED, weight=650, o=0)

    def show_beta(b, highlight_col=YELLOW):
        ws = weights[b]
        cos = cosines[b]
        ch = {'beta-lbl': {'o': 1, 'fill': highlight_col, 'text': f'β = {b:.2f}'}}
        for j, v in enumerate(ws):
            top = ax.Y(v)
            ch[f'w{j}'] = {
                'y': top,
                'height': max(base_y - top, 1.5 if v > 0.002 else 0),
                'o': 0.95 if v > 0.002 else 0.15,
                'fill': highlight_col if j == 0 else PURPLE,
            }
        ch['w0-lbl'] = {
            'o': 1,
            'y': max(ax.Y(ws[0]) - 6, ax.y + 12),
            'fill': highlight_col,
            'text': bi(f'p0 = {ws[0]:.3f}', f'模式0 = {ws[0]:.3f}'),
        }
        ch['g-bar'] = {'o': 1, 'width': cos * gw, 'fill': highlight_col}
        ch['g-val'] = {
            'o': 1,
            'x': min(GX(cos) + 6, gx + gw - 44) if cos < 0.8 else GX(cos) - 44,
            'fill': BG if cos >= 0.8 else WHITE,
            'text': f'{cos:.3f}',
        }
        return ch

    # Step 1: show classical overload at P = 50, d = 100
    s1 = {
        'g-lbl': {'o': 1}, 'g-bg': {'o': 1},
        'cl-ln': {'o': 1}, 'cl-lbl': {'o': 1},
        'g-bar': {'o': 1, 'width': classical_ov * gw, 'fill': RED},
    }
    sc.change(bi(f'With P = {P} patterns in d = {d} (P/d = {P/d:.2f}), the classical network fails even started exactly at pattern 0: overlap {classical_ov:.2f}.',
                 f'在 d = {d} 中存 P = {P} 个模式（P/d = {P/d:.2f}），即使从模式 0 本身出发，经典网络也会失效：重叠度 {classical_ov:.2f}。'), s1)

    # Step 2: modern update at beta = 0.01 (flat weights, blend)
    s2 = ax.show(1)
    s2.update(show_beta(0.01, BLUE))
    sc.change(bi(f'Modern update at β = 0.01: softmax spreads weight across patterns (p0 = {weights[0.01][0]:.3f}), giving a blend (cosine {cosines[0.01]:.3f}).',
                 f'β = 0.01 时，现代更新把权重分散开（模式 0 仅 {weights[0.01][0]:.3f}），得到混合结果（余弦 {cosines[0.01]:.3f}）。'), s2)

    # Step 3: beta = 0.05
    sc.change(bi(f'Raise β to 0.05: pattern 0 weight jumps to {weights[0.05][0]:.3f} and one update reaches cosine {cosines[0.05]:.3f}.',
                 f'将 β 升至 0.05：模式 0 权重跳至 {weights[0.05][0]:.3f}，单步更新余弦即达 {cosines[0.05]:.3f}。'),
              show_beta(0.05, YELLOW))

    # Step 4: beta = 0.10 (= 1/sqrt(100), attention scale)
    sc.change(bi(f'At β = 0.10 (= 1/√d, as in the article\'s attention check), pattern 0 takes {weights[0.10][0]:.3f} weight and cosine hits {cosines[0.10]:.3f}.',
                 f'β = 0.10（= 1/√d，与文章的注意力检验一致）时，模式 0 占 {weights[0.10][0]:.3f} 权重，余弦达 {cosines[0.10]:.3f}。'),
              show_beta(0.10, YELLOW))

    # Step 5: beta = 1.00
    sc.change(bi(f'At β = 1.00, softmax puts {weights[1.00][0]:.3f} weight on pattern 0 and retrieves it in one step (cosine {cosines[1.00]:.3f}).',
                 f'β = 1.00 时，softmax 把 {weights[1.00][0]:.3f} 的权重放在模式 0 上，一步取回（余弦 {cosines[1.00]:.3f}）。'),
              show_beta(1.00, TEAL))

    # Step 6: takeaway
    sc.change(bi('Larger β concentrates softmax on one stored pattern; at β = 1/√d_k, Ramsauer et al. identify this one update with scaled dot-product attention.',
                 '增大 β 让 softmax 聚焦到单个已存模式；取 β = 1/√d_k 时，Ramsauer 等人把这一步更新等同于缩放点积注意力。'),
              {'beta-lbl': {'text': bi('ξⁿᵉʷ = X softmax(β Xᵀξ)', 'ξⁿᵉʷ = X softmax(β Xᵀξ)'), 'fill': WHITE}})
    return sc


if __name__ == '__main__':
    dims = {}
    for name, fn in (('energy-descent-recall', energy_descent_recall), ('modern-softmax-beta', modern_softmax_beta)):
        dims[name] = fn().write(OUT, name)
    print(json.dumps(dims))
