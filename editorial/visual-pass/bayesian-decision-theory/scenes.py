import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('bayesian-decision-theory')
F = ns['F']
posterior = ns['posterior']
decision = ns['decision']
perfect_information_value = ns['perfect_information_value']

prior = [F(9, 10), F(1, 10)]
lik = [F(2, 5), F(9, 10)]
post, ev = posterior(prior, lik)
p_def = post[1]                                         # 1/5
p_norm = post[0]                                        # 4/5

direct = [[0, 10], [1, 0]]
insp_cost = F(1, 2)
losses = direct + [[insp_cost, insp_cost]]
risks, best = decision(post, losses)                    # [2, 4/5, 1/2]
gross_val, net_val = perfect_information_value(post, direct, insp_cost)  # 4/5, 3/10

p_tie_direct = F(direct[1][0] - direct[0][0], (direct[0][1] - direct[0][0]) + (direct[1][0] - direct[1][1]))
r_tie_direct = decision([1 - p_tie_direct, p_tie_direct], direct)[0][0]
assert r_tie_direct == decision([1 - p_tie_direct, p_tie_direct], direct)[0][1]
p_t1 = F(insp_cost - direct[0][0], direct[0][1] - direct[0][0])
assert decision([1 - p_t1, p_t1], losses)[0][0] == decision([1 - p_t1, p_t1], losses)[0][2]
p_t2 = F(direct[1][0] - insp_cost, direct[1][0] - direct[1][1])
assert decision([1 - p_t2, p_t2], losses)[0][1] == decision([1 - p_t2, p_t2], losses)[0][2]
zo_losses = [[0, 1], [1, 0]]
p_zo = F(zo_losses[1][0] - zo_losses[0][0], (zo_losses[0][1] - zo_losses[0][0]) + (zo_losses[1][0] - zo_losses[1][1]))
assert decision([1 - p_zo, p_zo], zo_losses)[0][0] == decision([1 - p_zo, p_zo], zo_losses)[0][1]

OUT = R / 'public' / 'anim' / 'bayesian-decision-theory'
dims = {}


