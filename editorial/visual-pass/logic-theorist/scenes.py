import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'logic-theorist'
dims = {}


def scene_subgoal_chain_and_premises():
    sc = Scene(bi('Proof search needs rules and a starting fact',
                  '证明搜索既要规则，也要存储中的起点'), h=252)

    # Three statement boxes: A -> B -> C
    bw, bh, ny = 84, 38, 88
    xs = [28, 158, 288]
    cxs = [x + bw / 2 for x in xs]

    sc.rect('box-a', xs[0], ny, bw, bh, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.text('txt-a', cxs[0], ny + bh / 2 + 5, bi('fact A ✓', '事实 A ✓'), size=13, color=BLUE, weight=700, o=0)

    sc.rect('box-b', xs[1], ny, bw, bh, fill='#172136', stroke=DIM, sw=1.8, rx=7, o=0)
    sc.text('txt-b', cxs[1], ny + bh / 2 + 5, 'B', size=14, color=GREY, weight=700, o=0)

    sc.rect('box-c', xs[2], ny, bw, bh, fill='#172136', stroke=WHITE, sw=1.8, rx=7, o=0)
    sc.text('txt-c', cxs[2], ny + bh / 2 + 5, bi('goal C', '目标 C'), size=13, color=WHITE, weight=700, o=0)

    # Forward implication arrows (if A -> B, if B -> C)
    sc.arrow('imp-1', xs[0] + bw + 4, ny + 19, xs[1] - 4, ny + 19, color=GREY, width=2.0, o=0)
    sc.text('imp-1-lbl', (xs[0] + bw + xs[1]) / 2, ny - 8, bi('A → B', '若A则B'),
            size=13, color=GREY, weight=600, o=0)

    sc.arrow('imp-2', xs[1] + bw + 4, ny + 19, xs[2] - 4, ny + 19, color=GREY, width=2.0, o=0)
    sc.text('imp-2-lbl', (xs[1] + bw + xs[2]) / 2, ny - 8, bi('B → C', '若B则C'),
            size=13, color=GREY, weight=600, o=0)

    # Backward subgoal arcs above/below
    sc.path('sub-cb', f'M {cxs[2] - 12} {ny + bh + 4} Q {(cxs[1] + cxs[2]) / 2} {ny + bh + 34} {cxs[1] + 12} {ny + bh + 4}',
            stroke=TEAL, width=2.0, dash='4 3', o=0)
    sc.path('sub-ba', f'M {cxs[1] - 12} {ny + bh + 4} Q {(cxs[0] + cxs[1]) / 2} {ny + bh + 34} {cxs[0] + 12} {ny + bh + 4}',
            stroke=TEAL, width=2.0, dash='4 3', o=0)
    sc.text('sub-lbl', W / 2, ny + bh + 42,
            bi('← backward subgoals: C needs B, B needs A', '← 后向子目标：证 C 需 B，证 B 需 A'),
            size=13, color=TEAL, weight=600, o=0)

    # Bottom two outcome chips: with A in memory vs without A in memory
    sc.rect('res-ok', 24, 194, 170, 36, fill='#172136', stroke=TEAL, sw=1.6, rx=7, o=0)
    sc.text('res-ok-t', 109, 194 + 18 + 5,
            bi('with A: C proved ✓', '有 A：证出 C ✓'), size=13, color=TEAL, weight=700, o=0)

    sc.rect('res-no', 206, 194, 170, 36, fill='#172136', stroke=RED, sw=1.6, rx=7, o=0)
    sc.text('res-no-t', 291, 194 + 18 + 5,
            bi('no A: unproved ✗', '缺 A：无法证出 ✗'), size=13, color=RED, weight=700, o=0)

    # Step 1: Memory holds fact A and two implications; target is C
    sc.step(bi('A tiny example of our own. The program’s memory holds fact A and two if-then rules (A gives B, B gives C). The goal is to prove C.',
               '一个我们自己设计的小例子。程序的存储里有事实 A 和两条“若……则……”规则（A 得 B，B 得 C），目标是证明 C。'),
            box__a={'o': 1}, txt__a={'o': 1},
            box__b={'o': 1}, txt__b={'o': 1},
            box__c={'o': 1, 'stroke': YELLOW}, txt__c={'o': 1, 'fill': YELLOW},
            imp__1={'o': 1}, imp__1__lbl={'o': 1},
            imp__2={'o': 1}, imp__2__lbl={'o': 1})

    # Step 2: Backward search sets subgoal B, then subgoal A — found in memory -> C proved!
    sc.step(bi('Work backward from C. To get C we need B; to get B we need A. A is in memory, so C is proved.',
               '从目标 C 倒着推：要得到 C 需要 B，要得到 B 需要 A。存储里正好有 A，所以 C 证出来了。'),
            sub__cb={'o': 1, 'stroke': YELLOW},
            sub__ba={'o': 1, 'stroke': YELLOW},
            sub__lbl={'o': 1, 'fill': YELLOW},
            box__b={'stroke': YELLOW}, txt__b={'fill': YELLOW},
            box__c={'stroke': YELLOW}, txt__c={'text': bi('C proved ✓', '已证出 C ✓'), 'fill': YELLOW},
            res__ok={'o': 1, 'stroke': YELLOW}, res__ok__t={'o': 1, 'fill': YELLOW})

    # Step 3: Remove A from memory -> rules remain, but C cannot be established
    sc.step(bi('Now take A out of memory. The two rules still link A to B to C, but with no starting fact they cannot prove C.',
               '现在把 A 从存储里拿走。两条规则还在，但没有起点事实，就证不出 C。'),
            sub__cb={'stroke': TEAL}, sub__ba={'stroke': TEAL}, sub__lbl={'fill': TEAL},
            res__ok={'stroke': TEAL}, res__ok__t={'fill': TEAL},
            box__a={'stroke': YELLOW, 'dash': '4 3'},
            txt__a={'text': bi('no A ✗', '缺少 A ✗'), 'fill': YELLOW},
            box__b={'stroke': DIM}, txt__b={'fill': GREY},
            box__c={'stroke': YELLOW},
            txt__c={'text': bi('unproved ✗', '无法证出 ✗'), 'fill': YELLOW},
            res__no={'o': 1, 'stroke': YELLOW}, res__no__t={'o': 1, 'fill': YELLOW})

    # Step 4: Final takeaway frame
    sc.step(bi('In this small example, proof search works through subgoals, and whether it succeeds depends on which facts are stored.',
               '在这个小例子里，证明搜索一步步处理子目标，能否成功，取决于存储里有哪些事实。'),
            box__a={'stroke': RED}, txt__a={'fill': RED},
            box__c={'stroke': RED}, txt__c={'fill': RED},
            res__no={'stroke': RED}, res__no__t={'fill': RED})

    return sc


dims['subgoal-chain-and-premises'] = scene_subgoal_chain_and_premises().write(OUT, 'subgoal-chain-and-premises')
print(json.dumps(dims))
