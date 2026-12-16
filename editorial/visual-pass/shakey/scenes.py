import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'shakey'
dims = {}


def scene_plan_and_observation():
    sc = Scene(bi('When an obstacle blocks a symbolic plan',
                  '当物理障碍遇上符号规划'), h=268)

    # Top: believed world model & planner state
    sc.rect('wm-b', 22, 20, 356, 44, fill='#172136', stroke=BLUE, sw=1.6, rx=7, o=0)
    sc.text('wm-t', 200, 47,
            bi('World model: R & Box in A, passage open',
               '世界模型：R 与箱在 A，通道可用'),
            size=13, color=WHITE, weight=600, o=0)

    # Physical rooms A and B + connecting doorway
    sc.rect('ra', 22, 94, 154, 96, fill='#131c30', stroke=DIM, sw=1.5, rx=7, o=0)
    sc.text('ra-t', 54, 113, bi('Room A', 'A 房间'), size=13, color=GREY, weight=600, o=0)

    sc.rect('pass-b', 176, 124, 48, 36, fill='#131c30', stroke=DIM, sw=1.4, rx=2, o=0)

    sc.rect('rb', 224, 94, 154, 96, fill='#131c30', stroke=DIM, sw=1.5, rx=7, o=0)
    sc.text('rb-t', 344, 113, bi('Room B', 'B 房间'), size=13, color=GREY, weight=600, o=0)

    # Robot R and Box inside Room A
    sc.rect('rob', 34, 128, 30, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=14, o=0)
    sc.text('rob-t', 49, 147, 'R', size=13, color=BLUE, weight=700, o=0)

    sc.rect('bx', 70, 128, 44, 28, fill='#172136', stroke=TEAL, sw=1.8, rx=5, o=0)
    sc.text('bx-t', 92, 147, bi('Box', '箱'), size=13, color=TEAL, weight=700, o=0)

    # Planned path arrow (Step 2 only, hidden before obstacle appears)
    sc.arrow('pl-ar', 120, 142, 276, 142, color=YELLOW, sw=2.2, dash='4 3', o=0)

    # Physical obstacle in doorway + observation feedback arrow up to world model
    sc.rect('obs', 187, 126, 26, 32, fill='#2a1822', stroke=RED, sw=1.8, rx=4, o=0)
    sc.text('obs-t', 200, 147, '✗', size=14, color=RED, weight=700, o=0)
    sc.arrow('fb-ar', 200, 120, 200, 68, color=YELLOW, sw=2.2, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 210, 360, 38, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('bt', 200, 234,
            bi('Valid plans in a model still answer to sensing',
               '模型内有效的计划，仍须接受物理观察的检验'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial room setup and world model
    sc.change(bi('In the simplified room example, robot R and the box start in room A, and the world model says the passage to B is open.',
                 '在简化房间例子中，机器人 R 与箱子起初都在 A 房间，世界模型记录通往 B 的通道可用。'), {
        'wm-b': {'o': 1, 'stroke': YELLOW}, 'wm-t': {'o': 1, 'fill': YELLOW},
        'ra': {'o': 1}, 'ra-t': {'o': 1}, 'pass-b': {'o': 1}, 'rb': {'o': 1}, 'rb-t': {'o': 1},
        'rob': {'o': 1, 'stroke': YELLOW}, 'rob-t': {'o': 1, 'fill': YELLOW},
        'bx': {'o': 1}, 'bx-t': {'o': 1},
    })

    # Step 2: Planner checks preconditions in the model and plans PushBox A -> B
    sc.change(bi('Because the preconditions hold in the believed model, the planner forms an internally valid plan: push the box into B.',
                 '由于前置条件在当前模型中成立，规划器给出内部有效的计划：把箱子推入 B 房间。'), {
        'rob': {'stroke': BLUE}, 'rob-t': {'fill': BLUE},
        'wm-b': {'stroke': YELLOW},
        'wm-t': {'text': bi('Plan: push Box A → B (valid in model)', '规划：把箱子从 A 推入 B（模型内有效）'), 'fill': YELLOW},
        'pl-ar': {'o': 1, 'stroke': YELLOW},
    })

    # Step 3: Physical motion meets an unmodeled obstacle in the doorway
    sc.change(bi('During motion, a newly placed obstacle blocks the doorway: the push cannot proceed as expected.',
                 '实际移动时，新出现的障碍物挡住通道：推动无法按预期进行。'), {
        'wm-b': {'stroke': BLUE}, 'wm-t': {'fill': WHITE},
        'pl-ar': {'o': 0},
        'rob': {'x': 92, 'stroke': YELLOW}, 'rob-t': {'x': 107, 'fill': YELLOW},
        'bx': {'x': 128, 'stroke': YELLOW}, 'bx-t': {'x': 150, 'fill': YELLOW},
        'obs': {'o': 1, 'stroke': YELLOW}, 'obs-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Observation updates the world model and triggers reconsideration
    sc.change(bi('Observation overrides the stale assumption: update the world model to mark the passage blocked, then reconsider the plan.',
                 '观察结果纠正了过时假设：系统先更新世界模型、标出通道受阻，再重新考虑动作。'), {
        'rob': {'stroke': BLUE}, 'rob-t': {'fill': BLUE},
        'bx': {'stroke': TEAL}, 'bx-t': {'fill': TEAL},
        'obs': {'stroke': RED}, 'obs-t': {'fill': RED},
        'fb-ar': {'o': 1, 'stroke': YELLOW},
        'wm-b': {'stroke': YELLOW},
        'wm-t': {'text': bi('Observed block → update model & replan', '观察到受阻 → 更新世界模型并重新规划'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('This example is a teaching sketch, not real Shakey commands; Shakey (1966–1972) tied sensing, models, planning and motion together.',
                 '这个例子只是教学示意，并非 Shakey 的真实指令；Shakey（1966–1972）把感知、模型、规划与运动连成一体。'), {
        'fb-ar': {'stroke': TEAL},
        'wm-b': {'stroke': TEAL}, 'wm-t': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['plan-and-observation'] = scene_plan_and_observation().write(OUT, 'plan-and-observation')
print(json.dumps(dims))
