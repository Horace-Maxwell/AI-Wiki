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
    sc = Scene(bi('Same 10⁻⁶ input nudge, two directions', '同样大小 10⁻⁶ 的输入扰动，两个方向'), h=308)

    # Top lane: worst direction Delta b = (0, 1e-6)
    sc.text('h1', 20, 56, bi('Sensitive direction: Δb = (0, 10⁻⁶)', '敏感方向：Δb = (0, 10⁻⁶)'),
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
    sc.text('h2', 20, 148, bi('Stiff direction: Δb = (10⁻⁶, 0)', '稳健方向：Δb = (10⁻⁶, 0)'),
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
    sc.rect('bar', 16, 244, 368, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 20 + 5,
            bi('κ₂ = 10⁶ caps worst-case stretch, not every direction',
               '条件数 κ₂ = 10⁶ 是最坏方向上界，并非每个方向都放大'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: System with A = diag(1, 1e-6), b = (1, 0), perturb second entry
    sc.change(bi('With two equations and input b = (1, 0), changing b₂ from 0 to 10⁻⁶ shifts the input by one part in a million.',
                 '两个方程、输入为 b = (1, 0) 时，把 b₂ 从 0 改成 10⁻⁶，输入只变了百万分之一。'), {
        'h1': {'o': 1}, 't1': {'o': 1, 'stroke': YELLOW}, 't1a': {'o': 1}, 't1b': {'o': 1},
    })

    # Step 2: Dividing by 1e-6 amplifies to 100% output change
    sc.change(bi('Dividing by 10⁻⁶ blows that tiny nudge up to Δx = (0, 1)—a hundred-percent jump in the answer, hitting worst-case multiplier κ₂ = 10⁶.',
                 '除以 10⁻⁶ 后，微小输入扰动被放大成解的变化 Δx = (0, 1)——相对原解跳变了整整一倍，触及条件数上界 κ₂ = 10⁶。'), {
        't1': {'stroke': BLUE}, 't1b': {'fill': WHITE},
        'ta1': {'o': 1}, 't2': {'o': 1, 'stroke': YELLOW}, 't2a': {'o': 1}, 't2b': {'o': 1, 'fill': YELLOW},
        'ta2': {'o': 1}, 't3': {'o': 1, 'stroke': YELLOW}, 't3a': {'o': 1}, 't3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Perturbing b1 instead gives zero amplification
    sc.change(bi('Nudging the first input b₁ by the exact same 10⁻⁶ instead gives Δx = (10⁻⁶, 0): relative answer change stays at 10⁻⁶.',
                 '若把同样大小的 10⁻⁶ 扰动改加在第一个输入 b₁ 上，解的变化仅为 Δx = (10⁻⁶, 0)，相对变化仍为 10⁻⁶。'), {
        't2': {'stroke': RED}, 't2b': {'fill': RED}, 't3': {'stroke': RED}, 't3b': {'fill': RED},
        'h2': {'o': 1}, 'b1': {'o': 1, 'stroke': YELLOW}, 'b1a': {'o': 1}, 'b1b': {'o': 1},
        'ba1': {'o': 1}, 'b2': {'o': 1, 'stroke': YELLOW}, 'b2a': {'o': 1}, 'b2b': {'o': 1, 'fill': YELLOW},
        'ba2': {'o': 1}, 'b3': {'o': 1, 'stroke': YELLOW}, 'b3a': {'o': 1}, 'b3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Condition number κ₂ = 10⁶ caps the worst-case relative amplification across directions; perturbations along stiffer directions stay calm.',
                 '条件数 κ₂ = 10⁶ 衡量的是最敏感方向上的相对误差放大上界，并不代表每个方向的扰动都会被放大。'), {
        'b1': {'stroke': BLUE}, 'b2': {'stroke': TEAL}, 'b2b': {'fill': TEAL},
        'b3': {'stroke': TEAL}, 'b3b': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_eigenvalues_vs_singular_values():
    sc = Scene(bi('Why eigenvalues and determinants mislead', '为什么特征值与行列式不能代替条件数'), h=308)

    # Left card: A = [[1, 10], [0, 1]]
    sc.rect('c1', 18, 56, 174, 168, fill='#172136', stroke=RED, sw=1.4, rx=8, o=0)
    sc.text('c1-h', 105, 80, 'A = [[1, 10], [0, 1]]', size=13, color=WHITE, weight=700, o=0)
    sc.text('c1-e1', 105, 108, bi('Eigenvalues: 1, 1', '特征值：1, 1'), size=13, color=GREY, o=0)
    sc.text('c1-e2', 105, 128, bi('Ratio = 1 (misleads)', '比值 = 1（误导）'), size=13, color=BLUE, weight=700, o=0)
    sc.line('c1-d', 34, 144, 176, 144, color='#2c3b5c', sw=1.1, o=0)
    sc.text('c1-s1', 105, 168, bi(f'max stretch σ₁ ≈ {s_max:.2f}', f'最大伸缩 σ₁ ≈ {s_max:.2f}'), size=13, color=TEAL, o=0)
    sc.text('c1-s2', 105, 188, bi(f'min stretch σ₂ ≈ {s_min:.3f}', f'最小伸缩 σ₂ ≈ {s_min:.3f}'), size=13, color=TEAL, o=0)
    sc.text('c1-k', 105, 212, f'κ₂ = σ₁/σ₂ ≈ {k_tri:.2f}', size=14, color=RED, weight=700, o=0)

    # Right card: 10^-12 I
    sc.rect('c2', 208, 56, 174, 168, fill='#172136', stroke=TEAL, sw=1.4, rx=8, o=0)
    sc.text('c2-h', 295, 80, 'B = 10⁻¹² I', size=13, color=WHITE, weight=700, o=0)
    sc.text('c2-d1', 295, 108, bi('Determinant = 10⁻²⁴', '行列式 = 10⁻²⁴'), size=13, color=GREY, o=0)
    sc.text('c2-d2', 295, 128, bi('Tiny size (misleads)', '数值极小（误导）'), size=13, color=BLUE, weight=700, o=0)
    sc.line('c2-d', 224, 144, 366, 144, color='#2c3b5c', sw=1.1, o=0)
    sc.text('c2-s1', 295, 168, bi('max stretch σ₁ = 10⁻¹²', '最大伸缩 σ₁ = 10⁻¹²'), size=13, color=TEAL, o=0)
    sc.text('c2-s2', 295, 188, bi('min stretch σ₂ = 10⁻¹²', '最小伸缩 σ₂ = 10⁻¹²'), size=13, color=TEAL, o=0)
    sc.text('c2-k', 295, 212, f'κ₂ = σ₁/σ₂ = {k_scale:g}', size=14, color=TEAL, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 12, 244, 376, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 20 + 5,
            bi('Use singular ratio σ₁/σ₂ (matches |λ| if symmetric)',
               '一般矩阵看奇异值比 σ₁/σ₂（实对称可逆阵才等于 |λ| 之比）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Triangular matrix has both eigenvalues = 1
    sc.change(bi('For the triangular, nonsymmetric matrix A = [[1, 10], [0, 1]], both eigenvalues equal one, so their ratio looks harmless.',
                 '对于上三角的非对称矩阵 A = [[1, 10], [0, 1]]，它的两个特征值都等于一，特征值之比看似毫无放大风险。'), {
        'c1': {'o': 1, 'stroke': YELLOW}, 'c1-h': {'o': 1},
        'c1-e1': {'o': 1}, 'c1-e2': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: True singular values reveal kappa_2 ≈ 101.99
    sc.change(bi(f'Yet A stretches one direction by {s_max:.2f} and pinches another to {s_min:.3f} (its singular values), making κ₂(A) ≈ {k_tri:.2f}.',
                 f'但该矩阵在最拉伸方向放大约 {s_max:.2f} 倍、最压缩方向缩至 {s_min:.3f}（即奇异值），真实条件数 κ₂(A) 约为 {k_tri:.2f}。'), {
        'c1-e2': {'fill': BLUE},
        'c1-d': {'o': 1}, 'c1-s1': {'o': 1}, 'c1-s2': {'o': 1},
        'c1-k': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Tiny determinant 10^-12 I still has kappa_2 = 1
    sc.change(bi('Conversely, scaling the identity to B = 10⁻¹²I gives a tiny determinant 10⁻²⁴, yet equal stretch in all directions keeps κ₂(B) = 1.',
                 '反过来，均匀缩小的矩阵 B = 10⁻¹²I 行列式小到 10⁻²⁴，但各方向伸缩完全一致，相对条件数 κ₂(B) 仍为 1。'), {
        'c1': {'stroke': RED}, 'c1-k': {'fill': RED},
        'c2': {'o': 1, 'stroke': YELLOW}, 'c2-h': {'o': 1},
        'c2-d1': {'o': 1}, 'c2-d2': {'o': 1},
        'c2-d': {'o': 1}, 'c2-s1': {'o': 1}, 'c2-s2': {'o': 1},
        'c2-k': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Compute κ₂ from largest over smallest singular stretch; eigenvalue ratios match it on real symmetric invertible matrices, not in general.',
                 '计算条件数 κ₂ 应取最大与最小奇异值（伸缩率）之比；特征值绝对值之比仅适用于可逆实对称矩阵。'), {
        'c2': {'stroke': TEAL}, 'c2-k': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('diagonal-amplification', scene_diagonal_amplification),
                 ('eigenvalues-vs-singular-values', scene_eigenvalues_vs_singular_values)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
