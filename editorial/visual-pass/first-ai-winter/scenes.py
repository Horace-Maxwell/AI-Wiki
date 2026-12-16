import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'first-ai-winter'
dims = {}

# Article's fictional three-line budget example
y1_vals = [60, 25, 15]
y2_vals = [20, 30, 20]
tot1 = sum(y1_vals)    # 100
tot2 = sum(y2_vals)    # 70
drop_pct = (tot1 - tot2) * 100 // tot1   # 30


def scene_contraction_and_redirection():
    sc = Scene(bi('Contraction without a complete shutdown',
                  '经费收缩与转向，并非全部停摆'), h=270)

    x0, u = 122, 1.9   # 100 units -> 190 px (x = 122..312)
    rows = [
        (34, bi('Auto service', '自动服务'), y1_vals[0], y2_vals[0]),
        (72, bi('Lang. science', '语言科学'), y1_vals[1], y2_vals[1]),
        (110, bi('Tools', '译者工具'), y1_vals[2], y2_vals[2]),
    ]

    for idx, (y, lbl, v1, _v2) in enumerate(rows):
        sc.text(f'rl{idx}', 114, y + 18, lbl, size=13, color=WHITE, anchor='end', weight=600, o=0)
        sc.rect(f'rg{idx}', x0, y, v1 * u, 24, fill='none', stroke=DIM, sw=1.3, dash='3 3', rx=4, o=0)
        sc.rect(f'rb{idx}', x0, y, v1 * u, 24, fill=BLUE, rx=4, o=0)
        sc.text(f'rv{idx}', 320, y + 18, f'{v1}', size=13, color=BLUE, anchor='start', weight=700, o=0)

    sc.line('div', 24, 148, 376, 148, color=DIM, sw=1.3, o=0)

    # Total budget row
    sc.text('tl', 114, 180, bi('Total budget', '预算总额'), size=13, color=WHITE, anchor='end', weight=700, o=0)
    sc.rect('tg', x0, 160, tot1 * u, 26, fill='none', stroke=DIM, sw=1.3, dash='3 3', rx=4, o=0)
    sc.rect('tb', x0, 160, tot1 * u, 26, fill=PURPLE, rx=4, o=0)
    sc.text('tv', 320, 180, f'{tot1}', size=13, color=PURPLE, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 214, 360, 38, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('bt', 200, 238,
            bi('Contraction and redirection, not a global full stop',
               '期待与经费发生收缩调整，而非全球研究彻底停摆'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Year 1 budget totaling 100
    s1 = {'div': {'o': 1}, 'tl': {'o': 1}, 'tg': {'o': 1},
          'tb': {'o': 1, 'fill': YELLOW}, 'tv': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s1[f'rl{i}'] = {'o': 1}
        s1[f'rg{i}'] = {'o': 1}
        s1[f'rb{i}'] = {'o': 1, 'fill': YELLOW}
        s1[f'rv{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Start with the fictional budget totaling {tot1} units: {y1_vals[0]} for an autonomous service, {y1_vals[1]} for language science, and {y1_vals[2]} for tools.',
                 f'先看总额 {tot1} 单位的虚构预算例子：自动服务占 {y1_vals[0]}，语言科学占 {y1_vals[1]}，译者工具占 {y1_vals[2]}。'), s1)

    # Step 2: Autonomous service cut from 60 to 20
    sc.change(bi(f'Next year, support for the promised autonomous service drops sharply from {y1_vals[0]} down to {y2_vals[0]}.',
                 f'到下一年，承诺中的自动服务经费从 {y1_vals[0]} 大幅缩减至 {y2_vals[0]}。'), {
        'rb1': {'fill': BLUE}, 'rv1': {'fill': BLUE},
        'rb2': {'fill': BLUE}, 'rv2': {'fill': BLUE},
        'tb': {'fill': PURPLE}, 'tv': {'fill': PURPLE},
        'rb0': {'width': y2_vals[0] * u, 'fill': YELLOW},
        'rv0': {'text': f'{y1_vals[0]} → {y2_vals[0]}', 'fill': YELLOW},
    })

    # Step 3: Language science (25->30) and tools (15->20) grow
    sc.change(bi(f'At the same time, language science rises from {y1_vals[1]} to {y2_vals[1]}, and translator tools grow from {y1_vals[2]} to {y2_vals[2]}.',
                 f'与此同时，语言科学从 {y1_vals[1]} 增至 {y2_vals[1]}，译者工具也从 {y1_vals[2]} 增至 {y2_vals[2]}。'), {
        'rb0': {'fill': RED}, 'rv0': {'fill': RED},
        'rb1': {'width': y2_vals[1] * u, 'fill': YELLOW},
        'rv1': {'text': f'{y1_vals[1]} → {y2_vals[1]}', 'fill': YELLOW},
        'rb2': {'width': y2_vals[2] * u, 'fill': YELLOW},
        'rv2': {'text': f'{y1_vals[2]} → {y2_vals[2]}', 'fill': YELLOW},
    })

    # Step 4: Overall total drops 100 -> 70 (-30%)
    sc.change(bi(f'Overall funding falls from {tot1} to {tot2} (down {drop_pct}%)—neither "nothing changed" nor "all research stopped" fits.',
                 f'总预算从 {tot1} 降至 {tot2}（减少 {drop_pct}%）：说“毫无变化”或“研究全部停止”都不符合事实。'), {
        'rb1': {'fill': TEAL}, 'rv1': {'fill': TEAL},
        'rb2': {'fill': TEAL}, 'rv2': {'fill': TEAL},
        'tb': {'width': tot2 * u, 'fill': YELLOW},
        'tv': {'text': f'{tot1} → {tot2}', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('The "first AI winter" names real contractions around episodes like ALPAC (1966) and Lighthill (1972), not one global shutdown.',
                 '“第一次 AI 寒冬”概括了 1966 与 1972 年前后的收缩与转向，并非全球共同停摆的一天。'), {
        'tb': {'fill': PURPLE}, 'tv': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['contraction-and-redirection'] = scene_contraction_and_redirection().write(OUT, 'contraction-and-redirection')
print(json.dumps(dims))
