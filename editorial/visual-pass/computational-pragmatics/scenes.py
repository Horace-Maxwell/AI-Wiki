import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('computational-pragmatics')
info = ns['demo']()

lit = info['base']['literal'][0]
spk0 = info['base']['speaker'][0]
l1_0 = info['base']['listener'][0]
spkc = info['costly_square']['speaker'][0]
l1_c = info['costly_square']['listener'][0]
sq_cost = int(info['costly_square']['costs'][1])

OUT = R / 'public' / 'anim' / 'computational-pragmatics'
dims = {}


def scene_unsaid_alternatives():
    sc = Scene(bi('How unsaid words shift what "red" points to',
                  '没说出口的词如何改变“红”的指向'), h=294)

    lit_sq, lit_ci, lit_bl = lit[0], lit[1], lit[2]
    spk0_sq, spk0_ci = spk0[0], spk0[1]
    l1_sq, l1_ci = l1_0[0], l1_0[1]
    spkc_sq, spkc_ci = spkc[0], spkc[1]
    l1c_sq, l1c_ci = l1_c[0], l1_c[1]

    # Top mode banner
    sc.rect('mode-bg', 50, 12, 300, 28, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('mode-tx', 200, 31,
            bi('Heard: "red" ("square" cost = 0)', '听到：“红”（说“方”成本 = 0）'),
            size=13, fill=WHITE, weight=700, o=0)

    # Three columns: red square (x=80), red circle (x=200), blue circle (x=320)
    cols = [80, 200, 320]
    # Shapes around y=68
    sc.rect('sh-0', cols[0] - 14, 54, 28, 28, fill=RED, stroke=WHITE, sw=1.5, rx=3, o=0)
    sc.circle('sh-1', cols[1], 68, 14, fill=RED, stroke=WHITE, sw=1.5, o=0)
    sc.circle('sh-2', cols[2], 68, 14, fill=BLUE, stroke=WHITE, sw=1.5, o=0)

    names = [bi('red square', '红方块'), bi('red circle', '红圆片'), bi('blue circle', '蓝圆片')]
    for i, cx in enumerate(cols):
        sc.text(f'nm-{i}', cx, 102, names[i], size=13, fill=WHITE, weight=600, o=0)

    # Speaker P("red" | shape) row around y=126
    sc.text('spk-0', cols[0], 126, bi(f'says "red": {spk0_sq:.2f}', f'说“红”: {spk0_sq:.2f}'),
            size=13, fill=PURPLE, weight=600, o=0)
    sc.text('spk-1', cols[1], 126, bi(f'says "red": {spk0_ci:.2f}', f'说“红”: {spk0_ci:.2f}'),
            size=13, fill=PURPLE, weight=600, o=0)
    sc.text('spk-2', cols[2], 126, bi('false ✗', '为假 ✗'),
            size=13, fill=GREY, o=0)

    # Listener belief bar chart: baseline y_base = 258, max bar height 115 for prob 1.0
    y_base, h_max, bw = 258, 115, 48
    sc.line('base', 28, y_base, 372, y_base, stroke=GREY, width=1.5, o=0)

    init_probs = [lit_sq, lit_ci, lit_bl]
    for i, cx in enumerate(cols):
        bh = init_probs[i] * h_max
        sc.rect(f'bar-{i}', cx - bw / 2, y_base - bh, bw, bh,
                fill=TEAL if i < 2 else DIM, rx=4, o=0)
        lbl = f'{init_probs[i]:.2f}' if i < 2 else '0 ✗'
        sc.text(f'val-{i}', cx, y_base - bh - 9, lbl,
                size=14, fill=WHITE if i < 2 else GREY, weight=700, o=0)

    sc.text('foot', 200, 281,
            bi('Listener belief after hearing "red"', '听者听到“红”后的判断概率'),
            size=13, fill=GREY, o=0)

    # Step 1: Literal meaning L0 -> 0.50, 0.50, 0
    sc.change(bi(f'In this made-up game with three shapes, hearing "red" rules out the blue circle (0) and splits belief evenly: {lit_sq:.2f} and {lit_ci:.2f}.',
                 f'在这个三图形虚构例子里，听到“红”会排除蓝圆片（0），让两个红图形平分信任：各 {lit_sq:.2f}。'), {
        'mode-bg': {'o': 1}, 'mode-tx': {'o': 1},
        'sh-0': {'o': 1}, 'sh-1': {'o': 1}, 'sh-2': {'o': 0.45},
        'nm-0': {'o': 1}, 'nm-1': {'o': 1}, 'nm-2': {'o': 0.55},
        'spk-2': {'o': 1},
        'base': {'o': 1}, 'foot': {'o': 1},
        'bar-0': {'o': 1, 'fill': YELLOW}, 'val-0': {'o': 1, 'fill': YELLOW},
        'bar-1': {'o': 1, 'fill': YELLOW}, 'val-1': {'o': 1, 'fill': YELLOW},
        'bar-2': {'o': 1}, 'val-2': {'o': 1},
    })

    # Step 2: Speaker S1 rates for saying "red": 0.33 vs 0.50
    sc.change(bi(f'To name the red square, a speaker says "red" only {spk0_sq:.2f} of the time (since "square" is clearer), versus {spk0_ci:.2f} for the red circle.',
                 f'若想指红方块，说话者只有 {spk0_sq:.2f} 的概率说“红”（因“方”更明确）；指红圆片时则为 {spk0_ci:.2f}。'), {
        'bar-0': {'fill': BLUE}, 'val-0': {'fill': BLUE},
        'bar-1': {'fill': BLUE}, 'val-1': {'fill': BLUE},
        'spk-0': {'o': 1, 'fill': YELLOW},
        'spk-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Pragmatic listener L1 shifts bars to 0.40 vs 0.60
    h0_p, h1_p = l1_sq * h_max, l1_ci * h_max
    sc.change(bi(f'Because the speaker skipped "square", the listener tilts toward the red circle: {l1_ci:.2f} versus {l1_sq:.2f} for the red square.',
                 f'正因说话者没说“方”，听者便偏向红圆片：概率升至 {l1_ci:.2f}，红方块降至 {l1_sq:.2f}。'), {
        'spk-0': {'fill': PURPLE}, 'spk-1': {'fill': PURPLE},
        'bar-0': {'y': y_base - h0_p, 'height': h0_p, 'fill': BLUE},
        'val-0': {'y': y_base - h0_p - 9, 'text': f'{l1_sq:.2f}', 'fill': BLUE},
        'bar-1': {'y': y_base - h1_p, 'height': h1_p, 'fill': YELLOW},
        'val-1': {'y': y_base - h1_p - 9, 'text': f'{l1_ci:.2f} ✓', 'fill': YELLOW},
    })

    # Step 4: Cost of "square" = 2 flips belief to 0.61 vs 0.39
    h0_c, h1_c = l1c_sq * h_max, l1c_ci * h_max
    sc.change(bi(f'With "square" costing {sq_cost}, a red-square speaker avoids it (saying "red" {spkc_sq:.2f} of the time), so belief flips to {l1c_sq:.2f} for the red square.',
                 f'若说“方”的成本升为 {sq_cost}，想指红方块的人会避开它（{spkc_sq:.2f} 的概率改说“红”），听者转而偏向红方块：{l1c_sq:.2f}。'), {
        'mode-bg': {'stroke': YELLOW},
        'mode-tx': {'text': bi(f'Heard: "red" ("square" cost = {sq_cost})', f'听到：“红”（说“方”成本 = {sq_cost}）'), 'fill': YELLOW},
        'spk-0': {'text': bi(f'says "red": {spkc_sq:.2f}', f'说“红”: {spkc_sq:.2f}'), 'fill': YELLOW},
        'bar-0': {'y': y_base - h0_c, 'height': h0_c, 'fill': YELLOW},
        'val-0': {'y': y_base - h0_c - 9, 'text': f'{l1c_sq:.2f} ✓', 'fill': YELLOW},
        'bar-1': {'y': y_base - h1_c, 'height': h1_c, 'fill': BLUE},
        'val-1': {'y': y_base - h1_c - 9, 'text': f'{l1c_ci:.2f}', 'fill': BLUE},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, "red" keeps the same literal truth, while beliefs shift with the choices and costs we assume.',
                 '在这个小例子里，“红”的字面真值从未改变，听者的判断随备选表达与成本假设而变。'), {
        'mode-bg': {'stroke': DIM}, 'mode-tx': {'fill': WHITE},
        'spk-0': {'fill': PURPLE},
        'bar-0': {'fill': TEAL}, 'val-0': {'fill': TEAL},
    })

    return sc


dims['unsaid-alternatives'] = scene_unsaid_alternatives().write(OUT, 'unsaid-alternatives')
print(json.dumps(dims))
