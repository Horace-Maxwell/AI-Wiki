import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('pddl')
load = ns['load']
validate = ns['validate']
model = load(ns['DOMAIN'], ns['PROBLEM'])

r_bad_step = validate(model, ('seal', 'inspect'))
r_bad_goal = validate(model, ('inspect',))
r_valid = validate(model, ('inspect', 'seal'))

assert r_bad_step['status'] == 'inapplicable' and r_bad_step['step'] == 2 and r_bad_step['missing'] == ('open',)
assert r_bad_goal['status'] == 'goal-not-met' and r_bad_goal['step'] == 1 and r_bad_goal['missing'] == ('sealed',)
assert r_valid['status'] == 'valid' and r_valid['step'] == 2 and r_valid['history'][-1] == ('checked', 'sealed')

s_bad = r_bad_step['step']
s_goal = r_bad_goal['step']
s_ok = r_valid['step']

OUT = R / 'public' / 'anim' / 'pddl'
dims = {}


def scene_plan_validation():
    sc = Scene(bi('Checking action rules versus final goals',
                  '逐步查前提，终点查目标'), h=242)

    # Top row: 3 parcel state badges
    fx = [18, 146, 274]
    fw, fh, fy = 108, 36, 16
    init_labels = [
        bi('✓ open', '✓ 敞开'),
        bi('goal: checked', '目标：已检查'),
        bi('goal: sealed', '目标：已封口'),
    ]
    for i, x in enumerate(fx):
        sc.rect(f'fbox-{i}', x, fy, fw, fh, fill='#162033', stroke=DIM, sw=1.4, rx=6, o=0)
        sc.text(f'ftxt-{i}', x + fw / 2, fy + fh / 2 + 5, init_labels[i],
                size=13, color=GREY, weight=600, o=0)

    # Three proposed plans
    rows = [
        ('p1', 76, bi('1. seal → inspect', '1. 封口 → 检查')),
        ('p2', 132, bi('2. inspect', '2. 只做检查')),
        ('p3', 188, bi('3. inspect → seal', '3. 检查 → 封口')),
    ]
    for pid, y, lbl in rows:
        sc.rect(f'{pid}-box', 18, y, 364, 38, fill='#172136', stroke=DIM, sw=1.5, rx=7, o=0)
        sc.text(f'{pid}-txt', 200, y + 19 + 5, lbl, size=13, color=WHITE, weight=600, o=0)
        sc.rect(f'{pid}-bar', 26, y + 42, 90, 5, fill=YELLOW, rx=2.5, o=0)

    # Step 1: Initial state (open) and two goal requirements (checked, sealed)
    sc.change(bi('Start with an open parcel. A valid plan must leave it both checked and sealed at the end.',
                 '包裹起初处于敞开状态。合法计划必须在结束时同时达成已检查与已封口。'), {
        'fbox-0': {'o': 1, 'stroke': BLUE, 'fill': '#182b49'},
        'ftxt-0': {'o': 1, 'fill': BLUE},
        'fbox-1': {'o': 1, 'stroke': YELLOW}, 'ftxt-1': {'o': 1, 'fill': YELLOW},
        'fbox-2': {'o': 1, 'stroke': YELLOW}, 'ftxt-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Proposal 1 (seal -> inspect) fails at step 2 (missing open)
    sc.change(bi(f'Proposal 1 seals first, closing the parcel, so step {s_bad} fails because inspect needs it open.',
                 f'提议 1 先封口关闭了包裹，第 {s_bad} 步检查因缺少“敞开”前提而无法执行。'), {
        'fbox-0': {'stroke': RED, 'fill': '#2b1922'},
        'ftxt-0': {'fill': RED, 'text': bi('✗ open', '✗ 已关闭')},
        'fbox-1': {'stroke': DIM}, 'ftxt-1': {'fill': GREY},
        'fbox-2': {'stroke': TEAL, 'fill': '#142c2e'},
        'ftxt-2': {'fill': TEAL, 'text': bi('✓ sealed', '✓ 已封口')},
        'p1-box': {'o': 1, 'stroke': YELLOW, 'fill': '#2b1922'},
        'p1-txt': {'o': 1, 'fill': YELLOW,
                   'text': bi(f'✗ seal → inspect (step {s_bad} blocked)', f'✗ 封口 → 检查（第 {s_bad} 步受阻）')},
        'p1-bar': {'o': 1, 'x': 26, 'width': 170, 'fill': RED},
    })

    # Step 3: Proposal 2 (inspect alone) runs legally for 1 step, but misses goal sealed
    sc.change(bi(f'Proposal 2 runs {s_goal} legal step on an open parcel, yet fails at the end because sealed is missing.',
                 f'提议 2 在敞开包裹上合法执行 {s_goal} 步，但结束时仍缺“已封口”，目标未达成。'), {
        'p1-box': {'stroke': RED}, 'p1-txt': {'fill': RED}, 'p1-bar': {'o': 0.35},
        'fbox-0': {'stroke': BLUE, 'fill': '#182b49'},
        'ftxt-0': {'fill': BLUE, 'text': bi('✓ open', '✓ 敞开')},
        'fbox-1': {'stroke': TEAL, 'fill': '#142c2e'},
        'ftxt-1': {'fill': TEAL, 'text': bi('✓ checked', '✓ 已检查')},
        'fbox-2': {'stroke': YELLOW, 'fill': '#2b1922'},
        'ftxt-2': {'fill': YELLOW, 'text': bi('✗ goal: sealed', '✗ 缺：已封口')},
        'p2-box': {'o': 1, 'stroke': YELLOW, 'fill': '#281d33'},
        'p2-txt': {'o': 1, 'fill': YELLOW,
                   'text': bi('✗ inspect (runs, misses goal)', '✗ 只做检查（可执行，未达目标）')},
        'p2-bar': {'o': 1, 'x': 26, 'width': 348, 'fill': PURPLE},
    })

    # Step 4: Proposal 3 step 1 (inspect) checks the open parcel and keeps it open
    sc.change(bi('Proposal 3 inspects first: the parcel is open, so checked turns on while open stays true.',
                 '提议 3 先执行检查：包裹处于敞开状态，达成“已检查”且继续保持敞开。'), {
        'p2-box': {'stroke': PURPLE}, 'p2-txt': {'fill': PURPLE}, 'p2-bar': {'o': 0.35},
        'fbox-0': {'stroke': BLUE, 'fill': '#182b49'},
        'ftxt-0': {'fill': BLUE, 'text': bi('✓ open', '✓ 敞开')},
        'fbox-1': {'stroke': YELLOW, 'fill': '#2b2818'},
        'ftxt-1': {'fill': YELLOW, 'text': bi('✓ checked', '✓ 已检查')},
        'fbox-2': {'stroke': DIM, 'fill': '#162033'},
        'ftxt-2': {'fill': GREY, 'text': bi('goal: sealed', '目标：已封口')},
        'p3-box': {'o': 1, 'stroke': YELLOW},
        'p3-txt': {'o': 1, 'fill': YELLOW},
        'p3-bar': {'o': 1, 'x': 26, 'width': 170, 'fill': YELLOW},
    })

    # Step 5: Proposal 3 step 2 (seal) adds sealed and removes open
    sc.change(bi(f'Step {s_ok} seals the open parcel, adding sealed and turning off open.',
                 f'第 {s_ok} 步对敞开包裹封口，建立“已封口”并移除“敞开”状态。'), {
        'fbox-0': {'stroke': DIM, 'fill': '#162033'},
        'ftxt-0': {'fill': GREY, 'text': bi('closed', '已封上')},
        'fbox-1': {'stroke': TEAL, 'fill': '#142c2e'},
        'ftxt-1': {'fill': TEAL},
        'fbox-2': {'stroke': YELLOW, 'fill': '#2b2818'},
        'ftxt-2': {'fill': YELLOW, 'text': bi('✓ sealed', '✓ 已封口')},
        'p3-bar': {'x': 26, 'width': 348, 'fill': YELLOW},
    })

    # Step 6: Takeaway - valid plan
    sc.change(bi('Validating a plan checks two separate things: every step obeys its rules, and the end meets the goal.',
                 '验证计划分开核对两件事：每步动作在当下满足前提，且终点状态达成全部目标。'), {
        'fbox-2': {'stroke': TEAL, 'fill': '#142c2e'},
        'ftxt-2': {'fill': TEAL},
        'p3-box': {'stroke': TEAL, 'fill': '#142c2e'},
        'p3-txt': {'fill': TEAL,
                   'text': bi(f'✓ inspect → seal (valid, {s_ok} steps)', f'✓ 检查 → 封口（合法，共 {s_ok} 步）')},
        'p3-bar': {'fill': TEAL},
    })

    return sc


dims['plan-validation'] = scene_plan_validation().write(OUT, 'plan-validation')
print(json.dumps(dims))
