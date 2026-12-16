import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('beam-search')
beam_search = ns['beam_search']
greedy_trap = ns['greedy_trap']
exp = ns['exp']

r0 = greedy_trap(())
pa, pb = r0['A'], r0['B']                                   # 0.6, 0.4
res1 = beam_search(greedy_trap, 1)
res2 = beam_search(greedy_trap, 2)
p_w1 = round(exp(res1['log_probability']), 2)               # 0.3
p_w2 = round(exp(res2['log_probability']), 2)               # 0.4
p_ax = round(pa * greedy_trap(('A',))['x'], 2)              # 0.3

OUT = R / 'public' / 'anim' / 'beam-search'
dims = {}


def scene_beam_width_vs_greedy():
    sc = Scene(bi('Keeping several unfinished choices alive',
                  '同时保留几个没写完的候选'), h=298)

    # Top-left beam width badge
    sc.rect('mode-b', 16, 14, 134, 30, fill='#172136', stroke=BLUE, sw=1.5, rx=7, o=0)
    sc.text('mode-t', 83, 14 + 15 + 5,
            bi('keep top 1', '只留前 1 个'),
            size=13, color=BLUE, weight=700, o=0)

    # Arrows between columns (drawn before boxes)
    sc.arrow('e-sa', 76, 125, 114, 82, color=BLUE, width=2.2, o=0)
    sc.arrow('e-sb', 76, 137, 114, 182, color=BLUE, width=2.2, o=0)
    sc.arrow('e-aae', 214, 76, 252, 54, color=BLUE, width=2.0, o=0)
    sc.arrow('e-aax', 214, 88, 252, 114, color=GREY, width=1.8, o=0)
    sc.arrow('e-bbe', 214, 183, 252, 183, color=TEAL, width=2.4, o=0)

    # Start box
    sc.rect('b-st', 16, 114, 60, 34, fill='#172136', stroke=GREY, sw=1.5, rx=7, o=0)
    sc.text('t-st', 46, 114 + 17 + 5, bi('start', '起点'),
            size=13, color=WHITE, weight=700, o=0)

    # Round 1 prefix boxes
    sc.rect('b-a', 116, 65, 98, 34, fill='#172136', stroke=BLUE, sw=1.6, rx=7, o=0)
    sc.text('t-a', 165, 65 + 17 + 5, f'A ({pa:.1f})',
            size=13, color=BLUE, weight=700, o=0)

    sc.rect('b-b', 116, 166, 98, 34, fill='#172136', stroke=BLUE, sw=1.6, rx=7, o=0)
    sc.text('t-b', 165, 166 + 17 + 5, f'B ({pb:.1f})',
            size=13, color=BLUE, weight=700, o=0)

    # Round 2 boxes
    sc.rect('b-ae', 254, 36, 130, 34, fill='#172136', stroke=BLUE, sw=1.6, rx=7, o=0)
    sc.text('t-ae', 319, 36 + 17 + 5,
            bi(f'A + end ({p_w1:.1f})', f'A + 结束 ({p_w1:.1f})'),
            size=13, color=BLUE, weight=700, o=0)

    sc.rect('b-ax', 254, 98, 130, 34, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)
    sc.text('t-ax', 319, 98 + 17 + 5, f'A + x ({p_ax:.1f})',
            size=13, color=GREY, weight=700, o=0)

    sc.rect('b-be', 254, 166, 130, 34, fill='#172136', stroke=TEAL, sw=1.8, rx=7, o=0)
    sc.text('t-be', 319, 166 + 17 + 5,
            bi(f'✓ B + end ({p_w2:.1f})', f'✓ B + 结束 ({p_w2:.1f})'),
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 244, 372, 36, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bar-txt', 200, 244 + 18 + 5,
            bi('Top-2 beam saves B (0.4 > 0.3); cut paths stay lost',
               '保留前 2 名救回 B（0.4 > 0.3）；被剪掉的前缀无法恢复'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: First-step probabilities A=0.6, B=0.4
    sc.change(bi(f'In this made-up example, from the start, first word A has probability {pa:.1f} while B has probability {pb:.1f}.',
                 f'在这个虚构的小例子里，从起点出发，开头选 A 的概率为 {pa:.1f}，选 B 的概率为 {pb:.1f}。'), {
        'b-st': {'o': 1}, 't-st': {'o': 1},
        'e-sa': {'o': 1, 'stroke': YELLOW}, 'e-sb': {'o': 1, 'stroke': YELLOW},
        'b-a': {'o': 1, 'stroke': YELLOW}, 't-a': {'o': 1, 'fill': YELLOW},
        'b-b': {'o': 1, 'stroke': YELLOW}, 't-b': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Width 1 (greedy) keeps A and cuts B
    sc.change(bi(f'At width 1 (greedy choice), only top scorer A ({pa:.1f}) survives round 1; B ({pb:.1f}) is discarded.',
                 f'束宽为 1（贪心选择）时，第 1 轮只留最高分 A（{pa:.1f}），直接丢弃 B（{pb:.1f}）。'), {
        'mode-b': {'o': 1, 'stroke': YELLOW}, 'mode-t': {'o': 1, 'fill': YELLOW},
        'e-sa': {'stroke': BLUE}, 'b-a': {'stroke': BLUE}, 't-a': {'fill': BLUE},
        'e-sb': {'stroke': RED, 'dash': '4 3'},
        'b-b': {'stroke': YELLOW},
        't-b': {'fill': YELLOW, 'text': f'✕ B ({pb:.1f})'},
    })

    # Step 3: A splits in half -> best complete sequence under width 1 is only 0.3
    sc.change(bi(f'Next, A splits equally into two branches of {p_w1:.1f} each, so width 1 finishes with probability {p_w1:.1f}.',
                 f'随后 A 平分为两条各 {p_w1:.1f} 的分支，束宽 1 最终只能拿到概率 {p_w1:.1f} 的答案。'), {
        'mode-b': {'stroke': BLUE}, 'mode-t': {'fill': BLUE},
        'b-b': {'stroke': RED, 'o': 0.5}, 't-b': {'fill': RED, 'o': 0.5},
        'e-sb': {'o': 0.4},
        'e-aae': {'o': 1, 'stroke': YELLOW}, 'e-aax': {'o': 1, 'stroke': YELLOW},
        'b-ae': {'o': 1, 'stroke': YELLOW}, 't-ae': {'o': 1, 'fill': YELLOW},
        'b-ax': {'o': 1, 'stroke': YELLOW}, 't-ax': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Width 2 keeps BOTH A (0.6) and B (0.4) alive in round 1
    sc.change(bi(f'Now widen the beam to 2: both A ({pa:.1f}) and B ({pb:.1f}) stay alive after round 1.',
                 f'把束宽扩大到 2：第 1 轮后 A（{pa:.1f}）与 B（{pb:.1f}）都得以保留。'), {
        'mode-b': {'stroke': YELLOW},
        'mode-t': {'fill': YELLOW, 'text': bi('keep top 2', '保留前 2 个')},
        'e-aae': {'stroke': BLUE}, 'e-aax': {'stroke': GREY},
        'b-ae': {'stroke': BLUE}, 't-ae': {'fill': BLUE},
        'b-ax': {'stroke': DIM}, 't-ax': {'fill': GREY},
        'e-sb': {'o': 1, 'stroke': YELLOW, 'dash': 'none'},
        'b-b': {'o': 1, 'stroke': YELLOW},
        't-b': {'o': 1, 'fill': YELLOW, 'text': f'B ({pb:.1f})'},
    })

    # Step 5: B finishes immediately at 0.4, beating A's 0.3
    sc.change(bi(f'In round 2, B ends directly with probability {p_w2:.1f}, beating A\'s {p_w1:.1f} branches to win.',
                 f'第 2 轮中 B 直接结束，保持概率 {p_w2:.1f}，击败 A 的 {p_w1:.1f} 分支胜出。'), {
        'mode-b': {'stroke': BLUE}, 'mode-t': {'fill': BLUE},
        'e-sb': {'stroke': TEAL}, 'b-b': {'stroke': TEAL}, 't-b': {'fill': TEAL},
        'b-ae': {'stroke': RED}, 't-ae': {'fill': RED, 'text': bi(f'✕ A + end ({p_w1:.1f})', f'✕ A + 结束 ({p_w1:.1f})')},
        'b-ax': {'stroke': RED}, 't-ax': {'fill': RED, 'text': f'✕ A + x ({p_ax:.1f})'},
        'e-bbe': {'o': 1, 'stroke': YELLOW},
        'b-be': {'o': 1, 'stroke': YELLOW},
        't-be': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: Takeaway (keep the article's hedge that wider beams still discard branches and do not guarantee optimality)
    sc.change(bi('Keeping several unfinished prefixes delays commitment, though pruning early still gives no guarantee of the best whole sequence.',
                 '保留多个未完前缀能推迟过早拍板，但中途剪枝仍不保证一定找到全局最优序列。'), {
        'e-bbe': {'stroke': TEAL}, 'b-be': {'stroke': TEAL}, 't-be': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims['beam-width-vs-greedy'] = scene_beam_width_vs_greedy().write(OUT, 'beam-width-vs-greedy')
print(json.dumps(dims))
