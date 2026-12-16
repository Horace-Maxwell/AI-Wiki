import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'hilbert-program'
dims = {}


def scene_proof_checking_vs_consistency():
    sc = Scene(bi('Checking one proof vs. trusting all the rules',
                  '查对一段证明 ≠ 整套规则不会自相矛盾'), h=274)

    # All rects created first
    sc.rect('b-sys', 16, 26, 188, 166, fill='#131d31', stroke=DIM, sw=1.4, rx=9, o=0)
    sc.rect('b-p', 24, 62, 74, 38, fill='#17243d', stroke=BLUE, sw=1.4, rx=7, o=0)
    sc.rect('b-q', 116, 62, 80, 38, fill='#17243d', stroke=BLUE, sw=1.4, rx=7, o=0)
    # Axiom not-Q starts slightly left (o=0) and slides into place in step 3
    sc.rect('b-nq', 24, 134, 134, 38, fill='#17243d', stroke=PURPLE, sw=1.4, rx=7, o=0)

    sc.rect('b-chk', 214, 44, 170, 56, fill='#172136', stroke=TEAL, sw=1.4, rx=8, o=0)
    sc.rect('b-con', 214, 118, 170, 56, fill='#172136', stroke=TEAL, sw=1.4, rx=8, o=0)
    sc.rect('bar', 16, 214, 368, 42, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)

    # Rule arrow P -> Q and contradiction link Q <-> not-Q
    sc.arrow('arr-pq', 98, 81, 114, 81, color=BLUE, sw=1.8, o=0)
    sc.line('ln-clash', 156, 100, 156, 134, color=RED, sw=2.2, dash='3 3', o=0)

    # Labels (7 total)
    sc.text('h-sys', 110, 47, bi('Rule set', '规则系统内部'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('t-p', 61, 62 + 19 + 5, bi('Start: P', '起点 P'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('t-q', 156, 62 + 19 + 5, bi('Proved: Q', '推出 Q'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('t-nq', 91, 134 + 19 + 5, bi('Added: not-Q', '新增起点：非 Q'),
            size=13, color=PURPLE, weight=700, o=0)

    sc.text('t-chk', 299, 44 + 28 + 5,
            bi('✓ Proof P→Q: valid', '✓ 这段 P→Q：有效'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('t-con', 299, 118 + 28 + 5,
            bi('✓ No clash (P, Q)', '✓ 无矛盾：仅 P, Q'),
            size=13, color=TEAL, weight=700, o=0)

    sc.text('bt', 200, 214 + 21 + 5,
            bi('One valid proof ✓ does not prove rules clash-free',
               '一段证明查对 ✓，不代表整套规则没有矛盾'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Local proof checking of [P, Q] inside the tiny P/Q system
    sc.change(bi('Start with a tiny rule set: given P (an axiom, or starting fact) and the rule "from P, conclude Q," checking P → Q is quick and finite.',
                 '先看一个极小的规则集：把 P 当作给定起点（公理），配规则“由 P 推出 Q”，核对 P → Q 只需查两步。'), {
        'b-sys': {'o': 1}, 'h-sys': {'o': 1},
        'b-p': {'o': 1}, 't-p': {'o': 1},
        'arr-pq': {'o': 1, 'stroke': YELLOW},
        'b-q': {'o': 1, 'stroke': YELLOW}, 't-q': {'o': 1, 'fill': YELLOW},
        'b-chk': {'o': 1, 'stroke': YELLOW}, 't-chk': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Exhaustive check of the tiny 2-symbol system (outside arithmetic's scope)
    sc.change(bi('Because this toy system is so small, we can check every path and see it produces only P and Q—no contradiction (unlike full arithmetic).',
                 '这个小例子足够简单，把所有推法列完也只得出 P 和 Q，没有矛盾（但真正的算术系统没法这样穷举）。'), {
        'arr-pq': {'stroke': BLUE}, 'b-q': {'stroke': BLUE}, 't-q': {'fill': BLUE},
        'b-chk': {'stroke': TEAL}, 't-chk': {'fill': TEAL},
        'b-con': {'o': 1, 'stroke': YELLOW}, 't-con': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Add new axiom not-Q; the original derivation P -> Q still passes local checks!
    sc.change(bi('Now add a new starting rule, "not-Q." Our old two-line proof of Q from P still passes the exact same step-by-step check!',
                 '现在再加一条新起点“非 Q”。原先从 P 推出 Q 的那两步证明，照样能通过一模一样的逐步检查！'), {
        'b-con': {'stroke': DIM}, 't-con': {'fill': GREY},
        'b-nq': {'o': 1, 'x': 62, 'stroke': YELLOW},
        't-nq': {'o': 1, 'x': 129, 'fill': YELLOW},
        'b-chk': {'stroke': YELLOW}, 't-chk': {'fill': YELLOW},
    })

    # Step 4: Global consistency flips to contradiction (Q and not-Q)
    sc.change(bi('Yet the enlarged rule set now proves both Q and not-Q. Checking one valid proof did not show the whole rule set is free of contradictions.',
                 '可扩大后的规则集却同时推出了 Q 和“非 Q”。查对某一段证明，并不等于证明整套规则不会自相矛盾。'), {
        'b-nq': {'stroke': PURPLE}, 't-nq': {'fill': PURPLE},
        'b-chk': {'stroke': TEAL}, 't-chk': {'fill': TEAL},
        'ln-clash': {'o': 1, 'stroke': YELLOW},
        'b-con': {'stroke': YELLOW},
        't-con': {'fill': YELLOW,
                  'text': bi('✗ Clash: Q & not-Q', '✗ 矛盾：Q 与非 Q')},
    })

    # Step 5: Takeaway
    sc.change(bi('Hilbert separated two jobs: checking one proof step by step inside a system, and stepping outside to prove the rules never contradict.',
                 '希尔伯特把两件事分得很清：在规则里一步步核对某段证明，和站在规则外证明整套规则永远不会导出矛盾。'), {
        'ln-clash': {'stroke': RED},
        'b-con': {'stroke': RED}, 't-con': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['proof-checking-vs-consistency'] = scene_proof_checking_vs_consistency().write(OUT, 'proof-checking-vs-consistency')
print(json.dumps(dims))
