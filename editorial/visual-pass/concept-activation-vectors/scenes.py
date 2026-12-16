import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('concept-activation-vectors')
np = ns['np']
X_class = ns['X_class']
A_class = ns['A_class']
head = ns['head']
layer = ns['layer']
tcav = ns['tcav']
ttest_ind = ns['ttest_ind']

# Planted ground-truth mean logit changes (Part 0)
Xp_str = X_class.copy(); Xp_str[:, 0:3] += 0.5
Xp_dot = X_class.copy(); Xp_dot[:, 3:6] += 0.5
gt_str = float(np.mean([head(layer(xp)) - head(layer(x)) for xp, x in zip(Xp_str, X_class)]))
gt_dot = float(np.mean([head(layer(xp)) - head(layer(x)) for xp, x in zip(Xp_dot, X_class)]))

# Part 1 single-run TCAV scores
s1_str = float(tcav(ns['v_str'], A_class)[0])
s1_dot = float(tcav(ns['v_dot'], A_class)[0])
s1_rnd = float(tcav(ns['v_rnd'], A_class)[0])

# Part 2 40-run distributions and two-sample t-tests
R_runs = int(ns['R'])
sc_str = [float(x) for x in ns['scores']['striped']]
sc_dot = [float(x) for x in ns['scores']['dotted']]
sc_rnd = [float(x) for x in ns['scores']['random']]

m_str = float(np.mean(sc_str))
m_dot = float(np.mean(sc_dot))
m_rnd = float(np.mean(sc_rnd))
n_above_str = int(sum(x > 0.5 for x in sc_str))
alpha = float(ns['alpha'])
t_str, p_str = ttest_ind(sc_str, sc_rnd)
t_dot, p_dot = ttest_ind(sc_dot, sc_rnd)
p_dot = float(p_dot)

OUT = R / 'public' / 'anim' / 'concept-activation-vectors'
dims = {}


