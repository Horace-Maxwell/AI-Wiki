import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('conditioning')
diagonal_sensitivity = ns['diagonal_sensitivity']

k_bad, ri_bad, ro_bad = diagonal_sensitivity([1., 1e-6], [1., 0.], [0., 1e-6])
k_good, ri_good, ro_good = diagonal_sensitivity([1., 1e-6], [1., 0.], [1e-6, 0.])
k_scale, _, _ = diagonal_sensitivity([1e-12, 1e-12], [1., 0.], [0., 1e-6])
k_tri = ns['k']                     # ~101.9902
s_max = math.sqrt(k_tri)            # ~10.0990
s_min = 1.0 / s_max                 # ~0.0990

OUT = R / 'public' / 'anim' / 'conditioning'
dims = {}


def scene_diagonal_amplification():
    sc = Scene(bi('Same input size 10⁻⁶, two directions', '同样大小 10⁻⁶ 的扰动，两个方向'), h=308)

    # Top lane: worst direction Delta b = (0, 1e-6)
    sc.text('h1', 20, 56, bi('Weak direction: Δb = (0, 10⁻⁶)', '敏感方向：Δb = (0, 10⁻⁶)'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    sc.rect('t1', 20, 68, 96, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('t1a', 68, 86, '‖Δb‖ / ‖b‖', size=13, color=GREY, o=0)
    sc.text('t1b', 68, 106, '10⁻⁶', size=13, color=YELLOW, weight=700, o=0)

    sc.text('ta1', 129, 98, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('t2', 142, 68, 104, 48, fill='#172136', stroke=RED, sw=1.3, rx=6, o=0)
    sc.text('t2a', 194, 86, '÷ 10⁻⁶', size=13, color=GREY, o=0)
    sc.text('t2b', 194, 106, 'Δx = (0, 1)', size=13, color=RED, weight=700, o=0)

    sc.text('ta2', 259, 98, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('t3', 272, 68, 108, 48, fill='#172136', stroke=RED, sw=1.3, rx=6, o=0)
    sc.text('t3a', 326, 86, '‖Δx‖ / ‖x‖', size=13, color=GREY, o=0)
    sc.text('t3b', 326, 106, f'{ro_bad:g} (100%)', size=13, color=RED, weight=700, o=0)

    # Bottom lane: safe direction Delta b = (1e-6, 0)
    sc.text('h2', 20, 148, bi('Strong direction: Δb = (10⁻⁶, 0)', '稳健方向：Δb = (10⁻⁶, 0)'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.rect('b1', 20, 160, 96, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('b1a', 68, 178, '‖Δb‖ / ‖b‖', size=13, color=GREY, o=0)
    sc.text('b1b', 68, 198, '10⁻⁶', size=13, color=WHITE, weight=700, o=0)

    sc.text('ba1', 129, 190, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('b2', 142, 160, 104, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('b2a', 194, 178, '÷ 1', size=13, color=GREY, o=0)
    sc.text('b2b', 194, 198, 'Δx = (10⁻⁶, 0)', size=13, color=TEAL, weight=700, o=0)

    sc.text('ba2', 259, 190, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('b3', 272, 160, 108, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('b3a', 326, 178, '‖Δx‖ / ‖x‖', size=13, color=GREY, o=0)
    sc.text('b3b', 326, 198, '10⁻⁶', size=13, color=TEAL, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 20, 244, 360, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 20 + 5,
            bi('κ₂ = 10⁶ is a worst-case bound, not every direction',
               'κ₂ = 10⁶ 是最坏方向上界，并非每个方向都会达到'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: System with A = diag(1, 1e-6), b = (1, 0), perturb second entry
    sc.change(bi('For A = diag(1, 10⁻⁶) and b = (1, 0), nudging b₂ by 10⁻⁶ is a 10⁻⁶ relative input change.',
                 '对 A = diag(1, 10⁻⁶) 和 b = (1, 0)，把 b₂ 改动 10⁻⁶，相对输入变化仅为 10⁻⁶。'), {
        'h1': {'o': 1}, 't1': {'o': 1, 'stroke': YELLOW}, 't1a': {'o': 1}, 't1b': {'o': 1},
    })

    # Step 2: Dividing by 1e-6 amplifies to 100% output change
    sc.change(bi('Dividing by 10⁻⁶ turns that tiny nudge into Δx = (0, 1)—a 100% relative solution jump (1 = κ₂·10⁻⁶).',
                 '除以 10⁻⁶ 后，这一微小扰动变成 Δx = (0, 1)，相对解变化高达 100%（恰好达到 κ₂·10⁻⁶）。'), {
        't1': {'stroke': BLUE}, 't1b': {'fill': WHITE},
        'ta1': {'o': 1}, 't2': {'o': 1, 'stroke': YELLOW}, 't2a': {'o': 1}, 't2b': {'o': 1, 'fill': YELLOW},
        'ta2': {'o': 1}, 't3': {'o': 1, 'stroke': YELLOW}, 't3a': {'o': 1}, 't3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Perturbing b1 instead gives zero amplification
    sc.change(bi('Applying the same-size perturbation to b₁ gives Δx = (10⁻⁶, 0): relative output change stays 10⁻⁶.',
                 '把同样大小的扰动加在 b₁ 上，得到 Δx = (10⁻⁶, 0)，相对输出变化仍只有 10⁻⁶。'), {
        't2': {'stroke': RED}, 't2b': {'fill': RED}, 't3': {'stroke': RED}, 't3b': {'fill': RED},
        'h2': {'o': 1}, 'b1': {'o': 1, 'stroke': YELLOW}, 'b1a': {'o': 1}, 'b1b': {'o': 1},
        'ba1': {'o': 1}, 'b2': {'o': 1, 'stroke': YELLOW}, 'b2a': {'o': 1}, 'b2b': {'o': 1, 'fill': YELLOW},
        'ba2': {'o': 1}, 'b3': {'o': 1, 'stroke': YELLOW}, 'b3a': {'o': 1}, 'b3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('κ₂ = 10⁶ bounds the worst-case amplification; other directions can stay near 1.',
                 'κ₂ = 10⁶ 给出最坏方向的放大上界，其他方向仍可保持在 1 附近。'), {
        'b1': {'stroke': BLUE}, 'b2': {'stroke': TEAL}, 'b2b': {'fill': TEAL},
        'b3': {'stroke': TEAL}, 'b3b': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_eigenvalues_vs_singular_values():
    sc = Scene(bi('Why eigenvalues and det fail for κ₂', '为什么特征值和行列式不能代替 κ₂'), h=308)

    # Left card: A = [[1, 10], [0, 1]]
    sc.rect('c1', 20, 56, 172, 168, fill='#172136', stroke=RED, sw=1.4, rx=8, o=0)
    sc.text('c1-h', 106, 80, 'A = [[1, 10], [0, 1]]', size=13, color=WHITE, weight=700, o=0)
    sc.text('c1-e1', 106, 108, bi('Eigenvalues: 1, 1', '特征值：1, 1'), size=13, color=GREY, o=0)
    sc.text('c1-e2', 106, 128, bi('Ratio = 1 (misleads)', '比值 = 1（误导）'), size=13, color=BLUE, weight=700, o=0)
    sc.line('c1-d', 36, 144, 176, 144, color='#2c3b5c', sw=1.1, o=0)
    sc.text('c1-s1', 106, 168, f'σ_max ≈ {s_max:.2f}', size=13, color=TEAL, o=0)
    sc.text('c1-s2', 106, 188, f'σ_min ≈ {s_min:.3f}', size=13, color=TEAL, o=0)
    sc.text('c1-k', 106, 212, f'κ₂ ≈ {k_tri:.2f}', size=14, color=RED, weight=700, o=0)

    # Right card: 10^-12 I
    sc.rect('c2', 208, 56, 172, 168, fill='#172136', stroke=TEAL, sw=1.4, rx=8, o=0)
    sc.text('c2-h', 294, 80, 'B = 10⁻¹² I', size=13, color=WHITE, weight=700, o=0)
    sc.text('c2-d1', 294, 108, bi('det(B) = 10⁻²⁴', '行列式 = 10⁻²⁴'), size=13, color=GREY, o=0)
    sc.text('c2-d2', 294, 128, bi('Tiny det (misleads)', '极小行列式（误导）'), size=13, color=BLUE, weight=700, o=0)
    sc.line('c2-d', 224, 144, 364, 144, color='#2c3b5c', sw=1.1, o=0)
    sc.text('c2-s1', 294, 168, 'σ_max = 10⁻¹²', size=13, color=TEAL, o=0)
    sc.text('c2-s2', 294, 188, 'σ_min = 10⁻¹²', size=13, color=TEAL, o=0)
    sc.text('c2-k', 294, 212, f'κ₂ = {k_scale:g}', size=14, color=TEAL, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 16, 244, 368, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 20 + 5,
            bi('σ_max/σ_min (real symmetric invertible: |λ|)',
               '一般矩阵看 σ_max/σ_min（实对称可逆阵也可看 |λ|）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Triangular matrix has both eigenvalues = 1
    sc.change(bi('For the nonsymmetric shear A = [[1, 10], [0, 1]], both eigenvalues equal 1, giving ratio 1.',
                 '对非对称剪切矩阵 A = [[1, 10], [0, 1]]，两个特征值都是 1，比值看似为 1。'), {
        'c1': {'o': 1, 'stroke': YELLOW}, 'c1-h': {'o': 1},
        'c1-e1': {'o': 1}, 'c1-e2': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: True singular values reveal kappa_2 ≈ 101.99
    sc.change(bi('Yet A stretches directions unevenly: σ_max ≈ 10.10 and σ_min ≈ 0.099, so κ₂(A) ≈ 101.99.',
                 '但它在不同方向伸缩极不均匀：σ_max ≈ 10.10、σ_min ≈ 0.099，实际 κ₂(A) ≈ 101.99。'), {
        'c1-e2': {'fill': BLUE},
        'c1-d': {'o': 1}, 'c1-s1': {'o': 1}, 'c1-s2': {'o': 1},
        'c1-k': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Tiny determinant 10^-12 I still has kappa_2 = 1
    sc.change(bi('Conversely, B = 10⁻¹²I has a tiny determinant 10⁻²⁴, yet equal singular values keep κ₂(B) = 1.',
                 '反过来，B = 10⁻¹²I 的行列式小到 10⁻²⁴，但奇异值相等，条件数 κ₂(B) 恰好为 1。'), {
        'c1': {'stroke': RED}, 'c1-k': {'fill': RED},
        'c2': {'o': 1, 'stroke': YELLOW}, 'c2-h': {'o': 1},
        'c2-d1': {'o': 1}, 'c2-d2': {'o': 1},
        'c2-d': {'o': 1}, 'c2-s1': {'o': 1}, 'c2-s2': {'o': 1},
        'c2-k': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Always use σ_max / σ_min for κ₂; |λ_max| / |λ_min| works for real symmetric invertible matrices, not in general.',
                 '计算 κ₂ 应始终用 σ_max / σ_min；特征值绝对值之比对可逆实对称矩阵成立，但不普遍成立。'), {
        'c2': {'stroke': TEAL}, 'c2-k': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('diagonal-amplification', scene_diagonal_amplification),
                 ('eigenvalues-vs-singular-values', scene_eigenvalues_vs_singular_values)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
