import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('htn-planning')
solve = ns['solve']
ATOMS = ns['ATOMS']
ACTIONS = ns['ACTIONS']
METHODS = ns['METHODS']

ans = solve(ATOMS, ACTIONS, ('prepare',), METHODS, ('powered',), ('prepare',), max_methods=1)
assert ans['status'] == 'found'
assert ans['plan'] == ('calibrate', 'label', 'certify')
assert ans['final'] == ('powered', 'calibrated', 'labelled', 'certified')
assert len(METHODS) == 2 and len(ATOMS) == 4

# Verify first method fails at step 3 (certify) after calibrate deletes labelled
ops = {row[0]: (set(row[1]), set(row[3]), set(row[4])) for row in ACTIONS}
st_m1 = {'powered'}
m1_body = METHODS[0][4]
for act in m1_body[:2]:
    pre, add, dele = ops[act]
    assert pre <= st_m1
    st_m1 = (st_m1 - dele) | add
assert st_m1 == {'powered', 'calibrated'}
assert not (ops[m1_body[2]][0] <= st_m1)

OUT = R / 'public' / 'anim' / 'htn-planning'
dims = {}


def scene_order_and_backtracking():
    sc = Scene(bi('Why task order forces backtracking',
                  '任务顺序不当如何触发回溯'), h=236)

    # Top row: 4 world-state fact badges
    fx = [16, 110, 204, 298]
    fw, fh, fy = 86, 36, 18
    flabels = [
        bi('✓ powered', '✓ 已通电'),
        bi('calibrated', '已校准'),
        bi('labelled', '已贴标签'),
        bi('certified', '已检验'),
    ]
    for i, x in enumerate(fx):
        sc.rect(f'fbox-{i}', x, fy, fw, fh, fill='#162033', stroke=DIM, sw=1.4, rx=6, o=0)
        sc.text(f'ftxt-{i}', x + fw / 2, fy + fh / 2 + 5, flabels[i],
                size=13, color=GREY, weight=600, o=0)

    # Left compound task box
    sc.rect('prep-box', 16, 118, 80, 44, fill='#172136', stroke=BLUE, sw=1.6, rx=7, o=0)
    sc.text('prep-txt', 56, 118 + 22 + 5, bi('prepare', '准备仪器'),
            size=13, color=WHITE, weight=700, o=0)

    # Branch arrows
    sc.arrow('arr-1', 98, 130, 118, 104, stroke=DIM, width=1.8, o=0)
    sc.arrow('arr-2', 98, 150, 118, 176, stroke=DIM, width=1.8, o=0)

    # Recipe 1 (top): label -> calibrate -> certify
    sc.rect('m1-box', 120, 80, 264, 42, fill='#172136', stroke=DIM, sw=1.5, rx=7, o=0)
    sc.text('m1-txt', 252, 80 + 21 + 5,
            bi('label → calibrate → certify', '贴标签 → 校准 → 检验'),
            size=13, color=WHITE, weight=600, o=0)
    sc.rect('m1-bar', 128, 126, 72, 5, fill=YELLOW, rx=2.5, o=0)

    # Recipe 2 (bottom): calibrate -> label -> certify
    sc.rect('m2-box', 120, 158, 264, 42, fill='#172136', stroke=DIM, sw=1.5, rx=7, o=0)
    sc.text('m2-txt', 252, 158 + 21 + 5,
            bi('calibrate → label → certify', '校准 → 贴标签 → 检验'),
            size=13, color=WHITE, weight=600, o=0)
    sc.rect('m2-bar', 128, 204, 72, 5, fill=YELLOW, rx=2.5, o=0)

    # Step 1: Powered instrument and compound task prepare
    sc.change(bi('Start with 1 powered instrument and 1 high-level task: prepare it for inspection.',
                 '从 1 台已通电的仪器和 1 项高层任务“准备仪器”开始。'), {
        'fbox-0': {'o': 1, 'stroke': BLUE, 'fill': '#182b49'},
        'ftxt-0': {'o': 1, 'fill': BLUE},
        'fbox-1': {'o': 1}, 'ftxt-1': {'o': 1},
        'fbox-2': {'o': 1}, 'ftxt-2': {'o': 1},
        'fbox-3': {'o': 1}, 'ftxt-3': {'o': 1},
        'prep-box': {'o': 1, 'stroke': YELLOW},
        'prep-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Expand first recipe; step 1 (label) adds labelled
    sc.change(bi('Try the first recipe of 3 steps: attaching a fresh label turns on the label fact.',
                 '先试第一种 3 步拆解法：贴上新标签，标签状态变为成立。'), {
        'prep-box': {'stroke': BLUE}, 'prep-txt': {'fill': WHITE},
        'arr-1': {'o': 1, 'stroke': YELLOW},
        'm1-box': {'o': 1, 'stroke': YELLOW},
        'm1-txt': {'o': 1},
        'm1-bar': {'o': 1, 'x': 128, 'width': 68, 'fill': YELLOW},
        'fbox-2': {'stroke': YELLOW, 'fill': '#2b2818'},
        'ftxt-2': {'fill': YELLOW, 'text': bi('✓ labelled', '✓ 已贴标签')},
    })

    # Step 3: Step 2 (calibrate) adds calibrated, erases labelled!
    sc.change(bi('Calibrating next succeeds, but calibration strips off the label we just attached.',
                 '接着执行校准虽然成功，却把刚贴好的标签擦掉了。'), {
        'arr-1': {'stroke': GREY},
        'm1-box': {'stroke': GREY},
        'm1-bar': {'x': 208, 'width': 82, 'fill': YELLOW},
        'fbox-1': {'stroke': YELLOW, 'fill': '#2b2818'},
        'ftxt-1': {'fill': YELLOW, 'text': bi('✓ calibrated', '✓ 已校准')},
        'fbox-2': {'stroke': RED, 'fill': '#2b1922'},
        'ftxt-2': {'fill': RED, 'text': bi('✗ labelled', '✗ 标签被擦')},
    })

    # Step 4: Step 3 (certify) fails because labelled is missing
    sc.change(bi('Inspection needs both calibration and a label, so this first recipe fails at step 3.',
                 '检验同时需要已校准和有标签，第一种方案在第 3 步失败。'), {
        'fbox-1': {'stroke': TEAL, 'fill': '#142c2e'},
        'ftxt-1': {'fill': TEAL},
        'm1-bar': {'x': 302, 'width': 74, 'fill': RED},
        'm1-box': {'stroke': YELLOW, 'fill': '#2b1922'},
        'm1-txt': {'fill': YELLOW,
                   'text': bi('✗ label → calibrate → certify', '✗ 贴标签 → 校准 → 检验')},
    })

    # Step 5: Backtrack to initial state and run calibrate -> label in Recipe 2
    sc.change(bi('The planner backtracks to the start and tries recipe 2: calibrate first, then label.',
                 '规划器回退到初始状态，改试第 2 种方案：先校准，再贴标签。'), {
        'm1-box': {'stroke': RED}, 'm1-txt': {'fill': RED},
        'm1-bar': {'o': 0.35},
        'arr-2': {'o': 1, 'stroke': YELLOW},
        'm2-box': {'o': 1, 'stroke': YELLOW},
        'm2-txt': {'o': 1},
        'm2-bar': {'o': 1, 'x': 128, 'width': 162, 'fill': YELLOW},
        'fbox-1': {'stroke': YELLOW, 'fill': '#2b2818'},
        'ftxt-1': {'fill': YELLOW, 'text': bi('✓ calibrated', '✓ 已校准')},
        'fbox-2': {'stroke': YELLOW, 'fill': '#2b2818'},
        'ftxt-2': {'fill': YELLOW, 'text': bi('✓ labelled', '✓ 已贴标签')},
    })

    # Step 6: Certify succeeds; takeaway
    sc.change(bi('Now the label survives for inspection: recipes guide the search, and backtracking fixes bad choices.',
                 '此时标签保留到检验阶段并顺利通过：拆解方案引导搜索，回溯负责纠正错误顺序。'), {
        'arr-2': {'stroke': TEAL},
        'm2-box': {'stroke': TEAL, 'fill': '#142c2e'},
        'm2-txt': {'fill': TEAL,
                   'text': bi('✓ calibrate → label → certify', '✓ 校准 → 贴标签 → 检验')},
        'm2-bar': {'x': 128, 'width': 248, 'fill': TEAL},
        'fbox-1': {'stroke': TEAL, 'fill': '#142c2e'}, 'ftxt-1': {'fill': TEAL},
        'fbox-2': {'stroke': TEAL, 'fill': '#142c2e'}, 'ftxt-2': {'fill': TEAL},
        'fbox-3': {'stroke': TEAL, 'fill': '#142c2e'},
        'ftxt-3': {'fill': TEAL, 'text': bi('✓ certified', '✓ 已检验')},
    })

    return sc


dims['order-and-backtracking'] = scene_order_and_backtracking().write(OUT, 'order-and-backtracking')
print(json.dumps(dims))
