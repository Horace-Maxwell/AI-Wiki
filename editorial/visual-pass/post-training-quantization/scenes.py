import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('post-training-quantization')
np = ns['np']
calib, test = ns['calib'], ns['test']
fake_quant, rel, mse_clip = ns['fake_quant'], ns['rel'], ns['mse_clip']

bits = 4
qmax = 2 ** (bits - 1) - 1          # 7 -> 15 levels (-7..7)
n_levels = 2 * qmax + 1             # 15
c_mm = float(np.abs(calib).max())   # 19.86
c_mse = float(mse_clip(calib, bits))  # 2.98
e_mm = 100.0 * float(rel(fake_quant(test, c_mm, bits), test))    # 76.21
e_mse = 100.0 * float(rel(fake_quant(test, c_mse, bits), test))  # 19.73

outliers = [float(v) for v in calib[np.abs(calib) > 8]]
n_out = len(outliers)               # 10
inliers = calib[np.abs(calib) <= 8]

OUT = R / 'public' / 'anim' / 'post-training-quantization'
dims = {}


def scene_clipping_range_tradeoff():
    sc = Scene(bi('Choosing a clipping range at 4 bits',
                  '4 位量化时如何选取裁剪范围'), h=222)

    lo, hi = -21.0, 21.0
    X = lambda v: 22.0 + (v - lo) / (hi - lo) * 356.0
    axis_y = 132.0

    # Central mound histogram of normal values
    edges = np.linspace(-3.8, 3.8, 20)
    counts, _ = np.histogram(inliers, bins=edges)
    cmax = float(counts.max())
    for i, cnt in enumerate(counts):
        x0, x1 = X(edges[i]), X(edges[i + 1])
        bh = 80.0 * float(cnt) / cmax
        sc.rect(f'h-{i}', x0 + 0.4, axis_y - bh, max(1.0, x1 - x0 - 0.8), bh,
                fill=BLUE, rx=1, o=0)

    sc.line('axis', X(lo), axis_y, X(hi), axis_y, color=GREY, sw=1.5, o=0)
    sc.text('ax-l', 22, 170, f'{-c_mm:.2f}', size=13, color=GREY, anchor='start', o=0)
    sc.text('ax-0', X(0.0), 170, '0', size=13, color=GREY, anchor='middle', o=0)
    sc.text('ax-r', 378, 170, f'{c_mm:.2f}', size=13, color=GREY, anchor='end', o=0)

    # 10 rare outlier points on the axis
    for i, v in enumerate(outliers):
        sc.circle(f'out-{i}', X(v), axis_y, 3.4, fill=BLUE, o=0)

    # Clipping brackets and 15 grid ticks
    sc.line('br-l', X(-c_mm), axis_y - 44, X(-c_mm), axis_y + 22, color=YELLOW, sw=2.2, o=0)
    sc.line('br-r', X(c_mm), axis_y - 44, X(c_mm), axis_y + 22, color=YELLOW, sw=2.2, o=0)
    for idx, k in enumerate(range(-qmax, qmax + 1)):
        xk = X(k * (c_mm / qmax))
        sc.line(f'g-{idx}', xk, axis_y + 3, xk, axis_y + 20, color=PURPLE, sw=1.8, o=0)

    sc.text('rng-lbl', 200, 28,
            bi(f'min-max range: ±{c_mm:.2f}', f'最大范围：±{c_mm:.2f}'),
            size=13, color=YELLOW, weight=700, o=0)

    sc.text('err-mm', 22, 202,
            bi(f'✗ wide: {e_mm:.2f}% error', f'✗ 宽范围：误差 {e_mm:.2f}%'),
            size=13, color=RED, anchor='start', weight=700, o=0)
    sc.text('err-mse', 378, 202,
            bi(f'✓ tight: {e_mse:.2f}% error', f'✓ 窄范围：误差 {e_mse:.2f}%'),
            size=13, color=TEAL, anchor='end', weight=700, o=0)

    # Step 1: Calibration mound near 0 plus 10 rare outliers out to ±19.86
    s1 = {'axis': {'o': 1}, 'ax-l': {'o': 1}, 'ax-0': {'o': 1}, 'ax-r': {'o': 1}}
    for i in range(len(counts)):
        s1[f'h-{i}'] = {'o': 0.9}
    for i in range(n_out):
        s1[f'out-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In the synthetic sample, almost every value sits near 0, while {n_out} rare outliers stretch out to {c_mm:.2f}.',
                 f'在这批合成样本里，绝大多数数值集中在 0 附近，只有 {n_out} 个罕见离群值远达 {c_mm:.2f}。'), s1)

    # Step 2: Min-max 4-bit range (±19.86) -> coarse grid, 76.21% error
    s2 = {
        'br-l': {'o': 1, 'stroke': YELLOW},
        'br-r': {'o': 1, 'stroke': YELLOW},
        'rng-lbl': {'o': 1, 'fill': YELLOW},
        'err-mm': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_out):
        s2[f'out-{i}'] = {'fill': BLUE}
    for idx in range(n_levels):
        s2[f'g-{idx}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Spanning ±{c_mm:.2f} with {n_levels} four-bit levels makes steps so wide that normal values collapse near 0, giving {e_mm:.2f}% error.',
                 f'把 {n_levels} 个四位刻度铺满 ±{c_mm:.2f} 会让步长过粗，正常值几乎全塌到 0，测试误差达 {e_mm:.2f}%。'), s2)

    # Step 3: MSE search pulls brackets and all 15 ticks inward to ±2.98
    s3 = {
        'err-mm': {'fill': RED},
        'br-l': {'x1': X(-c_mse), 'x2': X(-c_mse), 'stroke': YELLOW},
        'br-r': {'x1': X(c_mse), 'x2': X(c_mse), 'stroke': YELLOW},
        'rng-lbl': {'text': bi(f'MSE range: ±{c_mse:.2f}', f'均方误差范围：±{c_mse:.2f}'), 'fill': YELLOW},
    }
    for idx, k in enumerate(range(-qmax, qmax + 1)):
        xk = X(k * (c_mse / qmax))
        s3[f'g-{idx}'] = {'x1': xk, 'x2': xk, 'stroke': YELLOW}
    sc.change(bi(f'Searching for lowest squared error pulls the brackets in to ±{c_mse:.2f}, packing all {n_levels} levels across the main cluster.',
                 f'按最小均方误差搜索会把边界收紧到 ±{c_mse:.2f}，让全部 {n_levels} 个刻度密集覆盖中间的主体数据。'), s3)

    # Step 4: Rare outliers clip to ±2.98 while overall test error drops to 19.73%
    s4 = {
        'br-l': {'stroke': TEAL},
        'br-r': {'stroke': TEAL},
        'rng-lbl': {'fill': TEAL},
        'err-mse': {'o': 1, 'fill': YELLOW},
    }
    for idx in range(n_levels):
        s4[f'g-{idx}'] = {'stroke': PURPLE}
    for i, v in enumerate(outliers):
        clipped = max(-c_mse, min(c_mse, v))
        s4[f'out-{i}'] = {'cx': X(clipped), 'fill': YELLOW}
    sc.change(bi(f'The {n_out} rare outliers clip to ±{c_mse:.2f}, while finer steps on everything else cut total error from {e_mm:.2f}% to {e_mse:.2f}%.',
                 f'虽然 {n_out} 个离群值被截到 ±{c_mse:.2f}，但主体数据的刻度细得多，总误差从 {e_mm:.2f}% 降到 {e_mse:.2f}%。'), s4)

    # Step 5: Takeaway
    s5 = {'err-mse': {'fill': TEAL}}
    for i in range(n_out):
        s5[f'out-{i}'] = {'fill': TEAL}
    for idx in range(n_levels):
        s5[f'g-{idx}'] = {'stroke': TEAL}
    sc.change(bi('Narrower ranges trade rare clipped peaks for finer steps—unless those peaks carry vital signal, as in large language models.',
                 '收窄范围能牺牲罕见峰值来换取更细刻度——除非像大语言模型那样，峰值本身携带着关键信号。'), s5)

    return sc


dims['clipping-range-tradeoff'] = scene_clipping_range_tradeoff().write(OUT, 'clipping-range-tradeoff')
print(json.dumps(dims))
