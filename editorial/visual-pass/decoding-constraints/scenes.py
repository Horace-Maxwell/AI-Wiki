import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('decoding-constraints')
res = ns['demo']()
p_a, p_b, p_x = [float(v) for v in ns['START']]
p_xab = res['global_beam']['probability']
p_abx = res['banked_beam']['probability']
p_xa = ns['probability']((2, 0))
p_ab = ns['probability']((0, 1))

OUT = R / 'public' / 'anim' / 'decoding-constraints'
dims = {}


def scene_global_vs_banked_beam():
    sc = Scene(bi('Why global beam misses the best valid path',
                  '为什么全局束会错过最佳合法路径'), h=298)

    # Column headers: Left = Global (1 slot), Right = Per-state (1 slot / state)
    sc.text('h-glob', 100, 24, bi('Global beam (1 slot)', '全局束（共 1 槽）'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('h-bank', 300, 24, bi('State-banked (1 / state)', '按状态分槽（每态 1 槽）'),
            size=13, color=TEAL, weight=700, o=0)
    sc.line('mid-div', 200, 14, 200, 232, color=DIM, sw=1.4, dash='4 3', o=0)

    # Step 1 boxes (Position 1): X (0.60, s=0) and A (0.35, s=1) on both sides
    # Left side (Global):
    sc.rect('g-x1', 16, 40, 78, 36, fill='#1b2944', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('g-x1t', 55, 63, f'X {p_x:.2f}', size=13, color=WHITE, weight=700, o=0)

    sc.rect('g-a1', 106, 40, 78, 36, fill='#1b2944', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('g-a1t', 145, 63, f'A {p_a:.2f}', size=13, color=WHITE, weight=700, o=0)
    sc.text('g-pruned', 145, 96, bi('pruned ×', '被剪枝 ×'), size=13, color=RED, weight=700, o=0)

    # Right side (State-banked):
    sc.rect('b-x1', 216, 40, 78, 36, fill='#1b2944', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('b-x1t', 255, 63, f'X {p_x:.2f}', size=13, color=WHITE, weight=700, o=0)

    sc.rect('b-a1', 306, 40, 78, 36, fill='#1b2944', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('b-a1t', 345, 63, f'A {p_a:.2f}', size=13, color=WHITE, weight=700, o=0)
    sc.text('b-kept', 336, 98, bi('state 1 ✓', '状态 1 ✓'), size=13, color=TEAL, anchor='end', weight=700, o=0)

    # Position 2 nodes: XA (0.09) on left; XA (0.09) and AB (0.28) on right
    sc.arrow('g-e1', 55, 76, 55, 114, color=GREY, sw=1.8, o=0)
    sc.rect('g-x2', 16, 116, 78, 34, fill='#1b2944', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('g-x2t', 55, 138, f'XA {p_xa:.2f}', size=13, color=WHITE, weight=600, o=0)

    sc.arrow('b-e1', 345, 76, 345, 114, color=TEAL, sw=1.8, o=0)
    sc.rect('b-a2', 306, 116, 78, 34, fill='#1b2944', stroke=TEAL, sw=1.6, rx=6, o=0)
    sc.text('b-a2t', 345, 138, f'AB {p_ab:.2f}', size=13, color=WHITE, weight=600, o=0)

    # Position 3 final outputs: XAB (0.072) on left; ABX (0.224) on right
    sc.arrow('g-e2', 55, 150, 55, 186, color=GREY, sw=1.8, o=0)
    sc.rect('g-x3', 12, 188, 176, 36, fill='#2b1b24', stroke=RED, sw=1.8, rx=6, o=0)
    sc.text('g-x3t', 100, 211, bi(f'XAB: {p_xab:.3f}', f'XAB：{p_xab:.3f}'), size=13, color=RED, weight=700, o=0)

    sc.arrow('b-e2', 345, 150, 345, 186, color=TEAL, sw=1.8, o=0)
    sc.rect('b-a3', 212, 188, 176, 36, fill='#143330', stroke=TEAL, sw=1.8, rx=6, o=0)
    sc.text('b-a3t', 300, 211, bi(f'ABX: {p_abx:.3f} ✓', f'ABX：{p_abx:.3f} ✓'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 244, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 19 + 5,
            bi('Separating slots by constraint state saves A -> ABX',
               '按约束状态分槽，留住了后续胜出的 A -> ABX'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: First token candidates X (0.60) and A (0.35)
    sc.change(bi(f'In this example requiring AB, first token X scores {p_x:.2f} (state 0) and A scores {p_a:.2f} (state 1).',
                 f'在这个要求包含 AB 的例子里，首词元 X 概率为 {p_x:.2f}（状态 0），A 为 {p_a:.2f}（状态 1）。'), {
        'h-glob': {'o': 1}, 'h-bank': {'o': 1}, 'mid-div': {'o': 1},
        'g-x1': {'o': 1, 'stroke': YELLOW}, 'g-x1t': {'o': 1, 'fill': YELLOW},
        'g-a1': {'o': 1, 'stroke': YELLOW}, 'g-a1t': {'o': 1, 'fill': YELLOW},
        'b-x1': {'o': 1, 'stroke': YELLOW}, 'b-x1t': {'o': 1, 'fill': YELLOW},
        'b-a1': {'o': 1, 'stroke': YELLOW}, 'b-a1t': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Global 1-slot beam keeps X and prunes A
    sc.change(bi(f'With one global slot, the search keeps higher-scoring X ({p_x:.2f}) and prunes A ({p_a:.2f}) at step 1.',
                 f'只有一个全局槽位时，搜索在第 1 步留下得分更高的 X（{p_x:.2f}），直接剪掉 A（{p_a:.2f}）。'), {
        'g-x1': {'stroke': BLUE}, 'g-x1t': {'fill': WHITE},
        'b-x1': {'stroke': BLUE}, 'b-x1t': {'fill': WHITE},
        'b-a1': {'stroke': BLUE}, 'b-a1t': {'fill': WHITE},
        'g-a1': {'stroke': YELLOW, 'o': 0.55}, 'g-a1t': {'fill': YELLOW, 'o': 0.7},
        'g-pruned': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: State-banked beam keeps both X (state 0) and A (state 1)
    sc.change(bi('With one slot per automaton state, A stays alive in state 1 alongside X in state 0.',
                 '若每个自动机状态各有一个槽位，状态 1 的 A 与状态 0 的 X 会同时保留。'), {
        'g-a1': {'stroke': RED}, 'g-a1t': {'fill': RED}, 'g-pruned': {'fill': RED},
        'b-a1': {'stroke': YELLOW, 'sw': 2.2}, 'b-a1t': {'fill': YELLOW},
        'b-kept': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Steps 2-3 reveal X -> XA -> XAB (0.072) vs A -> AB -> ABX (0.224)
    sc.change(bi(f'Over steps 2 and 3, X is forced into XAB ({p_xab:.3f}), while the saved A path reaches ABX ({p_abx:.3f}).',
                 f'随后两步里，X 被迫补成 XAB（{p_xab:.3f}），而保留下来的 A 路径走出了 ABX（{p_abx:.3f}）。'), {
        'b-a1': {'stroke': TEAL, 'sw': 1.6}, 'b-a1t': {'fill': WHITE}, 'b-kept': {'fill': TEAL},
        'g-e1': {'o': 1}, 'g-x2': {'o': 1}, 'g-x2t': {'o': 1},
        'g-e2': {'o': 1}, 'g-x3': {'o': 1}, 'g-x3t': {'o': 1},
        'b-e1': {'o': 1, 'stroke': YELLOW}, 'b-a2': {'o': 1, 'stroke': YELLOW}, 'b-a2t': {'o': 1, 'fill': YELLOW},
        'b-e2': {'o': 1, 'stroke': YELLOW}, 'b-a3': {'o': 1, 'stroke': YELLOW}, 'b-a3t': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, a feasible greedy prefix can lose later; grouping slots by constraint state recovers the best valid output.',
                 '在这个小例子里，当前高分的可行前缀后续可能落后；按约束状态分槽可找回最优合法输出。'), {
        'b-e1': {'stroke': TEAL}, 'b-a2': {'stroke': TEAL}, 'b-a2t': {'fill': WHITE},
        'b-e2': {'stroke': TEAL}, 'b-a3': {'stroke': TEAL}, 'b-a3t': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['global-vs-banked-beam'] = scene_global_vs_banked_beam().write(OUT, 'global-vs-banked-beam')
print(json.dumps(dims))
