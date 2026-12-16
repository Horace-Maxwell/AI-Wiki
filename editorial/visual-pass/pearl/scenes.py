import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'pearl'
dims = {}


def scene_seeing_vs_intervening():
    p_half = F(1, 2)
    p_one = 1

    sc = Scene(bi('Observing a link vs. changing the switch',
                  '被动观察一致与主动拨动开关'), h=244)

    # Left: Model A (U -> X -> Y)
    sc.text('h-a', 102, 26, bi('Model A: switch → lamp', '模型 A：开关控制灯'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.rect('ua', 83, 42, 38, 26, fill='#172136', stroke=GREY, sw=1.5, rx=13, o=0)
    sc.text('tua', 102, 60, 'U', size=13, color=WHITE, weight=700, o=0)

    sc.rect('xa', 30, 102, 46, 26, fill='#172136', stroke=BLUE, sw=1.5, rx=13, o=0)
    sc.text('txa', 53, 120, 'X', size=13, color=BLUE, weight=700, o=0)

    sc.rect('ya', 128, 102, 46, 26, fill='#172136', stroke=BLUE, sw=1.5, rx=13, o=0)
    sc.text('tya', 151, 120, 'Y', size=13, color=BLUE, weight=700, o=0)

    sc.arrow('aa-ux', 89, 70, 61, 99, color=GREY, width=1.9, o=0)
    sc.arrow('aa-xy', 79, 115, 124, 115, color=BLUE, width=2.0, o=0)

    sc.rect('ba-bg', 42, 146, 120, 15, fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.rect('ba-f', 42, 146, 60, 15, fill=YELLOW, rx=4, o=0)
    sc.text('ta-p', 102, 182,
            bi(f'Passive lamp on: {p_half}', f'被动观察灯亮：{p_half}'),
            size=13, color=YELLOW, weight=600, o=0)

    # Right: Model B (X <- U -> Y)
    sc.text('h-b', 298, 26, bi('Model B: U drives both', '模型 B：隐藏源同时驱动'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.rect('ub', 279, 42, 38, 26, fill='#172136', stroke=GREY, sw=1.5, rx=13, o=0)
    sc.text('tub', 298, 60, 'U', size=13, color=WHITE, weight=700, o=0)

    sc.rect('xb', 226, 102, 46, 26, fill='#172136', stroke=BLUE, sw=1.5, rx=13, o=0)
    sc.text('txb', 249, 120, 'X', size=13, color=BLUE, weight=700, o=0)

    sc.rect('yb', 324, 102, 46, 26, fill='#172136', stroke=BLUE, sw=1.5, rx=13, o=0)
    sc.text('tyb', 347, 120, 'Y', size=13, color=BLUE, weight=700, o=0)

    sc.arrow('ab-ux', 285, 70, 257, 99, color=GREY, width=1.9, o=0)
    sc.arrow('ab-uy', 311, 70, 339, 99, color=BLUE, width=2.0, o=0)

    sc.rect('bb-bg', 238, 146, 120, 15, fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.rect('bb-f', 238, 146, 60, 15, fill=YELLOW, rx=4, o=0)
    sc.text('tb-p', 298, 182,
            bi(f'Passive lamp on: {p_half}', f'被动观察灯亮：{p_half}'),
            size=13, color=YELLOW, weight=600, o=0)

    # Takeaway
    sc.text('t-end', 200, 226,
            bi('Matching observations do not fix interventions',
               '被动观察完全相同，并不决定动手干预的结果'),
            size=13, color=WHITE, anchor='middle', weight=700, o=0)

    # Step 1: Identical observational distribution in both models
    sc.step(bi(f'In two made-up models, switch X and lamp Y always match in passive data, both on {p_half} of the time.',
               f'在两个虚构模型中，被动观察时开关 X 与灯 Y 总是一致，灯亮概率同为 {p_half}。'),
            h__a={'o': 1, 'fill': WHITE}, ua={'o': 1}, tua={'o': 1},
            xa={'o': 1}, txa={'o': 1}, ya={'o': 1}, tya={'o': 1},
            aa__ux={'o': 1}, aa__xy={'o': 1},
            ba__bg={'o': 1}, ba__f={'o': 1, 'fill': YELLOW}, ta__p={'o': 1, 'fill': YELLOW},
            h__b={'o': 1, 'fill': WHITE}, ub={'o': 1}, tub={'o': 1},
            xb={'o': 1}, txb={'o': 1}, yb={'o': 1}, tyb={'o': 1},
            ab__ux={'o': 1}, ab__uy={'o': 1},
            bb__bg={'o': 1}, bb__f={'o': 1, 'fill': YELLOW}, tb__p={'o': 1, 'fill': YELLOW})

    # Step 2: Intervene by forcing X to 1, severing U -> X
    sc.step(bi(f'Now intervene by forcing switch X to {p_one}, severing the old link from hidden input U into X.',
               f'现在动手把开关 X 强制设为 {p_one}，切断隐藏输入 U 对 X 的原有作用。'),
            ba__f={'fill': BLUE}, ta__p={'fill': GREY},
            bb__f={'fill': BLUE}, tb__p={'fill': GREY},
            aa__ux={'stroke': RED, 'dash': '3 3', 'o': 0.35},
            ab__ux={'stroke': RED, 'dash': '3 3', 'o': 0.35},
            xa={'stroke': YELLOW}, txa={'fill': YELLOW, 'text': f'X={p_one}'},
            xb={'stroke': YELLOW}, txb={'fill': YELLOW, 'text': f'X={p_one}'})

    # Step 3: Model A -> lamp probability jumps to 1
    sc.step(bi(f'In Model A, the arrow from X to Y stays intact, so forcing X to {p_one} drives lamp probability to {p_one}.',
               f'在模型 A 中，X 到 Y 的机制保留，强制设 X 为 {p_one} 会让灯亮概率升至 {p_one}。'),
            xa={'stroke': TEAL}, txa={'fill': TEAL},
            xb={'stroke': PURPLE}, txb={'fill': PURPLE},
            h__a={'fill': YELLOW},
            aa__xy={'stroke': YELLOW},
            ya={'stroke': YELLOW}, tya={'fill': YELLOW},
            ba__f={'width': 120, 'fill': YELLOW},
            ta__p={'fill': YELLOW, 'text': bi(f'✓ Set X → lamp: {p_one}', f'✓ 强制设 X → 灯亮：{p_one}')})

    # Step 4: Model B -> lamp still follows U with probability 1/2
    sc.step(bi(f'In Model B, Y still follows hidden U rather than X, so lamp probability stays at {p_half}.',
               f'在模型 B 中，Y 仍只跟随隐藏的 U 而不受 X 控制，灯亮概率仍停在 {p_half}。'),
            h__a={'fill': TEAL}, aa__xy={'stroke': TEAL},
            ya={'stroke': TEAL}, tya={'fill': TEAL},
            ba__f={'fill': TEAL}, ta__p={'fill': TEAL},
            h__b={'fill': YELLOW},
            ab__uy={'stroke': YELLOW},
            yb={'stroke': YELLOW}, tyb={'fill': YELLOW},
            bb__f={'fill': YELLOW},
            tb__p={'fill': YELLOW, 'text': bi(f'✕ Set X → lamp: {p_half}', f'✕ 强制设 X → 仍为 {p_half}')})

    # Step 5: Takeaway
    sc.step(bi('In these invented models, watching more cannot tell A from B. Forcing the switch, or knowing how it works, can.',
               '在这两个虚构的模型里，再多观察也分不出 A 和 B。动手拨开关，或者知道它怎么运作，才分得出。'),
            h__b={'fill': PURPLE}, ab__uy={'stroke': PURPLE},
            yb={'stroke': PURPLE}, tyb={'fill': PURPLE},
            bb__f={'fill': PURPLE}, tb__p={'fill': PURPLE},
            t__end={'o': 1})

    return sc


dims['seeing-vs-intervening'] = scene_seeing_vs_intervening().write(OUT, 'seeing-vs-intervening')
print(json.dumps(dims))
