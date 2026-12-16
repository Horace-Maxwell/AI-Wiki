import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('strips')
exhibit = ns['exhibit']
model = exhibit()
initial, goal = ('raw',), ('inspected', 'sealed')
ans = model.solve(initial, goal)
bad = model.solve(initial, ('painted', 'sealed'))

n_atoms = len(model.atoms)
n_actions = len(model.actions)
plan_len = len(ans['plan'])
n_exp = ans['expanded']
n_tests = ans['action_tests']
n_disc = ans['discovered']

assert ans['plan'] == ('wash', 'prime', 'paint', 'inspect', 'seal')
assert (n_atoms, n_actions, plan_len, n_exp, n_tests, n_disc) == (6, 5, 5, 13, 65, 17)
assert bad['status'] == 'no-plan'

OUT = R / 'public' / 'anim' / 'strips'


def scene_goal_regression_chain():
    sc = Scene(bi('Planning by working backward from the goal',
                  '从目标出发，倒着做计划'), h=272)

    # All backward regression arrows first
    sc.arrow('e-g2d', 222, 37, 178, 37, stroke=RED, width=1.9, o=0)
    sc.arrow('e-g2r1', 303, 58, 303, 84, stroke=BLUE, width=2.0, o=0)
    sc.arrow('e-r1r2', 222, 105, 178, 105, stroke=BLUE, width=2.0, o=0)
    sc.arrow('e-r2r3', 70, 126, 70, 148, stroke=BLUE, width=2.0, o=0)
    sc.arrow('e-r3r4', 124, 168, 146, 168, stroke=BLUE, width=2.0, o=0)
    sc.arrow('e-r4r5', 254, 168, 276, 168, stroke=TEAL, width=2.0, o=0)

    # All rects second
    sc.rect('b-goal', 222, 16, 162, 42, fill='#172136', stroke=PURPLE, sw=1.8, rx=7, o=0)
    sc.rect('b-dead', 16, 16, 162, 42, fill='#172136', stroke=RED, sw=1.7, rx=7, o=0)

    sc.rect('b-r1', 222, 84, 162, 42, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-r2', 16, 84, 162, 42, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)

    sc.rect('b-r3', 16, 148, 108, 40, fill='#172136', stroke=BLUE, sw=1.7, rx=6, o=0)
    sc.rect('b-r4', 146, 148, 108, 40, fill='#172136', stroke=BLUE, sw=1.7, rx=6, o=0)
    sc.rect('b-r5', 276, 148, 108, 40, fill='#172136', stroke=TEAL, sw=1.8, rx=6, o=0)

    sc.rect('b-fwd', 16, 204, 368, 52, fill='#172136', stroke=TEAL, sw=1.8, rx=7, o=0)

    # All texts third
    sc.text('t-goal1', 303, 34, bi('Goal', '终态目标'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-goal2', 303, 52, bi('inspected + sealed', '已检查 + 已封装'), size=13, fill=PURPLE, weight=700, o=0)

    sc.text('t-dead1', 97, 34, bi('inspect last ✗', '最后做检查 ✗'), size=13, fill=RED, weight=700, o=0)
    sc.text('t-dead2', 97, 52, bi('needs painted + sealed !', '需要 漆可见 + 已封装 !'), size=13, fill=WHITE, weight=600, o=0)

    sc.text('t-r1a', 303, 102, bi('← seal (last)', '← 最后封装'), size=13, fill=BLUE, weight=700, o=0)
    sc.text('t-r1b', 303, 120, bi('inspected + painted', '已检查 + 漆可见'), size=13, fill=WHITE, weight=600, o=0)

    sc.text('t-r2a', 97, 102, bi('← inspect', '← 先做检查'), size=13, fill=BLUE, weight=700, o=0)
    sc.text('t-r2b', 97, 120, bi('needs painted', '需要 漆面可见'), size=13, fill=WHITE, weight=600, o=0)

    sc.text('t-r3a', 70, 165, bi('← paint', '← 上色'), size=13, fill=BLUE, weight=700, o=0)
    sc.text('t-r3b', 70, 182, bi('needs primed', '需要 已底涂'), size=13, fill=WHITE, weight=600, o=0)

    sc.text('t-r4a', 200, 165, bi('← prime', '← 上底涂'), size=13, fill=BLUE, weight=700, o=0)
    sc.text('t-r4b', 200, 182, bi('needs clean', '需要 干净'), size=13, fill=WHITE, weight=600, o=0)

    sc.text('t-r5a', 330, 165, bi('← wash', '← 清洗'), size=13, fill=TEAL, weight=700, o=0)
    sc.text('t-r5b', 330, 182, bi('raw: our start ✓', '待处理 = 起点 ✓'), size=13, fill=TEAL, weight=700, o=0)

    sc.text('t-fwd1', 200, 224,
            bi('wash → prime → paint → inspect → seal ✓',
               '清洗 → 底涂 → 上色 → 检查 → 封装 ✓'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('t-fwd2', 200, 245,
            bi(f'Searched {n_disc} goals in {n_exp} tries',
               f'共查看 {n_disc} 个目标，试了 {n_exp} 次'),
            size=13, fill=WHITE, weight=600, o=0)

    # Step 1: Start backward from Goal
    sc.change(bi(
        f'In this small example, the goal is a part that is inspected and sealed. We start at the goal and ask what must come just before.',
        f'在这个小例子里，目标是零件“已检查、已封装”。我们从目标出发，问前一步必须做什么。',
    ), {
        'b-goal': {'o': 1, 'stroke': YELLOW},
        't-goal1': {'o': 1, 'fill': YELLOW}, 't-goal2': {'o': 1},
    })

    # Step 2: Inspect-last dead end {painted, sealed}
    sc.change(bi(
        'Try inspect as the last step: it needs the paint to show and the part sealed. But sealing hides the paint, so this dead-ends.',
        f'试试把检查放在最后：它需要漆面可见而且已封装。但封装会盖住漆面，所以这条路走不通。',
    ), {
        'b-goal': {'stroke': PURPLE}, 't-goal1': {'fill': WHITE},
        'e-g2d': {'o': 1, 'stroke': YELLOW},
        'b-dead': {'o': 1, 'stroke': YELLOW, 'dash': '4 3'},
        't-dead1': {'o': 1, 'fill': YELLOW}, 't-dead2': {'o': 1},
    })

    # Step 3: Seal last -> {inspected, painted} -> inspect -> {painted}
    sc.change(bi(
        'Put seal last instead: it needs the part inspected and painted. Going one step further back, inspect needs only the paint to show.',
        f'改成最后封装：它需要零件已检查、已上漆。再往前一步，检查只需要漆面可见。',
    ), {
        'e-g2d': {'stroke': RED, 'o': 0.45},
        'b-dead': {'stroke': RED, 'o': 0.45},
        't-dead1': {'fill': RED, 'o': 0.45}, 't-dead2': {'o': 0.45},
        'e-g2r1': {'o': 1, 'stroke': YELLOW},
        'b-r1': {'o': 1, 'stroke': YELLOW}, 't-r1a': {'o': 1, 'fill': YELLOW}, 't-r1b': {'o': 1},
        'e-r1r2': {'o': 1, 'stroke': YELLOW},
        'b-r2': {'o': 1, 'stroke': YELLOW}, 't-r2a': {'o': 1, 'fill': YELLOW}, 't-r2b': {'o': 1},
    })

    # Step 4: Paint -> prime -> wash -> {raw} <= initial
    sc.change(bi(
        'Keep going back through paint, prime and wash. We reach a raw part, which is exactly where we start, so we can stop.',
        f'继续往前推：上色、底涂、清洗。最后到达“待处理”，正是起点，可以停了。',
    ), {
        'e-g2r1': {'stroke': BLUE}, 'b-r1': {'stroke': BLUE}, 't-r1a': {'fill': BLUE},
        'e-r1r2': {'stroke': BLUE}, 'b-r2': {'stroke': BLUE}, 't-r2a': {'fill': BLUE},
        'e-r2r3': {'o': 1, 'stroke': YELLOW},
        'b-r3': {'o': 1, 'stroke': YELLOW}, 't-r3a': {'o': 1, 'fill': YELLOW}, 't-r3b': {'o': 1},
        'e-r3r4': {'o': 1, 'stroke': YELLOW},
        'b-r4': {'o': 1, 'stroke': YELLOW}, 't-r4a': {'o': 1, 'fill': YELLOW}, 't-r4b': {'o': 1},
        'e-r4r5': {'o': 1, 'stroke': YELLOW},
        'b-r5': {'o': 1, 'stroke': YELLOW}, 't-r5a': {'o': 1, 'fill': YELLOW}, 't-r5b': {'o': 1},
    })

    # Step 5: Takeaway forward plan
    sc.change(bi(
        f'Read the steps forward: wash, prime, paint, inspect, seal. In this example that is the shortest plan, {plan_len} steps.',
        f'把步骤正过来读：清洗、底涂、上色、检查、封装。在这个例子里这是最短的计划，共 {plan_len} 步。',
    ), {
        'e-r2r3': {'stroke': TEAL}, 'b-r3': {'stroke': TEAL}, 't-r3a': {'fill': TEAL},
        'e-r3r4': {'stroke': TEAL}, 'b-r4': {'stroke': TEAL}, 't-r4a': {'fill': TEAL},
        'e-r4r5': {'stroke': TEAL}, 'b-r5': {'stroke': TEAL}, 't-r5a': {'fill': TEAL},
        'b-fwd': {'o': 1}, 't-fwd1': {'o': 1}, 't-fwd2': {'o': 1},
    })

    return sc


dims = {'goal-regression-chain': scene_goal_regression_chain().write(OUT, 'goal-regression-chain')}
print(json.dumps(dims))
