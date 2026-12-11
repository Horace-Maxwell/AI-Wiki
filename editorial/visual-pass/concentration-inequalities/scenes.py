import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('concentration-inequalities')
F = ns['F']
compare = ns['compare']
required_n = ns['required']                                 # 185

n_ex = 20
eps1 = F(1, 5)                                              # 0.2
eps2 = F(3, 10)                                             # 0.3
ex1, ch1, hf1 = compare(n_ex, eps1)
ex2, ch2, hf2 = compare(n_ex, eps2)

ex1_f, ch1_f = float(ex1), float(ch1)                       # 0.115318, 0.3125
ex2_f, ch2_f = float(ex2), float(ch2)                       # 0.011818, 0.138889

OUT = R / 'public' / 'anim' / 'concentration-inequalities'
dims = {}


def scene_inequality_assumptions_ladder():
    sc = Scene(bi('Assumptions behind finite-n bounds', '不同前提换来不同的有限样本上界'), h=308)

    # Tier 1: Markov
    sc.rect('t1', 16, 52, 368, 52, fill='#172136', stroke=BLUE, sw=1.4, rx=7, o=0)
    sc.text('t1a', 28, 73, bi('Markov', 'Markov 不等式'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('t1b', 28, 94, bi('Needs: Z ≥ 0, finite mean', '前提：Z ≥ 0，均值有限'), size=13, color=GREY, anchor='start', o=0)
    sc.text('t1c', 372, 83, bi('E[Z] / a', '上界 E[Z] / a'), size=13, color=WHITE, weight=700, anchor='end', o=0)

    # Tier 2: Chebyshev
    sc.rect('t2', 16, 114, 368, 52, fill='#172136', stroke=TEAL, sw=1.4, rx=7, o=0)
    sc.text('t2a', 28, 135, bi('Chebyshev', 'Chebyshev 不等式'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.text('t2b', 28, 156, bi('Needs: i.i.d., known finite σ²', '前提：i.i.d.，已知有限方差 σ²'), size=13, color=GREY, anchor='start', o=0)
    sc.text('t2c', 372, 145, bi('σ² / (nε²)', '上界 σ² / (nε²)'), size=13, color=WHITE, weight=700, anchor='end', o=0)

    # Tier 3: Hoeffding
    sc.rect('t3', 16, 176, 368, 58, fill='#172136', stroke=PURPLE, sw=1.4, rx=7, o=0)
    sc.text('t3a', 28, 197, bi('Hoeffding', 'Hoeffding 不等式'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.text('t3b', 28, 218, bi('Needs: indep., in [0, 1]', '前提：独立、值在 [0, 1]'), size=13, color=GREY, anchor='start', o=0)
    sc.text('t3c', 372, 199, bi('2 exp(−2nε²)', '上界 2 exp(−2nε²)'), size=13, color=WHITE, weight=700, anchor='end', o=0)
    sc.text('t3d', 372, 222, bi(f'ε=0.1, δ=0.05 → n≥{required_n}', f'ε=0.1, δ=0.05 → n≥{required_n}'),
            size=13, color=PURPLE, weight=700, anchor='end', o=0)

    # Bottom bar
    sc.rect('bar', 16, 248, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 18 + 5,
            bi('Fixed-n bounds: peeking/selection needs extra control',
               '固定样本界：反复窥视停止或挑最佳候选需额外控制'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Markov
    sc.change(bi('Markov bounds Pr(Z ≥ a) ≤ E[Z]/a using only nonnegativity (Z ≥ 0) and a finite mean.',
                 'Markov 只需非负（Z ≥ 0）和有限均值，即可给出 Pr(Z ≥ a) ≤ E[Z]/a。'), {
        't1': {'o': 1, 'stroke': YELLOW}, 't1a': {'o': 1}, 't1b': {'o': 1}, 't1c': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Chebyshev
    sc.change(bi('Chebyshev applies Markov to (M_n − μ)², M_n the sample mean: for i.i.d. data with known finite variance σ², the bound is σ²/(nε²).',
                 'Chebyshev 把 Markov 用在 (M_n − μ)² 上（M_n 为样本均值）：独立同分布且已知有限方差 σ² 时，上界为 σ²/(nε²)。'), {
        't1': {'stroke': BLUE}, 't1c': {'fill': WHITE},
        't2': {'o': 1, 'stroke': YELLOW}, 't2a': {'o': 1}, 't2b': {'o': 1}, 't2c': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Hoeffding
    sc.change(bi(f'Hoeffding uses independence and [0, 1] range (no identical distribution needed): n ≥ {required_n} suffices for ε = 0.1, δ = 0.05.',
                 f'Hoeffding 依赖独立性与 [0, 1] 有界（不要求同分布）：ε = 0.1、δ = 0.05 时，n ≥ {required_n} 是充分样本量。'), {
        't2': {'stroke': TEAL}, 't2c': {'fill': WHITE},
        't3': {'o': 1, 'stroke': YELLOW}, 't3a': {'o': 1}, 't3b': {'o': 1},
        't3c': {'o': 1, 'fill': YELLOW}, 't3d': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Fixed-sample caveat
    sc.change(bi('All three are fixed-sample guarantees: picking the best candidate needs a union bound; stopping after peeking needs sequential bounds with extra assumptions.',
                 '三者都是固定样本保证：从候选中挑最佳需用联合界；看数据后提前停止需用带额外假设的序贯不等式。'), {
        't3': {'stroke': PURPLE}, 't3c': {'fill': WHITE}, 't3d': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_chebyshev_vs_hoeffding_crossover():
    sc = Scene(bi(f'n = {n_ex} coin: Chebyshev vs. Hoeffding',
                  f'n = {n_ex} 公平硬币：Chebyshev vs. Hoeffding'), h=308)

    ax = Axes(sc, 'ax', x=52, y=50, w=320, h=148,
              xlim=(0.14, 0.36), ylim=(0.0, 1.05),
              xticks=[0.15, 0.20, 0.25, 0.30, 0.35], yticks=[0, 0.25, 0.5, 0.75, 1],
              xlabel='ε', ylabel=bi('prob / bound', '概率 / 上界'), shown=False)

    # Curves for Chebyshev and Hoeffding over eps in [0.15, 0.35], clipped at 1.0
    es = [0.15 + 0.20 * i / 60 for i in range(61)]
    pts_ch = [(ax.X(e), ax.Y(min(1.0, 1.0 / (4 * n_ex * e * e)))) for e in es]
    pts_hf = [(ax.X(e), ax.Y(min(1.0, 2.0 * math.exp(-2 * n_ex * e * e)))) for e in es]
    d_ch = 'M ' + ' L '.join(f'{px:.1f} {py:.1f}' for px, py in pts_ch)
    d_hf = 'M ' + ' L '.join(f'{px:.1f} {py:.1f}' for px, py in pts_hf)

    sc.path('c-ch', d_ch, fill='none', stroke=BLUE, sw=2.3, o=0)
    sc.path('c-hf', d_hf, fill='none', stroke=PURPLE, sw=2.3, o=0)

    # Exact points and bound markers at eps1 = 0.2 and eps2 = 0.3
    sc.line('v1', ax.X(float(eps1)), ax.Y(0), ax.X(float(eps1)), ax.Y(hf1), color=DIM, sw=1.1, dash='4 3', o=0)
    sc.line('v2', ax.X(float(eps2)), ax.Y(0), ax.X(float(eps2)), ax.Y(ch2_f), color=DIM, sw=1.1, dash='4 3', o=0)

    sc.circle('p-ex1', ax.X(float(eps1)), ax.Y(ex1_f), 4.6, fill=TEAL, o=0)
    sc.circle('p-ex2', ax.X(float(eps2)), ax.Y(ex2_f), 4.6, fill=TEAL, o=0)
    sc.text('l-ex1', ax.X(float(eps1)) - 7, ax.Y(ex1_f) + 4, f'{ex1_f:.3f}', size=13, color=TEAL, weight=700, anchor='end', o=0)
    sc.line('ld-ex2', 260, 150, ax.X(float(eps2)) - 3, ax.Y(ex2_f) - 4, color=TEAL, sw=1.1, dash='2 2', o=0)
    sc.text('l-ex2', 264, 147, f'{ex2_f:.3f}', size=13, color=TEAL, weight=700, anchor='end', o=0)

    sc.circle('p-ch1', ax.X(float(eps1)), ax.Y(ch1_f), 4.2, fill=BLUE, o=0)
    sc.circle('p-ch2', ax.X(float(eps2)), ax.Y(ch2_f), 4.2, fill=BLUE, o=0)
    sc.text('l-ch1', ax.X(float(eps1)) - 8, ax.Y(ch1_f) + 13, f'{ch1_f:g}', size=13, color=BLUE, weight=700, anchor='end', o=0)
    sc.text('l-ch2', ax.X(float(eps2)) + 7, 150, f'{ch2_f:.3f}', size=13, color=BLUE, weight=700, anchor='start', o=0)

    sc.circle('p-hf1', ax.X(float(eps1)), ax.Y(hf1), 4.2, fill=PURPLE, o=0)
    sc.circle('p-hf2', ax.X(float(eps2)), ax.Y(hf2), 4.2, fill=PURPLE, o=0)
    sc.text('l-hf1', ax.X(float(eps1)) + 7, ax.Y(hf1) + 2, f'{hf1:.3f}', size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.line('ld-hf2', 329, 166, ax.X(float(eps2)) + 3, ax.Y(hf2) - 4, color=PURPLE, sw=1.1, dash='2 2', o=0)
    sc.text('l-hf2', 332, 168, f'{hf2:.3f}', size=13, color=PURPLE, weight=700, anchor='start', o=0)

    # Legend in upper right
    sc.text('lg-ch', 364, 62, bi('Chebyshev', 'Chebyshev 界'), size=13, color=BLUE, weight=700, anchor='end', o=0)
    sc.text('lg-hf', 364, 79, bi('Hoeffding', 'Hoeffding 界'), size=13, color=PURPLE, weight=700, anchor='end', o=0)
    sc.text('lg-ex', 364, 96, bi('Exact tail', '精确尾部'), size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Bottom bar
    sc.rect('bar', 16, 248, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 18 + 5,
            bi(f'ε={eps1}: Cheb tighter; ε={eps2}: Hoeff tighter (both > exact)',
               f'ε={eps1} Cheb 紧；ε={eps2} Hoeff 紧（均 > 精确值）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Exact binomial tails at 1/5 and 3/10
    s1 = ax.show(1)
    s1.update({
        'lg-ex': {'o': 1},
        'p-ex1': {'o': 1, 'fill': YELLOW}, 'p-ex2': {'o': 1, 'fill': YELLOW},
        'l-ex1': {'o': 1, 'fill': YELLOW}, 'l-ex2': {'o': 1, 'fill': YELLOW},
        'ld-ex2': {'o': 1, 'stroke': YELLOW},
    })
    sc.change(bi(f'For n = {n_ex} independent Bernoulli(1/2) trials, exact enumeration gives tails {ex1_f:.4f} (ε = {eps1}) and {ex2_f:.4f} (ε = {eps2}).',
                 f'n = {n_ex} 次独立 Bernoulli(1/2) 的精确枚举给出尾概率 {ex1_f:.4f}（ε = {eps1}）与 {ex2_f:.4f}（ε = {eps2}）。'), s1)

    # Step 2: Chebyshev curve
    sc.change(bi(f'Chebyshev (σ²/(nε²)) gives {ch1_f:.4f} at ε = {eps1} and {ch2_f:.4f} at ε = {eps2}—valid, yet conservative.',
                 f'Chebyshev（σ²/(nε²)）在 ε = {eps1} 给 {ch1_f:.4f}，在 ε = {eps2} 给 {ch2_f:.4f}：有效但偏保守。'), {
        'p-ex1': {'fill': TEAL}, 'p-ex2': {'fill': TEAL}, 'l-ex1': {'fill': TEAL}, 'l-ex2': {'fill': TEAL},
        'ld-ex2': {'stroke': TEAL},
        'lg-ch': {'o': 1}, 'c-ch': {'o': 1, 'stroke': YELLOW},
        'p-ch1': {'o': 1, 'fill': YELLOW}, 'p-ch2': {'o': 1, 'fill': YELLOW},
        'l-ch1': {'o': 1, 'fill': YELLOW}, 'l-ch2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Hoeffding curve and crossover
    sc.change(bi(f'Hoeffding (2 exp(−2nε²)) gives {hf1:.4f} at ε = {eps1} (looser than Chebyshev), then crosses to {hf2:.4f} at ε = {eps2} (tighter).',
                 f'Hoeffding 在 ε = {eps1} 为 {hf1:.4f}（比 Chebyshev 松），在 ε = {eps2} 降至 {hf2:.4f}（更紧）。'), {
        'c-ch': {'stroke': BLUE}, 'p-ch1': {'fill': BLUE}, 'p-ch2': {'fill': BLUE},
        'l-ch1': {'fill': BLUE}, 'l-ch2': {'fill': BLUE},
        'lg-hf': {'o': 1}, 'c-hf': {'o': 1, 'stroke': YELLOW}, 'v1': {'o': 1}, 'v2': {'o': 1},
        'p-hf1': {'o': 1, 'fill': YELLOW}, 'p-hf2': {'o': 1, 'fill': YELLOW},
        'l-hf1': {'o': 1, 'fill': YELLOW}, 'l-hf2': {'o': 1, 'fill': YELLOW},
        'ld-hf2': {'o': 1, 'stroke': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Neither bound always wins: constants and operating point ε matter, and both stay well above the exact tail.',
                 '两个上界并非谁总更紧：常数与容差 ε 的取值都很关键，而且两者都明显高于精确尾概率。'), {
        'c-hf': {'stroke': PURPLE}, 'p-hf1': {'fill': PURPLE}, 'p-hf2': {'fill': PURPLE},
        'l-hf1': {'fill': PURPLE}, 'l-hf2': {'fill': PURPLE}, 'ld-hf2': {'stroke': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('inequality-assumptions-ladder', scene_inequality_assumptions_ladder),
                 ('chebyshev-vs-hoeffding-crossover', scene_chebyshev_vs_hoeffding_crossover)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
