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
    sc = Scene(bi('Why false alarms outnumber true ones',
                  '为什么误报次数会盖过真报警'), h=308)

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
    sc.rect('bar', 12, 246, 376, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 20 + 5,
            bi(f'Fault given alarm: {true_alarms}/{total_alarms} = {post1_frac} ≈ {post_1*100:.1f}% (not {pct_sens}%)',
               f'报警时真故障：{true_alarms}/{total_alarms} = {post1_frac} ≈ {post_1*100:.1f}%（不是 {pct_sens}%）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Split machines by 1% base rate
    sc.change(bi(f'In this hypothetical example of {pop:,} machines where {pct_p1}% are faulty, {n_fault} have a fault and {n_healthy:,} are healthy.',
                 f'在这个 {pop:,} 台机器的假设性例子里，假设 {pct_p1}% 有故障，即 {n_fault} 台故障、{n_healthy:,} 台正常。'), {
        'root': {'o': 1}, 'rt1': {'o': 1}, 'rt2': {'o': 1},
        'a-f': {'o': 1}, 'a-h': {'o': 1},
        'mf': {'o': 1, 'stroke': YELLOW}, 'mf1': {'o': 1}, 'mf2': {'o': 1, 'fill': YELLOW},
        'mh': {'o': 1, 'stroke': YELLOW}, 'mh1': {'o': 1}, 'mh2': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: sensitivity on faulty -> true alarms
    sc.change(bi(f'The sensor catches {pct_sens}% of faults, so those {n_fault} faulty machines are expected to set off {true_alarms} true alarms.',
                 f'传感器能抓出 {pct_sens}% 的故障，因此这 {n_fault} 台故障机器预计会触发 {true_alarms} 次真报警。'), {
        'mf': {'stroke': TEAL}, 'mf2': {'fill': TEAL}, 'mh': {'stroke': RED}, 'mh2': {'fill': WHITE},
        'a-ta': {'o': 1, 'stroke': YELLOW},
        'ta': {'o': 1, 'stroke': YELLOW}, 'ta1': {'o': 1}, 'ta2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: false-positive rate on healthy -> false alarms
    sc.change(bi(f'Even a {pct_fpr}% false-alarm rate across {n_healthy:,} healthy machines is expected to add {false_alarms} false alarms—far more than {true_alarms}.',
                 f'就算误报率只有 {pct_fpr}%，放在 {n_healthy:,} 台正常机器上预计也会产生 {false_alarms} 次误报，远超 {true_alarms} 次。'), {
        'a-ta': {'stroke': TEAL}, 'ta': {'stroke': TEAL}, 'ta2': {'fill': TEAL},
        'a-fa': {'o': 1, 'stroke': YELLOW},
        'fa': {'o': 1, 'stroke': YELLOW}, 'fa1': {'o': 1}, 'fa2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Posterior
    sc.change(bi(f'Under this model, only {true_alarms} out of {total_alarms} total alarms come from a real fault—{post1_frac}, or about {post_1*100:.1f}%.',
                 f'在这个模型下，总共 {total_alarms} 次报警里只有 {true_alarms} 次真有故障，即 {post1_frac}（约 {post_1*100:.1f}%）。'), {
        'a-fa': {'stroke': RED}, 'fa': {'stroke': RED}, 'fa2': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_base_rate_shifts_posterior():
    sc = Scene(bi('Same sensor, different starting rates',
                  '同一个传感器，起点比例不同结果大不同'), h=308)

    # Row 1: Prior 1%
    sc.text('h1', 18, 56, bi(f'Rare faults: {pct_p1}% before alarm', f'故障罕见：报警前占 {pct_p1}%'),
            size=13, color=BLUE, weight=700, anchor='start', o=0)

    sc.rect('a1', 18, 66, 108, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('a1a', 72, 84, bi('Start odds', '起始赔率'), size=13, color=GREY, o=0)
    sc.text('a1b', 72, 104, f'{prior_odds1.numerator} / {prior_odds1.denominator}', size=13, color=WHITE, weight=700, o=0)

    sc.text('am1', 141, 96, f'×{lr}', size=13, color=YELLOW, weight=700, o=0)
    sc.rect('a2', 156, 66, 102, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('a2a', 207, 84, bi('New odds', '更新赔率'), size=13, color=GREY, o=0)
    sc.text('a2b', 207, 104, f'{post_odds1.numerator} / {post_odds1.denominator}', size=13, color=BLUE, weight=700, o=0)

    sc.text('am2', 268, 96, '→', size=15, color=WHITE, weight=700, o=0)
    sc.rect('a3', 278, 66, 106, 48, fill='#172136', stroke=BLUE, sw=1.4, rx=6, o=0)
    sc.text('a3a', 331, 84, bi('Fault chance', '故障概率'), size=13, color=GREY, o=0)
    sc.text('a3b', 331, 104, f'{post1_frac} ({post_1*100:.1f}%)', size=13, color=BLUE, weight=700, o=0)

    # Row 2: Prior 10%
    sc.text('h2', 18, 146, bi(f'More common: {pct_p2}% before alarm', f'故障较常见：报警前占 {pct_p2}%'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.rect('b1', 18, 156, 108, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('b1a', 72, 174, bi('Start odds', '起始赔率'), size=13, color=GREY, o=0)
    sc.text('b1b', 72, 194, f'{prior_odds2.numerator} / {prior_odds2.denominator}', size=13, color=WHITE, weight=700, o=0)

    sc.text('bm1', 141, 186, f'×{lr}', size=13, color=YELLOW, weight=700, o=0)
    sc.rect('b2', 156, 156, 102, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('b2a', 207, 174, bi('New odds', '更新赔率'), size=13, color=GREY, o=0)
    sc.text('b2b', 207, 194, f'{post_odds2.numerator} / {post_odds2.denominator}', size=13, color=TEAL, weight=700, o=0)

    sc.text('bm2', 268, 186, '→', size=15, color=WHITE, weight=700, o=0)
    sc.rect('b3', 278, 156, 106, 48, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('b3a', 331, 174, bi('Fault chance', '故障概率'), size=13, color=GREY, o=0)
    sc.text('b3b', 331, 194, f'{post2_frac} ({post_10*100:.1f}%)', size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 20 + 5,
            bi('Updated odds = starting odds × evidence multiplier',
               '更新赔率 = 起始赔率 × 证据放大倍数'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Sensor likelihood ratio = 18
    sc.change(bi(f'An alarm is {lr} times as likely on a faulty machine ({float(sens):g}) as on a healthy one ({float(fpr):g}), so it multiplies the faulty-to-healthy odds by {lr}.',
                 f'故障机器报警的概率（{float(sens):g}）是正常机器（{float(fpr):g}）的 {lr} 倍，所以一次报警会把故障对正常的赔率乘上 {lr}。'), {
        'am1': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Reveal row 1
    sc.change(bi(f'When faults start at {pct_p1}%, multiplying the starting odds by {lr} gives updated odds {post_odds1}, or about {post_1*100:.1f}% fault chance.',
                 f'当故障起始只占 {pct_p1}% 时，起始赔率乘上 {lr} 得更新赔率 {post_odds1}，对应故障概率约 {post_1*100:.1f}%。'), {
        'h1': {'o': 1}, 'a1': {'o': 1, 'stroke': YELLOW}, 'a1a': {'o': 1}, 'a1b': {'o': 1},
        'a2': {'o': 1, 'stroke': YELLOW}, 'a2a': {'o': 1}, 'a2b': {'o': 1, 'fill': YELLOW},
        'am2': {'o': 1}, 'a3': {'o': 1, 'stroke': YELLOW}, 'a3a': {'o': 1}, 'a3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Prior 10% -> odds 2/1 -> posterior 2/3 ≈ 66.7%
    sc.change(bi(f'Keep the exact same sensor, but start at {pct_p2}% faults: multiplying by {lr} lifts updated odds to {post_odds2}, or about {post_10*100:.1f}%.',
                 f'传感器丝毫不变，只把起始故障率提到 {pct_p2}%：乘上 {lr} 后赔率升为 {post_odds2}，故障概率跃升至约 {post_10*100:.1f}%。'), {
        'a1': {'stroke': BLUE}, 'a2': {'stroke': BLUE}, 'a2b': {'fill': BLUE}, 'a3': {'stroke': BLUE}, 'a3b': {'fill': BLUE},
        'h2': {'o': 1}, 'b1': {'o': 1, 'stroke': YELLOW}, 'b1a': {'o': 1}, 'b1b': {'o': 1},
        'bm1': {'o': 1}, 'b2': {'o': 1, 'stroke': YELLOW}, 'b2a': {'o': 1}, 'b2b': {'o': 1, 'fill': YELLOW},
        'bm2': {'o': 1}, 'b3': {'o': 1, 'stroke': YELLOW}, 'b3a': {'o': 1}, 'b3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('What an alarm means depends on how common faults were to begin with: the same evidence multiplier lands very differently.',
                 '同一声警报意味着什么，取决于故障原本有多常见：相同的证据倍数作用在不同起点上，结论截然不同。'), {
        'b1': {'stroke': TEAL}, 'b2': {'stroke': TEAL}, 'b2b': {'fill': TEAL},
        'b3': {'stroke': TEAL}, 'b3b': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('natural-frequencies-10000', scene_natural_frequencies_10000),
                 ('base-rate-shifts-posterior', scene_base_rate_shifts_posterior)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
