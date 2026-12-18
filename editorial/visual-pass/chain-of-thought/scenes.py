import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('chain-of-thought')
res = ns['demo']()

p_first = [0.55, 0.45]
table = np.array(res['joint'], dtype=float)          # [[0.33, 0.22], [0.045, 0.405]]
marg = [float(x) for x in res['answer_marginal']]    # [0.375, 0.625]
p_9_18 = float(table[0, 0])                          # 0.33
p_9_16 = float(table[0, 1])                          # 0.22
p_8_18 = float(table[1, 0])                          # 0.045
p_8_16 = float(table[1, 1])                          # 0.405
valid_mass = float(res['valid_trace_mass'])          # 0.33
lucky_mass = float(res['invalid_but_correct_mass'])  # 0.045

OUT = R / 'public' / 'anim' / 'chain-of-thought'
dims = {}


def scene_path_tree_vs_answer():
    sc = Scene(bi('How four step-by-step paths split and merge',
                  '四条分步路径如何分叉与汇总'), h=306)

    # Columns: x_start=34, x_mid=122, x_path=232, x_ans=346
    # Start node (12 - 3, x 2)
    sc.rect('n-st', 14, 110, 48, 32, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('t-st', 38, 131, '12', size=14, fill=WHITE, weight=700, o=0)

    # Intermediate step nodes: 9 (0.55 ✓) at y=74, 8 (0.45 ✗) at y=166
    sc.arrow('e-s9', 62, 120, 90, 92, stroke=TEAL, width=1.8, o=0)
    sc.arrow('e-s8', 62, 132, 90, 168, stroke=RED, width=1.8, o=0)

    sc.rect('n-9', 92, 72, 72, 30, fill='#172136', stroke=TEAL, sw=1.5, rx=6, o=0)
    sc.text('t-9', 128, 92, f'9 ({p_first[0]:.2f} ✓)', size=13, fill=TEAL, weight=700, o=0)

    sc.rect('n-8', 92, 158, 72, 30, fill='#172136', stroke=RED, sw=1.5, rx=6, o=0)
    sc.text('t-8', 128, 178, f'8 ({p_first[1]:.2f} ✗)', size=13, fill=RED, weight=700, o=0)

    # Four complete paths: y centers at 52, 98, 148, 194
    py = [52, 98, 148, 194]
    p_specs = [
        ('p0', 9, 18, f'9→18: {p_9_18:.2f} ✓', TEAL, 82),
        ('p1', 9, 16, f'9→16: {p_9_16:.2f} ✗', GREY, 92),
        ('p2', 8, 18, f'8→18: {p_8_18:.3f} ✗', PURPLE, 168),
        ('p3', 8, 16, f'8→16: {p_8_16:.3f} ✗', RED, 178),
    ]
    for pid, _, _, lbl, col, sy in p_specs:
        idx = int(pid[1])
        yc = py[idx]
        sc.arrow(f'ep-{idx}', 164, sy, 184, yc, stroke=col, width=1.6, o=0)
        sc.rect(f'rp-{idx}', 186, yc - 14, 102, 28, fill='#172136', stroke=col, sw=1.4, rx=5, o=0)
        sc.text(f'tp-{idx}', 237, yc + 5, lbl, size=13, fill=WHITE, weight=700, o=0)

    # Final summed answers: 18 (0.375) at y=76, 16 (0.625) at y=172
    sc.line('m-0', 288, py[0], 312, 74, stroke=TEAL, width=1.5, o=0)
    sc.line('m-2', 288, py[2], 312, 80, stroke=PURPLE, width=1.5, dash='3 2', o=0)
    sc.line('m-1', 288, py[1], 312, 168, stroke=GREY, width=1.5, o=0)
    sc.line('m-3', 288, py[3], 312, 176, stroke=RED, width=1.5, o=0)

    sc.rect('ans-18', 312, 56, 74, 42, fill='#172136', stroke=TEAL, sw=1.5, rx=6, o=0)
    sc.text('ta-18', 349, 73, '18 ✓', size=13, fill=TEAL, weight=700, o=0)
    sc.text('tv-18', 349, 91, f'{marg[0]:.3f}', size=13, fill=WHITE, weight=700, o=0)

    sc.rect('ans-16', 312, 152, 74, 42, fill='#172136', stroke=RED, sw=1.5, rx=6, o=0)
    sc.text('ta-16', 349, 169, '16 ✗', size=13, fill=RED, weight=700, o=0)
    sc.text('tv-16', 349, 187, f'{marg[1]:.3f}', size=13, fill=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 18 + 5,
            bi('Right answer (0.375) ≠ valid steps (0.33)',
               '答案正确（0.375）不等于每一步都有效（0.33）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: First step branches 9 (0.55) vs 8 (0.45)
    sc.change(bi(f'In this authored task, step one says 9 items are left (correct, {p_first[0]:.2f}) more often than 8 (wrong, {p_first[1]:.2f}).',
                 f'在这道人为设定的题里，第一步说“剩 9 件”（正确，{p_first[0]:.2f}）的概率高于“剩 8 件”（错误，{p_first[1]:.2f}）。'), {
        'n-st': {'o': 1}, 't-st': {'o': 1},
        'e-s9': {'o': 1, 'stroke': YELLOW}, 'e-s8': {'o': 1},
        'n-9': {'o': 1, 'stroke': YELLOW}, 't-9': {'o': 1, 'fill': YELLOW},
        'n-8': {'o': 1}, 't-8': {'o': 1},
    })

    # Step 2: Four full paths: greedy picks 9->18 (0.33), but 8->16 has highest single path (0.405)
    sc.change(bi(f'Taking the likeliest branch at each step ends on the correct path (chance {p_9_18:.2f}), yet the likeliest whole path is 8→16 ({p_8_16:.3f}).',
                 f'每步都挑最可能的分支，会走上正确路径（概率 {p_9_18:.2f}）；但整条概率最高的路径却是错解 8→16（{p_8_16:.3f}）。'), {
        'e-s9': {'stroke': TEAL}, 'n-9': {'stroke': TEAL}, 't-9': {'fill': TEAL},
        'ep-0': {'o': 1, 'stroke': YELLOW}, 'rp-0': {'o': 1, 'stroke': YELLOW}, 'tp-0': {'o': 1, 'fill': YELLOW},
        'ep-1': {'o': 1}, 'rp-1': {'o': 1}, 'tp-1': {'o': 1},
        'ep-2': {'o': 1}, 'rp-2': {'o': 1}, 'tp-2': {'o': 1},
        'ep-3': {'o': 1, 'stroke': YELLOW}, 'rp-3': {'o': 1, 'stroke': YELLOW}, 'tp-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Summing paths by final answer gives 0.375 for 18 and 0.625 for 16
    sc.change(bi(f'Adding paths that share an ending gives {marg[0]:.3f} for right answer 18 and {marg[1]:.3f} for wrong answer 16.',
                 f'把落到同一答案的路径相加，正确答案 18 总概率为 {marg[0]:.3f}，错误答案 16 为 {marg[1]:.3f}。'), {
        'ep-0': {'stroke': TEAL}, 'rp-0': {'stroke': TEAL}, 'tp-0': {'fill': WHITE},
        'ep-3': {'stroke': RED}, 'rp-3': {'stroke': RED}, 'tp-3': {'fill': WHITE},
        'm-0': {'o': 1}, 'm-2': {'o': 1}, 'm-1': {'o': 1}, 'm-3': {'o': 1},
        'ans-18': {'o': 1, 'stroke': YELLOW}, 'ta-18': {'o': 1}, 'tv-18': {'o': 1, 'fill': YELLOW},
        'ans-16': {'o': 1, 'stroke': YELLOW}, 'ta-16': {'o': 1}, 'tv-16': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Lucky wrong trace 8->18 (0.045) separates answer check (0.375) from step check (0.33)
    sc.change(bi(f'One wrong branch still lands on 18 ({lucky_mass:.3f}), so checking only the answer ({marg[0]:.3f}) scores more than checking every step ({valid_mass:.2f}).',
                 f'一条错误分支也撞对了 18（{lucky_mass:.3f}），所以只查答案（{marg[0]:.3f}）比逐步检查（{valid_mass:.2f}）得分更高。'), {
        'ans-18': {'stroke': TEAL}, 'tv-18': {'fill': WHITE},
        'ans-16': {'stroke': RED}, 'tv-16': {'fill': WHITE},
        'ep-2': {'stroke': YELLOW}, 'rp-2': {'stroke': YELLOW}, 'tp-2': {'fill': YELLOW},
        'm-2': {'stroke': YELLOW, 'sw': 2.2},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small authored tree, greedy choice, top path, top summed answer, and valid steps are four separate checks.',
                 '在这个人为构造的小树里，贪心解、最高单链、最高汇总答案与步骤有效是四件不同的事。'), {
        'ep-2': {'stroke': PURPLE}, 'rp-2': {'stroke': PURPLE}, 'tp-2': {'fill': WHITE},
        'm-2': {'stroke': PURPLE, 'sw': 1.5},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['path-tree-vs-answer'] = scene_path_tree_vs_answer().write(OUT, 'path-tree-vs-answer')
print(json.dumps(dims))
