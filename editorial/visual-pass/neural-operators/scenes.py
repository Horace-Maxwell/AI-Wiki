import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('neural-operators')
N0 = int(ns['N0'])                   # 64
N_FINE = 256
F0 = ns['F0']
U0_noisy = ns['U0_noisy']
te = ns['te']
on_grid = ns['on_grid']
fit_spectral = ns['fit_spectral']
apply_spectral = ns['apply_spectral']
rel_err = ns['rel_err']
W_dense = ns['W']
Rv = ns['Rv']
Fte_f = ns['Fte_f']
variable_op = ns['variable_op']

k_lo, k_hi = 4, 16
w_hi = 2 * k_hi                      # 32 real weights
n_dense = int(W_dense.size)          # 4096

R4 = fit_spectral(F0, U0_noisy, k_lo)
R16 = fit_spectral(F0, U0_noisy, k_hi)

e4_64 = round(float(rel_err(apply_spectral(R4, on_grid(te, N0)), on_grid(te, N0, True))) * 100, 3)
e4_256 = round(float(rel_err(apply_spectral(R4, on_grid(te, N_FINE)), on_grid(te, N_FINE, True))) * 100, 3)
e16_64 = round(float(rel_err(apply_spectral(R16, on_grid(te, N0)), on_grid(te, N0, True))) * 100, 3)
e16_256 = round(float(rel_err(apply_spectral(R16, on_grid(te, N_FINE)), on_grid(te, N_FINE, True))) * 100, 3)
e_dense_64 = round(float(rel_err(on_grid(te, N0) @ W_dense, on_grid(te, N0, True))) * 100, 3)
e_var_64 = round(float(rel_err(apply_spectral(Rv, on_grid(te, N0)), variable_op(Fte_f, N0))) * 100, 2)
e_var_256 = round(float(rel_err(apply_spectral(Rv, on_grid(te, N_FINE)), variable_op(Fte_f, N_FINE))) * 100, 2)

assert (e4_64, e16_64, e_dense_64, e_var_64) == (1.444, 0.106, 0.786, 20.07)

OUT = R / 'public' / 'anim' / 'neural-operators'
dims = {}


