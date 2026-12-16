import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'leibniz-calculus'
dims = {}


def scene_calculus_vs_facts():
    sc = Scene(bi('A rule check cannot verify the real world',
                  '符号推算能查规则，却查不了事实真假'), h=274)

    # All rects first
    sc.rect('b-t', 16, 30, 122, 36, fill='#172136', stroke=GREY, sw=1.4, rx=7, o=0)
    sc.rect('b-a', 16, 84, 122, 36, fill='#172136', stroke=GREY, sw=1.4, rx=7, o=0)
    sc.rect('b-gate', 162, 56, 92, 38, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)
    sc.rect('b-out', 274, 56, 110, 38, fill='#172136', stroke=GREY, sw=1.5, rx=7, o=0)

    sc.rect('b-world', 16, 148, 368, 50, fill='#131d31', stroke=PURPLE, sw=1.4, dash='4 3', rx=8, o=0)
    sc.rect('bar', 16, 218, 368, 40, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)

    # Wires and upstream question arrows (none cross any text)
    sc.line('w-t', 138, 48, 162, 68, color=GREY, sw=1.8, o=0)
    sc.line('w-a', 138, 102, 162, 82, color=GREY, sw=1.8, o=0)
    sc.arrow('w-out', 254, 75, 272, 75, color=GREY, sw=1.8, o=0)

    sc.arrow('arr-f1', 77, 148, 77, 123, color=PURPLE, sw=1.6, dash='3 3', o=0)
    sc.arrow('arr-f2', 208, 148, 208, 97, color=PURPLE, sw=1.6, dash='3 3', o=0)

    # Signal tokens moving along input wires
    sc.circle('sig-t', 141, 50, 4, fill=BLUE, o=0)
    sc.circle('sig-a', 141, 100, 4, fill=RED, o=0)

    # Labels (6 total)
    sc.text('t-t', 77, 30 + 18 + 5, bi('Training: ?', '培训：？'), size=13, color=GREY, weight=700, o=0)
    sc.text('t-a', 77, 84 + 18 + 5, bi('Approval: ?', '主管批准：？'), size=13, color=GREY, weight=700, o=0)
    sc.text('t-gate', 208, 56 + 19 + 5, bi('Both yes?', '两者都真？'), size=13, color=TEAL, weight=700, o=0)
    sc.text('t-out', 329, 56 + 19 + 5, bi('Entry: ?', '准入：？'), size=13, color=GREY, weight=700, o=0)

    sc.text('t-world', 200, 148 + 25 + 5,
            bi('? Outside the rule: record current? emergency rule?',
               '？推算之外：记录真有效？主管有权限？有紧急规则？'),
            size=13, color=PURPLE, weight=700, o=0)

    sc.text('bt', 200, 218 + 20 + 5,
            bi('Symbol rules settle the step ✓, not real facts ?',
               '符号规则能算清步骤 ✓，却核实不了现实事实 ？'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Workshop rule — both training and approval required
    sc.change(bi('Take a workshop rule: a person may enter only when training is current and a supervisor has approved access.',
                 '看一条车间规则：只有培训仍在有效期内，而且主管已经批准，才允许进入。'), {
        'b-t': {'o': 1}, 't-t': {'o': 1},
        'b-a': {'o': 1}, 't-a': {'o': 1},
        'w-t': {'o': 1}, 'w-a': {'o': 1}, 'w-out': {'o': 1},
        'b-gate': {'o': 1, 'stroke': YELLOW}, 't-gate': {'o': 1, 'fill': YELLOW},
        'b-out': {'o': 1}, 't-out': {'o': 1},
    })

    # Step 2: Record one case — training is Yes, approval is No
    sc.change(bi('Write down one case as clear inputs: training is current (Yes), while supervisor approval is missing (No).',
                 '把一种具体情况写成明确的输入：培训有效，但没有拿到主管批准。'), {
        'b-gate': {'stroke': TEAL}, 't-gate': {'fill': TEAL},
        'b-t': {'stroke': YELLOW}, 't-t': {'fill': YELLOW, 'text': bi('✓ Training: Yes', '✓ 培训：有效')},
        'b-a': {'stroke': YELLOW}, 't-a': {'fill': YELLOW, 'text': bi('✗ Approval: No', '✗ 批准：无')},
        'sig-t': {'o': 1, 'fill': YELLOW}, 'sig-a': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Signals travel into gate; rule settles result
    sc.change(bi('Once those inputs are fixed, checking the rule needs no debate: Yes combined with No gives a clear "No entry."',
                 '一旦输入给定，按规则推算就毫无争议：“有效”配“无批准”，必然得出“不准进入”。'), {
        'b-t': {'stroke': BLUE}, 't-t': {'fill': BLUE},
        'b-a': {'stroke': RED}, 't-a': {'fill': RED},
        'w-t': {'stroke': BLUE}, 'w-a': {'stroke': RED},
        'sig-t': {'cx': 159, 'cy': 66, 'fill': BLUE},
        'sig-a': {'cx': 159, 'cy': 84, 'fill': RED},
        'w-out': {'stroke': YELLOW},
        'b-out': {'stroke': YELLOW},
        't-out': {'fill': YELLOW, 'text': bi('✗ No entry', '✗ 不准进入')},
    })

    # Step 4: Upstream empirical & modeling questions remain outside the rule check
    sc.change(bi('Yet the rule table cannot check whether the training record is up to date, the supervisor had authority, or an emergency rule applies.',
                 '但规则表自己查不了培训记录是否过期、主管有没有权限，或者此刻是否该按紧急规则放行。'), {
        'w-out': {'stroke': RED}, 'b-out': {'stroke': RED}, 't-out': {'fill': RED},
        'b-world': {'o': 1, 'stroke': YELLOW},
        't-world': {'o': 1, 'fill': YELLOW},
        'arr-f1': {'o': 1, 'stroke': YELLOW},
        'arr-f2': {'o': 1, 'stroke': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Leibniz hoped symbols could turn disputes into calculations—that may settle the rule step, while leaving facts and rule choices open.',
                 '莱布尼茨设想用符号推算平息争论——这能消除推算步骤上的分歧，却替不了核实事实和选择规则。'), {
        'b-world': {'stroke': PURPLE}, 't-world': {'fill': PURPLE},
        'arr-f1': {'stroke': PURPLE}, 'arr-f2': {'stroke': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['calculus-vs-facts'] = scene_calculus_vs_facts().write(OUT, 'calculus-vs-facts')
print(json.dumps(dims))
