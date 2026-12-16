import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'embodied-cognition-history'
dims = {}


def scene_local_controller_loop():
    yr_brooks = 1991
    yr_wilson = 2002
    n_rules = 3
    n_claims = 6

    sc = Scene(bi('What a local action loop can and cannot show',
                  '局部感知—行动循环能说明什么'), h=246)

    # Left L-shaped corridor (front blocked at top, left open)
    sc.text('h-left', 98, 34, bi('✓ Open left turn', '✓ 左侧可转弯'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.polyline('w-l1', [(152, 172), (152, 54), (42, 54)], color=GREY, sw=3.0, o=0)
    sc.polyline('w-l2', [(108, 172), (108, 96), (42, 96)], color=GREY, sw=3.0, o=0)
    sc.line('tr-a1', 130, 156, 130, 156, color=YELLOW, sw=2.2, dash='4 3', o=0)
    sc.line('tr-a2', 130, 75, 130, 75, color=YELLOW, sw=2.2, dash='4 3', o=0)
    sc.circle('bot-a', 130, 156, 6.5, fill=YELLOW, o=0)
    sc.text('l-left', 98, 196,
            bi('No map, still has state', '无全局地图，仍有状态'),
            size=13, color=YELLOW, weight=600, o=0)

    # Right U-shaped cul-de-sac (front, left, and right all blocked)
    sc.text('h-right', 296, 34, bi('✕ Blocked dead end', '✕ 三面死胡同'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.polyline('w-r', [(268, 172), (268, 54), (324, 54), (324, 172)], color=GREY, sw=3.0, o=0)
    sc.line('tr-b', 296, 156, 296, 156, color=YELLOW, sw=2.2, dash='4 3', o=0)
    sc.line('sf-u', 296, 68, 296, 57, color=YELLOW, sw=2.2, o=0)
    sc.line('sf-l', 289, 75, 271, 75, color=YELLOW, sw=2.2, o=0)
    sc.line('sf-r', 303, 75, 321, 75, color=YELLOW, sw=2.2, o=0)
    sc.circle('bot-b', 296, 156, 6.5, fill=YELLOW, o=0)
    sc.text('l-right', 296, 196,
            bi(f'{n_rules} rules stall here', '三条规则在此卡住'),
            size=13, color=YELLOW, weight=600, o=0)

    # Takeaway
    sc.text('t-end', 200, 232,
            bi('“Embodied” covers distinct loops and claims',
               '“具身”标签背后是不同的循环设计与主张'),
            size=13, color=WHITE, anchor='middle', weight=700, o=0)

    # Step 1: Move forward when front is clear
    sc.step(bi('In a made-up local controller, when the hallway ahead is clear the agent moves straight forward.',
               '在一个虚构局部控制器里，只要前方走廊畅通，智能体就直接向前移动。'),
            w__l1={'o': 1}, w__l2={'o': 1},
            tr__a1={'o': 1, 'y2': 75, 'stroke': YELLOW},
            bot__a={'o': 1, 'cy': 75, 'fill': YELLOW})

    # Step 2: Turn left when front is blocked and left is clear (Brooks 1991 point + internal state nuance)
    sc.step(bi(f'With front blocked and left clear, it turns left without a global map—yet it still follows rules and keeps state.',
               f'遇到前阻左通便向左转，无需全局地图——但它仍依靠内部规则与状态。'),
            tr__a1={'stroke': TEAL},
            h__left={'o': 1, 'fill': YELLOW},
            tr__a2={'o': 1, 'x2': 60, 'stroke': YELLOW},
            bot__a={'cx': 60, 'fill': YELLOW},
            l__left={'o': 1, 'fill': YELLOW})

    # Step 3: Place same 3-rule controller in a cul-de-sac
    sc.step(bi(f'Put the same {n_rules}-rule controller in a dead end where front, left and right are all blocked: it stalls.',
               f'把同一个三规则控制器放进前、左、右全堵的死胡同，规则就不再完整。'),
            h__left={'fill': TEAL}, tr__a2={'stroke': TEAL}, bot__a={'fill': TEAL}, l__left={'fill': TEAL},
            h__right={'o': 1, 'fill': YELLOW},
            w__r={'o': 1},
            tr__b={'o': 1, 'y2': 75, 'stroke': YELLOW},
            bot__b={'o': 1, 'cy': 75, 'fill': YELLOW},
            sf__u={'o': 1, 'stroke': YELLOW},
            sf__l={'o': 1, 'stroke': YELLOW},
            sf__r={'o': 1, 'stroke': YELLOW},
            l__right={'o': 1, 'fill': YELLOW})

    # Step 4: Wilson (2002) separates 6 distinct claims under embodiment
    sc.step(bi(f'One local robot loop does not settle all cognition: Wilson separated {n_claims} distinct embodiment claims in {yr_wilson}.',
               f'一种局部交互设计不等于完整认知理论：Wilson 在 {yr_wilson} 年区分了 {n_claims} 种不同的具身主张。'),
            h__right={'fill': RED}, tr__b={'stroke': RED}, bot__b={'fill': RED},
            sf__u={'stroke': RED}, sf__l={'stroke': RED}, sf__r={'stroke': RED},
            l__left={'fill': YELLOW},
            l__right={'fill': YELLOW})

    # Step 5: Takeaway
    sc.step(bi('Specify what an agent senses, stores and changes in the world—and keep distinct embodiment claims separate.',
               '应写明系统感知什么、储存什么、怎样改变环境，并把不同的具身主张区分开。'),
            l__left={'fill': TEAL},
            l__right={'fill': RED},
            t__end={'o': 1})

    return sc


dims['local-controller-loop'] = scene_local_controller_loop().write(OUT, 'local-controller-loop')
print(json.dumps(dims))
