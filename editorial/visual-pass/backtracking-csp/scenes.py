import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('backtracking-csp')
backtrack = ns['backtrack']
DOMAINS = ns['DOMAINS']
CONSTRAINTS = ns['CONSTRAINTS']

res_good = backtrack(DOMAINS, CONSTRAINTS, ('A', 'B', 'C', 'D'))
res_late = backtrack(DOMAINS, CONSTRAINTS, ('D', 'B', 'C', 'A'))
assert len(res_good['solutions']) == len(res_late['solutions']) == 15

first = res_good['solutions'][0]
assert (first['A'], first['B'], first['C'], first['D']) == (0, 1, 1, 0)

skipped_cd = len(DOMAINS['C']) * len(DOMAINS['D'])
chk_good = res_good['checks']
chk_late = res_late['checks']
n_sol = len(res_good['solutions'])

OUT = R / 'public' / 'anim' / 'backtracking-csp'


def scene_early_conflict_and_order():
    sc = Scene(bi('Cutting dead branches early in search',
                  '在搜索中尽早剪掉冲突分支'), h=274)

    # Tree edges
    sc.arrow('e-ab0', 176, 38, 118, 62, stroke=GREY, width=2, o=0)
    sc.line('e-skip', 106, 88, 106, 112, stroke=RED, width=1.8, dash='4 3', o=0)
    sc.arrow('e-ab1', 224, 38, 282, 62, stroke=GREY, width=2, o=0)
    sc.arrow('e-b1c1', 294, 88, 294, 108, stroke=GREY, width=2, o=0)
    sc.arrow('e-c1d0', 294, 134, 294, 154, stroke=GREY, width=2, o=0)

    # Tree boxes (drawn before texts)
    sc.rect('a-box', 162, 12, 76, 26, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b0-box', 62, 62, 88, 26, fill='#2a1a22', stroke=RED, sw=1.8, rx=7, o=0)
    sc.rect('sk-box', 36, 112, 140, 34, fill='#1e1824', stroke=RED, sw=1.5, dash='4 3', rx=7, o=0)

    sc.rect('b1-box', 250, 62, 88, 26, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('c1-box', 250, 108, 88, 26, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('d0-box', 244, 154, 100, 26, fill='#172136', stroke=TEAL, sw=1.8, rx=7, o=0)

    # Order-comparison bars at bottom
    bw_max = 156.0
    bw_good = round(bw_max * chk_good / chk_late, 2)
    bx = 128
    sc.rect('bar-g', bx, 204, 4, 20, fill=TEAL, rx=4, o=0)
    sc.rect('bar-l', bx, 236, 4, 20, fill=RED, rx=4, o=0)

    # Texts
    sc.text('a-txt', 200, 30, f'A: {first["A"]}', size=14, fill=WHITE, weight=700, o=0)
    sc.text('b0-txt', 106, 80, f'B: {first["A"]} ✗', size=14, fill=RED, weight=700, o=0)
    sc.text('sk-txt', 106, 134,
            bi(f'skip {skipped_cd} C,D pairs ✗', f'跳过 {skipped_cd} 种 C,D ✗'),
            size=13, fill=RED, weight=700, o=0)

    sc.text('b1-txt', 294, 80, f'B: {first["B"]}', size=14, fill=WHITE, weight=700, o=0)
    sc.text('c1-txt', 294, 126, f'C: {first["C"]}', size=14, fill=WHITE, weight=700, o=0)
    sc.text('d0-txt', 294, 172, f'D: {first["D"]} ✓', size=14, fill=TEAL, weight=700, o=0)

    sc.text('lbl-g', bx - 8, 219, 'A,B,C,D', size=13, fill=GREY, anchor='end', weight=700, o=0)
    sc.text('lbl-l', bx - 8, 251, 'D,B,C,A', size=13, fill=GREY, anchor='end', weight=700, o=0)
    sc.text('val-g', bx + bw_good + 8, 219,
            bi(f'{chk_good} checks ✓', f'{chk_good} 次检查 ✓'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.text('val-l', bx + bw_max + 8, 251,
            bi(f'{chk_late} checks', f'{chk_late} 次检查'),
            size=13, fill=RED, anchor='start', weight=700, o=0)

    # Step 1: A = 0, try B = 0 -> immediate A != B failure
    sc.change(bi(f'Assign A to slot {first["A"]}, then try B at {first["A"]}: the shared-host rule fails right away.',
                 f'先把 A 设为时段 {first["A"]}，再试 B 取 {first["A"]}：共用主持人规则当场冲突。'), {
        'a-box': {'o': 1}, 'a-txt': {'o': 1},
        'e-ab0': {'o': 1, 'stroke': YELLOW},
        'b0-box': {'o': 1, 'stroke': YELLOW},
        'b0-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Prune all 6 (C, D) extensions under B = 0
    sc.change(bi(f'No choice of C and D can repair that clash, so backtracking skips all {skipped_cd} schedules below it.',
                 f'后续无论怎样选 C 和 D 都修不好这处冲突，回溯直接跳过下面全部 {skipped_cd} 种组合。'), {
        'e-ab0': {'stroke': RED},
        'b0-box': {'stroke': RED}, 'b0-txt': {'fill': RED},
        'e-skip': {'o': 1, 'stroke': YELLOW},
        'sk-box': {'o': 1, 'stroke': YELLOW},
        'sk-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Backtrack to B = 1 -> C = 1 -> D = 0
    sc.change(bi(f'Undo B and try slot {first["B"]}: extending C to {first["C"]} and D to {first["D"]} reaches a complete valid schedule.',
                 f'撤回 B 改试时段 {first["B"]}，继续取 C 为 {first["C"]}、D 为 {first["D"]}，得到第一个完整合法排程。'), {
        'e-skip': {'stroke': RED},
        'sk-box': {'stroke': RED, 'o': 0.65}, 'sk-txt': {'fill': RED, 'o': 0.65},
        'e-ab1': {'o': 1, 'stroke': YELLOW},
        'e-b1c1': {'o': 1, 'stroke': YELLOW},
        'e-c1d0': {'o': 1, 'stroke': YELLOW},
        'b1-box': {'o': 1, 'stroke': YELLOW}, 'b1-txt': {'o': 1, 'fill': YELLOW},
        'c1-box': {'o': 1, 'stroke': YELLOW}, 'c1-txt': {'o': 1, 'fill': YELLOW},
        'd0-box': {'o': 1, 'stroke': YELLOW}, 'd0-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Variable order comparison (32 checks vs 81 checks for all 15 solutions)
    sc.change(bi(f'Putting A first finds all {n_sol} schedules in {chk_good} rule checks; putting A last delays checks to {chk_late}.',
                 f'把 A 排最前只需 {chk_good} 次规则检查就能找齐 {n_sol} 个解；把 A 排最后则需 {chk_late} 次。'), {
        'e-ab1': {'stroke': TEAL}, 'e-b1c1': {'stroke': TEAL}, 'e-c1d0': {'stroke': TEAL},
        'b1-box': {'stroke': TEAL}, 'b1-txt': {'fill': WHITE},
        'c1-box': {'stroke': TEAL}, 'c1-txt': {'fill': WHITE},
        'd0-box': {'stroke': TEAL}, 'd0-txt': {'fill': TEAL},
        'lbl-g': {'o': 1}, 'lbl-l': {'o': 1},
        'bar-g': {'o': 1, 'width': bw_good, 'fill': YELLOW},
        'bar-l': {'o': 1, 'width': bw_max, 'fill': YELLOW},
        'val-g': {'o': 1, 'fill': YELLOW},
        'val-l': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Checking finished rules early cuts dead branches fast; variable order changes the work, not the valid answers.',
                 '尽早检查已填齐的规则能快速剪掉死分支；变量顺序只改变工作量，不改变合法解集合。'), {
        'bar-g': {'fill': TEAL}, 'val-g': {'fill': TEAL},
        'bar-l': {'fill': RED}, 'val-l': {'fill': RED},
    })

    return sc


dims = {'early-conflict-and-order': scene_early_conflict_and_order().write(OUT, 'early-conflict-and-order')}
print(json.dumps(dims))
