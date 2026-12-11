import json, sys
from fractions import Fraction
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('bayes-theorem')
posterior_alarm = ns['posterior_alarm']

pop = 10000
p_prior1 = Fraction(1, 100)
p_prior2 = Fraction(1, 10)
sens = Fraction(9, 10)
fpr = Fraction(5, 100)

n_fault = int(pop * p_prior1)
n_healthy = pop - n_fault
true_alarms = int(n_fault * sens)
false_alarms = int(n_healthy * fpr)
total_alarms = true_alarms + false_alarms

post_1 = posterior_alarm(float(p_prior1), float(sens), float(fpr))
post_10 = posterior_alarm(float(p_prior2), float(sens), float(fpr))
post1_frac = Fraction(true_alarms, total_alarms)
lr = sens / fpr
prior_odds1 = p_prior1 / (1 - p_prior1)
prior_odds2 = p_prior2 / (1 - p_prior2)
post_odds1 = prior_odds1 * lr
post_odds2 = prior_odds2 * lr
post2_frac = post_odds2 / (1 + post_odds2)

pct_p1 = int(p_prior1 * 100)
pct_h1 = int((1 - p_prior1) * 100)
pct_p2 = int(p_prior2 * 100)
pct_sens = int(sens * 100)
pct_fpr = int(fpr * 100)

OUT = R / 'public' / 'anim' / 'bayes-theorem'
dims = {}


