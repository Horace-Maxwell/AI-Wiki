import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'eliza'
dims = {}


def scene_template_reassembly():
    sc = Scene(bi('How a rule builds a reply without world facts',
                  '不靠世界知识、只靠规则拼出对话回复'), h=266)

    # Row 1: Input sentence split into prefix + captured remainder
    sc.rect('in-p', 22, 22, 156, 34, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('in-pt', 100, 44, bi('"I remember"', '前缀 "I remember"'),
            size=13, color=WHITE, weight=600, o=0)

    sc.rect('cap-b', 186, 22, 192, 34, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('cap-t', 282, 44, bi('"the station"', '片段 "the station"'),
            size=13, color=BLUE, weight=600, o=0)

    # Row 2: Response template card + blank slot
    sc.rect('rep-card', 22, 88, 356, 42, fill='#172136', stroke=TEAL, sw=1.6, rx=7, o=0)
    sc.rect('slot-b', 122, 92, 144, 34, fill='none', stroke=DIM, sw=1.4, dash='4 3', rx=5, o=0)
    sc.text('rep-l', 72, 114, bi('What about', '模板：关于'),
            size=13, color=WHITE, weight=600, o=0)
    sc.text('rep-r', 322, 114, bi('stays...?', '印象何在？'),
            size=13, color=WHITE, weight=600, o=0)

    # Moving captured token (glides from Row 1 down into Row 2's slot)
    sc.rect('tok-b', 210, 22, 144, 34, fill='#172136', stroke=YELLOW, sw=1.8, rx=5, o=0)
    sc.text('tok-t', 282, 44, bi('the station', 'the station（车站）'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.arrow('ar-drop', 282, 59, 194, 86, color=YELLOW, sw=2.0, o=0)

    # Row 3: Negated input check
    sc.rect('neg-b', 22, 148, 356, 36, fill='#172136', stroke=RED, sw=1.6, rx=6, o=0)
    sc.text('neg-t', 200, 171,
            bi('✗ "I do not remember..." → fallback reply',
               '✗ “I do not remember...” → 前缀不匹配，转入回退'),
            size=13, color=RED, weight=600, o=0)

    # Row 4: Takeaway bar
    sc.rect('bar', 20, 204, 360, 38, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('bt', 200, 228,
            bi('Echoing words by rule ≠ understanding the world',
               '按规则重组原话 ≠ 拥有关于世界的知识'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Read the user sentence in the article's invented rule example
    sc.change(bi('Take the invented rule example: the user types "I remember the station".',
                 '看文中的自拟规则例子：用户输入“I remember the station”（我记得那个车站）。'), {
        'in-p': {'o': 1, 'stroke': YELLOW}, 'in-pt': {'o': 1, 'fill': YELLOW},
        'cap-b': {'o': 1, 'stroke': YELLOW}, 'cap-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Match prefix and isolate the captured phrase + open template slot
    sc.change(bi('Decomposition checks the opening words "I remember " and captures whatever words come after.',
                 '分解规则核对开头前缀“I remember ”，把后面的剩余词语作为片段捕获出来。'), {
        'in-p': {'stroke': TEAL},
        'in-pt': {'text': bi('✓ "I remember"', '✓ 前缀 "I remember"'), 'fill': TEAL},
        'cap-b': {'stroke': BLUE}, 'cap-t': {'o': 0},
        'tok-b': {'o': 1, 'stroke': YELLOW}, 'tok-t': {'o': 1, 'fill': YELLOW},
        'rep-card': {'o': 1, 'stroke': DIM}, 'slot-b': {'o': 1, 'stroke': YELLOW},
        'rep-l': {'o': 1}, 'rep-r': {'o': 1},
    })

    # Step 3: Reassembly slides the captured segment into the reply template
    sc.change(bi('Reassembly drops "the station" straight into a reply template—no facts about trains or stations needed.',
                 '重组规则把“the station”直接填入问句模板，完全不需要知道车站或火车的真实信息。'), {
        'cap-t': {'o': 1, 'fill': BLUE},
        'ar-drop': {'o': 1, 'stroke': YELLOW},
        'tok-b': {'x': 122, 'y': 92, 'stroke': YELLOW},
        'tok-t': {'x': 194, 'y': 114, 'fill': YELLOW},
        'rep-card': {'stroke': YELLOW}, 'slot-b': {'o': 0},
    })

    # Step 4: Negated sentence fails the prefix match
    sc.change(bi('Change the input to "I do not remember the station": the prefix fails, so a careful rule switches to a fallback.',
                 '若改成“I do not remember the station”，前缀不再匹配，严谨的规则会转入回退回复。'), {
        'ar-drop': {'stroke': TEAL},
        'tok-b': {'stroke': TEAL}, 'tok-t': {'fill': TEAL},
        'rep-card': {'stroke': TEAL},
        'neg-b': {'o': 1, 'stroke': YELLOW}, 'neg-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Plausible replies can come from word-splitting templates alone, so judge a dialogue system by its mechanism.',
                 '通顺切题的回复可能仅来自拆词与模板拼接，评价对话系统必须看清它的内部机制。'), {
        'neg-b': {'stroke': RED}, 'neg-t': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['template-reassembly'] = scene_template_reassembly().write(OUT, 'template-reassembly')
print(json.dumps(dims))
