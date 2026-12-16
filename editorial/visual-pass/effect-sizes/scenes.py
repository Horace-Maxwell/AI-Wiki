import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('effect-sizes')
n_large = int(ns['n'])
n_k = int(n_large // 1000)
m_small = int(ns['m'])
diff_lg = float(ns['diff'])
se_lg = float(ns['se'])
Z975 = float(ns['Z975'])
sp_lg = float(ns['pooled_sd'](ns['x'], ns['y']))
d_large = float(ns['d'])
ci_lo_d = (diff_lg - Z975 * se_lg) / sp_lg
ci_hi_d = (diff_lg + Z975 * se_lg) / sp_lg
z_large = diff_lg / se_lg

p_perm = float(ns['p_perm'])
ds = float(ns['ds'])
gs = float(ns['gs'])
glo = float(ns['glo'])
ghi = float(ns['ghi'])

OUT = R / 'public' / 'anim' / 'effect-sizes'
dims = {}


def scene_pvalue_vs_effect_interval():
    sc = Scene(bi('Why a tiny p-value is not a big effect',
                  '为什么 p 值极小不代表效应很大'), h=290)

    x_min, x_max = 118, 358
    v_min, v_max = -0.5, 2.5

    def X(v):
        return round(x_min + (v - v_min) / (v_max - v_min) * (x_max - x_min), 1)

    xz = X(0.0)  # 158.0

    # Zero-effect reference line and bottom SD axis
    sc.text('z-hdr', xz, 28, bi('No gap (0)', '无差异 (0)'), size=13, color=GREY, o=0)
    sc.line('z-ln', xz, 38, xz, 210, color=DIM, sw=1.4, dash='4 3', o=0)
    sc.line('ax-ln', x_min, 210, x_max, 210, color=DIM, sw=1.4, o=0)
    for ti, tv in enumerate((0.0, 1.0, 2.0)):
        tx = X(tv)
        sc.line(f'tk-{ti}', tx, 210, tx, 215, color=DIM, sw=1.3, o=0)
        sc.text(f'tl-{ti}', tx, 231, f'{tv:.1f}', size=13, color=GREY, o=0)
    sc.text('ax-u', 350, 231, bi('SD', '标准差'), size=13, color=GREY, anchor='start', o=0)

    # Row 1: Large study (n = 50,000 per group)
    y1 = 84
    sc.text('r1-t', 106, 78, bi('Large study', '大样本研究'), size=13, color=WHITE, anchor='end', weight=700, o=0)
    sc.text('r1-n', 106, 96, bi(f'{n_k}k / group', f'每组 {n_k//10} 万人'), size=13, color=GREY, anchor='end', o=0)
    sc.text('r1-p', 268, 60, bi(f'z = {z_large:.2f} (sig. ✓)', f'z = {z_large:.2f}（显著 ✓）'),
            size=13, color=TEAL, weight=700, o=0)

    sc.line('ci1', X(ci_lo_d), y1, X(ci_hi_d), y1, color=BLUE, sw=2.6, o=0)
    sc.line('ci1-l', X(ci_lo_d), y1 - 5, X(ci_lo_d), y1 + 5, color=BLUE, sw=1.8, o=0)
    sc.line('ci1-r', X(ci_hi_d), y1 - 5, X(ci_hi_d), y1 + 5, color=BLUE, sw=1.8, o=0)
    sc.circle('dot1', X(d_large), y1, 4.5, fill=BLUE, o=0)
    sc.text('val1', 176, y1 + 5,
            bi(f'd = {d_large:.2f} [{ci_lo_d:.2f}, {ci_hi_d:.2f}]',
               f'd = {d_large:.2f} [{ci_lo_d:.2f}, {ci_hi_d:.2f}]'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Row 2: Small study (n = 8 per group)
    y2 = 162
    sc.text('r2-t', 106, 156, bi('Small study', '小样本研究'), size=13, color=WHITE, anchor='end', weight=700, o=0)
    sc.text('r2-n', 106, 174, bi(f'{m_small} / group', f'每组 {m_small} 人'), size=13, color=GREY, anchor='end', o=0)
    sc.text('r2-p', 268, 138, bi(f'p = {p_perm:.3f} (not sig. ✗)', f'p = {p_perm:.3f}（不显著 ✗）'),
            size=13, color=RED, weight=700, o=0)

    sc.line('ci2', X(glo), y2, X(ghi), y2, color=PURPLE, sw=2.6, o=0)
    sc.line('ci2-l', X(glo), y2 - 6, X(glo), y2 + 6, color=PURPLE, sw=1.8, o=0)
    sc.line('ci2-r', X(ghi), y2 - 6, X(ghi), y2 + 6, color=PURPLE, sw=1.8, o=0)
    sc.circle('dot2-d', X(ds), y2, 4.2, fill='none', stroke=GREY, sw=1.4, o=0)
    sc.circle('dot2-g', X(gs), y2, 4.8, fill=PURPLE, o=0)
    sc.text('val2', 268, 191,
            bi(f'g = {gs:.2f} [{glo:.2f}, {ghi:.2f}]',
               f'g = {gs:.2f} [{glo:.2f}, {ghi:.2f}]'),
            size=13, color=PURPLE, weight=700, o=0)

    # Takeaway banner
    sc.rect('bar', 18, 244, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 266,
            bi('Report effect size + interval: p is not size',
               '报告效应量与置信区间：p 值不衡量差异大小'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: P-value / test verdicts alone
    s1 = {
        'z-hdr': {'o': 1}, 'z-ln': {'o': 1}, 'ax-ln': {'o': 1}, 'ax-u': {'o': 1},
        'r1-t': {'o': 1}, 'r1-n': {'o': 1}, 'r1-p': {'o': 1, 'fill': YELLOW},
        'r2-t': {'o': 1}, 'r2-n': {'o': 1}, 'r2-p': {'o': 1, 'fill': YELLOW},
    }
    for ti in range(3):
        s1[f'tk-{ti}'] = {'o': 1}
        s1[f'tl-{ti}'] = {'o': 1}
    sc.change(bi(f'In this synthetic example, the {n_large:,}-per-group study wins on significance (z = {z_large:.2f}), while the {m_small}-per-group one fails (p = {p_perm:.3f}).',
                 f'在这个合成例子里，只看显著性，每组 {n_k//10} 万人的大研究似乎大获全胜（z = {z_large:.2f}），而每组 {m_small} 人的小研究未过关（p = {p_perm:.3f}）。'), s1)

    # Step 2: Large study's effect size & razor-thin CI hug zero
    sc.change(bi(f'Plotting the effect size reveals a tiny {d_large:.2f}-SD shift ({ci_lo_d:.2f} to {ci_hi_d:.2f}): huge samples make even trivial gains significant.',
                 f'画出效应量才发现，偏移仅 {d_large:.2f} 个标准差（区间 {ci_lo_d:.2f} 至 {ci_hi_d:.2f}）：样本极大时，微不足道的差异也会显著。'), {
        'r1-p': {'fill': TEAL},
        'r2-p': {'fill': RED},
        'ci1': {'o': 1, 'stroke': YELLOW},
        'ci1-l': {'o': 1, 'stroke': YELLOW},
        'ci1-r': {'o': 1, 'stroke': YELLOW},
        'dot1': {'o': 1, 'fill': YELLOW},
        'val1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Small study's point estimate (d = 0.88 -> Hedges' g = 0.83)
    sc.change(bi(f'The small study estimates a large {ds:.2f}-SD shift, which Hedges correction nudges down to {gs:.2f} to remove small-sample upward bias.',
                 f'小研究估计出 {ds:.2f} 个标准差的大偏移；经小样本校正后缩为 {gs:.2f}，以消除小样本向上的偏差。'), {
        'ci1': {'stroke': BLUE}, 'ci1-l': {'stroke': BLUE}, 'ci1-r': {'stroke': BLUE},
        'dot1': {'fill': BLUE}, 'val1': {'fill': BLUE},
        'dot2-d': {'o': 0.85},
        'dot2-g': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Wide 95% confidence interval [-0.06, 2.46]
    sc.change(bi(f'Its 95% interval stretches from {glo:.2f} to {ghi:.2f}: a large gain is plausible, not disproved—eight items just cannot pin it down.',
                 f'它的 95% 区间从 {glo:.2f} 跨过零一直拉到 {ghi:.2f}：大效应并非不存在，只是区区八个样本还定不准大小。'), {
        'dot2-g': {'fill': YELLOW},
        'ci2': {'o': 1, 'stroke': YELLOW},
        'ci2-l': {'o': 1, 'stroke': YELLOW},
        'ci2-r': {'o': 1, 'stroke': YELLOW},
        'val2': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('A test only asks whether zero is surprising; always pair the point effect size with a confidence interval to show practical magnitude.',
                 '检验只回答“零差异是否意外”；务必同时报告效应量与置信区间，才能看清实际大小与把握。'), {
        'dot2-g': {'fill': PURPLE},
        'ci2': {'stroke': PURPLE}, 'ci2-l': {'stroke': PURPLE}, 'ci2-r': {'stroke': PURPLE},
        'val2': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })
    return sc


for name, make_sc in [('pvalue-vs-effect-interval', scene_pvalue_vs_effect_interval)]:
    dims[name] = make_sc().write(OUT, name)

print(json.dumps(dims))
