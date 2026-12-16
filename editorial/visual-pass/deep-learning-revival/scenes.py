import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

c_direct = 4
c_pre = 6
c_fine = 4
c_tot_b = c_pre + c_fine   # 10
c_gap = c_tot_b - c_direct # 6

t0, t2, t4, t6, t8, t10 = 0, 2, 4, 6, 8, 10
assert (c_tot_b, c_gap) == (10, 6)

OUT = R / 'public' / 'anim' / 'deep-learning-revival'
dims = {}


def scene_compute_budget_attribution():
    sc = Scene(bi('Counting every stage in a training budget',
                  '比较深层训练配方要算全阶段预算'), h=284)

    x0, xw, cmax = 114.0, 250.0, 10.0

    def X(u):
        return x0 + (u / cmax) * xw

    def W_u(u):
        return (u / cmax) * xw

    # Compute ruler (0 to 10 compute units)
    sc.line('ax-x', x0, 186, x0 + xw, 186, color=GREY, sw=1.5, o=0)
    for tv in (t0, t2, t4, t6, t8, t10):
        tx = X(tv)
        sc.line(f'tk-{tv}', tx, 186, tx, 192, color=GREY, sw=1.4, o=0)
        sc.text(f'tl-{tv}', tx, 208, f'{tv}', size=13, color=GREY, o=0)
    sc.text('ax-lbl', 56, 208, bi('Compute', '计算单位'), size=13, color=GREY, o=0)

    # Row 1 (y=50): Pipeline A (direct training = 4 units, plus dashed matched extension to 10)
    sc.text('a-lbl', 104, 66, bi('Pipeline A', '流程 A'),
            size=13, color=GREY, anchor='end', weight=700, o=0)
    sc.rect('a-bar', X(0), 48, W_u(c_direct), 26, fill=BLUE, rx=4, o=0)
    sc.text('a-txt', X(c_direct / 2), 66, bi(f'Direct: {c_direct}', f'直接：{c_direct}'),
            size=13, color=BG, weight=700, o=0)
    sc.rect('a-ext', X(c_direct) + 2, 48, W_u(c_gap) - 2, 26,
            fill='none', stroke=YELLOW, sw=1.6, dash='4 3', rx=4, o=0)
    sc.text('a-extt', X(c_direct + c_gap / 2), 66,
            bi(f'+{c_gap} to match?', f'补 {c_gap} 拉齐？'),
            size=13, color=YELLOW, weight=700, o=0)

    # Row 2 (y=118): Pipeline B (pretraining 6 + fine-tuning 4 = 10 units)
    sc.text('b-lbl', 104, 134, bi('Pipeline B', '流程 B'),
            size=13, color=GREY, anchor='end', weight=700, o=0)
    sc.rect('b-pre', X(0), 116, W_u(c_pre), 26, fill=PURPLE, rx=4, o=0)
    sc.text('b-pret', X(c_pre / 2), 134, bi(f'Pretrain: {c_pre}', f'预训练：{c_pre}'),
            size=13, color=BG, weight=700, o=0)

    # Fine-tune bar starts at X(0) in Step 2 (hiding pretraining), then slides right to X(6) in Step 3!
    sc.rect('b-fine', X(0), 116, W_u(c_fine), 26, fill=TEAL, rx=4, o=0)
    sc.text('b-finet', X(c_fine / 2), 134, bi(f'Fine: {c_fine}', f'微调：{c_fine}'),
            size=13, color=BG, weight=700, o=0)

    # Vertical equal-budget line at 10 units
    sc.line('eq-ln', X(c_tot_b), 36, X(c_tot_b), 186, color=YELLOW, sw=1.6, dash='3 3', o=0)
    sc.text('eq-lbl', X(c_tot_b) - 4, 28,
            bi(f'Total = {c_tot_b}', f'总预算 = {c_tot_b}'),
            size=13, color=YELLOW, anchor='end', weight=700, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 232, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 255,
            bi('Count every training stage, budget and data split',
               '评估训练方法必须计入全部阶段、总预算与数据范围'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Made-up comparison, Pipeline A spends 4 units directly
    s1 = {'ax-x': {'o': 1}, 'ax-lbl': {'o': 1},
          'a-lbl': {'o': 1, 'fill': YELLOW},
          'a-bar': {'o': 1, 'fill': YELLOW},
          'a-txt': {'o': 1}}
    for tv in (t0, t2, t4, t6, t8, t10):
        s1[f'tk-{tv}'] = {'o': 1}
        s1[f'tl-{tv}'] = {'o': 1}
    sc.change(bi(f'In this invented example, Pipeline A trains a deep network straight away, using {c_direct} units of computing.',
                 f'在这个虚构例子里，流程 A 直接训练一个深层网络，用了 {c_direct} 个计算单位。'), s1)

    # Step 2: Showing only B's 4-unit fine-tuning hides pretraining
    sc.change(bi(f'Pipeline B ends with a stage of extra training called fine-tuning, {c_fine} units. Seen alone, B looks as cheap as A.',
                 f'流程 B 的最后一步叫微调，也就是再训练一轮，用了 {c_fine} 个单位。单看这一步，B 和 A 一样省。'), {
        'a-lbl': {'fill': GREY}, 'a-bar': {'fill': BLUE},
        'b-lbl': {'o': 1, 'fill': YELLOW},
        'b-fine': {'o': 1, 'fill': YELLOW},
        'b-finet': {'o': 1},
    })

    # Step 3: Slide fine-tuning right by 6 units -> reveal 6-unit pretraining -> total 10 units!
    sc.change(bi(f'But B first spent {c_pre} units on pretraining, a warm-up stage. B’s real total is {c_tot_b} units, more than twice A’s {c_direct}.',
                 f'但 B 先花了 {c_pre} 个单位做预训练（热身阶段）。B 实际总共用了 {c_tot_b} 个单位，是 A（{c_direct}）的两倍多。'), {
        'b-pre': {'o': 1, 'fill': YELLOW}, 'b-pret': {'o': 1},
        'b-fine': {'x': X(c_pre), 'fill': TEAL},
        'b-finet': {'x': X(c_pre + c_fine / 2)},
        'eq-ln': {'o': 1, 'stroke': YELLOW},
        'eq-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Fair comparison requires matching total budget (10 units) and controlling data access
    sc.change(bi(f'If B then scores better, only B’s whole {c_tot_b}-unit process did better. We have not shown that pretraining helps at equal cost.',
                 f'如果 B 的成绩更好，只能说明 B 的整个 {c_tot_b} 单位流程更好，不能说明在同样成本下预训练有帮助。'), {
        'b-lbl': {'fill': GREY}, 'b-pre': {'fill': PURPLE},
        'eq-ln': {'stroke': GREY}, 'eq-lbl': {'fill': GREY},
        'a-lbl': {'fill': YELLOW},
        'a-ext': {'o': 1, 'stroke': YELLOW},
        'a-extt': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this invented example, a fair comparison counts every stage of training, not just the last one.',
                 '在这个虚构例子里，公平的比较要把训练的每个阶段都算进去，而不只是最后一步。'), {
        'a-lbl': {'fill': GREY}, 'a-ext': {'stroke': BLUE}, 'a-extt': {'fill': BLUE},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['compute-budget-attribution'] = scene_compute_budget_attribution().write(OUT, 'compute-budget-attribution')
print(json.dumps(dims))
