import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

p_e1, p_fe1 = 0.6, 0.1
p_e2, p_fe2 = 0.3, 0.3
s1 = round(p_e1 * p_fe1, 2)   # 0.06
s2 = round(p_e2 * p_fe2, 2)   # 0.09
assert (s1, s2) == (0.06, 0.09)

OUT = R / 'public' / 'anim' / 'statistical-turn'
dims = {}


def scene_noisy_channel_tradeoff():
    sc = Scene(bi('Why translation multiplies fluency and fit',
                  '为什么统计翻译要兼顾通顺与贴合'), h=288)

    bw = 140.0
    max_p = 0.6

    # Column 1 (Candidate E1: x=24..184, center 104)
    sc.rect('c1-card', 20, 14, 168, 206, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('c1-h', 104, 34, bi('Candidate E1', '候选译文 E1'), size=14, color=WHITE, weight=700, o=0)

    sc.text('c1-el', 32, 58, bi(f'English: {p_e1}', f'英语合理度：{p_e1}'),
            size=13, color=BLUE, anchor='start', o=0)
    sc.rect('c1-ebg', 32, 66, bw, 10, fill='#0f1626', rx=3, o=0)
    sc.rect('c1-eb', 32, 66, bw * (p_e1 / max_p), 10, fill=BLUE, rx=3, o=0)

    sc.text('c1-fl', 32, 100, bi(f'French fit: {p_fe1}', f'法语匹配度：{p_fe1}'),
            size=13, color=PURPLE, anchor='start', o=0)
    sc.rect('c1-fbg', 32, 108, bw, 10, fill='#0f1626', rx=3, o=0)
    sc.rect('c1-fb', 32, 108, bw * (p_fe1 / max_p), 10, fill=PURPLE, rx=3, o=0)

    # 2D area block (width = English p_e, height = French fit p_fe): 120 x 16 = 1920 px^2
    w1_box, h1_box = 120.0 * (p_e1 / 0.6), 96.0 * p_fe1   # 120 x 9.6 -> scale height by 140 -> 120 x 14
    h1_box = 140.0 * p_fe1                                # 14.0
    sc.rect('c1-area', 104 - w1_box / 2, 184 - h1_box, w1_box, h1_box,
            fill=RED, fill_opacity=0.45, stroke=RED, sw=1.5, rx=3, o=0)
    sc.text('c1-sc', 104, 206, bi(f'Combined: {s1:.2f} ✗', f'乘积：{s1:.2f} ✗'),
            size=13, color=RED, weight=700, o=0)

    # Column 2 (Candidate E2: x=212..380, center 296)
    sc.rect('c2-card', 212, 14, 168, 206, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('c2-h', 296, 34, bi('Candidate E2', '候选译文 E2'), size=14, color=WHITE, weight=700, o=0)

    sc.text('c2-el', 224, 58, bi(f'English: {p_e2}', f'英语合理度：{p_e2}'),
            size=13, color=BLUE, anchor='start', o=0)
    sc.rect('c2-ebg', 224, 66, bw, 10, fill='#0f1626', rx=3, o=0)
    sc.rect('c2-eb', 224, 66, bw * (p_e2 / max_p), 10, fill=BLUE, rx=3, o=0)

    sc.text('c2-fl', 224, 100, bi(f'French fit: {p_fe2}', f'法语匹配度：{p_fe2}'),
            size=13, color=PURPLE, anchor='start', o=0)
    sc.rect('c2-fbg', 224, 108, bw, 10, fill='#0f1626', rx=3, o=0)
    sc.rect('c2-fb', 224, 108, bw * (p_fe2 / max_p), 10, fill=PURPLE, rx=3, o=0)

    # 2D area block for E2: 60 x 42 = 2520 px^2 (1.5x area of 120 x 14 = 1680 px^2!)
    w2_box, h2_box = 120.0 * (p_e2 / 0.6), 140.0 * p_fe2  # 60.0 x 42.0
    sc.rect('c2-area', 296 - w2_box / 2, 184 - h2_box, w2_box, h2_box,
            fill=TEAL, fill_opacity=0.45, stroke=TEAL, sw=1.6, rx=3, o=0)
    sc.text('c2-sc', 296, 206, bi(f'Combined: {s2:.2f} ✓', f'乘积：{s2:.2f} ✓'),
            size=13, color=TEAL, weight=700, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 234, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 257,
            bi('Both terms matter; a high score is not true quality',
               '两项都要看；模型高分不等于真正译得好'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Made-up example, English fluency alone (0.6 vs 0.3)
    sc.change(bi(f'In this invented example, a program turns French into English. Candidate E1 reads more naturally in English ({p_e1}) than E2 ({p_e2}).',
                 f'在这个虚构例子里，程序把法语译成英语。候选 E1 作为英语更自然（{p_e1}），E2 只有 {p_e2}。'), {
        'c1-card': {'o': 1, 'stroke': YELLOW}, 'c1-h': {'o': 1, 'fill': YELLOW},
        'c1-el': {'o': 1, 'fill': YELLOW}, 'c1-ebg': {'o': 1}, 'c1-eb': {'o': 1, 'fill': YELLOW},
        'c2-card': {'o': 1}, 'c2-h': {'o': 1},
        'c2-el': {'o': 1}, 'c2-ebg': {'o': 1}, 'c2-eb': {'o': 1},
    })

    # Step 2: Channel match to observed French (0.1 vs 0.3)
    sc.change(bi(f'Next, how well does each English version match the French we saw? E1 only gets {p_fe1}, but E2 gets {p_fe2}.',
                 f'再看每个英语版本与所见法语的匹配程度：E1 只有 {p_fe1}，E2 有 {p_fe2}。'), {
        'c1-card': {'stroke': DIM}, 'c1-h': {'fill': WHITE}, 'c1-el': {'fill': BLUE}, 'c1-eb': {'fill': BLUE},
        'c1-fl': {'o': 1, 'fill': YELLOW}, 'c1-fbg': {'o': 1}, 'c1-fb': {'o': 1, 'fill': YELLOW},
        'c2-card': {'stroke': YELLOW},
        'c2-fl': {'o': 1, 'fill': YELLOW}, 'c2-fbg': {'o': 1}, 'c2-fb': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Multiply width x height -> combined area 0.06 vs 0.09 -> E2 wins
    sc.change(bi(f'Multiply each pair of numbers: {s1:.2f} for E1, {s2:.2f} for E2. The higher product wins, so the choice flips.',
                 f'把每个候选的两个数相乘：E1 得 {s1:.2f}，E2 得 {s2:.2f}。乘积高的胜出，选择就翻转了。'), {
        'c1-fl': {'fill': PURPLE}, 'c1-fb': {'fill': PURPLE},
        'c2-fl': {'fill': PURPLE}, 'c2-fb': {'fill': PURPLE},
        'c1-area': {'o': 1}, 'c1-sc': {'o': 1},
        'c2-card': {'stroke': YELLOW}, 'c2-h': {'fill': YELLOW},
        'c2-area': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'c2-sc': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Drop the channel term -> system blindly prefers E1
    sc.change(bi('Without the French-match number, E1 wins however badly it fits the French. Without the English number, awkward text could win.',
                 '没有法语匹配这一项，E1 无论多不贴合法语都会胜出。没有英语这一项，生硬的句子也可能胜出。'), {
        'c2-card': {'stroke': DIM}, 'c2-h': {'fill': WHITE},
        'c2-area': {'fill': TEAL, 'stroke': TEAL, 'o': 0.35}, 'c2-sc': {'fill': GREY},
        'c1-fl': {'o': 0.25}, 'c1-fbg': {'o': 0.25}, 'c1-fb': {'o': 0.25},
        'c2-fl': {'o': 0.25}, 'c2-fbg': {'o': 0.25}, 'c2-fb': {'o': 0.25},
        'c1-card': {'stroke': YELLOW}, 'c1-h': {'fill': YELLOW},
        'c1-area': {'o': 0.25},
        'c1-sc': {'text': bi(f'No fit term: {p_e1} !', f'缺匹配项：{p_e1} !'), 'fill': YELLOW},
    })

    # Step 5: Restore combined tradeoff + takeaway
    sc.change(bi('In this invented example, multiplying balances natural English against fit to the French. A high score is still not a human judgment.',
                 '在这个虚构例子里，相乘能兼顾英语通顺和贴合法语。但高分仍不等于人的判断。'), {
        'c1-card': {'stroke': DIM}, 'c1-h': {'fill': WHITE},
        'c1-fl': {'o': 1}, 'c1-fbg': {'o': 1}, 'c1-fb': {'o': 1},
        'c2-fl': {'o': 1}, 'c2-fbg': {'o': 1}, 'c2-fb': {'o': 1},
        'c1-area': {'o': 1},
        'c1-sc': {'text': bi(f'Combined: {s1:.2f} ✗', f'乘积：{s1:.2f} ✗'), 'fill': RED},
        'c2-card': {'stroke': TEAL},
        'c2-area': {'o': 1}, 'c2-sc': {'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['noisy-channel-tradeoff'] = scene_noisy_channel_tradeoff().write(OUT, 'noisy-channel-tradeoff')
print(json.dumps(dims))
