import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('conjugate-priors')
F = ns['F']
beta_update = ns['beta_update']
dirichlet_update = ns['dirichlet_update']
gamma_poisson_update = ns['gamma_poisson_update']

# Beta sequential vs batch
a0, b0 = 2, 2
s_b1, f_b1 = 1, 1
s_b2, f_b2 = 2, 0
a1, b1 = beta_update(a0, b0, s_b1, f_b1)          # (3, 3)
a2, b2 = beta_update(a1, b1, s_b2, f_b2)          # (5, 3)
ab, bb = beta_update(a0, b0, s_b1 + s_b2, f_b1 + f_b2)  # (5, 3)
beta_mean = ab / (ab + bb)                        # 5/8

# Dirichlet update: (1, 2, 1) + (2, 0, 3) -> (3, 2, 4)
d_prior = (1, 2, 1)
d_counts = (2, 0, 3)
d_post = dirichlet_update(d_prior, d_counts)      # (3, 2, 4)
d_post_str = f'({d_post[0]}, {d_post[1]}, {d_post[2]})'
d_means = [x / sum(d_post) for x in d_post]       # [1/3, 2/9, 4/9]

# Gamma-Poisson update: Gamma(2, 1) + counts (1, 4), exposures (1, 2) -> Gamma(7, 4)
g_a0, g_b0 = 2, 1
g_counts = (1, 4)
g_exps = (1, 2)
g_a, g_b = gamma_poisson_update(g_a0, g_b0, g_counts, g_exps)  # (7, 4)
g_mean = g_a / g_b                                 # 7/4
g_var = g_a / (g_b ** 2)                           # 7/16
sum_y = sum(g_counts)                              # 5
sum_t = sum(g_exps)                                # 3

OUT = R / 'public' / 'anim' / 'conjugate-priors'
dims = {}


