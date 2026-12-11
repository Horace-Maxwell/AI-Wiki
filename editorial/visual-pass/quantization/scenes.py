"""Stepped animations for the quantization article (reference example for ANIMATION-STANDARD.md)."""
import contextlib, io, json, re, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *  # noqa: E402

mdx = (R / 'src/content/articles/en/quantization.mdx').read_text()
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(re.search(r'```python\n(.*?)```', mdx, re.S).group(1), ns)
np = ns['np']
OUT = R / 'public' / 'anim' / 'quantization'


# ---------------------------------------------------------------------------------------------
# Scene 1: six real weights snap to a 3-bit grid, then a 4-bit grid.
# ---------------------------------------------------------------------------------------------
def round_to_grid():
    w = ns['W'][0, :6].astype(float)          # first six weights of the article's matrix
    q3, s3 = ns['quant_sym'](w, 3)            # qmax = 3: levels -3..3
    q4, s4 = ns['quant_sym'](w, 4)            # qmax = 7: levels -7..7
    amax = float(np.max(np.abs(w)))
    sc = Scene(bi('Quantizing = snapping each number to a grid', '量化：把每个数吸附到网格上'), h=215)
    lo, hi = -amax * 1.08, amax * 1.08
    X = lambda v: 20 + (v - lo) / (hi - lo) * (W - 40)
    axis_y = 92
    sc.line('axis', X(lo), axis_y, X(hi), axis_y, stroke=GREY, width=1.5)
            # 15 grid ticks; the 3-bit grid uses 7 of them at first (others hidden at the centre)
    for i, k in enumerate(range(-7, 8)):
        sc.line(f'g{i}', X(0), axis_y - 26, X(0), axis_y + 26, stroke=PURPLE, width=1.5, o=0)
    # range brackets
    sc.line('br-l', X(-amax), axis_y - 30, X(-amax), axis_y + 30, stroke=YELLOW, width=2, o=0)
    sc.line('br-r', X(amax), axis_y - 30, X(amax), axis_y + 30, stroke=YELLOW, width=2, o=0)
    sc.text('br-lab', X(amax), axis_y + 58, bi(f'max |w| = {amax:.3f}', f'最大 |w| = {amax:.3f}'), size=13, fill=YELLOW, anchor='end', o=0)
    # weights
    for i, v in enumerate(w):
        y = axis_y - 66 + (i % 3) * 16     # stagger labels so they do not overlap
        sc.line(f'err{i}', X(v), axis_y, X(v), axis_y, stroke=RED, width=4, o=0)
        sc.circle(f'w{i}', X(v), axis_y, 6, fill=BLUE, o=0)
        sc.text(f'wl{i}', X(v), y, f'{v:.3f}', size=13, fill=BLUE, o=0)
        sc.text(f'ql{i}', X(v), axis_y + 50, '', size=15, fill=TEAL, weight=650, o=0)
    sc.text('scale', W / 2, 196, '', size=14, fill=WHITE, o=0)

    show_w = {}
    for i in range(6):
        show_w[f'w{i}'] = {'o': 1}; show_w[f'wl{i}'] = {'o': 1}
    sc.change(bi('Six weights from one row of the article\'s matrix: ordinary real numbers.',
                 '取文章矩阵第一行的六个权重：都是普通的实数。'), show_w)
    sc.change(bi(f'Symmetric quantization first finds the largest absolute value among these six, {amax:.3f}. The grid will span ±{amax:.3f}.',
                 f'对称量化先找出这六个数里最大的绝对值 {amax:.3f}，网格就铺在 ±{amax:.3f} 之间。'),
              {'br-l': {'o': 1}, 'br-r': {'o': 1}, 'br-lab': {'o': 1}})
    g3 = {}
    for i, k in enumerate(range(-7, 8)):
        on = abs(k) <= 3 and True
        g3[f'g{i}'] = {'x1': X(max(-3, min(3, k)) * s3), 'x2': X(max(-3, min(3, k)) * s3), 'o': 0.9 if abs(k) <= 3 else 0, 'stroke': YELLOW}
    g3['scale'] = {'o': 1, 'text': bi(f'3 bits: 7 levels, step s = {s3:.4f}', f'3 位：7 个刻度，步长 s = {s3:.4f}')}
    g3['br-lab'] = {'o': 0}
    sc.change(bi('With 3 bits the range is cut into equal steps: 7 levels from −3s to 3s.',
                 '用 3 位时，把这段范围等分：从 −3s 到 3s 共 7 个刻度。'), g3)
    snap = {}
    for i, v in enumerate(w):
        target = X(q3[i] * s3)
        snap[f'w{i}'] = {'cx': target, 'fill': YELLOW}
        snap.update({f'g{j}': {'stroke': PURPLE} for j in range(15)})
        snap[f'err{i}'] = {'x2': target, 'o': 1}
        snap[f'ql{i}'] = {'x': target, 'text': f'{int(q3[i])}', 'o': 1}
    sc.change(bi('Each weight jumps to its nearest level. The red gaps are the rounding error, never more than half a step.',
                 '每个权重跳到最近的刻度。红色缺口就是舍入误差，最多半个步长。'), snap)
    store = {f'wl{i}': {'o': 0.35} for i in range(6)}
    store.update({f'w{i}': {'fill': TEAL} for i in range(6)})
    sc.change(bi('Only the small integers (teal) are stored, plus one shared scale s. That is where the memory saving comes from.',
                 '真正存下来的只是这些小整数（青色）和一个共享的步长 s，省下的内存就来自这里。'), store)
    g4 = {}
    for i, k in enumerate(range(-7, 8)):
        g4[f'g{i}'] = {'x1': X(k * s4), 'x2': X(k * s4), 'o': 0.9, 'stroke': YELLOW}
    for i, v in enumerate(w):
        target = X(q4[i] * s4)
        g4[f'w{i}'] = {'cx': target, 'fill': TEAL}
        g4[f'err{i}'] = {'x1': X(v), 'x2': target}
        g4[f'ql{i}'] = {'x': target, 'text': f'{int(q4[i])}'}
    err3 = float(np.max(np.abs(q3 * s3 - w))); err4 = float(np.max(np.abs(q4 * s4 - w)))
    g4['scale'] = {'text': bi(f'4 bits: 15 levels, s = {s4:.4f}; max gap {err4:.4f}',
                              f'4 位：15 个刻度，s = {s4:.4f}；最大误差 {err4:.4f}')}
    sc.change(bi(f'One more bit: 15 levels instead of 7 and a step less than half as big, so the largest gap shrinks from {err3:.4f} to {err4:.4f}.',
                 f'多一位：刻度从 7 个变成 15 个，步长不到原来一半，最大误差从 {err3:.4f} 降到 {err4:.4f}。'), g4)
    sc.change(bi('Takeaway: store one small integer per weight plus one shared step. More bits mean a finer grid and smaller rounding error.',
                 '要点：每个权重只存一个小整数，外加一个共享的步长。位数越多，网格越细，舍入误差越小。'),
              {f'g{j}': {'stroke': PURPLE} for j in range(15)})
    return sc


