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
    sc = Scene(bi('Posterior risk vs defect probability p',
                  '后验期望损失与缺陷概率 p 的决策阈值'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=140,
              xlim=(0.0, 0.72), ylim=(0.0, 1.32),
              xticks=[0.0, 0.2, 0.4, 0.6], yticks=[0.0, 0.5, 1.0],
              xlabel=bi('defect probability p', '缺陷概率 p'),
              ylabel=bi('risk', '风险'), shown=False)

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

    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'Optimal: ship < {p_t1}, inspect [{p_t1}, {p_t2}], block > {p_t2}',
               f'最优：<{p_t1} 发货，[{p_t1},{p_t2}] 检查，>{p_t2} 拦截'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Direct risks 10p vs 1-p, tie at 1/11, plus posterior p=1/5
    s1 = ax.show(1)
    s1.update({'l-ship': {'o': 1, 'stroke': YELLOW}, 't-ship': {'o': 1},
               'l-blk': {'o': 1, 'stroke': YELLOW}, 't-blk': {'o': 1},
               'd-dir': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 't-dir': {'o': 1, 'fill': YELLOW},
               'p-v': {'o': 1}, 'p-blk': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'p-lbl': {'o': 1}, 'p-ship': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Direct risks 10p (ship) and 1−p (block) tie at p = {p_tie_direct}; at flagged posterior p = {p_def}, blocking ({risks[1]}) beats shipping ({risks[0]}).',
                 f'直接行动风险 10p（发货）与 1−p（拦截）在 p = {p_tie_direct} 打平；警报后验 p = {p_def} 时拦截（{risks[1]}）优于发货（{risks[0]}）。'), s1)

    # Step 2: Add idealized perfect inspection at cost 1/2
    sc.change(bi(f'Adding idealized perfect inspection at cost {insp_cost} gives constant risk {insp_cost}, beating both direct actions at p = {p_def}.',
                 f'加入成本 {insp_cost} 的理想完美检查后，风险恒为 {insp_cost}，在 p = {p_def} 处优于两种直接行动。'), {
        'l-ship': {'stroke': RED}, 'l-blk': {'stroke': BLUE},
        'p-blk': {'fill': BLUE, 'stroke': BLUE}, 'p-ship': {'fill': RED},
        'd-dir': {'fill': PURPLE, 'stroke': PURPLE}, 't-dir': {'fill': PURPLE},
        'l-ins': {'o': 1, 'stroke': YELLOW}, 't-ins': {'o': 1, 'fill': YELLOW},
        'p-ins': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
    })

    # Step 3: Exact boundary ties at 1/20 and 1/2
    sc.change(bi(f'Adjacent actions tie exactly at p = {p_t1} (ship & inspect) and p = {p_t2} (inspect & block); tie-breaking is an extra policy choice.',
                 f'相邻行动在 p = {p_t1}（发货与检查）及 p = {p_t2}（检查与拦截）精确打平；如何打破平局是额外策略选择。'), {
        'l-ins': {'stroke': TEAL}, 't-ins': {'fill': TEAL},
        'p-ins': {'fill': TEAL, 'stroke': TEAL},
        'd-t1': {'o': 1}, 'd-t2': {'o': 1}, 't-t1': {'o': 1}, 't-t2': {'o': 1},
    })

    # Step 4: Takeaway — loss table changes threshold vs 0-1 MAP rule
    sc.change(bi(f'Although normal has posterior {p_norm}, minimum risk selects inspection; a largest-posterior rule would instead use a {p_zo} threshold under zero-one loss.',
                 f'尽管正常后验高达 {p_norm}，最小后验风险仍选择检查；零一损失下的最大后验标签规则则会改用 {p_zo} 门槛。'), {
        'd-t1': {'fill': TEAL, 'stroke': TEAL}, 'd-t2': {'fill': TEAL, 'stroke': TEAL},
        't-t1': {'fill': GREY}, 't-t2': {'fill': GREY},
        'p-ins': {'fill': YELLOW, 'stroke': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_perfect_information_value():
    sc = Scene(bi(f'Perfect information value at p = {p_def}',
                  f'p = {p_def} 处的后验风险与完美信息价值'), h=308)

    ax = Axes(sc, 'ax', x=48, y=52, w=332, h=124,
              xlim=(-0.6, 3.6), ylim=(0.0, 2.35),
              xticks=[], yticks=[0.0, 0.5, 1.0, 1.5, 2.0],
              xlabel='',
              ylabel=bi('loss units', '损失单位'), shown=False)
    sc.text('xl-t', 214, ax.Y(0) + 36, bi('action or value', '行动或价值'), size=13, color=GREY, o=0)

    items = [
        (bi('Ship', '发货'), float(risks[0]), str(risks[0]), RED),
        (bi('Block', '拦截'), float(risks[1]), str(risks[1]), BLUE),
        (bi('Inspect', '检查'), float(risks[2]), str(risks[2]), TEAL),
        (bi('Net benefit', '净收益'), float(net_val), str(net_val), PURPLE),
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
    sc.text('g-lbl', ax.X(2.45), y_g - 8,
            bi(f'gross value = {gross_val}', f'毛价值 = {gross_val}'),
            size=13, color=YELLOW, weight=700, o=0)

    sc.rect('bar', 16, 234, 368, 54, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 256,
            bi(f'Gross {gross_val} − cost {insp_cost} = net benefit {net_val}',
               f'毛价值 {gross_val} − 成本 {insp_cost} = 净收益 {net_val}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 277,
            bi('Under stated assumptions gross EVSI ≥ 0; net can be < 0',
               '在所述假设下信息毛价值非负，但检测足够贵时净收益为负'),
            size=13, color=GREY, o=0)

    # Step 1: Direct risks Ship=2, Block=4/5
    s1 = ax.show(1)
    s1['xl-t'] = {'o': 1}
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'b-0': {'o': 1, 'stroke': YELLOW}, 'bl-0': {'o': 1, 'fill': YELLOW},
               'b-1': {'o': 1, 'stroke': YELLOW}, 'bl-1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'After seeing the flag (event prob {ev}, posterior p = {p_def}), direct risks are {risks[0]} (ship) and {risks[1]} (block).',
                 f'看到警报后（事件概率 {ev}，缺陷后验 {p_def}），直接行动风险为发货 {risks[0]}、拦截 {risks[1]}。'), s1)

    # Step 2: Gross value of perfect information = 4/5
    sc.change(bi(f'Revealing θ drops future direct risk to 0, so the gross value of perfect information is {gross_val} − 0 = {gross_val}.',
                 f'完美揭示 θ 使后续直接行动风险降为 0，因此完美信息的毛价值为 {gross_val} − 0 = {gross_val}。'), {
        'b-0': {'stroke': RED}, 'bl-0': {'fill': RED},
        'b-1': {'stroke': BLUE}, 'bl-1': {'fill': BLUE},
        'g-line': {'o': 1}, 'g-lbl': {'o': 1},
    })

    # Step 3: Inspection cost 1/2 -> net benefit 3/10
    sc.change(bi(f'Paying inspection cost {insp_cost} achieves risk {risks[2]}, a net benefit over the best direct action of {gross_val} − {insp_cost} = {net_val}.',
                 f'支付检查成本 {insp_cost} 使总风险降至 {risks[2]}，相对最佳直接行动净收益为 {gross_val} − {insp_cost} = {net_val}。'), {
        'g-line': {'stroke': TEAL}, 'g-lbl': {'fill': TEAL},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'bl-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Scope & cost caveat
    sc.change(bi('Under stated assumptions gross information value is nonnegative, yet a costly enough test can net a loss; this covers perfect information only, not general EVSI.',
                 '在所述假设下信息毛价值非负，但检测足够贵时净收益为负；本程序仅算完美信息特例，不算一般 EVSI。'), {
        'b-2': {'stroke': TEAL}, 'bl-2': {'fill': WHITE},
        'b-3': {'stroke': PURPLE}, 'bl-3': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': GREY}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('posterior-risk-and-thresholds', scene_posterior_risk_and_thresholds),
                 ('perfect-information-value', scene_perfect_information_value)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
