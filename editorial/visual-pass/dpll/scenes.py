import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('dpll')
FORMULA = ns['FORMULA']
restrict = ns['restrict']
dpll = ns['dpll']

r1 = dpll(4, FORMULA, budget=1)
r2 = dpll(4, FORMULA, budget=2, trace=True)
assert r1['verdict'] == 'UNKNOWN' and r1['decisions'] == 1 and r1['conflicts'] == 1
assert r2['verdict'] == 'SAT' and r2['model'] == (True, False, True, True)

# Verify exact residual clauses via the article's restrict() helper
res_f = restrict(FORMULA, -1)
assert res_f == ((2,), (-2,), (-3, 4))
res_f_after_u2 = restrict(res_f, 2)
assert () in res_f_after_u2

res_t = restrict(FORMULA, 1)
assert res_t == ((3,), (-3, 4))
res_t_after_u3 = restrict(res_t, 3)
assert res_t_after_u3 == ((4,),)
assert restrict(res_t_after_u3, 4) == ()

m0, m1, m2, m3 = (int(v) for v in r2['model'])
n_dec = r2['decisions']
n_prop = r2['propagations']

OUT = R / 'public' / 'anim' / 'dpll'


def scene_branch_and_unit_propagation():
    sc = Scene(bi('Propagate forced literals, split on the rest',
                  '先传播必然文字，再在剩余处分支'), h=272)

    lx, rx = 102, 298

    # Tree arrows (drawn before boxes and texts)
    sc.arrow('e-rf', 156, 44, lx + 12, 66, stroke=GREY, width=2, o=0)
    sc.arrow('e-f1', lx, 94, lx, 114, stroke=GREY, width=2, o=0)
    sc.arrow('e-f2', lx, 144, lx, 164, stroke=GREY, width=2, o=0)

    sc.arrow('e-rt', 244, 44, rx - 12, 66, stroke=GREY, width=2, o=0)
    sc.arrow('e-t1', rx, 94, rx, 114, stroke=GREY, width=2, o=0)
    sc.arrow('e-t2', rx, 144, rx, 164, stroke=GREY, width=2, o=0)

    # Boxes (all rects before all texts)
    sc.rect('root-box', 20, 14, 360, 30, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)

    sc.rect('df-box', lx - 62, 66, 124, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('uf-box', lx - 78, 114, 156, 30, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('cf-box', lx - 80, 164, 160, 32, fill='#2a1a22', stroke=RED, sw=1.8, rx=7, o=0)

    sc.rect('dt-box', rx - 62, 66, 124, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('ut-box', rx - 78, 114, 156, 30, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('ct-box', rx - 82, 164, 164, 32, fill='#172136', stroke=TEAL, sw=1.8, rx=7, o=0)

    sc.rect('bar', 20, 218, 360, 34, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)

    # Texts
    sc.text('root-txt', 200, 34,
            '(x₁∨x₂) ∧ (x₁∨¬x₂) ∧ (¬x₁∨x₃) ∧ (¬x₃∨x₄)',
            size=13, fill=WHITE, weight=700, o=0)

    sc.text('df-txt', lx, 85, bi('Try x₁ = 0', '先试 x₁ = 0'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('uf-txt', lx, 134, '(x₂) ∧ (¬x₂)',
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('cf-txt', lx, 185, bi('x₂=1 → empty () ✗', 'x₂=1 → 空子句 () ✗'),
            size=13, fill=RED, weight=700, o=0)

    sc.text('dt-txt', rx, 85, bi('Try x₁ = 1', '再试 x₁ = 1'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('ut-txt', rx, 134, '(x₃) ∧ (¬x₃∨x₄)',
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('ct-txt', rx, 185, 'x₃=1 → x₄=1 ✓',
            size=13, fill=TEAL, weight=700, o=0)

    sc.text('bar-txt', 200, 240,
            bi(f'Witness ({m0},{m1},{m2},{m3}): {n_dec} decisions, {n_prop} forced ✓',
               f'满足解 ({m0},{m1},{m2},{m3})：{n_dec} 次分支，{n_prop} 次被迫传播 ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Root 4-clause CNF has no unit clause -> split on x1
    sc.change(bi('Four 2-literal clauses start with no single-literal (unit) clause, so DPLL splits on x₁ first.',
                 '四条双文字子句起初没有单文字（单位）子句，因此 DPLL 先对 x₁ 分支。'), {
        'root-box': {'o': 1, 'stroke': YELLOW},
        'root-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Left branch x1 = 0 shrinks first two clauses to opposite units (x2) and (~x2)
    sc.change(bi('First try x₁ at 0: dropping false x₁ shrinks the first two clauses into opposite units (x₂) and (¬x₂).',
                 '先试 x₁ 取 0：删去为假的 x₁ 后，前两条子句缩成相反的单位子句 (x₂) 与 (¬x₂)。'), {
        'root-box': {'stroke': BLUE}, 'root-txt': {'fill': WHITE},
        'e-rf': {'o': 1, 'stroke': YELLOW},
        'df-box': {'o': 1, 'stroke': YELLOW}, 'df-txt': {'o': 1, 'fill': YELLOW},
        'e-f1': {'o': 1, 'stroke': YELLOW},
        'uf-box': {'o': 1, 'stroke': YELLOW}, 'uf-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Propagating x2 = 1 creates empty clause () -> conflict on left branch
    sc.change(bi('Forcing x₂ to 1 empties (¬x₂) into a contradiction—yet one failed branch leaves the whole formula unknown.',
                 '单位传播迫使 x₂ 取 1，使 (¬x₂) 变成空子句而冲突；但单侧失败还不能判全式无解。'), {
        'e-rf': {'stroke': RED}, 'e-f1': {'stroke': RED},
        'df-box': {'stroke': RED}, 'df-txt': {'fill': WHITE},
        'uf-box': {'stroke': RED}, 'uf-txt': {'fill': WHITE},
        'e-f2': {'o': 1, 'stroke': YELLOW},
        'cf-box': {'o': 1, 'stroke': YELLOW}, 'cf-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Right branch x1 = 1 starts fresh -> satisfies first 2 clauses, shrinks 3rd to unit (x3)
    sc.change(bi('Start fresh with x₁ at 1: the first two clauses vanish, and (¬x₁ ∨ x₃) shrinks into unit clause (x₃).',
                 '换试全新的 x₁ 取 1：前两条子句直接满足消去，(¬x₁ ∨ x₃) 缩成单位子句 (x₃)。'), {
        'e-f2': {'stroke': RED},
        'cf-box': {'stroke': RED, 'o': 0.75}, 'cf-txt': {'fill': RED, 'o': 0.75},
        'e-rt': {'o': 1, 'stroke': YELLOW},
        'dt-box': {'o': 1, 'stroke': YELLOW}, 'dt-txt': {'o': 1, 'fill': YELLOW},
        'e-t1': {'o': 1, 'stroke': YELLOW},
        'ut-box': {'o': 1, 'stroke': YELLOW}, 'ut-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Unit chain x3 = 1 -> x4 = 1 clears all remaining clauses -> SAT
    sc.change(bi('Unit (x₃) forces x₃ to 1, which shrinks (¬x₃ ∨ x₄) and forces x₄ to 1, clearing every remaining clause.',
                 '单位子句 (x₃) 迫使 x₃ 取 1，进而把第四条缩成单位子句并迫使 x₄ 取 1，清空全部子句。'), {
        'e-rt': {'stroke': TEAL}, 'e-t1': {'stroke': TEAL},
        'dt-box': {'stroke': TEAL}, 'dt-txt': {'fill': WHITE},
        'ut-box': {'stroke': TEAL}, 'ut-txt': {'fill': WHITE},
        'e-t2': {'o': 1, 'stroke': YELLOW},
        'ct-box': {'o': 1, 'stroke': YELLOW}, 'ct-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi(f'In {n_dec} branch choices and {n_prop} forced steps, DPLL finds a solution; UNSAT holds only if both branches fail.',
                 f'仅用 {n_dec} 次分支选择和 {n_prop} 次被迫传播就找到满足解；只有两侧分支都冲突才能判无解。'), {
        'e-t2': {'stroke': TEAL},
        'ct-box': {'stroke': TEAL}, 'ct-txt': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims = {'branch-and-unit-propagation': scene_branch_and_unit_propagation().write(OUT, 'branch-and-unit-propagation')}
print(json.dumps(dims))
