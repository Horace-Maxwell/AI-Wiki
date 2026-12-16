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
    sc = Scene(bi('Step-by-step vs batch Beta update',
                  'Beta–伯努利：分批顺序更新与一次汇总一致'), h=308)

    # Top lane: Sequential updates
    sc.text('h1', 10, 56, bi('Step by step: add +(successes, failures)', '分批更新：依次加上 +(成功, 失败)'),
            size=13, color=BLUE, weight=700, anchor='start', o=0)

    sc.rect('s0', 10, 68, 80, 48, fill='#172136', stroke=GREY, sw=1.3, rx=6, o=0)
    sc.text('s0a', 50, 86, bi('Prior', '初始先验'), size=13, color=GREY, o=0)
    sc.text('s0b', 50, 106, f'Beta({a0},{b0})', size=13, color=WHITE, weight=700, o=0)

    sc.text('sa1', 118, 82, f'+({s_b1},{f_b1})', size=13, color=TEAL, weight=700, o=0)
    sc.text('sa1a', 118, 100, '→', size=15, color=WHITE, weight=700, o=0)

    sc.rect('s1', 146, 68, 86, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('s1a', 189, 86, bi('Batch 1', '第 1 批后'), size=13, color=GREY, o=0)
    sc.text('s1b', 189, 106, f'Beta({a1},{b1})', size=13, color=BLUE, weight=700, o=0)

    sc.text('sa2', 255, 82, f'+({s_b2},{f_b2})', size=13, color=TEAL, weight=700, o=0)
    sc.text('sa2a', 255, 100, '→', size=15, color=WHITE, weight=700, o=0)

    sc.rect('s2', 278, 68, 112, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('s2a', 334, 86, bi('Posterior', '最终后验'), size=13, color=GREY, o=0)
    sc.text('s2b', 334, 106, f'Beta({a2},{b2})', size=13, color=TEAL, weight=700, o=0)

    # Bottom lane: One batch update
    sc.text('h2', 10, 148, bi('One batch: add total +(successes, failures)', '批量更新：一次汇总加上总 +(成功, 失败)'),
            size=13, color=PURPLE, weight=700, anchor='start', o=0)

    sc.rect('b0', 10, 160, 80, 48, fill='#172136', stroke=GREY, sw=1.3, rx=6, o=0)
    sc.text('b0a', 50, 178, bi('Prior', '初始先验'), size=13, color=GREY, o=0)
    sc.text('b0b', 50, 198, f'Beta({a0},{b0})', size=13, color=WHITE, weight=700, o=0)

    sc.text('ba1', 118, 174, f'+({s_b1 + s_b2},{f_b1 + f_b2})', size=13, color=PURPLE, weight=700, o=0)
    sc.text('ba1a', 118, 192, '→', size=15, color=WHITE, weight=700, o=0)

    sc.rect('b1', 146, 160, 112, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('b1a', 202, 178, bi('Same posterior', '相同后验'), size=13, color=GREY, o=0)
    sc.text('b1b', 202, 198, f'Beta({ab},{bb})', size=13, color=TEAL, weight=700, o=0)

    sc.rect('b2', 278, 160, 112, 48, fill='#172136', stroke=PURPLE, sw=1.3, rx=6, o=0)
    sc.text('b2a', 334, 178, bi('Posterior mean', '后验均值'), size=13, color=GREY, o=0)
    sc.text('b2b', 334, 198, f'E[p|D] = {beta_mean}', size=13, color=PURPLE, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 16, 244, 368, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 20 + 5,
            bi(f'Counts add directly: Beta({a2}, {b2}) ignores arrival order',
               f'计数统计量直接相加：后验 Beta({a2}, {b2}) 与到达顺序无关'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Start from Beta(2,2), observe (1s, 1f) -> Beta(3,3)
    sc.change(bi(f'Start with a Beta({a0}, {b0}) belief about the success chance p. One success and one failure just add to it: Beta({a1}, {b1}).',
                 f'对成功率 p 的初始看法是 Beta({a0}, {b0})。一次成功、一次失败直接加到参数上，得到 Beta({a1}, {b1})。'), {
        'h1': {'o': 1}, 's0': {'o': 1}, 's0a': {'o': 1}, 's0b': {'o': 1},
        'sa1': {'o': 1, 'fill': YELLOW}, 'sa1a': {'o': 1},
        's1': {'o': 1, 'stroke': YELLOW}, 's1a': {'o': 1}, 's1b': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Second batch (2s, 0f) -> Beta(5,3)
    sc.change(bi(f'Next, from Beta({a1}, {b1}), two successes and no failures add on to reach Beta({a2}, {b2}).',
                 f'接着以 Beta({a1}, {b1}) 作为新先验，再观察到两胜零败并继续相加，后验变为 Beta({a2}, {b2})。'), {
        'sa1': {'fill': TEAL}, 's1': {'stroke': BLUE}, 's1b': {'fill': BLUE},
        'sa2': {'o': 1, 'fill': YELLOW}, 'sa2a': {'o': 1},
        's2': {'o': 1, 'stroke': YELLOW}, 's2a': {'o': 1}, 's2b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: One batch of (3s, 1f) lands on the exact same Beta(5,3)
    sc.change(bi(f'Updating Beta({a0}, {b0}) in one batch of three successes and one failure lands on the exact same Beta({ab}, {bb}).',
                 f'若从初始先验 Beta({a0}, {b0}) 出发一次性批量加入三胜一败，同样准确落到同一个后验 Beta({ab}, {bb})。'), {
        'sa2': {'fill': TEAL}, 's2': {'stroke': TEAL}, 's2b': {'fill': TEAL},
        'h2': {'o': 1}, 'b0': {'o': 1}, 'b0a': {'o': 1}, 'b0b': {'o': 1},
        'ba1': {'o': 1, 'fill': YELLOW}, 'ba1a': {'o': 1},
        'b1': {'o': 1, 'stroke': YELLOW}, 'b1a': {'o': 1}, 'b1b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Posterior mean = 5/8, fixed p and conditional independence required
    sc.change(bi(f'Both routes give posterior mean {beta_mean}: because counts just add, arrival order never changes the answer under independent fixed-p trials.',
                 f'两条路线都给出后验均值 {beta_mean}：在成功率 p 固定且各次试验条件独立时，更新结果与数据到达顺序无关。'), {
        'ba1': {'fill': PURPLE}, 'b1': {'stroke': TEAL}, 'b1b': {'fill': TEAL},
        'b2': {'o': 1, 'stroke': YELLOW}, 'b2a': {'o': 1}, 'b2b': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_dirichlet_and_gamma_updates():
    sc = Scene(bi('Dirichlet counts & Gamma exposure updates',
                  '多类别计数与泊松时长的共轭更新'), h=308)

    # Left panel: Dirichlet posterior means (1/3, 2/9, 4/9)
    ax = Axes(sc, 'ax', x=46, y=50, w=182, h=146,
              xlim=(-0.5, 2.5), ylim=(0.0, 0.55),
              xticks=[], yticks=[0, 0.2, 0.4],
              xlabel=bi('category (times seen)', '类别（观测次数）'), ylabel='E[pᵢ|D]', shown=False)
    for i in range(3):
        sc.line(f'xtk-{i}', ax.X(i), ax.Y(0), ax.X(i), ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', ax.X(i), ax.Y(0) + 17, bi(f'seen {d_counts[i]}', f'见到 {d_counts[i]}'), size=13, color=GREY, o=0)

    bar_cols = [BLUE, TEAL, PURPLE]
    for i, mval in enumerate(d_means):
        cx = ax.X(i)
        y_top = ax.Y(float(mval))
        h_bar = ax.Y(0) - y_top
        sc.rect(f'db-{i}', cx - 16, y_top, 32, h_bar, fill=bar_cols[i], fill_opacity=0.85,
                stroke=bar_cols[i], sw=1.4, rx=3, o=0)
        sc.text(f'dl-{i}', cx, y_top - 6, f'{mval}', size=13, color=bar_cols[i], weight=700, o=0)

    # Right card: Gamma-Poisson (shape, rate) update
    sc.rect('card', 238, 50, 152, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 314, 70, bi('Gamma–Poisson', 'Gamma–泊松'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 314, 98, bi(f'prior: shape {g_a0}, rate {g_b0}', f'先验: 形状 {g_a0}, 速率 {g_b0}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 314, 124, bi(f'add +{sum_y} events, +{sum_t} time', f'加总次数 +{sum_y}, 总时长 +{sum_t}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 314, 150, bi(f'Gamma({g_a}, {g_b})', f'后验 Gamma({g_a}, {g_b})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 314, 178, bi(f'mean {g_mean}, var {g_var}', f'均值 {g_mean}, 方差 {g_var}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 246, 372, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'Add counts to shapes; add total exposure {sum_t} to rate',
               f'观测次数加进形状参数；总观测时长 {sum_t} 加进速率参数'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Dirichlet (1,2,1) + counts (2,0,3) -> (3,2,4)
    s1 = ax.show(1)
    s1.update({'xtk-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtk-2': {'o': 1},
               'xtl-0': {'o': 1}, 'xtl-1': {'o': 1}, 'xtl-2': {'o': 1},
               'db-0': {'o': 1, 'stroke': YELLOW}, 'dl-0': {'o': 1, 'fill': YELLOW},
               'db-1': {'o': 1, 'stroke': YELLOW}, 'dl-1': {'o': 1, 'fill': YELLOW},
               'db-2': {'o': 1, 'stroke': YELLOW}, 'dl-2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'For three categories, adding the counts seen to the prior’s starting numbers (one, two, one) gives expected shares ({d_means[0]}, {d_means[1]}, {d_means[2]}).',
                 f'推广到三个类别：把见到的次数加到先验的起始数字（一、二、一）上，得到期望占比 ({d_means[0]}, {d_means[1]}, {d_means[2]})。'), s1)

    # Step 2: Unobserved category 2 still has positive mean 2/9
    sc.change(bi(f'The middle category saw {d_counts[1]} events, yet keeps positive posterior mean {d_means[1]} because its prior shape started at {d_prior[1]}.',
                 f'中间类别的观测次数虽为 {d_counts[1]}，但因先验形状取 {d_prior[1]} 为正，其后验均值仍保留正值 {d_means[1]} 而非零。'), {
        'db-0': {'stroke': BLUE}, 'dl-0': {'fill': BLUE},
        'db-2': {'stroke': PURPLE}, 'dl-2': {'fill': PURPLE},
        'db-1': {'stroke': YELLOW}, 'dl-1': {'fill': YELLOW},
    })

    # Step 3: Gamma(2,1) + counts (1,4) over exposures (1,2) -> Gamma(7,4)
    sc.change(bi(f'For event rates, starting from Gamma shape two and rate one, adding total count {sum_y} and total exposure time {sum_t} gives Gamma({g_a}, {g_b}).',
                 f'对单位时间事件率，从形状二、速率一的 Gamma 先验出发，分别加上总次数 {sum_y} 与总观测时长 {sum_t}，得 Gamma({g_a}, {g_b})。'), {
        'db-1': {'stroke': TEAL}, 'dl-1': {'fill': TEAL},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Mean 7/4 and variance 7/16 with total exposure sum
    sc.change(bi(f'Adding total exposure time {sum_t} (not the window count) to the rate gives posterior mean {g_mean} and variance {g_var}.',
                 f'把总观测时长 {sum_t}（而非时段个数）加到速率参数上，得到后验均值 {g_mean} 与方差 {g_var}。'), {
        'r2': {'fill': TEAL}, 'r3': {'fill': BLUE},
        'r4': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('beta-sequential-vs-batch', scene_beta_sequential_vs_batch),
                 ('dirichlet-and-gamma-updates', scene_dirichlet_and_gamma_updates)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