# ---------------------------------------------------------------------------------------------
# Scene 2: one-sided GELU-like activations — symmetric grid wastes levels, asymmetric fits.
# ---------------------------------------------------------------------------------------------
def asymmetric_grid():
    a = ns['a']
    lo_v, hi_v = float(a.min()), float(a.max())
    qs, ss = ns['quant_sym'](a, 4)
    qa, sa, za = ns['quant_asym'](a, 4)
    err_s = 100 * float(ns['rel'](qs * ss, a)); err_a = 100 * float(ns['rel'](sa * (qa - za), a))
    sc = Scene(bi('One-sided data needs a shifted grid', '偏向一侧的数据需要平移网格'), h=230)
    lo, hi = -hi_v * 1.05, hi_v * 1.05
    X = lambda v: 20 + (v - lo) / (hi - lo) * (W - 40)
    base = 150
    # histogram of the 10,000 activations
    edges = np.linspace(lo_v, hi_v, 25)
    counts, _ = np.histogram(a, bins=edges)
    cmax = counts.max()
    for i, c in enumerate(counts):
        x0, x1 = X(edges[i]), X(edges[i + 1])
        sc.rect(f'h{i}', x0 + 0.5, base, x1 - x0 - 1, 0, fill=BLUE, rx=1, o=0.95)
    sc.line('axis', X(lo), base, X(hi), base, stroke=GREY, width=1.5)
    sc.text('min', X(lo_v) - 2, base + 40, f'{lo_v:.3f}', size=13, fill=BLUE, anchor='end', o=0)
    sc.text('max', X(hi_v), base + 40, f'{hi_v:.3f}', size=13, fill=BLUE, anchor='end', o=0)
    for i in range(16):
        sc.line(f't{i}', X(0), base + 4, X(0), base + 22, stroke=PURPLE, width=2, o=0)
    sc.rect('waste', X(-hi_v), base - 125, X(lo_v) - X(-hi_v), 152, fill=RED, rx=4, o=0)
    sc.text('waste-l', (X(-hi_v) + X(lo_v)) / 2, base - 100, bi('no data here', '这里没有数据'), size=14, fill=RED, o=0)
    sc.text('err', W / 2, 218, '', size=14, fill=WHITE, o=0)

    grow = {f'h{i}': {'y': base - 120 * c / cmax, 'height': 120 * c / cmax} for i, c in enumerate(counts)}
    grow.update({'min': {'o': 1}, 'max': {'o': 1}})
    sc.change(bi(f'10,000 GELU-like activations from the article\'s code: a tiny negative tail down to {lo_v:.3f}, a long positive tail up to {hi_v:.3f}.',
                 f'文章代码中的 10,000 个类 GELU 激活值：负的一侧只到 {lo_v:.3f}，正的一侧一直拖到 {hi_v:.3f}。'), grow)
    sym = {}
    for i in range(16):
        k = i - 7
        sym[f't{i}'] = {'x1': X(k * ss), 'x2': X(k * ss), 'o': 1 if -7 <= k <= 7 else 0, 'stroke': YELLOW}
    sc.change(bi('A symmetric 4-bit grid centres on zero: 15 levels from −3.814 to 3.814.',
                 '对称的 4 位网格以 0 为中心：15 个刻度，从 −3.814 到 3.814。'), sym)
    waste = {'waste': {'o': 0.16}, 'waste-l': {'o': 1}}
    for i in range(16):
        k = i - 7
        if k * ss < lo_v - ss / 2:
            waste[f't{i}'] = {'stroke': RED}
        else:
            waste[f't{i}'] = {'stroke': PURPLE}
    sc.change(bi('Almost half the levels sit where no value ever falls. They are wasted.',
                 '将近一半的刻度落在根本没有数据的地方，白白浪费了。'), waste)
    asym = {'waste': {'o': 0}, 'waste-l': {'o': 0}}
    for i in range(16):
        x = X(sa * (i - za))
        asym[f't{i}'] = {'x1': x, 'x2': x, 'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'An asymmetric grid shifts the zero-point (z = {za}) and spreads all 16 levels over the data\'s range.',
                 f'非对称网格把零点移到 z = {za}，16 个刻度全部铺在数据所在的范围上。'), asym)
    sc.change(bi(f'Finer steps where the data are: error falls from {err_s:.2f}% to {err_a:.2f}% at 4 bits.',
                 f'刻度用在有数据的地方，步长更细：4 位时误差从 {err_s:.2f}% 降到 {err_a:.2f}%。'),
              {**{f't{i}': {'stroke': TEAL} for i in range(16)}, 'err': {'o': 1, 'text': bi(f'4-bit error: symmetric {err_s:.2f}%  →  asymmetric {err_a:.2f}%',
                                          f'4 位误差：对称 {err_s:.2f}%  →  非对称 {err_a:.2f}%')}})
    return sc


if __name__ == '__main__':
    dims = {}
    for name, fn in (('round-to-grid', round_to_grid), ('asymmetric-grid', asymmetric_grid)):
        dims[name] = fn().write(OUT, name)
    print(json.dumps(dims))
