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
    sc = Scene(bi('Shift down by the max so exponents fit', '先减去最大值，指数就不会爆表'), h=308)

    # Top lane: Direct way
    sc.text('h1', 20, 56, bi('Direct way: log(e¹⁰⁰⁰ + e¹⁰⁰¹)', '直接硬算：log(e¹⁰⁰⁰ + e¹⁰⁰¹)'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    sc.rect('n1', 20, 68, 96, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('n1a', 68, 86, bi('Scores', '原始分数'), size=13, color=GREY, o=0)
    sc.text('n1b', 68, 106, '1000, 1001', size=13, color=YELLOW, weight=700, o=0)

    sc.text('na1', 129, 98, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('n2', 142, 68, 104, 48, fill='#172136', stroke=RED, sw=1.3, rx=6, o=0)
    sc.text('n2a', 194, 86, 'e¹⁰⁰⁰, e¹⁰⁰¹', size=13, color=GREY, o=0)
    sc.text('n2b', 194, 106, bi('Overflows', '直接溢出'), size=13, color=RED, weight=700, o=0)

    sc.text('na2', 259, 98, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('n3', 272, 68, 108, 48, fill='#172136', stroke=RED, sw=1.3, rx=6, o=0)
    sc.text('n3a', 326, 86, bi('Result', '计算结果'), size=13, color=GREY, o=0)
    sc.text('n3b', 326, 106, bi('Fails (∞)', '失败 (∞)'), size=13, color=RED, weight=700, o=0)

    # Bottom lane: Safe shift by 1001
    sc.text('h2', 20, 148, bi('Safe shift: 1001 + log(e⁻¹ + e⁰)', '安全平移：1001 + log(e⁻¹ + e⁰)'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.rect('s1', 20, 160, 96, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('s1a', 68, 178, bi('Minus 1001', '减去 1001'), size=13, color=GREY, o=0)
    sc.text('s1b', 68, 198, '−1, 0', size=13, color=WHITE, weight=700, o=0)

    sc.text('sa1', 129, 190, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('s2', 142, 160, 104, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('s2a', 194, 178, 'e⁻¹ + e⁰', size=13, color=GREY, o=0)
    sc.text('s2b', 194, 198, f'≈ {sum_shifted:.3f}', size=13, color=TEAL, weight=700, o=0)

    sc.text('sa2', 259, 190, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('s3', 272, 160, 108, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('s3a', 326, 178, bi('Add 1001', '加回 1001'), size=13, color=GREY, o=0)
    sc.text('s3b', 326, 198, f'{lse_big:.3f}', size=13, color=TEAL, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 16, 244, 368, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 20 + 5,
            bi(f'Stays between 1001 and {upper_big:.3f}',
               f'结果落在 1001 与 {upper_big:.3f} 之间'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Raw scores 1000, 1001
    sc.change(bi('Take two made-up log scores, 1000 and 1001: their combined log score is near 1001, easy for a computer to store.',
                 '取两个虚构对数分数 1000 和 1001：合并后的最终结果就在 1001 附近，普通浮点数完全装得下。'), {
        'h1': {'o': 1}, 'n1': {'o': 1, 'stroke': YELLOW}, 'n1a': {'o': 1}, 'n1b': {'o': 1},
    })

    # Step 2: Naive path overflows
    sc.change(bi('Yet raising e to 1000 first blows past what ordinary floating-point numbers can hold, turning into infinity before log can shrink it.',
                 '但如果先直接算 e 的 1000 次方，中途就会超出普通浮点数的上限变成无穷大，等不到取对数就失败了。'), {
        'n1': {'stroke': BLUE}, 'n1b': {'fill': WHITE},
        'na1': {'o': 1}, 'n2': {'o': 1, 'stroke': YELLOW}, 'n2a': {'o': 1}, 'n2b': {'o': 1, 'fill': YELLOW},
        'na2': {'o': 1}, 'n3': {'o': 1, 'stroke': YELLOW}, 'n3a': {'o': 1}, 'n3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Subtract 1001 and sum shifted exponentials
    sc.change(bi(f'Fix: subtract the top score (1001) first to get −1 and 0, so the exponentials add up safely to about {sum_shifted:.3f}.',
                 f'解决办法：先减去最大分 1001 得到 −1 和 0，指数相加只有约 {sum_shifted:.3f}，非常安全。'), {
        'n2': {'stroke': RED}, 'n2b': {'fill': RED}, 'n3': {'stroke': RED}, 'n3b': {'fill': RED},
        'h2': {'o': 1}, 's1': {'o': 1, 'stroke': YELLOW}, 's1a': {'o': 1}, 's1b': {'o': 1},
        'sa1': {'o': 1}, 's2': {'o': 1, 'stroke': YELLOW}, 's2a': {'o': 1}, 's2b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Take log and add back 1001
    sc.change(bi(f'Take the log of that small sum and add 1001 back to recover {lse_big:.3f} with no overflow along the way.',
                 f'对这个安全的和取对数，再把 1001 加回来，就稳稳算出 {lse_big:.3f}，全程不会溢出。'), {
        's1': {'stroke': BLUE}, 's2': {'stroke': TEAL}, 's2b': {'fill': TEAL},
        'sa2': {'o': 1}, 's3': {'o': 1, 'stroke': YELLOW}, 's3a': {'o': 1}, 's3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Bounds
    sc.change(bi(f'Because shifted scores never exceed 0, the sum stays at least 1—pinning the answer between 1001 and {upper_big:.3f}.',
                 f'平移后没有正指数且最大项为 0，指数和至少是 1，结果必定落在 1001 与 {upper_big:.3f} 之间。'), {
        's3': {'stroke': TEAL}, 's3b': {'fill': TEAL},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_log_softmax_shifted_coords():
    sc = Scene(bi('Stay shifted so huge numbers do not cancel', '留在平移坐标里，避免大数相减丢精度'), h=308)

    # Top lane: Add back & subtract at [10^16, 10^16]
    sc.text('h1', 20, 56, bi('Add back & subtract at [10¹⁶, 10¹⁶]', '先加回再相减（分数同为 10¹⁶）'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    sc.rect('n1', 20, 68, 102, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('n1a', 71, 86, bi('10¹⁶ + log 2', '10¹⁶ 加 log 2'), size=13, color=GREY, o=0)
    sc.text('n1b', 71, 106, bi('rounds → 10¹⁶', '舍入成 10¹⁶'), size=13, color=YELLOW, weight=700, o=0)

    sc.text('na1', 135, 98, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('n2', 148, 68, 104, 48, fill='#172136', stroke=RED, sw=1.3, rx=6, o=0)
    sc.text('n2a', 200, 86, '10¹⁶ − 10¹⁶', size=13, color=GREY, o=0)
    sc.text('n2b', 200, 106, f'= {naive_1e16:g}', size=14, color=RED, weight=700, o=0)

    sc.text('na2', 265, 98, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('n3', 278, 68, 102, 48, fill='#172136', stroke=RED, sw=1.3, rx=6, o=0)
    sc.text('n3a', 329, 86, bi('Wrong', '结果错误'), size=13, color=GREY, o=0)
    sc.text('n3b', 329, 106, bi('log 2 lost', '丢失 log 2'), size=13, color=RED, weight=700, o=0)

    # Bottom lane: Stay shifted
    sc.text('h2', 20, 148, bi('Stay shifted: subtract log 2 from 0', '留在平移后：直接从 0 减去 log 2'),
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
    sc.text('s3a', 329, 178, bi('Kept', '结果准确'), size=13, color=GREY, o=0)
    sc.text('s3b', 329, 198, bi('−log 2', '保住 −log 2'), size=13, color=TEAL, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 16, 244, 368, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 20 + 5,
            bi('Stay shifted instead of canceling giants',
               '留在平移坐标中，别让两个巨数相减'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 1e16 + log 2 rounds back to 1e16
    sc.change(bi('With two tied made-up scores of 10¹⁶, adding 0.693 (log 2) is too tiny for ordinary floating-point precision and rounds right back.',
                 '当两个虚构分数同为 10¹⁶ 时，加上 0.693（即 log 2）在普通浮点精度下太微小，会被直接舍掉。'), {
        'h1': {'o': 1}, 'n1': {'o': 1, 'stroke': YELLOW}, 'n1a': {'o': 1}, 'n1b': {'o': 1},
    })

    # Step 2: Subtracting gives 0 instead of -log 2
    sc.change(bi('Subtracting that rounded total from the raw score computes 10¹⁶ − 10¹⁶ = 0, wiping out the true half-and-half log share.',
                 '再用原始大分数减去这个舍入后的总和，就会算出 10¹⁶ − 10¹⁶ = 0，把对半分的对数概率彻底抹掉。'), {
        'n1': {'stroke': BLUE}, 'n1b': {'fill': WHITE},
        'na1': {'o': 1}, 'n2': {'o': 1, 'stroke': YELLOW}, 'n2a': {'o': 1}, 'n2b': {'o': 1, 'fill': YELLOW},
        'na2': {'o': 1}, 'n3': {'o': 1, 'stroke': YELLOW}, 'n3a': {'o': 1}, 'n3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Subtracting from shifted [0, 0] keeps -log 2
    sc.change(bi(f'Instead, keep the shifted scores [0, 0] and subtract log 2 right there, preserving the true log-probability {neg_log2:.3f}.',
                 f'正确做法是保留平移后的 [0, 0]，直接减去 log 2，就能完整留住真实的对数概率 {neg_log2:.3f}。'), {
        'n2': {'stroke': RED}, 'n2b': {'fill': RED}, 'n3': {'stroke': RED}, 'n3b': {'fill': RED},
        'h2': {'o': 1}, 's1': {'o': 1, 'stroke': YELLOW}, 's1a': {'o': 1}, 's1b': {'o': 1},
        'sa1': {'o': 1}, 's2': {'o': 1, 'stroke': YELLOW}, 's2a': {'o': 1}, 's2b': {'o': 1, 'fill': YELLOW},
        'sa2': {'o': 1}, 's3': {'o': 1, 'stroke': YELLOW}, 's3a': {'o': 1}, 's3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('For normalized log-probabilities and losses, finish the subtraction in shifted coordinates instead of adding a giant max back.',
                 '算对数概率或分类损失时，直接在平移后的小数字上做减法，千万别把巨大的最大值加回去再相减。'), {
        's1': {'stroke': BLUE}, 's2': {'stroke': TEAL}, 's2b': {'fill': TEAL},
        's3': {'stroke': TEAL}, 's3b': {'fill': TEAL},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('shift-avoids-overflow', scene_shift_avoids_overflow),
                 ('log-softmax-shifted-coords', scene_log_softmax_shifted_coords)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
