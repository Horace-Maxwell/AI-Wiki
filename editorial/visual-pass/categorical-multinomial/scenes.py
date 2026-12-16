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
    sc = Scene(bi(f'Three orderings add up to chance {p_cnt}',
                  f'三种顺序相加得出总概率 {p_cnt}'), h=308)

    # Top: 3 sequence cards
    seqs = [
        ('s0', bi('cache-cache-calc', '缓存-缓存-计算'), 8),
        ('s1', bi('cache-calc-cache', '缓存-计算-缓存'), 137),
        ('s2', bi('calc-cache-cache', '计算-缓存-缓存'), 266),
    ]
    for sid, lbl, sx in seqs:
        sc.rect(sid, sx, 54, 126, 56, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
        sc.text(f'{sid}a', sx + 63, 76, lbl, size=13, color=WHITE, weight=700, o=0)
        sc.text(f'{sid}b', sx + 63, 98, f'p = {p_seq}', size=13, color=YELLOW, weight=700, o=0)

    # Arrows converging into count card
    sc.arrow('a0', 71, 110, 152, 150, color=TEAL, sw=1.8, o=0)
    sc.arrow('a1', 200, 110, 200, 150, color=TEAL, sw=1.8, o=0)
    sc.arrow('a2', 329, 110, 248, 150, color=TEAL, sw=1.8, o=0)

    # Middle count card
    sc.rect('cnt', 50, 154, 300, 66, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)
    sc.text('cnta', 200, 178, bi(f'Count vector x = {counts_ex}', f'计数向量 x = {counts_ex}'), size=13, color=GREY, weight=700, o=0)
    sc.text('cntb', 200, 204, f'P(X = {counts_ex}) = {n_orderings} × {p_seq} = {p_cnt}', size=14, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 246, 376, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 20 + 5,
            bi('The multiplier 3 counts the separate orderings',
               '乘数 3 就是互不重叠的排列顺序的个数'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: First ordered sequence C-C-Calc
    sc.change(bi(f'An invented router sends each request to cache, calculator or search with chances {p_str}. Cache-cache-calc has chance {p_seq}.',
                 f'一个编出来的路由器以概率 {p_str} 把请求发往缓存、计算或搜索。“缓存-缓存-计算”这个顺序的概率是 {p_seq}。'), {
        's0': {'o': 1, 'stroke': YELLOW}, 's0a': {'o': 1}, 's0b': {'o': 1},
    })

    # Step 2: Other 2 orderings share the same 1/12
    sc.change(bi(f'Two other non-overlapping orderings yield the same service counts {counts_ex}, and each one also has chance {p_seq}.',
                 f'另外两种互不重叠的先后顺序也会产生同样的计数 {counts_ex}，而且每种顺序的概率同样是 {p_seq}。'), {
        's0': {'stroke': BLUE}, 's0b': {'fill': WHITE},
        's1': {'o': 1, 'stroke': YELLOW}, 's1a': {'o': 1}, 's1b': {'o': 1},
        's2': {'o': 1, 'stroke': YELLOW}, 's2a': {'o': 1}, 's2b': {'o': 1},
    })

    # Step 3: Add all 3 -> 1/4
    sc.change(bi(f'Adding all three non-overlapping sequences gives the chance of that count: P(X = {counts_ex}) = {p_cnt}.',
                 f'把这三种互不重叠的顺序概率相加，就得到这组计数的概率：P(X = {counts_ex}) = {p_cnt}。'), {
        's1': {'stroke': BLUE}, 's1b': {'fill': WHITE}, 's2': {'stroke': BLUE}, 's2b': {'fill': WHITE},
        'a0': {'o': 1}, 'a1': {'o': 1}, 'a2': {'o': 1},
        'cnt': {'o': 1, 'stroke': YELLOW}, 'cnta': {'o': 1}, 'cntb': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('A categorical draw picks one label; a multinomial counts how often each label shows up over several independent draws.',
                 '类别分布描述单次抽到哪个标签；多项分布则统计多次独立抽样中各个标签各出现了几次。'), {
        'cnt': {'stroke': TEAL}, 'cntb': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_negative_count_covariance():
    sc = Scene(bi(f'Fixed total n = {n_draws} links category counts',
                  f'固定总数 n = {n_draws} 使各类计数负相关'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=184, h=148,
              xlim=(-0.6, 2.6), ylim=(0.0, 1.85),
              xticks=[], yticks=[0, 0.5, 1, 1.5],
              xlabel='', ylabel='E[Xᵢ]', shown=False)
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
    sc.rect('card', 242, 50, 146, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 72, bi(f'Multinomial (n = {n_draws})', f'多项分布 (n = {n_draws})'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 100, f'X₁ + X₂ + X₃ = {n_draws}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('r2', 315, 126, bi('More X₁ → less X₂', 'X₁ 越多 → X₂ 越少'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 315, 152, f'Cov(X₁, X₂) = {str(cov_01).replace("-", "−")}', size=13, color=RED, weight=700, o=0)
    sc.text('r4', 315, 178, 'Cov = −n pᵢ pⱼ', size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 248, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 19 + 5,
            bi('Independent draws ≠ independent counts under fixed n',
               '各次抽样独立 ≠ 各类计数独立（总次数固定为 n）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Expected counts (3/2, 1, 1/2)
    s1 = ax.show(1)
    s1.update({'xtk-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtk-2': {'o': 1},
               'xtl-0': {'o': 1}, 'xtl-1': {'o': 1}, 'xtl-2': {'o': 1},
               'card': {'o': 1}, 'ch': {'o': 1}})
    for i in range(3):
        s1[f'b-{i}'] = {'o': 1}
        s1[f'bt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In the invented router, three requests average {exp_str} hits on cache, calculator, search; averages need not be whole.',
                 f'在编出来的路由器例子里，三次请求平均命中缓存、计算、搜索各 {exp_str} 次；平均值不必是整数。'), s1)

    # Step 2: Fixed sum X1 + X2 + X3 = 3
    sc.change(bi(f'Because the three counts must always add up to n = {n_draws}, getting extra cache hits leaves fewer slots for calculator hits.',
                 f'由于三类计数加起来总等于固定总数 n = {n_draws}，缓存命中越多，留给计算服务的名额就必然越少。'), {
        'r1': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW},
        **{f'bt-{i}': {'fill': c} for i, c in enumerate(cols)},
        'b-0': {'stroke': YELLOW, 'sw': 2.0}, 'b-1': {'stroke': YELLOW, 'sw': 2.0},
    })

    # Step 3: Negative covariance -1/2 (reset r1 color)
    sc.change(bi(f'Here, cache and calculator counts tend to move in opposite directions; their covariance (how they move together) is {str(cov_01).replace("-", "−")} here.',
                 f'在这个例子里，缓存与计算的计数往往此消彼长；它们的协方差（衡量两者如何一起变化）在这里是 {str(cov_01).replace("-", "−")}。'), {
        'b-0': {'stroke': BLUE, 'sw': 1.2}, 'b-1': {'stroke': TEAL, 'sw': 1.2},
        'r1': {'fill': WHITE}, 'r2': {'fill': TEAL}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('Independent draws still give linked counts: the total is fixed, so the last count is set by the others.',
                 '各次抽样独立，各类计数却并不独立：总次数是固定的，知道其余几类，最后一类就确定了。'), {
        'r3': {'fill': RED}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('ordered-vs-multinomial-count', scene_ordered_vs_multinomial_count),
                 ('negative-count-covariance', scene_negative_count_covariance)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
