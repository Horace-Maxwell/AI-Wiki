import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('case-based-reasoning')
CASES = ns['CASES']
QUERY = ns['QUERY']
propose = ns['propose']
record_observation = ns['record_observation']

prop = propose(CASES, QUERY)
updated, audit = record_observation(CASES, QUERY, 'E', 38, 'log-E')

q_pages = QUERY[0]
a_pages, a_mins = CASES[0][1], CASES[0][4]
c_pages, c_mins = CASES[2][1], CASES[2][4]
d_pages, d_mins = CASES[3][1], CASES[3][4]

d_A, chosen_id, est_A, _ = prop['ranked'][0]
d_C, _, est_C, _ = prop['ranked'][1]
est_A_int = int(est_A)
est_C_int = int(est_C)
obs_E = audit['observed_minutes']
err_E = int(audit['absolute_error'])
n_old, n_new = len(CASES), len(updated)

assert chosen_id == 'A' and str(d_A) == '2/5' and str(d_C) == '2/5'
assert (est_A_int, est_C_int, obs_E, err_E, n_old, n_new) == (36, 33, 38, 2, 4, 5)

OUT = R / 'public' / 'anim' / 'case-based-reasoning'


def scene_cbr_four_stage_cycle():
    sc = Scene(bi('Learning from past jobs',
                  '从旧例子里学：找、改、核对、留'), h=268)

    # Arrows first
    sc.arrow('e-r2u', 72, 104, 72, 122, stroke=BLUE, width=2.0, o=0)
    sc.arrow('e-u2v', 192, 148, 208, 148, stroke=PURPLE, width=2.0, o=0)
    sc.arrow('e-v2t', 297, 174, 297, 194, stroke=TEAL, width=2.0, o=0)

    # Boxes second
    sc.rect('b-qry', 30, 12, 340, 32, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)

    sc.rect('b-cA', 14, 56, 116, 48, fill='#172136', stroke=TEAL, sw=1.8, rx=7, o=0)
    sc.rect('b-cC', 142, 56, 116, 48, fill='#172136', stroke=BLUE, sw=1.7, rx=7, o=0)
    sc.rect('b-cD', 270, 56, 116, 48, fill='#172136', stroke=RED, sw=1.7, rx=7, o=0)

    sc.rect('b-reu', 14, 122, 178, 52, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-rev', 208, 122, 178, 52, fill='#172136', stroke=PURPLE, sw=1.8, rx=7, o=0)

    sc.rect('b-ret', 14, 194, 372, 58, fill='#172136', stroke=TEAL, sw=1.8, rx=7, o=0)

    # Texts third
    sc.text('t-qry', 200, 33,
            bi(f'New job: {q_pages} pages, flatbed',
               f'新任务：{q_pages} 页，平板扫描'),
            size=13, fill=WHITE, weight=700, o=0)

    sc.text('t-cA1', 72, 75,
            bi(f'A: {a_pages}p, {a_mins}m', f'A: {a_pages}页 {a_mins}分'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-cA2', 72, 95,
            bi(f'gap {d_A} ✓ pick', f'差距 {d_A} ✓ 选中'),
            size=13, fill=TEAL, weight=700, o=0)

    sc.text('t-cC1', 200, 75,
            bi(f'C: {c_pages}p, {c_mins}m', f'C: {c_pages}页 {c_mins}分'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-cC2', 200, 95,
            bi(f'gap {d_C} (tie)', f'差距 {d_C}（并列）'),
            size=13, fill=GREY, weight=600, o=0)

    sc.text('t-cD1', 328, 75,
            bi(f'D: {d_pages}p, {d_mins}m', f'D: {d_pages}页 {d_mins}分'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-cD2', 328, 95,
            bi('other kind ✗', '类型不同 ✗'),
            size=13, fill=RED, weight=700, o=0)

    sc.text('t-reu1', 103, 143,
            bi('2. Adapt (scale)', '2. 改造（按页缩放）'),
            size=13, fill=BLUE, weight=700, o=0)
    sc.text('t-reu2', 103, 164,
            f'{a_mins} × {q_pages}/{a_pages} = {est_A_int}m',
            size=13, fill=WHITE, weight=700, o=0)

    sc.text('t-rev1', 297, 143,
            bi(f'3. Check (real {obs_E}m)', f'3. 核对（实际 {obs_E} 分）'),
            size=13, fill=PURPLE, weight=700, o=0)
    sc.text('t-rev2', 297, 164,
            bi(f'off by {err_E}m',
               f'差了 {err_E} 分钟'),
            size=13, fill=WHITE, weight=700, o=0)

    sc.text('t-ret1', 200, 216,
            bi(f'4. Keep as case E: real {obs_E}m ✓',
               f'4. 存为案例 E：实际 {obs_E} 分钟 ✓'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('t-ret2', 200, 239,
            bi(f'Memory {n_old} → {n_new}: not the guess {est_A_int}m ✗',
               f'案例库 {n_old} → {n_new} 条：不存估计的 {est_A_int} 分 ✗'),
            size=13, fill=WHITE, weight=600, o=0)

    # Step 1: Retrieve
    sc.change(bi(
        f'In this fictional example, a new job must be timed. Step 1 drops job D (a different kind) and picks A over C, whose gap is the same.',
        f'这个虚构的例子要估算一份新任务的用时。第一步排除类型不同的 D，在差距相同的 A 和 C 中选了 A。',
    ), {
        'b-qry': {'o': 1}, 't-qry': {'o': 1},
        'b-cA': {'o': 1, 'stroke': YELLOW}, 't-cA1': {'o': 1}, 't-cA2': {'o': 1, 'fill': YELLOW},
        'b-cC': {'o': 1}, 't-cC1': {'o': 1}, 't-cC2': {'o': 1},
        'b-cD': {'o': 1, 'dash': '4 3'}, 't-cD1': {'o': 1}, 't-cD2': {'o': 1},
    })

    # Step 2: Reuse
    sc.change(bi(
        f'Next, case A is scaled to the new size: {a_mins} minutes for {a_pages} pages becomes {est_A_int} for {q_pages}.',
        f'第二步按大小缩放案例 A：{a_pages} 页用 {a_mins} 分钟，换算成 {q_pages} 页就是 {est_A_int} 分钟。',
    ), {
        'b-cA': {'stroke': TEAL}, 't-cA2': {'fill': TEAL},
        'b-cC': {'o': 0.5}, 't-cC1': {'o': 0.5}, 't-cC2': {'o': 0.5},
        'b-cD': {'o': 0.38}, 't-cD1': {'o': 0.38}, 't-cD2': {'o': 0.38},
        'e-r2u': {'o': 1, 'stroke': YELLOW},
        'b-reu': {'o': 1, 'stroke': YELLOW},
        't-reu1': {'o': 1, 'fill': YELLOW}, 't-reu2': {'o': 1},
    })

    # Step 3: Revise
    sc.change(bi(
        f'Step 3 checks the guess ({est_A_int} minutes) against what really happened ({obs_E} minutes): it was off by {err_E}.',
        f'第三步把估计的 {est_A_int} 分钟与实际的 {obs_E} 分钟对比：差了 {err_E} 分钟。',
    ), {
        'e-r2u': {'stroke': BLUE},
        'b-reu': {'stroke': BLUE}, 't-reu1': {'fill': BLUE},
        'e-u2v': {'o': 1, 'stroke': YELLOW},
        'b-rev': {'o': 1, 'stroke': YELLOW},
        't-rev1': {'o': 1, 'fill': YELLOW}, 't-rev2': {'o': 1},
    })

    # Step 4: Retain
    sc.change(bi(
        f'Step 4 saves the new job with its real time, {obs_E} minutes, not the guess. The memory grows from {n_old} to {n_new} cases.',
        f'第四步把新任务连同它的实际用时 {obs_E} 分钟存起来，而不是估计值。案例库从 {n_old} 条增加到 {n_new} 条。',
    ), {
        'e-u2v': {'stroke': PURPLE},
        'b-rev': {'stroke': PURPLE}, 't-rev1': {'fill': PURPLE},
        'e-v2t': {'o': 1, 'stroke': YELLOW},
        'b-ret': {'o': 1, 'stroke': YELLOW},
        't-ret1': {'o': 1, 'fill': YELLOW}, 't-ret2': {'o': 1},
    })

    # Step 5: Takeaway
    sc.change(bi(
        'Finding a similar case is only the first step. The program also adapts it, checks the result, and keeps the real outcome.',
        '找到相似的旧例子只是第一步。还要改造它、核对结果，并把真实结果留下来。',
    ), {
        'e-v2t': {'stroke': TEAL},
        'b-ret': {'stroke': TEAL}, 't-ret1': {'fill': TEAL},
        'b-cC': {'o': 0.8}, 't-cC1': {'o': 0.8}, 't-cC2': {'o': 0.8},
    })

    return sc


dims = {'cbr-four-stage-cycle': scene_cbr_four_stage_cycle().write(OUT, 'cbr-four-stage-cycle')}
print(json.dumps(dims))