def scene_spectral_grid_transfer_and_limit():
    sc = Scene(bi('Running on finer grids vs being accurate',
                  '跨网格求值与模型准确度不是一回事'), h=294)

    x0, bw, emax = 152.0, 166.0, 22.0

    def W_e(pct):
        return max(bw * (pct / emax), 3.0)

    # Legend at top: top bar = 64-pt training grid, bottom bar = 256-pt finer grid
    sc.rect('lg-1', 152, 16, 12, 8, fill=BLUE, rx=2, o=0)
    sc.text('lgt-1', 168, 24, bi(f'{N0}-pt grid', f'{N0} 点网格'),
            size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg-2', 258, 16, 12, 8, fill=TEAL, rx=2, o=0)
    sc.text('lgt-2', 274, 24, bi(f'{N_FINE}-pt grid', f'{N_FINE} 点细网格'),
            size=13, color=TEAL, anchor='start', o=0)

    # Bottom error scale (0%, 10%, 20%)
    t0, t10, t20 = 0, 10, 20
    sc.line('ax-x', x0, 196, x0 + bw, 196, color=GREY, sw=1.4, o=0)
    for tv in (t0, t10, t20):
        tx = x0 + bw * (tv / emax)
        sc.line(f'tk-{tv}', tx, 196, tx, 202, color=GREY, sw=1.3, o=0)
        sc.text(f'tl-{tv}', tx, 218, f'{tv}%', size=13, color=GREY, o=0)
    sc.text('ax-lbl', 78, 218, bi('Test error', '相对测试误差'), size=13, color=GREY, o=0)

    # Row 1 (y=46..72): Spectral layer on Poisson (-u'' = f): 4 modes (1.44%) -> 16 modes (0.11%)
    sc.text('r1-l', 142, 63, bi(f'Spectral ({k_lo} modes)', f'谱层（{k_lo} 模态）'),
            size=13, color=GREY, anchor='end', weight=700, o=0)
    sc.rect('r1-b64', x0, 47, W_e(e4_64), 10, fill=BLUE, rx=2, o=0)
    sc.rect('r1-b256', x0, 61, W_e(e4_256), 10, fill=TEAL, rx=2, o=0)
    sc.text('r1-v', x0 + bw + 8, 63, f'{e4_64:.3f}%',
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Row 2 (y=98..124): Dense 64x64 matrix baseline (tied to 64-pt grid; 0.79%)
    sc.text('r2-l', 142, 115, bi(f'Matrix ({N0}×{N0})', f'稠密矩阵 {N0}×{N0}'),
            size=13, color=GREY, anchor='end', weight=700, o=0)
    sc.rect('r2-b64', x0, 99, W_e(e_dense_64), 10, fill=BLUE, rx=2, o=0)
    sc.rect('r2-lock', x0, 113, 116, 10, fill='none', stroke=DIM, sw=1.2, dash='3 2', rx=2, o=0)
    sc.text('r2-v', x0 + bw + 8, 115, f'{e_dense_64:.3f}%',
            size=13, color=GREY, anchor='start', weight=700, o=0)

    # Row 3 (y=150..176): Coupled variable-coefficient operator (-u'' = a(x)f): 20.1% on BOTH grids!
    sc.text('r3-l', 142, 167, bi('Mixed patterns', '波形互相混合'),
            size=13, color=GREY, anchor='end', weight=700, o=0)
    sc.rect('r3-b64', x0, 151, W_e(e_var_64), 10, fill=RED, rx=2, o=0)
    sc.rect('r3-b256', x0, 165, W_e(e_var_256), 10, fill=RED, rx=2, o=0)
    sc.text('r3-v', x0 + bw + 8, 167, f'✗ {e_var_64:.2f}%',
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 238, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 261,
            bi('Runs on finer grids ≠ accurate',
               '能在更细网格上运行 ≠ 准确'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Spectral layer trained at 64 pts with 4 modes -> 1.44% at both 64 and 256 pts
    s1 = {'lg-1': {'o': 1}, 'lgt-1': {'o': 1}, 'lg-2': {'o': 1}, 'lgt-2': {'o': 1},
          'ax-x': {'o': 1}, 'ax-lbl': {'o': 1},
          'r1-l': {'o': 1, 'fill': YELLOW},
          'r1-b64': {'o': 1, 'fill': YELLOW}, 'r1-b256': {'o': 1, 'fill': YELLOW},
          'r1-v': {'o': 1, 'fill': YELLOW}}
    for tv in (t0, t10, t20):
        s1[f'tk-{tv}'] = {'o': 1}
        s1[f'tl-{tv}'] = {'o': 1}
    sc.change(bi(f'Toy example, synthetic data: a small model learns an equation on {N0} points. With {k_lo} wave patterns its error is {e4_64:.3f}%, also on {N_FINE} points.',
                 f'玩具例子，数据是合成的：一个小模型在 {N0} 点网格上学一个方程。只保留 {k_lo} 个波形时，换到 {N_FINE} 点网格误差也是 {e4_64:.3f}%。'), s1)

    # Step 2: Keeping 16 wave modes (32 weights) cuts error to 0.11% on both grids
    sc.change(bi(f'Keep {k_hi} wave patterns ({w_hi} weights) instead, and the error drops to {e16_64:.3f}% on both grids.',
                 f'改成保留 {k_hi} 个波形（{w_hi} 个权重），两种网格上的误差都降到 {e16_64:.3f}%。'), {
        'r1-l': {'text': bi(f'Spectral ({k_hi} modes)', f'谱层（{k_hi} 模态）'), 'fill': YELLOW},
        'r1-b64': {'width': W_e(e16_64), 'fill': YELLOW},
        'r1-b256': {'width': W_e(e16_256), 'fill': YELLOW},
        'r1-v': {'text': f'✓ {e16_64:.3f}%', 'fill': YELLOW},
    })

    # Step 3: Dense 64x64 matrix uses 4096 weights tied to the 64-point grid
    sc.change(bi(f'A plain {N0}-by-{N0} table of numbers needs {n_dense} weights for {e_dense_64:.3f}% error, and is built for that one grid only.',
                 f'普通的 {N0}×{N0} 数表要 {n_dense} 个权重，误差 {e_dense_64:.3f}%，而且只适用于这一种网格。'), {
        'r1-l': {'fill': GREY}, 'r1-b64': {'fill': BLUE}, 'r1-b256': {'fill': TEAL}, 'r1-v': {'fill': TEAL},
        'r2-l': {'o': 1, 'fill': YELLOW},
        'r2-b64': {'o': 1, 'fill': YELLOW}, 'r2-lock': {'o': 1, 'stroke': YELLOW},
        'r2-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Coupled variable-coefficient problem -> spectral layer gets 20.1% on BOTH grids!
    sc.change(bi(f'Now change the equation so the wave patterns mix. The one layer still runs on both grids, but it is wrong by {e_var_64:.2f}% on each.',
                 f'现在换一个会让波形互相混合的方程。这一层在两种网格上都能运行，但每种网格上误差都有 {e_var_64:.2f}%。'), {
        'r2-l': {'fill': GREY}, 'r2-b64': {'fill': BLUE}, 'r2-lock': {'stroke': DIM}, 'r2-v': {'fill': GREY},
        'r3-l': {'o': 1, 'fill': YELLOW},
        'r3-b64': {'o': 1, 'fill': YELLOW}, 'r3-b256': {'o': 1, 'fill': YELLOW},
        'r3-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy, the same weights ran on a finer grid, but running on any grid does not make a model accurate.',
                 '在这个玩具例子里，同一组权重能在更细的网格上运行，但能在任何网格上运行并不等于准确。'), {
        'r3-l': {'fill': GREY}, 'r3-b64': {'fill': RED}, 'r3-b256': {'fill': RED}, 'r3-v': {'fill': RED},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['spectral-grid-transfer-and-limit'] = scene_spectral_grid_transfer_and_limit().write(
    OUT, 'spectral-grid-transfer-and-limit'
)
print(json.dumps(dims))
