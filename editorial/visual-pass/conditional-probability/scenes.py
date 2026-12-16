import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('conditional-probability')
counts = ns['counts']
conditional = ns['conditional']
fault = ns['fault']
alarm = ns['alarm']

n_fa = counts[(True, True)]     # 18
n_fn = counts[(True, False)]    # 2
n_ha = counts[(False, True)]    # 8
n_hn = counts[(False, False)]   # 72
tot_f = n_fa + n_fn             # 20
tot_h = n_ha + n_hn             # 80
tot_a = n_fa + n_ha             # 26
tot = tot_f + tot_h             # 100

p_f_a = conditional(fault, alarm)  # 9/13
p_a_f = conditional(alarm, fault)  # 9/10
share_f = tot_f / tot              # 0.2
share_h = tot_h / tot              # 0.8
rate_f = float(p_a_f)              # 0.9
rate_h = n_ha / tot_h              # 0.1
contrib_f = share_f * rate_f       # 0.18
contrib_h = share_h * rate_h       # 0.08
p_alarm = contrib_f + contrib_h    # 0.26
naive_avg = (rate_f + rate_h) / 2  # 0.50

OUT = R / 'public' / 'anim' / 'conditional-probability'
dims = {}


def scene_same_numerator_two_denominators():
    sc = Scene(bi(f'Same numerator {n_fa}, two different groups', f'同样的分子 {n_fa}，两种不同的分母群体'), h=308)

    # 2x2 table on the left
    gx, gy = 76, 80
    cw, ch = 72, 54

    sc.text('ch-a', gx + cw / 2, gy - 10, bi('Alarm', '报警'), size=13, color=GREY, weight=700, o=0)
    sc.text('ch-n', gx + cw * 1.5, gy - 10, bi('Quiet', '不报警'), size=13, color=GREY, weight=700, o=0)
    sc.text('rh-f', gx - 8, gy + ch / 2 + 5, bi('Faulty', '故障'), size=13, color=GREY, weight=700, anchor='end', o=0)
    sc.text('rh-h', gx - 8, gy + ch * 1.5 + 5, bi('Healthy', '正常'), size=13, color=GREY, weight=700, anchor='end', o=0)

    sc.rect('c-fa', gx, gy, cw, ch, fill='#172136', stroke=BLUE, sw=1.4, rx=4, o=0)
    sc.text('t-fa', gx + cw / 2, gy + 32, str(n_fa), size=16, color=WHITE, weight=700, o=0)

    sc.rect('c-fn', gx + cw, gy, cw, ch, fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.text('t-fn', gx + cw * 1.5, gy + 32, str(n_fn), size=16, color=WHITE, weight=700, o=0)

    sc.rect('c-ha', gx, gy + ch, cw, ch, fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.text('t-ha', gx + cw / 2, gy + ch + 32, str(n_ha), size=16, color=WHITE, weight=700, o=0)

    sc.rect('c-hn', gx + cw, gy + ch, cw, ch, fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.text('t-hn', gx + cw * 1.5, gy + ch + 32, str(n_hn), size=16, color=GREY, weight=700, o=0)

    # Highlight frames for Alarm column (26) and Faulty row (20)
    sc.rect('hl-col', gx - 3, gy - 3, cw + 6, ch * 2 + 6, fill='none', stroke=YELLOW, sw=2.4, rx=6, o=0)
    sc.rect('hl-row', gx - 3, gy - 3, cw * 2 + 6, ch + 6, fill='none', stroke=TEAL, sw=2.4, rx=6, o=0)

    sc.text('sum-col', gx + cw / 2, gy + ch * 2 + 20, f'Σ = {tot_a}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('sum-row', gx + cw * 2 + 6, gy + ch / 2 + 5, f'{tot_f}', size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Right readout cards
    sc.rect('r1', 246, 72, 138, 62, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('r1a', 315, 95, bi('P(fault | alarm)', 'P(故障 | 报警)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1b', 315, 119, f'{n_fa}/{tot_a} = {p_f_a}', size=14, color=YELLOW, weight=700, o=0)

    sc.rect('r2', 246, 148, 138, 62, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('r2a', 315, 171, bi('P(alarm | fault)', 'P(报警 | 故障)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r2b', 315, 195, f'{n_fa}/{tot_f} = {p_a_f}', size=14, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 248, 370, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 201, 248 + 19 + 5,
            bi(f'The condition picks the denominator: {tot_a} vs {tot_f}',
               f'给定条件决定分母群体：{tot_a} 台与 {tot_f} 台'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Full 100-machine table
    sc.change(bi(f'In an invented table of machines: {n_fa} are faulty and alarm, {n_fn} faulty and quiet, {n_ha} healthy false alarms, and {n_hn} healthy and quiet.',
                 f'在一百台虚构设备中：{n_fa} 台故障且报警，{n_fn} 台故障却静默，{n_ha} 台正常却误报，其余 {n_hn} 台正常且静默。'), {
        'ch-a': {'o': 1}, 'ch-n': {'o': 1}, 'rh-f': {'o': 1}, 'rh-h': {'o': 1},
        'c-fa': {'o': 1, 'stroke': YELLOW}, 't-fa': {'o': 1, 'fill': YELLOW},
        'c-fn': {'o': 1}, 't-fn': {'o': 1},
        'c-ha': {'o': 1}, 't-ha': {'o': 1}, 'c-hn': {'o': 1}, 't-hn': {'o': 1},
    })

    # Step 2: Condition on Alarm -> 18 / 26 = 9/13
    sc.change(bi(f'Once an alarm sounds, count only inside the {tot_a} alarming machines: P(fault | alarm) = {n_fa}/{tot_a} = {p_f_a}.',
                 f'得知设备报警后，只需在左侧 {tot_a} 台报警设备里计数：P(故障 | 报警) = {n_fa}/{tot_a} = {p_f_a}。'), {
        'c-fa': {'stroke': BLUE}, 't-fa': {'fill': WHITE},
        'hl-col': {'o': 1, 'stroke': YELLOW}, 'sum-col': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'stroke': YELLOW}, 'r1a': {'o': 1}, 'r1b': {'o': 1, 'fill': YELLOW},
        'c-fn': {'o': 0.35}, 't-fn': {'o': 0.35}, 'c-hn': {'o': 0.35}, 't-hn': {'o': 0.35},
    })

    # Step 3: Condition on Faulty -> 18 / 20 = 9/10
    sc.change(bi(f'Knowing a machine is faulty instead restricts to the {tot_f} faulty machines: P(alarm | fault) = {n_fa}/{tot_f} = {p_a_f}.',
                 f'若改为已知设备故障，则只在上方 {tot_f} 台故障设备里计数：P(报警 | 故障) = {n_fa}/{tot_f} = {p_a_f}。'), {
        'hl-col': {'o': 0.3, 'stroke': BLUE}, 'sum-col': {'fill': BLUE},
        'r1': {'stroke': BLUE}, 'r1b': {'fill': BLUE},
        'c-fn': {'o': 1}, 't-fn': {'o': 1}, 'c-ha': {'o': 0.35}, 't-ha': {'o': 0.35},
        'hl-row': {'o': 1, 'stroke': YELLOW}, 'sum-row': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'stroke': YELLOW}, 'r2a': {'o': 1}, 'r2b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'Swapping the condition changes the question: both share numerator {n_fa}, but divide by different reference groups ({tot_a} vs {tot_f}).',
                 f'交换条件与结果就换了问题：两者虽共享分子 {n_fa}，却除以完全不同的参考群体（{tot_a} 台与 {tot_f} 台）。'), {
        'hl-row': {'stroke': TEAL}, 'sum-row': {'fill': TEAL},
        'r2': {'stroke': TEAL}, 'r2b': {'fill': TEAL},
        'c-ha': {'o': 1}, 't-ha': {'o': 1}, 'c-hn': {'o': 1}, 't-hn': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_weighted_alarm_rate():
    sc = Scene(bi('Total alarm rate weights groups by size', '总报警率按各群体的规模加权'), h=308)

    # Row 1: Faulty group contribution
    sc.rect('f1', 18, 54, 104, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('f1a', 70, 72, bi('Faulty share', '故障占比'), size=13, color=GREY, o=0)
    sc.text('f1b', 70, 92, f'{tot_f}/{tot} = {share_f:.1f}', size=13, color=WHITE, weight=700, o=0)

    sc.text('fm1', 132, 84, '×', size=15, color=WHITE, weight=700, o=0)
    sc.rect('f2', 142, 54, 108, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('f2a', 196, 72, bi('P(alarm|fault)', 'P(报警|故障)'), size=13, color=GREY, o=0)
    sc.text('f2b', 196, 92, f'{n_fa}/{tot_f} = {rate_f:.1f}', size=13, color=YELLOW, weight=700, o=0)

    sc.text('fm2', 260, 84, '=', size=15, color=WHITE, weight=700, o=0)
    sc.rect('f3', 270, 54, 112, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('f3a', 326, 72, bi('Contribution', '加权贡献'), size=13, color=GREY, o=0)
    sc.text('f3b', 326, 92, f'{contrib_f:.2f} ({n_fa}/{tot})', size=13, color=TEAL, weight=700, o=0)

    # Row 2: Healthy group contribution
    sc.rect('h1', 18, 116, 104, 48, fill='#172136', stroke=PURPLE, sw=1.3, rx=6, o=0)
    sc.text('h1a', 70, 134, bi('Healthy share', '正常占比'), size=13, color=GREY, o=0)
    sc.text('h1b', 70, 154, f'{tot_h}/{tot} = {share_h:.1f}', size=13, color=WHITE, weight=700, o=0)

    sc.text('hm1', 132, 146, '×', size=15, color=WHITE, weight=700, o=0)
    sc.rect('h2', 142, 116, 108, 48, fill='#172136', stroke=PURPLE, sw=1.3, rx=6, o=0)
    sc.text('h2a', 196, 134, bi('P(alarm|healthy)', 'P(报警|正常)'), size=13, color=GREY, o=0)
    sc.text('h2b', 196, 154, f'{n_ha}/{tot_h} = {rate_h:.1f}', size=13, color=YELLOW, weight=700, o=0)

    sc.text('hm2', 260, 146, '=', size=15, color=WHITE, weight=700, o=0)
    sc.rect('h3', 270, 116, 112, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('h3a', 326, 134, bi('Contribution', '加权贡献'), size=13, color=GREY, o=0)
    sc.text('h3b', 326, 154, f'{contrib_h:.2f} ({n_ha}/{tot})', size=13, color=TEAL, weight=700, o=0)

    # Row 3: Weighted sum vs naive average
    sc.rect('s-ok', 18, 180, 178, 48, fill='#172136', stroke=TEAL, sw=1.4, rx=7, o=0)
    sc.text('s-oka', 107, 198, bi('Weighted P(alarm)', '加权总报警率'), size=13, color=GREY, o=0)
    sc.text('s-okb', 107, 218, f'{contrib_f:.2f} + {contrib_h:.2f} = {p_alarm:.2f}', size=13, color=TEAL, weight=700, o=0)

    sc.rect('s-no', 204, 180, 178, 48, fill='#172136', stroke=RED, sw=1.4, rx=7, o=0)
    sc.text('s-noa', 293, 198, bi('Unweighted (wrong)', '直接平均（错误）'), size=13, color=GREY, o=0)
    sc.text('s-nob', 293, 218, f'({rate_f:.1f} + {rate_h:.1f})/2 = {naive_avg:.2f}', size=13, color=RED, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 12, 246, 376, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 20 + 5,
            bi('Weight rates by group size; keep denominators visible',
               '合并分组概率须按组规模加权，并保留原始分母'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Faulty group contribution
    sc.change(bi(f'Faulty machines are {tot_f}/{tot} = {share_f:.1f} of this invented fleet and alarm at rate {rate_f:.1f}, adding {contrib_f:.2f} to overall alarm chance.',
                 f'在这批虚构设备中，故障机占 {tot_f}/{tot} = {share_f:.1f} 且报警率为 {rate_f:.1f}，贡献了 {contrib_f:.2f} 的总报警率。'), {
        'f1': {'o': 1, 'stroke': YELLOW}, 'f1a': {'o': 1}, 'f1b': {'o': 1},
        'fm1': {'o': 1}, 'f2': {'o': 1, 'stroke': YELLOW}, 'f2a': {'o': 1}, 'f2b': {'o': 1},
        'fm2': {'o': 1}, 'f3': {'o': 1, 'stroke': YELLOW}, 'f3a': {'o': 1}, 'f3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Healthy group contribution
    sc.change(bi(f'Healthy machines make up {tot_h}/{tot} = {share_h:.1f} and false-alarm at rate {rate_h:.1f}, adding the remaining {contrib_h:.2f}.',
                 f'正常机占总数的 {tot_h}/{tot} = {share_h:.1f}，误报率为 {rate_h:.1f}，贡献了其余 {contrib_h:.2f} 的总报警率。'), {
        'f1': {'stroke': BLUE}, 'f2': {'stroke': BLUE}, 'f2b': {'fill': WHITE},
        'f3': {'stroke': TEAL}, 'f3b': {'fill': TEAL},
        'h1': {'o': 1, 'stroke': YELLOW}, 'h1a': {'o': 1}, 'h1b': {'o': 1},
        'hm1': {'o': 1}, 'h2': {'o': 1, 'stroke': YELLOW}, 'h2a': {'o': 1}, 'h2b': {'o': 1},
        'hm2': {'o': 1}, 'h3': {'o': 1, 'stroke': YELLOW}, 'h3a': {'o': 1}, 'h3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Total probability vs naive average
    sc.change(bi(f'Adding both weighted parts gives overall alarm chance {p_alarm:.2f}, whereas averaging {rate_f:.1f} and {rate_h:.1f} unweighted wrongly gives {naive_avg:.2f}.',
                 f'两项按占比相加得总报警率 {p_alarm:.2f}；若忽略人数悬殊直接把 {rate_f:.1f} 与 {rate_h:.1f} 平均，会误得 {naive_avg:.2f}。'), {
        'h1': {'stroke': PURPLE}, 'h2': {'stroke': PURPLE}, 'h2b': {'fill': WHITE},
        'h3': {'stroke': TEAL}, 'h3b': {'fill': TEAL},
        's-ok': {'o': 1, 'stroke': YELLOW}, 's-oka': {'o': 1}, 's-okb': {'o': 1, 'fill': YELLOW},
        's-no': {'o': 1}, 's-noa': {'o': 1}, 's-nob': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('Total probability weights each group’s rate by its share of the whole; keeping denominators visible exposes tiny-group traps.',
                 '全概率公式按各组占比对组内概率加权；保留分母人数还能一眼看出小样本组或统计口径变化。'), {
        's-ok': {'stroke': TEAL}, 's-okb': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('same-numerator-two-denominators', scene_same_numerator_two_denominators),
                 ('weighted-alarm-rate', scene_weighted_alarm_rate)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