def scene_natural_frequencies_10000():
    sc = Scene(bi(f'Natural frequencies out of {pop:,} machines',
                  f'{pop:,} 台机器的自然频数拆分'), h=308)

    # Left root box: 10,000 machines
    sc.rect('root', 14, 114, 92, 54, fill='#172136', stroke=BLUE, sw=1.4, rx=7, o=0)
    sc.text('rt1', 60, 136, f'{pop:,}', size=15, color=WHITE, weight=700, o=0)
    sc.text('rt2', 60, 156, bi('machines', '台机器'), size=13, color=GREY, o=0)

    # Arrows from root to Faulty and Healthy
    sc.arrow('a-f', 106, 130, 134, 96, color=TEAL, sw=1.8, o=0)
    sc.arrow('a-h', 106, 152, 134, 186, color=RED, sw=1.8, o=0)

    # Middle column: Faulty vs Healthy
    sc.rect('mf', 138, 62, 108, 52, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('mf1', 192, 83, bi(f'Faulty ({pct_p1}%)', f'故障 ({pct_p1}%)'), size=13, color=GREY, o=0)
    sc.text('mf2', 192, 103, f'{n_fault:,}', size=14, color=TEAL, weight=700, o=0)

    sc.rect('mh', 138, 162, 108, 52, fill='#172136', stroke=RED, sw=1.3, rx=6, o=0)
    sc.text('mh1', 192, 183, bi(f'Healthy ({pct_h1}%)', f'正常 ({pct_h1}%)'), size=13, color=GREY, o=0)
    sc.text('mh2', 192, 203, f'{n_healthy:,}', size=14, color=WHITE, weight=700, o=0)

    # Arrows to alarm counts
    sc.arrow('a-ta', 246, 88, 272, 88, color=TEAL, sw=1.8, o=0)
    sc.arrow('a-fa', 246, 188, 272, 188, color=RED, sw=1.8, o=0)

    # Right column: true alarms vs false alarms
    sc.rect('ta', 276, 62, 110, 52, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('ta1', 331, 83, bi(f'{pct_sens}% alarm', f'{pct_sens}% 报警'), size=13, color=GREY, o=0)
    sc.text('ta2', 331, 103, bi(f'{true_alarms} true', f'{true_alarms} 次真报'), size=13, color=TEAL, weight=700, o=0)

    sc.rect('fa', 276, 162, 110, 52, fill='#172136', stroke=RED, sw=1.4, rx=6, o=0)
    sc.text('fa1', 331, 183, bi(f'{pct_fpr}% false', f'{pct_fpr}% 误报'), size=13, color=GREY, o=0)
    sc.text('fa2', 331, 203, bi(f'{false_alarms} false', f'{false_alarms} 次误报'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 20 + 5,
            bi(f'P(H|E) = {true_alarms}/{total_alarms} = {post1_frac} ≈ {post_1*100:.1f}% (not {pct_sens}%)',
               f'P(H|E) = {true_alarms}/{total_alarms} = {post1_frac} ≈ {post_1*100:.1f}%（不是 {pct_sens}%）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Split machines by 1% base rate
    sc.change(bi(f'Start with {pop:,} machines at a {pct_p1}% prior: {n_fault} are faulty and {n_healthy:,} are healthy.',
                 f'从 {pop:,} 台机器出发，按 {pct_p1}% 先验拆分：{n_fault} 台故障，{n_healthy:,} 台正常。'), {
        'root': {'o': 1}, 'rt1': {'o': 1}, 'rt2': {'o': 1},
        'a-f': {'o': 1}, 'a-h': {'o': 1},
        'mf': {'o': 1, 'stroke': YELLOW}, 'mf1': {'o': 1}, 'mf2': {'o': 1, 'fill': YELLOW},
        'mh': {'o': 1, 'stroke': YELLOW}, 'mh1': {'o': 1}, 'mh2': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: sensitivity on faulty -> true alarms
    sc.change(bi(f'At {pct_sens}% sensitivity, the {n_fault} faulty machines are expected to produce {true_alarms} true alarms.',
                 f'在 {pct_sens}% 灵敏度下，{n_fault} 台故障机器预计产生 {true_alarms} 次真报警。'), {
        'mf': {'stroke': TEAL}, 'mf2': {'fill': TEAL}, 'mh': {'stroke': RED}, 'mh2': {'fill': WHITE},
        'a-ta': {'o': 1, 'stroke': YELLOW},
        'ta': {'o': 1, 'stroke': YELLOW}, 'ta1': {'o': 1}, 'ta2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: false-positive rate on healthy -> false alarms
    sc.change(bi(f'At a {pct_fpr}% false-alarm rate, the {n_healthy:,} healthy machines are expected to produce {false_alarms} false alarms, far more than the true alarms.',
                 f'按 {pct_fpr}% 误报率，{n_healthy:,} 台正常机器预计产生 {false_alarms} 次误报，远多于真报警。'), {
        'a-ta': {'stroke': TEAL}, 'ta': {'stroke': TEAL}, 'ta2': {'fill': TEAL},
        'a-fa': {'o': 1, 'stroke': YELLOW},
        'fa': {'o': 1, 'stroke': YELLOW}, 'fa1': {'o': 1}, 'fa2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Posterior
    sc.change(bi(f'Conditional on this model and an alarm, only {true_alarms} of {total_alarms} alarms are faults: {post1_frac} ≈ {post_1*100:.1f}%.',
                 f'在这个模型和报警证据条件下，{total_alarms} 次报警中只有 {true_alarms} 次是故障：{post1_frac} ≈ {post_1*100:.1f}%。'), {
        'a-fa': {'stroke': RED}, 'fa': {'stroke': RED}, 'fa2': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_base_rate_shifts_posterior():
    sc = Scene(bi(f'Same sensor (LR = {lr}), two base rates',
                  f'同一传感器（似然比 {lr}），两种基础发生率'), h=308)

    # Row 1: Prior 1%
    sc.text('h1', 18, 56, bi(f'Low base rate: prior = {pct_p1}%', f'低基础发生率：先验 = {pct_p1}%'),
            size=13, color=BLUE, weight=700, anchor='start', o=0)

    sc.rect('a1', 18, 66, 108, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('a1a', 72, 84, bi('Prior odds', '先验赔率'), size=13, color=GREY, o=0)
    sc.text('a1b', 72, 104, f'{prior_odds1.numerator} / {prior_odds1.denominator}', size=13, color=WHITE, weight=700, o=0)

    sc.text('am1', 141, 96, f'×{lr}', size=13, color=YELLOW, weight=700, o=0)
    sc.rect('a2', 156, 66, 102, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('a2a', 207, 84, bi('Post. odds', '后验赔率'), size=13, color=GREY, o=0)
    sc.text('a2b', 207, 104, f'{post_odds1.numerator} / {post_odds1.denominator}', size=13, color=BLUE, weight=700, o=0)

    sc.text('am2', 268, 96, '→', size=15, color=WHITE, weight=700, o=0)
    sc.rect('a3', 278, 66, 106, 48, fill='#172136', stroke=BLUE, sw=1.4, rx=6, o=0)
    sc.text('a3a', 331, 84, 'P(H | E)', size=13, color=GREY, o=0)
    sc.text('a3b', 331, 104, f'{post1_frac} ({post_1*100:.1f}%)', size=13, color=BLUE, weight=700, o=0)

    # Row 2: Prior 10%
    sc.text('h2', 18, 146, bi(f'Higher base rate: prior = {pct_p2}%', f'较高基础发生率：先验 = {pct_p2}%'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.rect('b1', 18, 156, 108, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('b1a', 72, 174, bi('Prior odds', '先验赔率'), size=13, color=GREY, o=0)
    sc.text('b1b', 72, 194, f'{prior_odds2.numerator} / {prior_odds2.denominator}', size=13, color=WHITE, weight=700, o=0)

    sc.text('bm1', 141, 186, f'×{lr}', size=13, color=YELLOW, weight=700, o=0)
    sc.rect('b2', 156, 156, 102, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('b2a', 207, 174, bi('Post. odds', '后验赔率'), size=13, color=GREY, o=0)
    sc.text('b2b', 207, 194, f'{post_odds2.numerator} / {post_odds2.denominator}', size=13, color=TEAL, weight=700, o=0)

    sc.text('bm2', 268, 186, '→', size=15, color=WHITE, weight=700, o=0)
    sc.rect('b3', 278, 156, 106, 48, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('b3a', 331, 174, 'P(H | E)', size=13, color=GREY, o=0)
    sc.text('b3b', 331, 194, f'{post2_frac} ({post_10*100:.1f}%)', size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 246, 366, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 201, 246 + 20 + 5,
            bi('Posterior odds = prior odds × likelihood ratio',
               '后验赔率 = 先验赔率 × 似然比'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Sensor likelihood ratio = 18 (highlight only am1)
    sc.change(bi(f'With sensitivity {float(sens):g} and false-positive rate {float(fpr):g}, an alarm multiplies odds by LR = {lr}.',
                 f'灵敏度 {float(sens):g}、误报率 {float(fpr):g} 时，一次报警的似然比 LR = {float(sens):g} / {float(fpr):g} = {lr}。'), {
        'am1': {'o': 1},
    })

    # Step 2: Reveal a1 and complete row 1
    sc.change(bi(f'At {pct_p1}% prior (odds {prior_odds1}), multiplying by {lr} yields posterior odds {post_odds1}, or probability {post1_frac} ≈ {post_1*100:.1f}%.',
                 f'先验 {pct_p1}%（赔率 {prior_odds1}）乘以 {lr} 后，后验赔率为 {post_odds1}，换算成概率即 {post1_frac} ≈ {post_1*100:.1f}%。'), {
        'h1': {'o': 1}, 'a1': {'o': 1, 'stroke': YELLOW}, 'a1a': {'o': 1}, 'a1b': {'o': 1},
        'a2': {'o': 1, 'stroke': YELLOW}, 'a2a': {'o': 1}, 'a2b': {'o': 1, 'fill': YELLOW},
        'am2': {'o': 1}, 'a3': {'o': 1, 'stroke': YELLOW}, 'a3a': {'o': 1}, 'a3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Prior 10% -> odds 2/1 -> posterior 2/3 ≈ 66.7%
    sc.change(bi(f'Keep the exact same sensor but raise prevalence to {pct_p2}% (odds {prior_odds2}): posterior jumps to {post2_frac} ≈ {post_10*100:.1f}%.',
                 f'传感器完全不变，把故障先验提高到 {pct_p2}%（赔率 {prior_odds2}）：后验概率跃升到 {post2_frac} ≈ {post_10*100:.1f}%。'), {
        'a1': {'stroke': BLUE}, 'a2': {'stroke': BLUE}, 'a2b': {'fill': BLUE}, 'a3': {'stroke': BLUE}, 'a3b': {'fill': BLUE},
        'h2': {'o': 1}, 'b1': {'o': 1, 'stroke': YELLOW}, 'b1a': {'o': 1}, 'b1b': {'o': 1},
        'bm1': {'o': 1}, 'b2': {'o': 1, 'stroke': YELLOW}, 'b2a': {'o': 1}, 'b2b': {'o': 1, 'fill': YELLOW},
        'bm2': {'o': 1}, 'b3': {'o': 1, 'stroke': YELLOW}, 'b3a': {'o': 1}, 'b3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (en and zh match; no unshown conditional independence)
    sc.change(bi('Posterior conclusions depend on the prior: the same likelihood ratio gives different posteriors when base rates differ.',
                 '后验结论依赖先验：基础发生率不同时，相同的似然比会给出不同的后验。'), {
        'b1': {'stroke': TEAL}, 'b2': {'stroke': TEAL}, 'b2b': {'fill': TEAL},
        'b3': {'stroke': TEAL}, 'b3b': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('natural-frequencies-10000', scene_natural_frequencies_10000),
                 ('base-rate-shifts-posterior', scene_base_rate_shifts_posterior)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
