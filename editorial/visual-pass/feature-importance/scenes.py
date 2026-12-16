import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('feature-importance')
np = ns['np']
OUT = R / 'public' / 'anim' / 'feature-importance'


def scene_impurity_cardinality_bias():
    imp_fn = ns['impurity_importance']
    null_sh = ns['shares'] / 200.0

    # Re-run exact seed 17 up to Part 2 (~0.1s) to get exact Part 2 arrays from ns['impurity_importance']
    rng2 = np.random.default_rng(17)
    ns['rng'] = rng2
    for _ in range(200):
        n1 = 120
        X1 = np.column_stack([
            rng2.normal(size=n1), rng2.integers(0, 20, n1),
            rng2.integers(0, 4, n1), rng2.integers(0, 2, n1),
        ]).astype(float)
        y1 = rng2.integers(0, 2, n1).astype(float)
        imp_fn(X1, y1)

    n2 = 300
    xb = rng2.integers(0, 2, n2).astype(float)
    X2 = np.column_stack([
        xb, rng2.normal(size=n2),
        rng2.integers(0, 20, n2).astype(float),
        rng2.integers(0, 2, n2).astype(float),
    ])
    y2 = (rng2.random(n2) < np.where(xb == 1, 0.7, 0.3)).astype(float)
    p2_def = imp_fn(X2, y2, trees=100, m_try=2)
    p2_big = imp_fn(X2, y2, trees=100, m_try=2, min_leaf=40)

    fair_v = 0.25
    n0, n1_v, n2_v, n3_v = [round(float(v), 3) + 0.0 for v in null_sh]
    d0, d1, d2, d3 = [round(float(v), 3) + 0.0 for v in p2_def]
    b0, b1, b2, b3 = [round(float(v), 3) + 0.0 for v in p2_big]
    min_leaf_big = 40

    sc = Scene(
        bi('Why tree scores favour many-valued noise', '树的重要性为何偏爱取值多的噪声'),
        h=282,
    )

    ax = Axes(
        sc, 'ax', x=118, y=38, w=214, h=188,
        xlim=(0.0, 0.78), ylim=(0.0, 4.4),
        xticks=[0.0, 0.25, 0.50, 0.75], yticks=[],
        xlabel=bi('Share of tree impurity gain', '树不纯度下降所占份额'),
    )
    x0 = ax.X(0.0)
    xfair = ax.X(fair_v)

    sc.line('fline', xfair, 38, xfair, 226, stroke=GREY, sw=1.4, dash='4 3', o=0)
    sc.text('flbl', xfair, 26, bi(f'Equal {fair_v:.2f}', f'均分 {fair_v:.2f}'),
            size=13, fill=GREY, o=0)

    ys = [ax.Y(3.7), ax.Y(2.7), ax.Y(1.7), ax.Y(0.7)]
    null_labels = [
        bi('Cont. noise', '连续噪声'),
        bi('20-lvl noise', '20类噪声'),
        bi('4-lvl noise', '4类噪声'),
        bi('2-lvl noise', '2类噪声'),
    ]
    sig_labels = [
        bi('Signal (2) ✓', '真信号(2类) ✓'),
        bi('Cont. noise ✗', '连续噪声 ✗'),
        bi('20-lvl noise', '20类噪声'),
        bi('2-lvl noise', '2类噪声'),
    ]

    bh = 20
    w_fair = round(xfair - x0, 1)
    for k in range(4):
        sc.text(f'rl{k}', 110, ys[k] + 4, null_labels[k],
                size=13, fill=WHITE, anchor='end', o=0)
        sc.rect(f'rb{k}', x0, ys[k] - bh / 2, w_fair, bh, fill=GREY, rx=3, o=0)
        sc.text(f'rv{k}', 340, ys[k] + 4, f'{fair_v:.2f}',
                size=13, fill=GREY, weight='bold', anchor='start', o=0)

    def w_of(val):
        return max(2.0, round(ax.X(val) - x0, 1))

    # Step 1: Pure noise baseline -> equal share 0.25
    s1 = {
        **ax.show(),
        'fline': {'o': 1, 'stroke': YELLOW},
        'flbl': {'o': 1, 'fill': YELLOW},
    }
    for k in range(4):
        s1[f'rl{k}'] = {'o': 1}
        s1[f'rb{k}'] = {'o': 1}
        s1[f'rv{k}'] = {'o': 1}
    sc.change(
        bi(f'When four synthetic features are pure noise and labels are coin flips, '
           f'a fair importance share would give each {fair_v:.2f}.',
           f'当四个合成特征全是噪声、标签如抛硬币时，公平的重要性份额应各占 {fair_v:.2f}。'),
        s1,
    )

    # Step 2: Single-tree impurity share on null data -> [0.554, 0.275, 0.116, 0.056]
    null_vals = [n0, n1_v, n2_v, n3_v]
    s2 = {'fline': {'stroke': DIM}, 'flbl': {'fill': GREY}}
    for k, v in enumerate(null_vals):
        s2[f'rb{k}'] = {'width': w_of(v), 'fill': YELLOW if k == 0 else BLUE}
        s2[f'rv{k}'] = {'text': bi(f'{v:.3f}', f'{v:.3f}'), 'fill': YELLOW if k == 0 else WHITE}
    sc.change(
        bi(f'On average, the usual tree score favours the many-valued noise ({n0:.3f}) over the yes/no noise ({n3_v:.3f}): '
           f'more values, more lucky cuts.',
           f'平均来看，树常用的打分仍偏爱取值很多的噪声（{n0:.3f}），而不是只有两种取值的噪声（{n3_v:.3f}）：取值越多，碰巧的切分点就越多。'),
        s2,
    )

    # Step 3: Weak binary signal vs many-valued noise in default 100-tree forest
    def_vals = [d0, d1, d2, d3]
    s3 = {'fline': {'o': 0}, 'flbl': {'o': 0}}
    for k, v in enumerate(def_vals):
        s3[f'rl{k}'] = {'text': sig_labels[k], 'fill': TEAL if k == 0 else (YELLOW if k == 1 else GREY)}
        s3[f'rb{k}'] = {'width': w_of(v), 'fill': TEAL if k == 0 else (YELLOW if k == 1 else DIM)}
        s3[f'rv{k}'] = {'text': bi(f'{v:.3f}', f'{v:.3f}'), 'fill': TEAL if k == 0 else (YELLOW if k == 1 else GREY)}
    sc.change(
        bi(f'Now the first row is a real yes/no signal, yet a forest of trees still scores '
           f'the many-valued noise higher ({d1:.3f} vs {d0:.3f}).',
           f'现在第一行是真正有用的“是/否”特征，但一片树组成的森林仍给取值很多的噪声打了更高的分（{d1:.3f} 对 {d0:.3f}）。'),
        s3,
    )

    # Step 4: Larger leaves (min_leaf = 40) curb chance splits -> signal jumps to 0.702
    big_vals = [b0, b1, b2, b3]
    s4 = {}
    for k, v in enumerate(big_vals):
        s4[f'rl{k}'] = {'fill': YELLOW if k == 0 else GREY}
        s4[f'rb{k}'] = {'width': w_of(v), 'fill': YELLOW if k == 0 else (RED if k == 1 else DIM)}
        s4[f'rv{k}'] = {'text': bi(f'{v:.3f}', f'{v:.3f}'), 'fill': YELLOW if k == 0 else (RED if k == 1 else GREY)}
    sc.change(
        bi(f'Making every branch end hold at least {min_leaf_big} examples cuts lucky splits: '
           f'the real signal rises to {b0:.3f} and the noise drops to {b1:.3f}.',
           f'要求每个分支末端至少有 {min_leaf_big} 个样本，就能减少碰巧的切分：真信号升到 {b0:.3f}，噪声降到 {b1:.3f}。'),
        s4,
    )

    # Step 5: Takeaway
    sc.change(
        bi(f'In these examples, the usual tree score favoured many-valued features; '
           f'check it with a different kind of score first.',
           f'在这些例子里，树常用的打分偏袒取值很多的特征；相信排名之前，最好再用另一种打分核对。'),
        {
            'rl0': {'fill': TEAL}, 'rb0': {'fill': TEAL}, 'rv0': {'fill': TEAL},
            'rl1': {'fill': RED},
        },
    )

    return sc


dims = {'impurity-cardinality-bias': scene_impurity_cardinality_bias().write(OUT, 'impurity-cardinality-bias')}
print(json.dumps(dims))
