import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('log-sum-exp')
logsumexp = ns['logsumexp']
log_softmax = ns['log_softmax']

lse_big = logsumexp([1000., 1001.])          # ~1001.313262
m_big = 1001.0
sum_shifted = math.exp(-1.0) + math.exp(0.0) # ~1.367879
upper_big = m_big + math.log(2.0)            # ~1001.693147

logs_1e16 = log_softmax([1e16, 1e16])        # [-0.693147..., -0.693147...]
naive_1e16 = 1e16 - logsumexp([1e16, 1e16])  # 0.0
neg_log2 = -math.log(2.0)                    # -0.693147...

OUT = R / 'public' / 'anim' / 'log-sum-exp'
dims = {}


def scene_shift_avoids_overflow():
    sc = Scene(bi('Subtract m = 1001 before exponentiating', '先减去最大值 m = 1001 再取指数'), h=308)

    # Top lane: Naive log(e^1000 + e^1001)
    sc.text('h1', 20, 56, bi('Naive: log(e¹⁰⁰⁰ + e¹⁰⁰¹)', '直接计算：log(e¹⁰⁰⁰ + e¹⁰⁰¹)'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    sc.rect('n1', 20, 68, 96, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('n1a', 68, 86, bi('Scores', '原始分数'), size=13, color=GREY, o=0)
    sc.text('n1b', 68, 106, '1000, 1001', size=13, color=YELLOW, weight=700, o=0)

    sc.text('na1', 129, 98, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('n2', 142, 68, 104, 48, fill='#172136', stroke=RED, sw=1.3, rx=6, o=0)
    sc.text('n2a', 194, 86, 'e¹⁰⁰⁰, e¹⁰⁰¹', size=13, color=GREY, o=0)
    sc.text('n2b', 194, 106, bi('Overflow', '直接溢出'), size=13, color=RED, weight=700, o=0)

    sc.text('na2', 259, 98, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('n3', 272, 68, 108, 48, fill='#172136', stroke=RED, sw=1.3, rx=6, o=0)
    sc.text('n3a', 326, 86, bi('Result', '结果'), size=13, color=GREY, o=0)
    sc.text('n3b', 326, 106, bi('Fails / inf', '失败 / inf'), size=13, color=RED, weight=700, o=0)

    # Bottom lane: Shifted by m = 1001
    sc.text('h2', 20, 148, bi('Shifted: m + log(e⁻¹ + e⁰)', '平移公式：m + log(e⁻¹ + e⁰)'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.rect('s1', 20, 160, 96, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('s1a', 68, 178, bi('Subtract 1001', '减去 1001'), size=13, color=GREY, o=0)
    sc.text('s1b', 68, 198, '−1, 0', size=13, color=WHITE, weight=700, o=0)

    sc.text('sa1', 129, 190, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('s2', 142, 160, 104, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('s2a', 194, 178, 'e⁻¹ + e⁰', size=13, color=GREY, o=0)
    sc.text('s2b', 194, 198, f'≈ {sum_shifted:.3f}', size=13, color=TEAL, weight=700, o=0)

    sc.text('sa2', 259, 190, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('s3', 272, 160, 108, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('s3a', 326, 178, bi('Add back m', '补回 m'), size=13, color=GREY, o=0)
    sc.text('s3b', 326, 198, f'{lse_big:.3f}', size=13, color=TEAL, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 20, 244, 360, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 20 + 5,
            bi(f'1001 ≤ {lse_big:.3f} ≤ {upper_big:.3f} (m + log 2)',
               f'1001 ≤ {lse_big:.3f} ≤ {upper_big:.3f}（m + log 2）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Raw scores 1000, 1001
    sc.change(bi('Start with unnormalized log scores 1000 and 1001—the true answer fits, yet e¹⁰⁰⁰ overflows binary64.',
                 '从对数分数 1000 和 1001 出发：最终答案装得下，但 e¹⁰⁰⁰ 在 binary64 里会直接溢出。'), {
        'h1': {'o': 1}, 'n1': {'o': 1, 'stroke': YELLOW}, 'n1a': {'o': 1}, 'n1b': {'o': 1},
    })

    # Step 2: Naive path overflows
    sc.change(bi('Direct exponentiation overflows before log can bring the result back into range.',
                 '直接取指数在 log 把结果拉回范围之前就已经溢出失败。'), {
        'n1': {'stroke': BLUE}, 'n1b': {'fill': WHITE},
        'na1': {'o': 1}, 'n2': {'o': 1, 'stroke': YELLOW}, 'n2a': {'o': 1}, 'n2b': {'o': 1, 'fill': YELLOW},
        'na2': {'o': 1}, 'n3': {'o': 1, 'stroke': YELLOW}, 'n3a': {'o': 1}, 'n3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Subtract m = 1001 and sum shifted exponentials in [1, 2]
    sc.change(bi(f'Subtracting m = 1001 shifts scores to [−1, 0], so e⁻¹ + e⁰ ≈ {sum_shifted:.3f} stays safely in [1, 2].',
                 f'先减最大值 m = 1001 把分数移到 [−1, 0]，使 e⁻¹ + e⁰ ≈ {sum_shifted:.3f} 安全落在 [1, 2] 内。'), {
        'n2': {'stroke': RED}, 'n2b': {'fill': RED}, 'n3': {'stroke': RED}, 'n3b': {'fill': RED},
        'h2': {'o': 1}, 's1': {'o': 1, 'stroke': YELLOW}, 's1a': {'o': 1}, 's1b': {'o': 1},
        'sa1': {'o': 1}, 's2': {'o': 1, 'stroke': YELLOW}, 's2a': {'o': 1}, 's2b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Take log and add back m = 1001
    sc.change(bi(f'Taking log and adding m = 1001 back yields {lse_big:.3f} without any intermediate overflow.',
                 f'取对数再补回 m = 1001，即可得到 {lse_big:.3f}，全程没有任何中间溢出。'), {
        's1': {'stroke': BLUE}, 's2': {'stroke': TEAL}, 's2b': {'fill': TEAL},
        'sa2': {'o': 1}, 's3': {'o': 1, 'stroke': YELLOW}, 's3a': {'o': 1}, 's3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Bounds m <= L(x) <= m + log n
    sc.change(bi(f'Every shifted exponent is ≤ 0 and at least one is 0, guaranteeing 1001 ≤ L(x) ≤ {upper_big:.3f}.',
                 f'所有平移后指数均 ≤ 0 且至少一项为 0，从而保证 1001 ≤ L(x) ≤ {upper_big:.3f}。'), {
        's3': {'stroke': TEAL}, 's3b': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_log_softmax_shifted_coords():
    sc = Scene(bi('Keep log-softmax in shifted coordinates', '在平移后的坐标里直接算 log-softmax'), h=308)

    # Top lane: Naive x - logsumexp(x) for x = [1e16, 1e16]
    sc.text('h1', 20, 56, bi('Naive: x − logsumexp(x) at x = [10¹⁶, 10¹⁶]', '直接相减：x = [10¹⁶, 10¹⁶] 时算 x − logsumexp(x)'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    sc.rect('n1', 20, 68, 102, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('n1a', 71, 86, bi('10¹⁶ + log 2', '10¹⁶ 加 log 2'), size=13, color=GREY, o=0)
    sc.text('n1b', 71, 106, bi('rounds → 10¹⁶', '舍入 → 10¹⁶'), size=13, color=YELLOW, weight=700, o=0)

    sc.text('na1', 135, 98, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('n2', 148, 68, 104, 48, fill='#172136', stroke=RED, sw=1.3, rx=6, o=0)
    sc.text('n2a', 200, 86, '10¹⁶ − 10¹⁶', size=13, color=GREY, o=0)
    sc.text('n2b', 200, 106, f'= {naive_1e16:g}', size=14, color=RED, weight=700, o=0)

    sc.text('na2', 265, 98, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('n3', 278, 68, 102, 48, fill='#172136', stroke=RED, sw=1.3, rx=6, o=0)
    sc.text('n3a', 329, 86, bi('Error', '误差'), size=13, color=GREY, o=0)
    sc.text('n3b', 329, 106, bi('log 2 lost', '丢失 log 2'), size=13, color=RED, weight=700, o=0)

    # Bottom lane: Shifted log_softmax
    sc.text('h2', 20, 148, bi('Direct: shifted − log(Σ e^(shifted))', '直接平移：shifted − log(Σ e^(shifted))'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.rect('s1', 20, 160, 102, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('s1a', 71, 178, bi('shifted', '平移后'), size=13, color=GREY, o=0)
    sc.text('s1b', 71, 198, '[0, 0]', size=13, color=WHITE, weight=700, o=0)

    sc.text('sa1', 135, 190, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('s2', 148, 160, 104, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('s2a', 200, 178, bi('0 − log 2', '0 减 log 2'), size=13, color=GREY, o=0)
    sc.text('s2b', 200, 198, f'{logs_1e16[0]:.3f}', size=13, color=TEAL, weight=700, o=0)

    sc.text('sa2', 265, 190, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('s3', 278, 160, 102, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('s3a', 329, 178, bi('Correct', '正确'), size=13, color=GREY, o=0)
    sc.text('s3b', 329, 198, bi('−log 2', '得 −log 2'), size=13, color=TEAL, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 20, 244, 360, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 20 + 5,
            bi('Never add back a huge m just to subtract it again',
               '别把巨大的 m 加回去再相减，直接留在平移坐标里'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 1e16 + log 2 rounds back to 1e16
    sc.change(bi('For x = [10¹⁶, 10¹⁶], adding log 2 ≈ 0.693 to 10¹⁶ rounds right back to 10¹⁶ in binary64.',
                 '对 x = [10¹⁶, 10¹⁶]，把 log 2 ≈ 0.693 加到 10¹⁶ 上在 binary64 里会直接舍入回 10¹⁶。'), {
        'h1': {'o': 1}, 'n1': {'o': 1, 'stroke': YELLOW}, 'n1a': {'o': 1}, 'n1b': {'o': 1},
    })

    # Step 2: Subtracting x - logsumexp(x) gives 0 instead of -log 2
    sc.change(bi('Subtracting x − logsumexp(x) then yields 0 instead of −log 2, erasing the normalization term.',
                 '再算 x − logsumexp(x) 就会得到 0 而不是 −log 2，归一化项被彻底抹掉。'), {
        'n1': {'stroke': BLUE}, 'n1b': {'fill': WHITE},
        'na1': {'o': 1}, 'n2': {'o': 1, 'stroke': YELLOW}, 'n2a': {'o': 1}, 'n2b': {'o': 1, 'fill': YELLOW},
        'na2': {'o': 1}, 'n3': {'o': 1, 'stroke': YELLOW}, 'n3a': {'o': 1}, 'n3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Subtracting log_total from shifted [0, 0] keeps -log 2
    sc.change(bi(f'log_softmax subtracts log 2 from shifted = [0, 0] and keeps −log 2 ≈ {neg_log2:.3f}.',
                 f'log_softmax 直接从平移后的 [0, 0] 减去 log 2，保留了 −log 2 ≈ {neg_log2:.3f}。'), {
        'n2': {'stroke': RED}, 'n2b': {'fill': RED}, 'n3': {'stroke': RED}, 'n3b': {'fill': RED},
        'h2': {'o': 1}, 's1': {'o': 1, 'stroke': YELLOW}, 's1a': {'o': 1}, 's1b': {'o': 1},
        'sa1': {'o': 1}, 's2': {'o': 1, 'stroke': YELLOW}, 's2a': {'o': 1}, 's2b': {'o': 1, 'fill': YELLOW},
        'sa2': {'o': 1}, 's3': {'o': 1, 'stroke': YELLOW}, 's3a': {'o': 1}, 's3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Staying in shifted coordinates avoids canceling huge rounded numbers in both log-softmax and loss.',
                 '留在平移坐标中既能保住 log-softmax，也能避免交叉熵损失在相减时丢精度。'), {
        's1': {'stroke': BLUE}, 's2': {'stroke': TEAL}, 's2b': {'fill': TEAL},
        's3': {'stroke': TEAL}, 's3b': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('shift-avoids-overflow', scene_shift_avoids_overflow),
                 ('log-softmax-shifted-coords', scene_log_softmax_shifted_coords)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
