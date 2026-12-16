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

    sc = Scene(bi('One-by-one flips repair a memory cue',
                  '逐个翻转压低能量，由残缺线索找回记忆'), h=245)

    # Left: 10x10 grid of the 100 units (x=20..148, y=28..156)
    sc.text('grid-lbl', 84, 20, bi('100 on/off units', '100 个正负单元'),
            size=13, fill=GREY, o=0)
    cell, gap = 11, 2
    gx0, gy0 = 20, 28
    for idx in range(N):
        r, c = divmod(idx, 10)
        sc.rect(f'u{idx}', gx0 + c * (cell + gap), gy0 + r * (cell + gap),
                cell, cell, fill=TEAL, rx=2, o=0)

    # Right: Energy curve over 500 single-unit updates
    ax = Axes(sc, 'ax', x=196, y=34, w=182, h=124, xlim=(0, 500), ylim=(-54, -10),
              xlabel=bi('single-unit checks', '单单元检查次数'),
              ylabel=bi('energy score', '能量分数'),
              xticks=[0, 250, 500], yticks=[-50, -30, -10])
    sample_xs = list(range(0, 501, 10))

    def curve_pts(upto):
        return ax.pts([min(t, upto) for t in sample_xs], [energies[min(t, upto)] for t in sample_xs])

    sc.polyline('ecurve', curve_pts(0), stroke=BLUE, width=2.5, o=0)
    sc.circle('edot', ax.X(0), ax.Y(en[0]), 4.5, fill=YELLOW, o=0)
    sc.text('elbl', ax.X(0) + 8, ax.Y(en[0]) + 4, f'{en[0]:.2f}',
            size=13, fill=YELLOW, anchor='start', weight=650, o=0)

    sc.text('de-lbl', ax.X(295), ax.Y(-22), bi('never rises', '能量从不上升'),
            size=13, fill=TEAL, weight=700, o=0)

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
    s1 = {
        'grid-lbl': {'o': 1, 'fill': YELLOW},
        'foot': {'o': 1, 'fill': YELLOW,
                 'text': bi('Stored pattern 0 (100 units, 5 patterns)', '已存模式 0（100 个单元，共存 5 个模式）')},
    }
    s1.update(grid_colors(target))
    sc.change(bi('Synthetic toy example: a network of 100 ±1 units stores 5 random patterns in its symmetric connection weights; here is pattern zero.',
                 '合成玩具例子：由 100 个正负 1 单元组成的网络在对称权重里存了 5 个随机模式；左图是零号模式。'), s1)

    # Step 2: flip 20 bits to make the cue
    s2 = ax.show(1)
    s2.update(grid_colors(snaps[0]))
    s2['grid-lbl'] = {'fill': GREY}
    s2['ecurve'] = {'o': 1, 'points': pts_str(curve_pts(0)), 'stroke': RED}
    s2['edot'] = {'o': 1, 'cx': ax.X(0), 'cy': ax.Y(en[0]), 'fill': YELLOW}
    s2['elbl'] = {'o': 1, 'x': ax.X(0) + 8, 'y': ax.Y(en[0]) - 8, 'fill': YELLOW, 'text': f'{en[0]:.2f}'}
    s2['foot'] = {'fill': WHITE,
                  'text': bi(f'Cue (20 flipped): match {ov[0]:.2f}, energy {en[0]:.2f}',
                             f'翻转 20 位线索：重合度 {ov[0]:.2f}，能量 {en[0]:.2f}')}
    sc.change(bi(f'Flipping 20 units creates a damaged cue (red): match score (overlap) drops to {ov[0]:.2f} and energy starts high at {en[0]:.2f}.',
                 f'随机翻转 20 个单元造出受损线索（红格）：与原模式的重合度跌至 {ov[0]:.2f}，初始能量升至 {en[0]:.2f}。'), s2)

    # Step 3: after 50 single-unit updates
    s3 = grid_colors(snaps[50], prev_vec=snaps[0])
    s3['ecurve'] = {'points': pts_str(curve_pts(50)), 'stroke': YELLOW}
    s3['edot'] = {'cx': ax.X(50), 'cy': ax.Y(en[50]), 'fill': YELLOW}
    s3['elbl'] = {'x': ax.X(50) + 8, 'y': ax.Y(en[50]) - 8, 'fill': YELLOW, 'text': f'{en[50]:.2f}'}
    s3['foot'] = {'text': bi(f'After 50 checks: match {ov[50]:.2f}, energy {en[50]:.2f}',
                             f'检查 50 次后：重合度 {ov[50]:.2f}，能量 {en[50]:.2f}')}
    sc.change(bi(f'Checking 50 random units one at a time repairs several red squares (yellow), lifting match score to {ov[50]:.2f} as energy drops.',
                 f'逐个随机检查 50 次单元后，一批红格被修复（黄格），重合度回升到 {ov[50]:.2f}，能量随之下降。'), s3)

    # Step 4: after 100 updates (1 full pass)
    s4 = grid_colors(snaps[100], prev_vec=snaps[50])
    s4['ecurve'] = {'points': pts_str(curve_pts(100)), 'stroke': BLUE}
    s4['edot'] = {'cx': ax.X(100), 'cy': ax.Y(en[100]), 'fill': YELLOW}
    s4['elbl'] = {'x': ax.X(100) + 8, 'y': ax.Y(en[100]) - 6, 'fill': YELLOW, 'text': f'{en[100]:.2f}'}
    s4['foot'] = {'text': bi(f'After 100 checks (1 pass): match {ov[100]:.2f}, energy {en[100]:.2f}',
                             f'100 次检查（1 轮）后：重合度 {ov[100]:.2f}，能量 {en[100]:.2f}')}
    sc.change(bi(f'After one full pass of 100 unit checks, match score reaches {ov[100]:.2f} and energy falls to {en[100]:.2f}.',
                 f'完成第一轮共 100 次单单元检查后，重合度达到 {ov[100]:.2f}，能量进一步降至 {en[100]:.2f}。'), s4)

    # Step 5: after 500 updates (5 passes)
    s5 = grid_colors(snaps[500])
    s5['ecurve'] = {'points': pts_str(curve_pts(500)), 'stroke': TEAL}
    s5['edot'] = {'cx': ax.X(500), 'cy': ax.Y(en[500]), 'fill': YELLOW}
    s5['elbl'] = {'x': ax.X(500) - 8, 'y': ax.Y(en[500]) - 8, 'anchor': 'end', 'fill': YELLOW, 'text': f'{en[500]:.2f}'}
    s5['foot'] = {'fill': YELLOW,
                  'text': bi(f'Match {ov[0]:.2f} → {ov[500]:.2f}  |  {rises} of 500 checks raised energy',
                             f'重合度 {ov[0]:.2f} → {ov[500]:.2f}  |  500 次检查中 {rises} 次抬高能量')}
    sc.change(bi(f'Across all 500 single-unit checks in this run, {rises} raised energy, and the network settles cleanly at energy {en[500]:.2f}.',
                 f'在这轮共 500 次单单元检查中，有 {rises} 次使能量上升，网络最终稳停在能量 {en[500]:.2f} 处。'), s5)

    # Step 6: takeaway
    sc.change(bi('With symmetric weights, zero self-links, and one-by-one updates, energy never rises, so the finite network must stop at a local valley.',
                 '在权重对称、无自连接且逐个更新的条件下，能量从不上升；因状态数有限，网络必停在某个局部低谷。'),
              {'edot': {'fill': TEAL}, 'elbl': {'fill': TEAL}, 'foot': {'fill': TEAL}, 'de-lbl': {'o': 1}})
    return sc