def scene_beta_sequential_vs_batch():
    sc = Scene(bi('Sequential vs. batch Beta–Bernoulli update',
                  'Beta–伯努利：顺序更新与批量更新一致'), h=308)

    # Top lane: Sequential updates
    sc.text('h1', 10, 56, bi('Sequential: +(successes, failures)', '顺序更新：+(成功, 失败)'),
            size=13, color=BLUE, weight=700, anchor='start', o=0)

    sc.rect('s0', 10, 68, 80, 48, fill='#172136', stroke=GREY, sw=1.3, rx=6, o=0)
    sc.text('s0a', 50, 86, bi('Prior', '先验'), size=13, color=GREY, o=0)
    sc.text('s0b', 50, 106, f'Beta({a0},{b0})', size=13, color=WHITE, weight=700, o=0)

    sc.text('sa1', 118, 82, f'+({s_b1},{f_b1})', size=13, color=TEAL, weight=700, o=0)
    sc.text('sa1a', 118, 100, '→', size=15, color=WHITE, weight=700, o=0)

    sc.rect('s1', 146, 68, 86, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('s1a', 189, 86, bi('Batch 1', '第 1 批后'), size=13, color=GREY, o=0)
    sc.text('s1b', 189, 106, f'Beta({a1},{b1})', size=13, color=BLUE, weight=700, o=0)

    sc.text('sa2', 260, 82, f'+({s_b2},{f_b2})', size=13, color=TEAL, weight=700, o=0)
    sc.text('sa2a', 260, 100, '→', size=15, color=WHITE, weight=700, o=0)

    sc.rect('s2', 288, 68, 102, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('s2a', 339, 86, bi('Posterior', '后验'), size=13, color=GREY, o=0)
    sc.text('s2b', 339, 106, f'Beta({a2},{b2})', size=13, color=TEAL, weight=700, o=0)

    # Bottom lane: One batch update
    sc.text('h2', 10, 148, bi('Batch: all counts +(s, f) at once', '批量更新：一次汇总 +(成功, 失败)'),
            size=13, color=PURPLE, weight=700, anchor='start', o=0)

    sc.rect('b0', 10, 160, 80, 48, fill='#172136', stroke=GREY, sw=1.3, rx=6, o=0)
    sc.text('b0a', 50, 178, bi('Prior', '先验'), size=13, color=GREY, o=0)
    sc.text('b0b', 50, 198, f'Beta({a0},{b0})', size=13, color=WHITE, weight=700, o=0)

    sc.text('ba1', 118, 174, f'+({s_b1 + s_b2},{f_b1 + f_b2})', size=13, color=PURPLE, weight=700, o=0)
    sc.text('ba1a', 118, 192, '→', size=15, color=WHITE, weight=700, o=0)

    sc.rect('b1', 146, 160, 110, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('b1a', 201, 178, bi('Same posterior', '相同后验'), size=13, color=GREY, o=0)
    sc.text('b1b', 201, 198, f'Beta({ab},{bb})', size=13, color=TEAL, weight=700, o=0)

    sc.rect('b2', 288, 160, 102, 48, fill='#172136', stroke=PURPLE, sw=1.3, rx=6, o=0)
    sc.text('b2a', 339, 178, bi('Post. mean', '后验均值'), size=13, color=GREY, o=0)
    sc.text('b2b', 339, 198, f'E[p|D] = {beta_mean}', size=13, color=PURPLE, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 20, 244, 364, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 244 + 20 + 5,
            bi(f'Sufficient counts add: Beta({a2},{b2}) is order-invariant',
               f'充分统计量直接相加：Beta({a2},{b2}) 与到达顺序无关'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Start from Beta(2,2), observe (1s, 1f) -> Beta(3,3)
    sc.change(bi(f'Starting from Beta({a0},{b0}), observing {s_b1} success and {f_b1} failure updates the shapes to Beta({a1},{b1}).',
                 f'从 Beta({a0},{b0}) 出发，观察到 {s_b1} 次成功、{f_b1} 次失败后，后验更新为 Beta({a1},{b1})。'), {
        'h1': {'o': 1}, 's0': {'o': 1}, 's0a': {'o': 1}, 's0b': {'o': 1},
        'sa1': {'o': 1, 'fill': YELLOW}, 'sa1a': {'o': 1},
        's1': {'o': 1, 'stroke': YELLOW}, 's1a': {'o': 1}, 's1b': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Second batch (2s, 0f) -> Beta(5,3)
    sc.change(bi(f'Using Beta({a1},{b1}) as the new prior and adding {s_b2} more successes yields Beta({a2},{b2}).',
                 f'以 Beta({a1},{b1}) 作为新先验，再加入 {s_b2} 次成功，得到后验 Beta({a2},{b2})。'), {
        'sa1': {'fill': TEAL}, 's1': {'stroke': BLUE}, 's1b': {'fill': BLUE},
        'sa2': {'o': 1, 'fill': YELLOW}, 'sa2a': {'o': 1},
        's2': {'o': 1, 'stroke': YELLOW}, 's2a': {'o': 1}, 's2b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: One batch of (3s, 1f) lands on the exact same Beta(5,3)
    sc.change(bi(f'Updating Beta({a0},{b0}) in one batch with ({s_b1 + s_b2}, {f_b1 + f_b2}) reaches the exact same Beta({ab},{bb}).',
                 f'从 Beta({a0},{b0}) 一次性批量加入 ({s_b1 + s_b2}, {f_b1 + f_b2})，同样得到 Beta({ab},{bb})。'), {
        'sa2': {'fill': TEAL}, 's2': {'stroke': TEAL}, 's2b': {'fill': TEAL},
        'h2': {'o': 1}, 'b0': {'o': 1}, 'b0a': {'o': 1}, 'b0b': {'o': 1},
        'ba1': {'o': 1, 'fill': YELLOW}, 'ba1a': {'o': 1},
        'b1': {'o': 1, 'stroke': YELLOW}, 'b1a': {'o': 1}, 'b1b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Posterior mean = 5/8, fixed p and conditional independence required
    sc.change(bi(f'Both routes give posterior mean {beta_mean}, provided trials have fixed p and are conditionally independent.',
                 f'两条路径给出相同的后验均值 {beta_mean}，前提是概率 p 固定且各次试验条件独立。'), {
        'ba1': {'fill': PURPLE}, 'b1': {'stroke': TEAL}, 'b1b': {'fill': TEAL},
        'b2': {'o': 1, 'stroke': YELLOW}, 'b2a': {'o': 1}, 'b2b': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_dirichlet_and_gamma_updates():
    sc = Scene(bi('Dirichlet & Gamma–Poisson updates',
                  'Dirichlet 计数与 Gamma–泊松时长更新'), h=308)

    # Left panel: Dirichlet posterior means (1/3, 2/9, 4/9)
    ax = Axes(sc, 'ax', x=46, y=50, w=186, h=146,
              xlim=(-0.5, 2.5), ylim=(0.0, 0.55),
              xticks=[], yticks=[0, 0.2, 0.4],
              xlabel=bi('category', '类别'), ylabel=bi('E[pᵢ|D]', 'E[pᵢ|D]'), shown=False)
    for i in range(3):
        sc.line(f'xtk-{i}', ax.X(i), ax.Y(0), ax.X(i), ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', ax.X(i), ax.Y(0) + 17, f'n{i+1}={d_counts[i]}', size=13, color=GREY, o=0)

    bar_cols = [BLUE, TEAL, PURPLE]
    for i, mval in enumerate(d_means):
        cx = ax.X(i)
        y_top = ax.Y(float(mval))
        h_bar = ax.Y(0) - y_top
        sc.rect(f'db-{i}', cx - 16, y_top, 32, h_bar, fill=bar_cols[i], fill_opacity=0.85,
                stroke=bar_cols[i], sw=1.4, rx=3, o=0)
        sc.text(f'dl-{i}', cx, y_top - 6, f'{mval}', size=13, color=bar_cols[i], weight=700, o=0)

    # Right card: Gamma-Poisson (shape, rate) update
    sc.rect('card', 244, 50, 142, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 70, bi('Gamma–Poisson', 'Gamma–泊松'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 98, bi(f'prior: ({g_a0}, {g_b0})', f'先验: ({g_a0}, {g_b0})'), size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 315, 124, f'+Σy={sum_y}, +Σt={sum_t}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 315, 150, bi(f'Gamma({g_a}, {g_b})', f'后验 Gamma({g_a}, {g_b})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 315, 178, f'E={g_mean}, V={g_var}', size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi(f'Add counts to shapes; add total exposure Σt={sum_t} to rate',
               f'计数加到形状参数；总观察时长 Σt={sum_t} 加到速率参数'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Dirichlet (1,2,1) + counts (2,0,3) -> (3,2,4)
    s1 = ax.show(1)
    s1.update({'xtk-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtk-2': {'o': 1},
               'xtl-0': {'o': 1}, 'xtl-1': {'o': 1}, 'xtl-2': {'o': 1},
               'db-0': {'o': 1, 'stroke': YELLOW}, 'dl-0': {'o': 1, 'fill': YELLOW},
               'db-1': {'o': 1, 'stroke': YELLOW}, 'dl-1': {'o': 1, 'fill': YELLOW},
               'db-2': {'o': 1, 'stroke': YELLOW}, 'dl-2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Dirichlet{d_prior} plus counts {d_counts} gives posterior {d_post_str} with means ({d_means[0]}, {d_means[1]}, {d_means[2]}).',
                 f'Dirichlet{d_prior} 加上计数 {d_counts} 得到后验 {d_post_str}，均值分别为 ({d_means[0]}, {d_means[1]}, {d_means[2]})。'), s1)

    # Step 2: Unobserved category 2 still has positive mean 2/9
    sc.change(bi(f'Category 2 has count {d_counts[1]}, yet keeps positive posterior mean {d_means[1]} because its prior shape is {d_prior[1]}.',
                 f'第 2 类虽未观察到（计数 {d_counts[1]}），因先验形状为 {d_prior[1]}，仍保留正后验均值 {d_means[1]}。'), {
        'db-0': {'stroke': BLUE}, 'dl-0': {'fill': BLUE},
        'db-2': {'stroke': PURPLE}, 'dl-2': {'fill': PURPLE},
        'db-1': {'stroke': YELLOW}, 'dl-1': {'fill': YELLOW},
    })

    # Step 3: Gamma(2,1) + counts (1,4) over exposures (1,2) -> Gamma(7,4)
    sc.change(bi(f'For Gamma({g_a0},{g_b0}) (shape, rate), counts {g_counts} (sum {sum_y}) over exposures {g_exps} (sum {sum_t}) give Gamma({g_a},{g_b}).',
                 f'Gamma({g_a0},{g_b0})（形状、速率）在时长 {g_exps}（总和 {sum_t}）内观察计数 {g_counts}（总和 {sum_y}），得 Gamma({g_a},{g_b})。'), {
        'db-1': {'stroke': TEAL}, 'dl-1': {'fill': TEAL},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Mean 7/4 and variance 7/16 with total exposure sum
    sc.change(bi(f'Gamma({g_a},{g_b}) has mean {g_mean} and variance {g_var} after adding total exposure Σt = {sum_t} to the rate.',
                 f'加入总观察时长 Σt = {sum_t} 后，Gamma({g_a},{g_b}) 的均值为 {g_mean}、方差为 {g_var}。'), {
        'r2': {'fill': TEAL}, 'r3': {'fill': BLUE},
        'r4': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('beta-sequential-vs-batch', scene_beta_sequential_vs_batch),
                 ('dirichlet-and-gamma-updates', scene_dirichlet_and_gamma_updates)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
