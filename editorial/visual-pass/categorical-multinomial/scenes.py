import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('categorical-multinomial')
F = ns['F']
multinomial_pmf = ns['multinomial_pmf']
p = ns['p']                                      # (1/2, 1/3, 1/6)
p_str = f'({p[0]}, {p[1]}, {p[2]})'

n_draws = 3
counts_ex = (2, 1, 0)
counts_fact = ''.join(f'{c}!' for c in counts_ex)
p_seq = p[0] * p[0] * p[1]                       # 1/12
p_cnt = multinomial_pmf(n_draws, counts_ex, p)   # 1/4
n_orderings = int(p_cnt / p_seq)                 # 3
exp_counts = [n_draws * pi for pi in p]          # [3/2, 1, 1/2]
exp_str = f'({exp_counts[0]}, {exp_counts[1]}, {exp_counts[2]})'
cov_01 = -n_draws * p[0] * p[1]                  # -1/2

OUT = R / 'public' / 'anim' / 'categorical-multinomial'
dims = {}


def scene_ordered_vs_multinomial_count():
    sc = Scene(bi(f'{n_orderings} orderings give count {counts_ex} prob {p_cnt}',
                  f'{n_orderings} 种顺序合并得计数 {counts_ex} 概率 {p_cnt}'), h=308)

    # Top: 3 sequence cards
    seqs = [
        ('s0', bi('C – C – Calc', '缓 – 缓 – 算'), 20),
        ('s1', bi('C – Calc – C', '缓 – 算 – 缓'), 146),
        ('s2', bi('Calc – C – C', '算 – 缓 – 缓'), 272),
    ]
    for sid, lbl, sx in seqs:
        sc.rect(sid, sx, 54, 110, 56, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
        sc.text(f'{sid}a', sx + 55, 76, lbl, size=13, color=WHITE, weight=700, o=0)
        sc.text(f'{sid}b', sx + 55, 98, f'p = {p_seq}', size=13, color=YELLOW, weight=700, o=0)

    # Arrows converging into count card
    sc.arrow('a0', 75, 110, 152, 150, color=TEAL, sw=1.8, o=0)
    sc.arrow('a1', 201, 110, 201, 150, color=TEAL, sw=1.8, o=0)
    sc.arrow('a2', 327, 110, 250, 150, color=TEAL, sw=1.8, o=0)

    # Middle count card
    sc.rect('cnt', 66, 154, 270, 66, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)
    sc.text('cnta', 201, 178, bi(f'Count vector x = {counts_ex}', f'计数向量 x = {counts_ex}'), size=13, color=GREY, weight=700, o=0)
    sc.text('cntb', 201, 204, f'P(X={counts_ex}) = {n_orderings} × {p_seq} = {p_cnt}', size=14, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 246, 366, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 201, 246 + 20 + 5,
            bi('Independent draws: n!/(x₁!x₂!x₃!) counts sequences',
               '固定 n 次独立抽样：多项系数在数互斥的有序序列'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: First ordered sequence C-C-Calc
    sc.change(bi(f'With p = {p_str}, the ordered sequence cache–cache–calc has probability ({p[0]})²({p[1]}) = {p_seq}.',
                 f'在 p = {p_str} 下，有序序列“缓–缓–算”的概率为 ({p[0]})²({p[1]}) = {p_seq}。'), {
        's0': {'o': 1, 'stroke': YELLOW}, 's0a': {'o': 1}, 's0b': {'o': 1},
    })

    # Step 2: Other 2 orderings share the same 1/12
    sc.change(bi(f'Two other disjoint orderings give the same counts {counts_ex}; each also has probability {p_seq}.',
                 f'另外两种互斥顺序也对应同一组计数 {counts_ex}，各自的概率同样是 {p_seq}。'), {
        's0': {'stroke': BLUE}, 's0b': {'fill': WHITE},
        's1': {'o': 1, 'stroke': YELLOW}, 's1a': {'o': 1}, 's1b': {'o': 1},
        's2': {'o': 1, 'stroke': YELLOW}, 's2a': {'o': 1}, 's2b': {'o': 1},
    })

    # Step 3: Add all 3 -> 1/4
    sc.change(bi(f'Summing all {n_draws}!/({counts_fact}) = {n_orderings} disjoint orderings yields multinomial mass P(X = {counts_ex}) = {p_cnt}.',
                 f'把全部 {n_draws}!/({counts_fact}) = {n_orderings} 种互斥序列相加，得到多项分布概率 P(X = {counts_ex}) = {p_cnt}。'), {
        's1': {'stroke': BLUE}, 's1b': {'fill': WHITE}, 's2': {'stroke': BLUE}, 's2b': {'fill': WHITE},
        'a0': {'o': 1}, 'a1': {'o': 1}, 'a2': {'o': 1},
        'cnt': {'o': 1, 'stroke': YELLOW}, 'cnta': {'o': 1}, 'cntb': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Categorical describes one label (n = 1); multinomial describes counts across fixed n independent draws with unchanged p.',
                 '类别分布描述单次标签（n = 1），多项分布描述固定 n 次独立且概率不变抽样的计数向量。'), {
        'cnt': {'stroke': TEAL}, 'cntb': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_negative_count_covariance():
    sc = Scene(bi(f'Fixed n = {n_draws} couples counts: Cov = {cov_01}',
                  f'固定总数 n = {n_draws} 让计数负相关：Cov = {cov_01}'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=186, h=148,
              xlim=(-0.6, 2.6), ylim=(0.0, 1.85),
              xticks=[], yticks=[0, 0.5, 1, 1.5],
              xlabel='', ylabel='E[X_i]', shown=False)
    for i, xlbl in enumerate([bi('cache', '缓存'), bi('calc', '计算'), bi('search', '搜索')]):
        sc.line(f'xtk-{i}', ax.X(i), ax.Y(0), ax.X(i), ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', ax.X(i), ax.Y(0) + 17, xlbl, size=13, color=GREY, o=0)

    cols = [BLUE, TEAL, PURPLE]
    bw = 26
    for i, ev in enumerate(exp_counts):
        h_px = ax.Y(0) - ax.Y(float(ev))
        sc.rect(f'b-{i}', ax.X(i) - bw / 2, ax.Y(float(ev)), bw, h_px,
                fill=cols[i], fill_opacity=0.85, stroke=cols[i], sw=1.2, rx=3, o=0)
        sc.text(f'bt-{i}', ax.X(i), ax.Y(float(ev)) - 6, str(ev), size=13, color=cols[i], weight=700, o=0)

    # Right summary card
    sc.rect('card', 246, 50, 140, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 72, bi(f'Multinomial({n_draws}, p)', f'多项分布 (n = {n_draws})'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 100, f'X₁ + X₂ + X₃ = {n_draws}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('r2', 316, 126, bi('More X₁ → less X₂', 'X₁ 越多 → X₂ 越少'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 316, 152, f'Cov(X₁,X₂) = {cov_01}', size=13, color=RED, weight=700, o=0)
    sc.text('r4', 316, 178, 'Cov = −n p_i p_j', size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 248 + 19 + 5,
            bi('Independent draws ≠ independent counts (sum = n)',
               '各次抽样独立 ≠ 各类计数独立（总和固定为 n）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Expected counts (3/2, 1, 1/2)
    s1 = ax.show(1)
    s1.update({'xtk-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtk-2': {'o': 1},
               'xtl-0': {'o': 1}, 'xtl-1': {'o': 1}, 'xtl-2': {'o': 1},
               'card': {'o': 1}, 'ch': {'o': 1}})
    for i in range(3):
        s1[f'b-{i}'] = {'o': 1}
        s1[f'bt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'For n = {n_draws} and p = {p_str}, expected counts are np = {exp_str}—fractions that need not be integers.',
                 f'n = {n_draws}、p = {p_str} 时，期望计数 np = {exp_str}，不必是实际能观察到的整数。'), s1)

    # Step 2: Fixed sum X1 + X2 + X3 = 3
    sc.change(bi(f'Because all counts must sum to the fixed total n = {n_draws}, extra cache requests leave fewer slots for calculator requests.',
                 f'由于三类计数总和固定为 n = {n_draws}，缓存请求越多，留给计算服务的名额就越少。'), {
        'r1': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW},
        **{f'bt-{i}': {'fill': c} for i, c in enumerate(cols)},
        'b-0': {'stroke': YELLOW, 'sw': 2.0}, 'b-1': {'stroke': YELLOW, 'sw': 2.0},
    })

    # Step 3: Negative covariance -1/2 (reset r1 color)
    sc.change(bi(f'For distinct categories, Cov(X_i, X_j) = −n p_i p_j: here Cov(cache, calc) = {cov_01} (it vanishes if a category has p = 0 or 1).',
                 f'不同类别的协方差为 Cov(X_i, X_j) = −n p_i p_j：这里缓存与计算协方差为 {cov_01}（若某类概率为 0 或 1，协方差为零）。'), {
        'b-0': {'stroke': BLUE, 'sw': 1.2}, 'b-1': {'stroke': TEAL, 'sw': 1.2},
        'r1': {'fill': WHITE}, 'r2': {'fill': TEAL}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('Independent draws still produce coupled counts, making the covariance matrix n(diag(p) − ppᵀ) singular.',
                 '各次抽样独立仍会产生相互牵连的计数，因此协方差矩阵 n(diag(p) − ppᵀ) 必然奇异。'), {
        'r3': {'fill': RED}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('ordered-vs-multinomial-count', scene_ordered_vs_multinomial_count),
                 ('negative-count-covariance', scene_negative_count_covariance)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