def modern_softmax_beta():
    Xm, q, softmax = ns['Xm'], ns['q'], ns['softmax']
    d, P = Xm.shape
    classical_ov = float(ns['Sc'][:, 0] @ Xm[:, 0] / d)

    betas = (0.01, 0.05, 0.10, 1.00)
    weights, cosines = {}, {}
    for b in betas:
        p = softmax(b * Xm.T @ q)
        new = Xm @ p
        weights[b] = [float(v) for v in p[:12]]
        cosines[b] = float(new @ Xm[:, 0] / (np.linalg.norm(new) * np.linalg.norm(Xm[:, 0])))

    sc = Scene(bi('Sharper focus retrieves past overload',
                  '提高聚焦锐度，单步取回突破经典过载'), h=272)

    # Top: softmax weights on pattern 0 and 11 other patterns
    ax = Axes(sc, 'ax', x=48, y=30, w=330, h=116, xlim=(-0.6, 11.6), ylim=(0, 1.05),
              ylabel=bi('pattern weight', '模式权重'),
              xlabel=bi('stored patterns (first 12 of 50)', '已存模式（前 12 个，共 50 个）'),
              xticks=[0, 5, 10], yticks=[0, 0.5, 1])
    bw = 18
    base_y = ax.Y(0)
    for j in range(12):
        sc.rect(f'w{j}', ax.X(j) - bw / 2, base_y, bw, 0,
                fill=YELLOW if j == 0 else PURPLE, rx=2, o=0)
    sc.text('w0-lbl', ax.X(0) + 14, base_y - 6, '', size=13, fill=YELLOW, anchor='start', weight=650, o=0)
    sc.text('beta-lbl', 376, 44, '', size=13, fill=YELLOW, anchor='end', weight=650, o=0)

    # Bottom: similarity gauge (0..1) comparing modern one-step vs classical 0.56
    gx, gw, gy = 48, 330, 210
    GX = lambda v: gx + v * gw
    sc.text('g-lbl', gx, gy - 8, bi('one-step similarity to target (0 to 1)', '一步后与目标模式的相似度（0 到 1）'),
            size=13, fill=GREY, anchor='start', o=0)
    sc.rect('g-bg', gx, gy, gw, 16, fill='#182238', rx=4, stroke=DIM, stroke_width=1, o=0)
    sc.rect('g-bar', gx, gy, 0, 16, fill=BLUE, rx=4, o=0)
    sc.text('g-val', gx + 4, gy + 13, '', size=13, fill=WHITE, anchor='start', weight=650, o=0)
    sc.line('cl-ln', GX(classical_ov), gy - 4, GX(classical_ov), gy + 20, stroke=RED, width=2.5, o=0)
    sc.text('cl-lbl', GX(classical_ov), gy + 35,
            bi(f'classical stalls: {classical_ov:.2f}', f'经典网络卡在：{classical_ov:.2f}'),
            size=13, fill=RED, weight=650, o=0)

    def show_beta(b, highlight_col=YELLOW):
        ws = weights[b]
        cos = cosines[b]
        ch = {'beta-lbl': {'o': 1, 'fill': highlight_col,
                           'text': bi(f'sharpness β = {b:.2f}', f'锐度 β = {b:.2f}')}}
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
            'text': bi(f'target: {ws[0]:.3f}', f'目标权重：{ws[0]:.3f}'),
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
        'cl-ln': {'o': 1, 'stroke': YELLOW},
        'cl-lbl': {'o': 1, 'fill': YELLOW},
        'g-bar': {'o': 1, 'width': classical_ov * gw, 'fill': YELLOW},
    }
    sc.change(bi(f'Synthetic toy example: storing {P} patterns in {d} units overloads the classical network, which drifts to {classical_ov:.2f} even from pattern 0.',
                 f'合成玩具例子：在 {d} 个单元里存 {P} 个模式会使经典网络严重过载，即使从零号模式本身出发也会滑落到 {classical_ov:.2f}。'), s1)

    # Step 2: modern update at beta = 0.01
    s2 = ax.show(1)
    s2['cl-ln'] = {'stroke': RED}
    s2['cl-lbl'] = {'fill': RED}
    s2.update(show_beta(0.01, YELLOW))
    sc.change(bi(f'From a damaged cue, the continuous rule at low sharpness 0.01 spreads weight flatly (target gets {weights[0.01][0]:.3f}), returning a blurry blend ({cosines[0.01]:.3f}).',
                 f'从受损线索出发，改用现代连续更新并取低锐度 0.01，权重平摊在众多模式上（目标仅占 {weights[0.01][0]:.3f}），输出模糊混合（相似度 {cosines[0.01]:.3f}）。'), s2)

    # Step 3: beta = 0.05
    sc.change(bi(f'Raising sharpness to 0.05 lifts the target pattern’s share to {weights[0.05][0]:.3f}, and a single step reaches cosine similarity {cosines[0.05]:.3f}.',
                 f'把锐度调高到 0.05，目标模式分得的权重跃升至 {weights[0.05][0]:.3f}，仅一步更新相似度就达到 {cosines[0.05]:.3f}。'),
              show_beta(0.05, YELLOW))

    # Step 4: beta = 0.10 (= 1/sqrt(100), attention scale)
    sc.change(bi(f'At sharpness 0.10 (one over √{d}, the transformer attention scale), target weight reaches {weights[0.10][0]:.3f} and similarity hits {cosines[0.10]:.3f}.',
                 f'在对应注意力缩放尺度的锐度 0.10（即 √{d} 的倒数）下，目标权重达 {weights[0.10][0]:.3f}，单步相似度升至 {cosines[0.10]:.3f}。'),
              show_beta(0.10, YELLOW))

    # Step 5: beta = 1.00
    sc.change(bi(f'At sharpness 1.00, nearly all weight ({weights[1.00][0]:.3f}) lands on the target pattern, recovering it in one step (similarity {cosines[1.00]:.3f}).',
                 f'当锐度升至 1.00 时，几乎全部权重（{weights[1.00][0]:.3f}）都聚焦在目标模式上，一步取回原模式（相似度 {cosines[1.00]:.3f}）。'),
              show_beta(1.00, YELLOW))

    # Step 6: takeaway
    sc.change(bi('Higher sharpness focuses on one well-separated pattern (similar ones still blend); Ramsauer et al. match this single step to attention.',
                 '高锐度会聚焦在分离良好的单个模式上（相近模式仍会混合）；Ramsauer 等人指出这一步更新与缩放点积注意力同式。'),
              {
                  'w0': {'fill': TEAL},
                  'w0-lbl': {'fill': TEAL},
                  'g-bar': {'fill': TEAL},
                  'beta-lbl': {'text': bi('1 step = attention', '单步更新 = 注意力公式'), 'fill': TEAL},
              })
    return sc


if __name__ == '__main__':
    dims = {}
    for name, fn in (('energy-descent-recall', energy_descent_recall), ('modern-softmax-beta', modern_softmax_beta)):
        dims[name] = fn().write(OUT, name)
    print(json.dumps(dims))
