import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'mycin'
dims = {}

# Article's 1979 meningitis evaluation arithmetic
n_cases = 10
n_eval = 8
n_judg = n_cases * n_eval       # 80
acc_judg = 52
pct_judg = acc_judg * 100 // n_judg   # 65
acc_cases = 7
pct_cases = acc_cases * 100 // n_cases  # 70


def scene_denominator_audit():
    sc = Scene(bi('One study, two scores: 65% vs 70%',
                  '同一评测为何得出 65% 与 70%'), h=274)

    # Top setup card
    sc.rect('top-b', 22, 16, 356, 34, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('top-t', 200, 38,
            bi(f'{n_cases} cases × {n_eval} experts = {n_judg} ratings',
               f'{n_cases} 个病例 × {n_eval} 位评审 = {n_judg} 份方案评价'),
            size=13, color=WHITE, weight=600, o=0)

    # Scale endpoints (x0 = 112, bar_w = 180 -> x1 = 292)
    x0, bar_w = 112, 180
    w_judg = bar_w * pct_judg / 100.0
    w_cases = bar_w * pct_cases / 100.0

    sc.text('sc-0', x0, 68, '0%', size=13, color=GREY, o=0)
    sc.text('sc-100', x0 + bar_w, 68, '100%', size=13, color=GREY, o=0)

    # Row 1: Individual evaluator-case judgments (52 / 80 = 65%)
    sc.text('r1-l', 104, 99, bi('Ratings', '按单份评价'), size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('r1-bg', x0, 78, bar_w, 30, fill='#172136', stroke=DIM, sw=1.4, rx=5, o=0)
    sc.rect('r1-fill', x0, 78, 2, 30, fill=BLUE, rx=5, o=0)
    sc.text('r1-v', 300, 99, f'{acc_judg}/{n_judg} ({pct_judg}%)',
            size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Row 2: Cases accepted by a majority of evaluators (7 / 10 = 70%)
    sc.text('r2-l', 104, 141, bi('Cases', '按多数病例'), size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('r2-bg', x0, 120, bar_w, 30, fill='#172136', stroke=DIM, sw=1.4, rx=5, o=0)
    sc.rect('r2-fill', x0, 120, 2, 30, fill=TEAL, rx=5, o=0)
    sc.text('r2-v', 300, 141, f'{acc_cases}/{n_cases} ({pct_cases}%)',
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Row 3: What was NOT measured
    sc.rect('warn-b', 22, 166, 356, 34, fill='#172136', stroke=RED, sw=1.5, rx=6, o=0)
    sc.text('warn-t', 200, 188,
            bi(f'✗ Plan ratings ≠ {n_judg} patients or a cure rate',
               f'✗ 方案盲评 ≠ {n_judg} 名独立患者，也不是治愈率'),
            size=13, color=RED, weight=600, o=0)

    # Row 4: Takeaway bar
    sc.rect('bar', 20, 216, 360, 38, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('bt', 200, 240,
            bi('Check the denominator and outcome of every score',
               '解读任何评测分数，先核对分母单位与所测结局'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Study design (10 cases x 8 experts = 80 blinded judgments)
    sc.change(bi(f'In the 1979 study, {n_eval} experts rated advice on {n_cases} meningitis cases, yielding {n_judg} blinded judgments on plans.',
                 f'在 1979 年评测中，{n_eval} 位专家对 {n_cases} 个脑膜炎病例的建议做盲评，共产生 {n_judg} 份判断。'), {
        'top-b': {'o': 1, 'stroke': YELLOW}, 'top-t': {'o': 1, 'fill': YELLOW},
        'sc-0': {'o': 1}, 'sc-100': {'o': 1},
    })

    # Step 2: 52 / 80 = 65% of individual ratings
    sc.change(bi(f"Count individual ratings: {acc_judg} of the {n_judg} judgments marked MYCIN's advice acceptable, giving {pct_judg}%.",
                 f'按单份评价计数：{n_judg} 份判断中有 {acc_judg} 份认为 MYCIN 建议可接受，占比 {pct_judg}%。'), {
        'top-b': {'stroke': BLUE}, 'top-t': {'fill': WHITE},
        'r1-l': {'o': 1, 'fill': YELLOW}, 'r1-bg': {'o': 1},
        'r1-fill': {'o': 1, 'width': w_judg, 'fill': YELLOW},
        'r1-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 7 / 10 = 70% of cases by majority acceptance
    sc.change(bi(f'Count whole cases instead: {acc_cases} of the {n_cases} cases won majority expert approval, giving {pct_cases}% from the same study.',
                 f'改按病例计数：{n_cases} 个病例中有 {acc_cases} 个获多数专家认可，同一实验得出 {pct_cases}%。'), {
        'r1-l': {'fill': WHITE}, 'r1-fill': {'fill': BLUE}, 'r1-v': {'fill': BLUE},
        'r2-l': {'o': 1, 'fill': YELLOW}, 'r2-bg': {'o': 1},
        'r2-fill': {'o': 1, 'width': w_cases, 'fill': YELLOW},
        'r2-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Neither score is a cure rate
    sc.change(bi('Neither percentage is a cure rate: experts judged recommended plans on selected cases, not whether patients recovered.',
                 '两个百分比都不是治愈率：专家评判的是回顾病例上的推荐方案，而非患者实际康复结局。'), {
        'r2-l': {'fill': WHITE}, 'r2-fill': {'fill': TEAL}, 'r2-v': {'fill': TEAL},
        'warn-b': {'o': 1, 'stroke': YELLOW}, 'warn-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('MYCIN organized reasoning with goal-driven rules; to read its evaluation, check what unit is counted and what outcome is measured.',
                 'MYCIN 用目标导向规则组织推理；读它的评测，要先看清数的是什么单位、测的是什么结果。'), {
        'warn-b': {'stroke': RED}, 'warn-t': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['denominator-audit'] = scene_denominator_audit().write(OUT, 'denominator-audit')
print(json.dumps(dims))