def scene_tcav_random_testing():
    sc = Scene(bi('Testing concept scores against chance',
                  '为什么单个概念分数必须和随机检验对比'), h=292)

    x0, w_track = 84.0, 210.0

    def X(val):
        return x0 + val * w_track

    y_rows = {'str': 58.0, 'dot': 118.0, 'rnd': 178.0}

    # Horizontal axis and 0.5 midpoint reference
    sc.line('mid-line', X(0.5), 34, X(0.5), 204, color=DIM, sw=1.4, dash='4 3', o=0)
    sc.line('ax-x', X(0.0), 204, X(1.0), 204, color=GREY, sw=1.5, o=0)
    for ti, tv in enumerate((0.0, 0.5, 1.0)):
        lbl = '0' if tv == 0 else ('1' if tv == 1 else '0.5')
        sc.text(f'xt-{ti}', X(tv), 222, lbl, size=13, color=GREY, o=0)

    # Row guides and row names
    row_meta = [
        ('str', bi('striped', '条纹'), TEAL),
        ('dot', bi('dotted', '点状'), BLUE),
        ('rnd', bi('random', '随机'), GREY),
    ]
    for key, lbl, col in row_meta:
        yr = y_rows[key]
        sc.line(f'tr-{key}', X(0.0), yr, X(1.0), yr, color=DIM, sw=1.2, o=0)
        sc.text(f'nm-{key}', 74, yr + 5, lbl, size=13, color=WHITE, anchor='end', weight=700, o=0)

    # 40 run dots per row (deterministic vertical spread so overlaps show density)
    offsets = [-7, -4, -1, 2, 5, 7, -5, 4]
    for key, vals, col in [('str', sc_str, TEAL), ('dot', sc_dot, BLUE), ('rnd', sc_rnd, GREY)]:
        yr = y_rows[key]
        for i, v in enumerate(vals):
            dy = offsets[i % len(offsets)]
            sc.circle(f'd-{key}-{i}', X(v), yr + dy, 3.0, fill=col, fill_opacity=0.65, o=0)

    # Summary marker bars (start at single-run scores, slide to 40-run means)
    for key, s1, col in [('str', s1_str, TEAL), ('dot', s1_dot, BLUE), ('rnd', s1_rnd, GREY)]:
        yr = y_rows[key]
        sc.rect(f'mk-{key}', X(s1) - 2.5, yr - 12, 5, 24, fill=col, rx=2, o=0)

    # Right-side value badges next to each row
    sc.text('rt-str', 310, y_rows['str'] + 5, f'+{gt_str:.2f}', size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('rt-dot', 310, y_rows['dot'] + 5, f'+{gt_dot:.2f}', size=13, color=GREY, anchor='start', weight=700, o=0)
    sc.text('rt-rnd', 310, y_rows['rnd'] + 5, bi('base', '基线'), size=13, color=GREY, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 246, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 17 + 5,
            bi('Repeat across random sets and test the gap',
               '单次方向可能碰巧误导；必须多次重跑并与随机方向检验'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Planted ground truth on the three rows
    s1 = {
        'mid-line': {'o': 1}, 'ax-x': {'o': 1},
        'xt-0': {'o': 1}, 'xt-1': {'o': 1}, 'xt-2': {'o': 1},
        'tr-str': {'o': 1}, 'tr-dot': {'o': 1}, 'tr-rnd': {'o': 1},
        'nm-str': {'o': 1, 'fill': YELLOW}, 'nm-dot': {'o': 1}, 'nm-rnd': {'o': 1, 'fill': GREY},
        'rt-str': {'o': 1, 'fill': YELLOW}, 'rt-dot': {'o': 1}, 'rt-rnd': {'o': 1},
    }
    sc.change(bi(f'In this synthetic network, stripes truly raise the class score (+{gt_str:.2f}), while dots nearly cancel out (+{gt_dot:.2f}).',
                 f'在这个合成网络里，条纹确实会推高类别分数（+{gt_str:.2f}），而点状几乎相互抵消（+{gt_dot:.2f}）。'), s1)

    # Step 2: Single CAV run gives dotted a misleading 1.00 score
    s2 = {
        'nm-str': {'fill': WHITE},
        'mk-str': {'o': 1, 'fill': TEAL},
        'mk-dot': {'o': 1, 'fill': YELLOW},
        'mk-rnd': {'o': 1, 'fill': GREY},
        'nm-dot': {'fill': YELLOW},
        'rt-str': {'text': f'{s1_str:.2f}', 'fill': TEAL},
        'rt-dot': {'text': f'{s1_dot:.2f} ?', 'fill': YELLOW},
        'rt-rnd': {'text': f'{s1_rnd:.2f}', 'fill': GREY},
    }
    sc.change(bi(f'Yet one concept vector gives unused "dotted" a perfect {s1_dot:.2f} score, beating "striped" ({s1_str:.2f}); random scores {s1_rnd:.2f}.',
                 f'但单次训练却给没用的“点状”打出满分 {s1_dot:.2f}，比“条纹”（{s1_str:.2f}）还高；随机为 {s1_rnd:.2f}。'), s2)

    # Step 3: 40 runs for striped stay tightly high (mean 0.975, 40/40 > 0.5)
    s3 = {
        'nm-dot': {'fill': WHITE}, 'mk-dot': {'fill': BLUE}, 'rt-dot': {'fill': BLUE},
        'nm-str': {'fill': YELLOW},
        'mk-str': {'x': X(m_str) - 2.5, 'fill': YELLOW},
        'rt-str': {'text': f'{m_str:.2f}', 'fill': YELLOW},
    }
    for i in range(R_runs):
        s3[f'd-str-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Train {R_runs} times against fresh random sets: "striped" stays high every time (average {m_str:.3f}, all {n_above_str} above 0.5).',
                 f'换不同随机集重跑 {R_runs} 次：“条纹”每次都稳居高位（均值 {m_str:.3f}，全部 {n_above_str} 次高于 0.5）。'), s3)

    # Step 4: 40 runs for dotted and random scatter across [0, 1]
    s4 = {
        'nm-str': {'fill': WHITE}, 'mk-str': {'fill': TEAL}, 'rt-str': {'fill': TEAL},
        'nm-dot': {'fill': YELLOW},
        'mk-dot': {'x': X(m_dot) - 2.5, 'fill': YELLOW},
        'mk-rnd': {'x': X(m_rnd) - 2.5, 'fill': GREY},
        'rt-dot': {'text': f'{m_dot:.2f}', 'fill': YELLOW},
        'rt-rnd': {'text': f'{m_rnd:.2f}', 'fill': GREY},
    }
    for i in range(R_runs):
        s4[f'd-str-{i}'] = {'fill': TEAL}
        s4[f'd-dot-{i}'] = {'o': 1, 'fill': YELLOW}
        s4[f'd-rnd-{i}'] = {'o': 1}
    sc.change(bi(f'Over {R_runs} runs, "dotted" swings from zero to one (average {m_dot:.2f}), behaving much like random sets ({m_rnd:.2f}).',
                 f'在 {R_runs} 次运行中，“点状”从零剧烈摆动到一（均值 {m_dot:.2f}），表现和随机集（{m_rnd:.2f}）几乎一样。'), s4)

    # Step 5: Statistical test verdict (striped passes, dotted fails)
    s5 = {
        'mk-dot': {'fill': RED},
        'rt-str': {'text': f'{m_str:.2f} ✓', 'fill': TEAL},
        'rt-dot': {'text': f'{m_dot:.2f} ✗', 'fill': YELLOW},
        'nm-dot': {'fill': YELLOW},
    }
    for i in range(R_runs):
        s5[f'd-dot-{i}'] = {'fill': RED}
    sc.change(bi(f'Testing against random directions keeps "striped" and rejects "dotted" (it may be just chance: p = {p_dot:.2f}, cutoff {alpha:.3f}).',
                 f'与随机方向做统计检验后，“条纹”显著通过，而“点状”被剔除（可能只是碰巧：p = {p_dot:.2f}，门槛 {alpha:.3f}）。'), s5)

    # Step 6: Takeaway
    s6 = {
        'nm-dot': {'fill': WHITE},
        'rt-dot': {'fill': RED},
        'bar': {'o': 1},
        'bt': {'o': 1},
    }
    sc.change(bi('A single concept direction can look convincing by luck; always repeat against many random sets and test the gap.',
                 '单次算出的概念方向可能纯属碰巧；必须换多组随机样本重复测试，检验差距是否真实。'), s6)

    return sc


dims['tcav-random-testing'] = scene_tcav_random_testing().write(OUT, 'tcav-random-testing')
print(json.dumps(dims))
