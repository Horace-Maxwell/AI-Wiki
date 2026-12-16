import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('tool-use')
CASES = ns['CASES']
score = ns['score']

by_name = {c['name']: score(c) for c in CASES}
r_calc = by_name['calculator-sum']
r_leak = by_name['input-leaks-answer']
r_known = by_name['already-predictable']
r_stale = by_name['tool-agrees-with-stale-text']

c_minus, c_plus, c_drop = round(r_calc['L_minus'], 2), round(r_calc['L_plus'], 2), round(r_calc['reduction'], 2)
l_minus, l_plus, l_rise = round(r_leak['L_minus'], 2), round(r_leak['L_plus'], 2), round(-r_leak['reduction'], 2)
k_minus, k_plus, k_rise = round(r_known['L_minus'], 2), round(r_known['L_plus'], 2), round(-r_known['reduction'], 2)
s_minus, s_plus, s_drop = round(r_stale['L_minus'], 2), round(r_stale['L_plus'], 2), round(r_stale['reduction'], 2)
tau_keep = 1.0

OUT = R / 'public' / 'anim' / 'tool-use'
dims = {}


def scene_loss_filtering():
    sc = Scene(bi('Which tool calls earn a place in the text?',
                  '哪些工具调用值得留在文本里？'), h=248)

    bx = 124
    scale = 26.0  # 0..7 units -> 182 px

    sc.text('hdr', bx, 22,
            bi('Prediction error (shorter is better)', '预测误差（越短越易预测）'),
            size=13, color=GREY, anchor='start', o=0)

    rows = [
        ('calc', 40, bi('Sum → 42', '加法 → 42'), c_minus, c_plus, f'-{c_drop:.2f} ✓'),
        ('leak', 84, bi('Answer in input', '输入含答案'), l_minus, l_plus, f'+{l_rise:.2f} ✗'),
        ('known', 128, bi('Already known', '模型已知'), k_minus, k_plus, f'+{k_rise:.2f} ✗'),
        ('stale', 172, bi('Stale 1960', '过时 1960'), s_minus, s_plus, f'-{s_drop:.2f} ✓'),
    ]

    for key, yy, label, vm, vp, tag in rows:
        sc.text(f'lbl-{key}', bx - 8, yy + 15, label, size=13, color=WHITE, anchor='end', o=0)
        # Dashed outline = best baseline without tool result (L_minus)
        sc.rect(f'base-{key}', bx, yy, vm * scale, 20, fill='none', stroke=GREY, sw=1.4, dash='3 3', rx=3, o=0)
        # Solid bar = error with tool result (L_plus); calc starts at vm and shrinks to vp
        init_w = vm * scale if key == 'calc' else vp * scale
        sc.rect(f'bar-{key}', bx, yy, init_w, 20, fill=YELLOW, fill_opacity=0.85, rx=3, o=0)
        rx_tag = bx + max(vm, vp) * scale + 8
        sc.text(f'tag-{key}', rx_tag, yy + 15, tag, size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Bottom scale 0 .. 7
    sc.line('ax', bx, 210, bx + 7 * scale, 210, stroke=DIM, width=1.4, o=0)
    for idx, tv in enumerate((0, 3.5, 7)):
        sc.text(f'tk-{idx}', bx + tv * scale, 228, fmt(tv), size=13, color=GREY, o=0)

    # Step 1: Calculator baseline error before adding tool result
    sc.change(bi(f'In this toy model, before keeping a calculator call, measure how hard the next words are to predict without its result: error {c_minus:.2f}.',
                 f'在这个玩具模型里，决定是否保留计算器调用前，先测没有工具结果时预测下文的误差：{c_minus:.2f}。'), {
        'hdr': {'o': 1}, 'ax': {'o': 1}, 'tk-0': {'o': 1}, 'tk-1': {'o': 1}, 'tk-2': {'o': 1},
        'lbl-calc': {'o': 1, 'fill': YELLOW},
        'base-calc': {'o': 1},
        'bar-calc': {'o': 1, 'width': c_minus * scale, 'fill': YELLOW},
    })

    # Step 2: Inserting result 42 shrinks calculator error from 4.95 to 3.35 (drop 1.60 >= 1.0)
    sc.change(bi(f'Inserting result 42 shrinks error to {c_plus:.2f}. That {c_drop:.2f} drop beats the {tau_keep:.1f} threshold, so the call is kept.',
                 f'填入结果 42 后误差缩至 {c_plus:.2f}，降幅 {c_drop:.2f} 超过阈值 {tau_keep:.1f}，调用被保留。'), {
        'bar-calc': {'width': c_plus * scale, 'fill': YELLOW},
        'tag-calc': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Input leaks answer — baseline 4.03 rises to 4.31 -> rejected
    sc.change(bi(f'When the question already names the answer, error is {l_minus:.2f} before the result and rises to {l_plus:.2f} after—rejected.',
                 f'若问题本身已写出答案，拿到结果前误差已达 {l_minus:.2f}，加结果反升至 {l_plus:.2f}，拒绝。'), {
        'lbl-calc': {'fill': WHITE}, 'bar-calc': {'fill': TEAL}, 'tag-calc': {'fill': TEAL},
        'lbl-leak': {'o': 1, 'fill': YELLOW},
        'base-leak': {'o': 1},
        'bar-leak': {'o': 1, 'fill': YELLOW},
        'tag-leak': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Already predictable fact — baseline 0.62 rises to 2.17 -> rejected
    sc.change(bi(f'For boiling water, the model already predicts well (error {k_minus:.2f}); calling a tool raises error to {k_plus:.2f} and is cut.',
                 f'对水的沸点这类已知常识，原误差仅 {k_minus:.2f}；调用反使误差升至 {k_plus:.2f}，也被剔除。'), {
        'lbl-leak': {'fill': WHITE}, 'bar-leak': {'fill': RED}, 'tag-leak': {'fill': RED},
        'lbl-known': {'o': 1, 'fill': YELLOW},
        'base-known': {'o': 1},
        'bar-known': {'o': 1, 'fill': YELLOW},
        'tag-known': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Stale text — baseline 6.27 drops to 3.40 -> kept even though outdated
    sc.change(bi(f'A tool repeating an outdated year cuts error from {s_minus:.2f} to {s_plus:.2f} (drop {s_drop:.2f}), so the filter still keeps it.',
                 f'工具若附和语料里的过时年份，误差也会从 {s_minus:.2f} 降到 {s_plus:.2f}（降 {s_drop:.2f}），仍会被保留。'), {
        'lbl-known': {'fill': WHITE}, 'bar-known': {'fill': RED}, 'tag-known': {'fill': RED},
        'lbl-stale': {'o': 1, 'fill': YELLOW},
        'base-stale': {'o': 1},
        'bar-stale': {'o': 1, 'fill': YELLOW},
        'tag-stale': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi('Loss filtering keeps only calls whose answers help predict the text—rewarding useful tools, without verifying truth.',
                 '按误差筛选只保留真正帮模型预测下文的工具结果，但它只能检验吻合度，无法分辨真假。'), {
        'lbl-stale': {'fill': WHITE}, 'bar-stale': {'fill': PURPLE}, 'tag-stale': {'fill': PURPLE},
    })

    return sc


dims['loss-filtering'] = scene_loss_filtering().write(OUT, 'loss-filtering')
print(json.dumps(dims))