def scene_posterior_risk_and_thresholds():
    sc = Scene(bi('Why the most likely state need not win',
                  '为什么最可能的状态不直接决定行动'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=140,
              xlim=(0.0, 0.72), ylim=(0.0, 1.32),
              xticks=[0.0, 0.2, 0.4, 0.6], yticks=[0.0, 0.5, 1.0],
              xlabel=bi('defect chance p', '包裹有缺陷的概率 p'),
              ylabel=bi('expected cost', '期望损失'), shown=False)

    # Ship line: 10p clipped at y=1.30 (p=0.13)
    sc.line('l-ship', ax.X(0), ax.Y(0), ax.X(0.13), ax.Y(1.30), color=RED, sw=2.1, o=0)
    sc.text('t-ship', ax.X(0.14), ax.Y(1.13), bi('Ship 10p', '发货 10p'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    # Block line: 1 - p
    sc.line('l-blk', ax.X(0), ax.Y(1.0), ax.X(0.72), ax.Y(0.28), color=BLUE, sw=2.1, o=0)
    sc.text('t-blk', ax.X(0.36), ax.Y(0.84), bi('Block 1−p', '拦截 1−p'),
            size=13, color=BLUE, weight=700, anchor='middle', o=0)

    # Inspect line: 1/2
    y_ins = ax.Y(float(insp_cost))
    sc.line('l-ins', ax.X(0), y_ins, ax.X(0.72), y_ins, color=TEAL, sw=2.1, o=0)
    sc.text('t-ins', ax.X(0.70), y_ins - 8, bi(f'Inspect {insp_cost}', f'检查 {insp_cost}'),
            size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Direct tie dot at (1/11, 10/11)
    sc.circle('d-dir', ax.X(float(p_tie_direct)), ax.Y(float(r_tie_direct)), r=3.8, fill=PURPLE, stroke=PURPLE, o=0)
    sc.text('t-dir', ax.X(0.13), ax.Y(0.95), f'{p_tie_direct}', size=13, color=PURPLE, weight=700, anchor='start', o=0)

    # Inspection boundary dots at 1/20 and 1/2
    sc.circle('d-t1', ax.X(float(p_t1)), y_ins, r=3.8, fill=YELLOW, stroke=YELLOW, o=0)
    sc.circle('d-t2', ax.X(float(p_t2)), y_ins, r=3.8, fill=YELLOW, stroke=YELLOW, o=0)
    sc.text('t-t1', ax.X(float(p_t1)) + 4, y_ins + 18, f'{p_t1}', size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.text('t-t2', ax.X(float(p_t2)), y_ins + 18, f'{p_t2}', size=13, color=YELLOW, weight=700, anchor='middle', o=0)

    # Posterior vertical marker at p = 1/5
    xp = ax.X(float(p_def))
    sc.line('p-v', xp, ax.Y(0), xp, ax.Y(float(risks[1])), color=GREY, sw=1.3, dash='3 3', o=0)
    sc.circle('p-blk', xp, ax.Y(float(risks[1])), r=3.8, fill=BLUE, stroke=BLUE, o=0)
    sc.circle('p-ins', xp, y_ins, r=4.2, fill=TEAL, stroke=TEAL, o=0)
    sc.text('p-lbl', xp + 4, ax.Y(0.14), f'p={p_def}', size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.text('p-ship', xp, ax.Y(1.30), f'↑ {risks[0]}', size=13, color=RED, weight=700, anchor='start', o=0)

    sc.rect('bar', 10, 246, 380, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'Best: ship < {p_t1}, inspect {p_t1}–{p_t2}, block > {p_t2}',
               f'损失最小：<{p_t1} 发货，{p_t1} 至 {p_t2} 检查，>{p_t2} 拦截'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Direct risks 10p vs 1-p, tie at 1/11, plus posterior p=1/5
    s1 = ax.show(1)
    s1.update({'l-ship': {'o': 1, 'stroke': YELLOW}, 't-ship': {'o': 1},
               'l-blk': {'o': 1, 'stroke': YELLOW}, 't-blk': {'o': 1},
               'd-dir': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 't-dir': {'o': 1, 'fill': YELLOW},
               'p-v': {'o': 1}, 'p-blk': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'p-lbl': {'o': 1}, 'p-ship': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this hypothetical case, p is the chance a parcel is defective. Expected cost: ship 10p, block 1−p (tie at {p_tie_direct}). At {p_def}, blocking wins.',
                 f'在这个假设性例子里，p 是包裹有缺陷的概率。期望损失：发货 10p，拦截 1−p（在 {p_tie_direct} 打平）。p = {p_def} 时拦截更省。'), s1)

    # Step 2: Add idealized perfect inspection at cost 1/2
    sc.change(bi(f'Add an idealized perfect inspection costing {insp_cost}: its flat cost {insp_cost} undercuts both shipping and blocking at p = {p_def}.',
                 f'再加入成本固定为 {insp_cost} 的理想完美检查：在 p = {p_def} 处，它的损失 {insp_cost} 比直接发货和拦截都低。'), {
        'l-ship': {'stroke': RED}, 'l-blk': {'stroke': BLUE},
        'p-blk': {'fill': BLUE, 'stroke': BLUE}, 'p-ship': {'fill': RED},
        'd-dir': {'fill': PURPLE, 'stroke': PURPLE}, 't-dir': {'fill': PURPLE},
        'l-ins': {'o': 1, 'stroke': YELLOW}, 't-ins': {'o': 1, 'fill': YELLOW},
        'p-ins': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
    })

    # Step 3: Exact boundary ties at 1/20 and 1/2
    sc.change(bi(f'Neighboring choices tie at p = {p_t1} (ship or inspect) and p = {p_t2} (inspect or block); breaking exact ties is an extra rule.',
                 f'相邻行动在 p = {p_t1}（发货或检查）和 p = {p_t2}（检查或拦截）处刚好打平；平局怎么选属于额外规定。'), {
        'l-ins': {'stroke': TEAL}, 't-ins': {'fill': TEAL},
        'p-ins': {'fill': TEAL, 'stroke': TEAL},
        'd-t1': {'o': 1, 'fill': YELLOW}, 'd-t2': {'o': 1, 'fill': YELLOW},
        't-t1': {'o': 1, 'fill': YELLOW}, 't-t2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'Even though "normal" has {p_norm} probability, mistake costs pick inspection—whereas equal mistake costs would switch at {p_zo}.',
                 f'虽然包裹“正常”的概率高达 {p_norm}，计入代价后仍该选检查；若各种错误代价相同，分界点才会落在 {p_zo}。'), {
        'd-t1': {'fill': TEAL, 'stroke': TEAL}, 'd-t2': {'fill': TEAL, 'stroke': TEAL},
        't-t1': {'fill': GREY}, 't-t2': {'fill': GREY},
        'p-ins': {'fill': YELLOW, 'stroke': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_perfect_information_value():
    sc = Scene(bi('What knowing the truth is worth before cost',
                  '在付检测费之前，查明真相值多少'), h=308)

    ax = Axes(sc, 'ax', x=48, y=52, w=332, h=124,
              xlim=(-0.6, 3.6), ylim=(0.0, 2.35),
              xticks=[], yticks=[0.0, 0.5, 1.0, 1.5, 2.0],
              xlabel='',
              ylabel=bi('expected cost', '期望损失'), shown=False)
    sc.text('xl-t', 214, ax.Y(0) + 36, bi('action or saving', '行动损失与净节省'), size=13, color=GREY, o=0)

    items = [
        (bi('Ship', '发货'), float(risks[0]), str(risks[0]), RED),
        (bi('Block', '拦截'), float(risks[1]), str(risks[1]), BLUE),
        (bi('Inspect', '检查'), float(risks[2]), str(risks[2]), TEAL),
        (bi('Net gain', '净节省'), float(net_val), str(net_val), PURPLE),
    ]

    for i, (lbl, val, txt, col) in enumerate(items):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        sc.rect(f'b-{i}', cx - 18, yv, 36, ax.Y(0) - yv,
                fill=col, fill_opacity=0.70, stroke=col, sw=1.3, rx=2, o=0)
        if i == 2:
            sc.text(f'bl-{i}', cx, yv + 18, txt, size=13, color=WHITE, weight=700, o=0)
        else:
            sc.text(f'bl-{i}', cx, yv - 6, txt, size=13, color=col, weight=700, o=0)

    # Dashed line at best direct risk = 4/5 = gross value
    y_g = ax.Y(float(gross_val))
    sc.line('g-line', ax.X(0.55), y_g, ax.X(3.5), y_g, color=YELLOW, sw=1.4, dash='4 3', o=0)
    sc.text('g-lbl', ax.X(2.35), y_g - 8,
            bi(f'saving before fee = {gross_val}', f'扣费前节省 = {gross_val}'),
            size=13, color=YELLOW, weight=700, o=0)

    sc.rect('bar', 12, 234, 376, 54, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 256,
            bi(f'Saving {gross_val} − fee {insp_cost} = net gain {net_val}',
               f'扣费前节省 {gross_val} − 检测费 {insp_cost} = 净节省 {net_val}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 277,
            bi('Free information never hurts here; overpriced tests lose',
               '在所述假设下免费信息不会添乱，但检测太贵会倒贴'),
            size=13, color=GREY, o=0)

    # Step 1: Direct risks Ship=2, Block=4/5
    s1 = ax.show(1)
    s1['xl-t'] = {'o': 1}
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'b-0': {'o': 1, 'stroke': YELLOW}, 'bl-0': {'o': 1, 'fill': YELLOW},
               'b-1': {'o': 1, 'stroke': YELLOW}, 'bl-1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'After the warning flag leaves defect chance p = {p_def}, acting immediately has expected cost {risks[0]} for shipping or {risks[1]} for blocking.',
                 f'警报出现后缺陷概率为 p = {p_def}；若直接行动，发货期望损失为 {risks[0]}，拦截为 {risks[1]}。'), s1)

    # Step 2: Gross value of perfect information = 4/5
    sc.change(bi(f'Learning the true state removes all mistake cost (down from {gross_val} to 0), so perfect knowledge is worth {gross_val} before paying any fee.',
                 f'若能直接查明真假，后续错误损失就从最佳直接行动的 {gross_val} 降为 0，因此扣费前的价值是 {gross_val}。'), {
        'b-0': {'stroke': RED}, 'bl-0': {'fill': RED},
        'b-1': {'stroke': BLUE}, 'bl-1': {'fill': BLUE},
        'g-line': {'o': 1, 'stroke': YELLOW}, 'g-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Inspection cost 1/2 -> net benefit 3/10
    sc.change(bi(f'Paying the {insp_cost} inspection fee lowers total cost to {risks[2]}, leaving a net gain of {net_val} compared with blocking at {gross_val}.',
                 f'付掉 {insp_cost} 的检查费后总损失降为 {risks[2]}，相比损失 {gross_val} 的直接拦截净省下 {net_val}。'), {
        'g-line': {'stroke': TEAL}, 'g-lbl': {'fill': TEAL},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'bl-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Scope & cost caveat
    sc.change(bi('With consistent probabilities and fixed costs, free information never hurts; an overpriced test loses money. Only perfect tests shown.',
                 '在概率自洽且损失表固定时，免费信息不会让结果变差；但检测太贵就会倒贴。这里只演示了完美检查。'), {
        'b-2': {'stroke': TEAL}, 'bl-2': {'fill': WHITE},
        'b-3': {'stroke': PURPLE}, 'bl-3': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': GREY}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('posterior-risk-and-thresholds', scene_posterior_risk_and_thresholds),
                 ('perfect-information-value', scene_perfect_information_value)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
