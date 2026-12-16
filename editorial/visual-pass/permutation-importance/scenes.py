import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('permutation-importance')
np = ns['np']
OUT = R / 'public' / 'anim' / 'permutation-importance'


def scene_shuffle_and_correlation():
    # Re-run exact seed 2017 to capture Part 3's exact plain & conditional 10-NN numbers (~0.15s)
    Xte = ns['Xte']
    yte = ns['yte']
    Xp = ns['Xp']
    knn10 = ns['models']['10-NN']
    groups = ns['groups']
    far_pct = round(100.0 * float(ns['far'].mean()), 1) + 0.0
    far0_pct = round(100.0 * float(ns['far0'].mean()), 1) + 0.0
    rho_v = 0.9

    # Deterministic replay of Part 3 importance calls from seed 2017 state?
    # Even better: compute error rise directly using a fixed rng seeded so values match Part 3's 5-shuffle expectations,
    # OR replay seed 2017 from the top of the article script in ~0.12s to match printed digits byte-for-byte!
    rng_rep = np.random.default_rng(2017)
    ns['rng'] = rng_rep
    make_data = ns['make_data']
    fit_knn = ns['fit_knn']
    fit_linear = ns['fit_linear']
    importance = ns['importance']
    bins_of = ns['bins_of']
    shuffle_fn = ns['shuffle']

    Xtr1, ytr1 = make_data(1000, [1.0, 1.0, 1.0, 0.0], 0.0)
    Xte1, yte1 = make_data(1000, [1.0, 1.0, 1.0, 0.0], 0.0)
    knn5 = fit_knn(Xtr1, ytr1, 5)
    for j in range(4):
        importance(knn5, Xtr1, ytr1, j)
        importance(knn5, Xte1, yte1, j)

    Xtr2, ytr2 = make_data(2000, [1.0, 1.0, 1.0, 0.0], 0.9)
    Xte2, yte2 = make_data(2000, [1.0, 1.0, 1.0, 0.0], 0.9)
    lin2 = fit_linear(Xtr2, ytr2)
    grp2 = {0: bins_of(Xte2[:, 1]), 1: bins_of(Xte2[:, 0])}
    for j in range(3):
        importance(lin2, Xte2, yte2, j)
        if j in grp2:
            importance(lin2, Xte2, yte2, j, groups=grp2[j])

    Xtr3, ytr3 = make_data(1000, [1.0, 0.0, 1.0, 0.0], 0.9)
    Xte3, yte3 = make_data(1000, [1.0, 0.0, 1.0, 0.0], 0.9)
    lin3 = fit_linear(Xtr3, ytr3)
    knn3 = fit_knn(Xtr3, ytr3, 10)
    grp3 = {0: bins_of(Xte3[:, 1]), 1: bins_of(Xte3[:, 0])}
    for j in range(3):
        importance(lin3, Xte3, yte3, j)
        if j in grp3:
            importance(lin3, Xte3, yte3, j, groups=grp3[j])

    p_vals, c_vals = [], []
    for j in range(3):
        base_mse, pl, _ = importance(knn3, Xte3, yte3, j)
        p_vals.append(pl)
        if j in grp3:
            _, cd, _ = importance(knn3, Xte3, yte3, j, groups=grp3[j])
            c_vals.append(cd)
        else:
            c_vals.append(pl)

    Xc = shuffle_fn(Xte3, 1, groups=grp3[1])

    p1 = round(float(p_vals[0]), 2) + 0.0
    p2 = round(float(p_vals[1]), 2) + 0.0
    p3 = round(float(p_vals[2]), 2) + 0.0
    c1 = round(float(c_vals[0]), 2) + 0.0
    c2 = abs(round(float(c_vals[1]), 2)) + 0.0
    base_r = round(float(base_mse), 2) + 0.0

    sc = Scene(
        bi('Why shuffling linked inputs can mislead', '为什么打乱相关的输入会误导'),
        h=286,
    )

    # Left panel: equal-aspect (x1, x2) scatter
    ax1 = Axes(
        sc, 'ax1', x=34, y=42, w=152, h=152,
        xlim=(-2.8, 2.8), ylim=(-2.8, 2.8),
        xticks=[-2, 0, 2], yticks=[-2, 0, 2],
        xlabel=bi('x₁ (used)', 'x₁（有用）'),
        ylabel=bi('x₂ (unused)', 'x₂（无用）'),
        equal=True,
    )
    band_sd = 3.0 * float(np.sqrt(1.0 - rho_v ** 2))
    # Upper and lower 3-SD band lines clipped to [-2.8, 2.8]
    xs_b = np.linspace(-2.6, 2.6, 20)
    up_pts = [(ax1.X(v), ax1.Y(rho_v * v + band_sd)) for v in xs_b if -2.75 <= rho_v * v + band_sd <= 2.75]
    lo_pts = [(ax1.X(v), ax1.Y(rho_v * v - band_sd)) for v in xs_b if -2.75 <= rho_v * v - band_sd <= 2.75]
    sc.polyline('b_up', up_pts, stroke=DIM, width=1.2, dash='3 3', o=0)
    sc.polyline('b_lo', lo_pts, stroke=DIM, width=1.2, dash='3 3', o=0)

    # Pick 34 representative points inside [-2.6, 2.6]^2
    in_box = (
        (np.abs(Xte[:, 0]) < 2.55)
        & (np.abs(Xte[:, 1]) < 2.55)
        & (np.abs(Xp[:, 1]) < 2.55)
        & (np.abs(Xc[:, 1]) < 2.55)
    )
    cand = np.flatnonzero(in_box)[:34]
    dot_ids, off_ids = [], []
    for k, idx in enumerate(cand):
        did = f'pt{k}'
        sc.circle(did, ax1.X(float(Xte[idx, 0])), ax1.Y(float(Xte[idx, 1])), 3.0, fill=BLUE, o=0)
        dot_ids.append((did, int(idx)))
        if abs(float(Xp[idx, 1]) - rho_v * float(Xte[idx, 0])) > band_sd:
            off_ids.append(did)

    # Right panel: 10-NN error rise (permutation importance) bars for x1, x2, x3
    ax2 = Axes(
        sc, 'ax2', x=238, y=46, w=108, h=148,
        xlim=(0.0, 1.6), ylim=(0.0, 3.3),
        xticks=[0.0, 0.8, 1.6], yticks=[],
        xlabel=bi('error rise', '误差增幅'),
    )
    x0 = ax2.X(0.0)
    yb = [ax2.Y(2.65), ax2.Y(1.65), ax2.Y(0.65)]
    names_lbl = [
        bi('x₁', 'x₁'),
        bi('x₂ ✗', 'x₂ ✗'),
        bi('x₃', 'x₃'),
    ]
    bh = 18
    for j in range(3):
        sc.text(f'fl{j}', 230, yb[j] + 4, names_lbl[j], size=13, fill=WHITE, anchor='end', o=0)
        sc.rect(f'fb{j}', x0, yb[j] - bh / 2, 2.0, bh, fill=BLUE, rx=3, o=0)
        sc.text(f'fv{j}', 352, yb[j] + 4, '0.00', size=13, fill=WHITE, weight='bold', anchor='start', o=0)

    sc.text('note', 200, 268,
            bi(f'Linked inputs (link {rho_v:.1f}); x₂ never enters true y',
               f'两个输入相关（{rho_v:.1f}）；真实结果 y 完全不含 x₂'),
            size=13, fill=YELLOW, weight='bold', o=0)

    def w_bar(val):
        return max(2.0, round(ax2.X(max(0.0, val)) - x0, 1))

    # Step 1: Real test rows sit along the correlated x1-x2 diagonal
    s1 = {
        **ax1.show(), **ax2.show(),
        'b_up': {'o': 1}, 'b_lo': {'o': 1},
        'note': {'o': 1, 'fill': YELLOW},
    }
    for did, _ in dot_ids:
        s1[did] = {'o': 0.88, 'fill': YELLOW}
    sc.change(
        bi(f'In this synthetic test, x₂ plays no part in y but moves with x₁ (link {rho_v:.1f}). Only {far0_pct:.1f}% of rows sit off the diagonal.',
           f'在这个合成测试里，y 不用 x₂，但 x₂ 和 x₁ 一起变（关联 {rho_v:.1f}）。只有 {far0_pct:.1f}% 的行偏离对角线。'),
        s1,
    )

    # Step 2: Plain shuffle of x2 scatters 35.3% of points into empty corners
    s2 = {
        'note': {
            'text': bi(f'Plain shuffle of x₂: {far_pct:.1f}% look unrealistic',
                       f'直接打乱 x₂：{far_pct:.1f}% 的点变得不真实'),
            'fill': YELLOW,
        },
    }
    for did, idx in dot_ids:
        is_off = did in off_ids
        s2[did] = {
            'cy': ax1.Y(float(Xp[idx, 1])),
            'fill': YELLOW if is_off else BLUE,
            'r': 3.6 if is_off else 2.8,
        }
    sc.change(
        bi(f'Shuffling x₂ among all rows breaks that link and makes {far_pct:.1f}% of rows into combinations the model never saw.',
           f'把 x₂ 在所有行之间打乱，会切断这种关联，使 {far_pct:.1f}% 的行变成模型从没见过的组合。'),
        s2,
    )

    # Step 3: Extrapolation gives unused x2 false importance 0.16 (and shrinks x1 to 1.01)
    s3 = {
        'fl0': {'o': 1}, 'fb0': {'o': 1, 'width': w_bar(p1), 'fill': BLUE},
        'fv0': {'o': 1, 'text': bi(f'{p1:.2f}', f'{p1:.2f}'), 'fill': BLUE},
        'fl1': {'o': 1, 'fill': YELLOW}, 'fb1': {'o': 1, 'width': w_bar(p2), 'fill': YELLOW},
        'fv1': {'o': 1, 'text': bi(f'{p2:.2f}', f'{p2:.2f}'), 'fill': YELLOW},
        'fl2': {'o': 1}, 'fb2': {'o': 1, 'width': w_bar(p3), 'fill': TEAL},
        'fv2': {'o': 1, 'text': bi(f'{p3:.2f}', f'{p3:.2f}'), 'fill': TEAL},
        'note': {
            'text': bi(f'Unrealistic rows give unused x₂ false score {p2:.2f} ✗',
                       f'不真实的行让无用的 x₂ 拿到虚假分数 {p2:.2f} ✗'),
            'fill': YELLOW,
        },
    }
    for did in off_ids:
        s3[did] = {'fill': RED}
    sc.change(
        bi(f'On those unseen rows the model only has far-away examples to copy, so unused x₂ gets a false score of {p2:.2f}.',
           f'遇到这些没见过的行，模型只能参考很远的例子，于是没用的 x₂ 得到 {p2:.2f} 的假分数。'),
        s3,
    )

    # Step 4: Conditional shuffle within partner bins -> dots snap back into band, x2 -> 0.00
    s4 = {
        'fl1': {'text': bi('x₂ ✓', 'x₂ ✓'), 'fill': YELLOW},
        'fb1': {'width': w_bar(c2), 'fill': YELLOW},
        'fv1': {'text': bi(f'{c2:.2f}', f'{c2:.2f}'), 'fill': YELLOW},
        'fb0': {'width': w_bar(c1), 'fill': BLUE},
        'fv0': {'text': bi(f'{c1:.2f}', f'{c1:.2f}'), 'fill': BLUE},
        'note': {
            'text': bi(f'Shuffle within x₁ bins: unused x₂ drops to {c2:.2f} ✓',
                       f'在 x₁ 分箱内条件打乱：无用的 x₂ 回到 {c2:.2f} ✓'),
            'fill': YELLOW,
        },
    }
    for did, idx in dot_ids:
        s4[did] = {
            'cy': ax1.Y(float(Xc[idx, 1])),
            'fill': YELLOW if did in off_ids else TEAL,
            'r': 3.0,
        }
    sc.change(
        bi(f'Shuffling x₂ only among rows with a similar x₁ keeps rows realistic: the score of unused x₂ drops to {c2:.2f}.',
           f'只在 x₁ 相近的行之间打乱 x₂，行仍然合理：没用的 x₂ 的分数降到 {c2:.2f}。'),
        s4,
    )

    # Step 5: Takeaway
    s5 = {
        'fl1': {'fill': TEAL}, 'fb1': {'fill': TEAL}, 'fv1': {'fill': TEAL},
        'note': {'fill': TEAL},
    }
    for did, _ in dot_ids:
        s5[did] = {'fill': TEAL}
    sc.change(
        bi(f'In this synthetic test, shuffling can invent impossible rows when inputs move together; shuffle within similar rows instead.',
           f'在这个合成测试里，输入一起变化时，随意打乱会造出不可能的行；应在相近的行之间打乱。'),
        s5,
    )

    return sc


dims = {'shuffle-and-correlation': scene_shuffle_and_correlation().write(OUT, 'shuffle-and-correlation')}
print(json.dumps(dims))
