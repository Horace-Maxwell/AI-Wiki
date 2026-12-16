"""Stepped animations for the quantization article (follows ANIMATION-STANDARD.md)."""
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
    sc = Scene(bi('Snapping decimal weights onto a ruler grid', '把小数权重就近对齐到刻度格上'), h=215)
    lo, hi = -amax * 1.08, amax * 1.08
    X = lambda v: 20 + (v - lo) / (hi - lo) * (W - 40)
    axis_y = 92
    sc.line('axis', X(lo), axis_y, X(hi), axis_y, stroke=GREY, width=1.5)
    # 15 grid ticks; the 3-bit grid uses 7 of them at first (others hidden at the centre)
    for i, k in enumerate(range(-7, 8)):
        sc.line(f'g{i}', X(0), axis_y - 26, X(0), axis_y + 26, stroke=PURPLE, width=1.5, o=0)
    # range brackets
    sc.line('br-l', X(-amax), axis_y - 30, X(-amax), axis_y + 30, stroke=GREY, width=2, o=0)
    sc.line('br-r', X(amax), axis_y - 30, X(amax), axis_y + 30, stroke=GREY, width=2, o=0)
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
        show_w[f'w{i}'] = {'o': 1, 'fill': YELLOW}; show_w[f'wl{i}'] = {'o': 1}
    sc.change(bi('In this toy example, start with six learned weights: ordinary decimal numbers along a number line.',
                 '在这个玩具例子里，先看数轴上的六个权重（模型参数）：都是普通小数。'), show_w)

    s2 = {f'w{i}': {'fill': BLUE} for i in range(6)}
    s2.update({'br-l': {'o': 1, 'stroke': YELLOW}, 'br-r': {'o': 1, 'stroke': YELLOW}, 'br-lab': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'First find the farthest distance from zero, {amax:.3f}. A centered grid stretches across ±{amax:.3f}.',
                 f'先找出离零最远的幅度 {amax:.3f}，对称刻度网就铺在 ±{amax:.3f} 之间。'), s2)

    g3 = {'br-l': {'stroke': GREY}, 'br-r': {'stroke': GREY}, 'br-lab': {'o': 0}}
    for i, k in enumerate(range(-7, 8)):
        g3[f'g{i}'] = {'x1': X(max(-3, min(3, k)) * s3), 'x2': X(max(-3, min(3, k)) * s3), 'o': 0.9 if abs(k) <= 3 else 0, 'stroke': YELLOW}
    g3['scale'] = {'o': 1, 'text': bi(f'3 bits: 7 marks, step s = {s3:.4f}', f'3 位：7 个刻度，步长 s = {s3:.4f}')}
    sc.change(bi('With 3 bits of storage, cut that span into 7 equal marks, spaced one step s apart.',
                 '只用 3 位二进制时，把这段范围等分成 7 个刻度，相邻间隔一个步长 s。'), g3)

    snap = {}
    for i, v in enumerate(w):
        target = X(q3[i] * s3)
        snap[f'w{i}'] = {'cx': target, 'fill': YELLOW}
        snap.update({f'g{j}': {'stroke': PURPLE} for j in range(15)})
        snap[f'err{i}'] = {'x2': target, 'o': 1}
        snap[f'ql{i}'] = {'x': target, 'text': f'{int(q3[i])}', 'o': 1}
    sc.change(bi('Each weight snaps to its nearest mark. The red bars show the rounding gap—never more than half a step.',
                 '每个权重跳到最近的刻度格上；红线段就是舍入误差，最多不超过半格。'), snap)

    store = {f'wl{i}': {'o': 0.35} for i in range(6)}
    store.update({f'w{i}': {'fill': TEAL} for i in range(6)})
    store.update({f'ql{i}': {'fill': YELLOW} for i in range(6)})
    sc.change(bi('We store only the small whole-number tick labels (−3 to 3) plus one shared step size s, saving memory.',
                 '真正存下来的只是 −3 到 3 的小整数编号外加一个共用步长 s，内存就是这样省出来的。'), store)

    g4 = {}
    for i, k in enumerate(range(-7, 8)):
        g4[f'g{i}'] = {'x1': X(k * s4), 'x2': X(k * s4), 'o': 0.9, 'stroke': YELLOW}
    for i, v in enumerate(w):
        target = X(q4[i] * s4)
        g4[f'w{i}'] = {'cx': target, 'fill': TEAL}
        g4[f'err{i}'] = {'x1': X(v), 'x2': target}
        g4[f'ql{i}'] = {'x': target, 'text': f'{int(q4[i])}', 'fill': TEAL}
    err3 = float(np.max(np.abs(q3 * s3 - w))); err4 = float(np.max(np.abs(q4 * s4 - w)))
    g4['scale'] = {'text': bi(f'4 bits: 15 marks, s = {s4:.4f}; max gap {err4:.4f}',
                              f'4 位：15 个刻度，s = {s4:.4f}；最大误差 {err4:.4f}')}
    sc.change(bi(f'Add one bit (4 bits, 15 marks): steps shrink past half, cutting the worst rounding gap from {err3:.4f} to {err4:.4f}.',
                 f'多加一位（4 位共 15 个刻度）：步长不到原来一半，最大误差从 {err3:.4f} 降到 {err4:.4f}。'), g4)

    sc.change(bi('Storing one small whole number per weight plus one shared step size trades a small rounding gap for much less memory.',
                 '每个权重只存一个小整数加一个共用步长，用一点舍入误差换来少得多的内存；位数越多，误差越小。'),
              {f'g{j}': {'stroke': PURPLE} for j in range(15)})
    return sc


# ---------------------------------------------------------------------------------------------
# Scene 2: one-sided layer outputs — centered grid wastes marks, shifted grid fits.
# ---------------------------------------------------------------------------------------------
def asymmetric_grid():
    a = ns['a']
    lo_v, hi_v = float(a.min()), float(a.max())
    qs, ss = ns['quant_sym'](a, 4)
    qa, sa, za = ns['quant_asym'](a, 4)
    err_s = 100 * float(ns['rel'](qs * ss, a)); err_a = 100 * float(ns['rel'](sa * (qa - za), a))
    sc = Scene(bi('Lopsided values need a shifted grid', '偏向一侧的数据，要把刻度网平移过来'), h=230)
    lo, hi = -hi_v * 1.05, hi_v * 1.05
    X = lambda v: 20 + (v - lo) / (hi - lo) * (W - 40)
    base = 150
    # histogram of the 10,000 layer outputs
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
    sc.text('waste-l', (X(-hi_v) + X(lo_v)) / 2, base - 100, bi('no values here', '这里没有数据'), size=14, fill=RED, o=0)
    sc.text('err', W / 2, 218, '', size=13, fill=WHITE, o=0)

    grow = {f'h{i}': {'y': base - 120 * c / cmax, 'height': 120 * c / cmax} for i, c in enumerate(counts)}
    grow.update({'min': {'o': 1, 'fill': YELLOW}, 'max': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this toy batch of 10,000 synthetic layer outputs, values dip only to {lo_v:.3f} on the left yet stretch out to {hi_v:.3f} on the right.',
                 f'在这批合成的 10,000 个层输出里，负侧只到 {lo_v:.3f}，正侧却一路拖到 {hi_v:.3f}。'), grow)

    sym = {'min': {'fill': BLUE}, 'max': {'fill': BLUE}}
    for i in range(16):
        k = i - 7
        sym[f't{i}'] = {'x1': X(k * ss), 'x2': X(k * ss), 'o': 1 if -7 <= k <= 7 else 0, 'stroke': YELLOW}
    sc.change(bi(f'A centered 4-bit grid puts zero in the middle, spreading 15 marks evenly from −{hi_v:.3f} to {hi_v:.3f}.',
                 f'居中对称的 4 位网格把零放在正中间，15 个刻度从 −{hi_v:.3f} 铺到 {hi_v:.3f}。'), sym)

    waste = {'waste': {'o': 0.16}, 'waste-l': {'o': 1, 'fill': YELLOW}}
    for i in range(16):
        k = i - 7
        if k * ss < lo_v - ss / 2:
            waste[f't{i}'] = {'stroke': YELLOW}
        else:
            waste[f't{i}'] = {'stroke': PURPLE}
    sc.change(bi('Nearly half the marks sit on the empty left side where no value ever lands—wasted resolution.',
                 '将近一半刻度落在左侧根本没有数据的地方，白白浪费了精度。'), waste)

    asym = {'waste': {'o': 0}, 'waste-l': {'o': 0}}
    for i in range(16):
        x = X(sa * (i - za))
        asym[f't{i}'] = {'x1': x, 'x2': x, 'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Shifting which integer stands for zero (zero-point z = {za}) places all 16 marks right across the actual values.',
                 f'把代表零的整数编号移到 z = {za}，就能把全部 16 个刻度都铺在真有数据的区间上。'), asym)

    sc.change(bi(f'Packing marks where values actually live makes steps finer, cutting 4-bit relative error from {err_s:.2f}% to {err_a:.2f}% in this run.',
                 f'把刻度集中到有数据的地方，步长更细：在此例中 4 位相对误差从 {err_s:.2f}% 降到 {err_a:.2f}%。'),
              {**{f't{i}': {'stroke': TEAL} for i in range(16)},
               'err': {'o': 1, 'text': bi(f'4-bit error: centered {err_s:.2f}%  →  shifted {err_a:.2f}%',
                                          f'4 位误差：居中对称 {err_s:.2f}%  →  平移后 {err_a:.2f}%')}})
    return sc


if __name__ == '__main__':
    dims = {}
    for name, fn in (('round-to-grid', round_to_grid), ('asymmetric-grid', asymmetric_grid)):
        dims[name] = fn().write(OUT, name)
    print(json.dumps(dims))
