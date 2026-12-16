import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

t_scan = 0
t_late = 10

OUT = R / 'public' / 'anim' / 'stanford-ai-lab'
dims = {}


def scene_perception_planning_interface():
    sc = Scene(bi('Why sensing and planning need clear rules',
                  '为什么感知与规划之间需要明确接口'), h=290)

    # Top panel: Physical corridor (Robot on left, path across middle, obstacle drops in at t=10m)
    sc.rect('cor-bg', 20, 18, 360, 56, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('cor-t', 32, 36, bi(f'Corridor, minute {t_scan}', f'走廊，第 {t_scan} 分钟'),
            size=13, color=GREY, anchor='start', weight=700, o=0)

    # Robot pill inside corridor
    sc.rect('rob', 34, 44, 72, 22, fill='#223252', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('rob-t', 70, 60, bi('Robot', '机器人'), size=13, color=BLUE, weight=700, o=0)

    # Motion arrow inside corridor (stops clear of obstacle box at x=256)
    sc.arrow('mot-ar', 112, 55, 244, 55, color=TEAL, width=2.2, o=0)

    # Obstacle block that enters corridor at t = 10 min
    sc.rect('obs', 254, 42, 108, 26, fill='#3b1d26', stroke=RED, sw=1.8, rx=5, o=0)
    sc.text('obs-t', 308, 60, bi('Obstacle!', '新出现障碍！'),
            size=13, color=RED, weight=700, o=0)

    # Pipeline boxes below: Sensor -> Interface Gate -> Planner
    # Arrows stay strictly between box borders (120..146 and 254..280)
    sc.arrow('ar-1', 120, 134, 144, 134, color=GREY, width=2.0, o=0)
    sc.arrow('ar-2', 256, 134, 280, 134, color=GREY, width=2.0, o=0)

    # Box 1: Sensor report (x=20..118)
    sc.rect('b-sen', 20, 104, 98, 60, fill='#172136', stroke=BLUE, sw=1.6, rx=8, o=0)
    sc.text('t-sen1', 69, 128, bi('Sensor', '传感器'), size=13, color=BLUE, weight=700, o=0)
    sc.text('t-sen2', 69, 150, bi(f'minute {t_scan}: none', f'第 {t_scan} 分：未见'),
            size=13, color=WHITE, o=0)

    # Box 2: Interface bridge / contract (x=146..254)
    sc.rect('b-if', 146, 104, 108, 60, fill='#172136', stroke=DIM, sw=1.6, rx=8, o=0)
    sc.text('t-if1', 200, 128, bi('Interface', '接口规则'), size=13, color=GREY, weight=700, o=0)
    sc.text('t-if2', 200, 150, bi('Says clear ✓', '直接判畅通'), size=13, color=WHITE, o=0)

    # Box 3: Planner & Controller action (x=282..380)
    sc.rect('b-pln', 282, 104, 98, 60, fill='#172136', stroke=TEAL, sw=1.6, rx=8, o=0)
    sc.text('t-pln1', 331, 128, bi('Planner', '规划器'), size=13, color=TEAL, weight=700, o=0)
    sc.text('t-pln2', 331, 150, bi('Move', '执行前进'), size=13, color=TEAL, weight=700, o=0)

    # Missing-condition status note (y=198)
    sc.text('note', 200, 204,
            bi('Assumes full view and current timestamp',
               '默认视野完整，且未区分观测时间与送达时间'),
            size=13, color=GREY, weight=700, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 234, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 257,
            bi('State coverage, age and missing-data rules explicitly',
               '必须在接口处写明视野覆盖、数据时效与缺失含义'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Made-up corridor example at t=0 -> no obstacle seen -> naive "Clear" -> Move
    sc.change(bi(f"In this teaching example, the robot's sensor sees no obstacle at minute {t_scan}, so the link tells the planner: path clear.",
                 f'在这个教学例子里，机器人的传感器在第 {t_scan} 分钟没看到障碍，于是传话环节告诉规划器：路径畅通。'), {
        'cor-bg': {'o': 1}, 'cor-t': {'o': 1},
        'rob': {'o': 1}, 'rob-t': {'o': 1}, 'mot-ar': {'o': 1},
        'b-sen': {'o': 1}, 't-sen1': {'o': 1}, 't-sen2': {'o': 1},
        'ar-1': {'o': 1, 'stroke': YELLOW}, 'ar-2': {'o': 1, 'stroke': YELLOW},
        'b-if': {'o': 1, 'stroke': YELLOW},
        't-if1': {'o': 1, 'fill': YELLOW}, 't-if2': {'o': 1, 'fill': YELLOW},
        'b-pln': {'o': 1}, 't-pln1': {'o': 1}, 't-pln2': {'o': 1},
        'note': {'o': 1},
    })

    # Step 2: At t = 10 min, corridor changes (obstacle appears!) while delayed t=0 scan arrives
    sc.change(bi(f'By minute {t_late} an obstacle blocks the corridor. But a delayed message still carries the old "clear" scan from minute {t_scan}.',
                 f'到第 {t_late} 分钟走廊里出现了障碍。但延迟的消息里装的，仍是第 {t_scan} 分钟那次“畅通”的旧扫描。'), {
        'ar-1': {'stroke': GREY}, 'ar-2': {'stroke': GREY},
        'b-if': {'stroke': DIM}, 't-if1': {'fill': GREY}, 't-if2': {'fill': WHITE},
        'cor-t': {'text': bi(f'Corridor, minute {t_late}', f'走廊，第 {t_late} 分钟'), 'fill': YELLOW},
        'obs': {'o': 1, 'stroke': YELLOW}, 'obs-t': {'o': 1, 'fill': YELLOW},
        'b-sen': {'stroke': YELLOW},
        't-sen2': {'text': bi(f'old scan: min {t_scan}', f'旧：第 {t_scan} 分'), 'fill': YELLOW},
    })

    # Step 3: Refreshing arrival timestamp hides stale data -> planner commands unsafe Move ✗!
    sc.change(bi(f'The receiver restamps the message with the time it arrived, hiding that the scan is {t_late} minutes old. So the planner says move.',
                 f'接收端把消息重新盖上到达时间，藏起了扫描已经过期 {t_late} 分钟的事实。于是规划器下令前进。'), {
        'cor-t': {'fill': GREY}, 'obs': {'stroke': RED}, 'obs-t': {'fill': RED},
        'b-sen': {'stroke': BLUE}, 't-sen2': {'fill': GREY},
        'b-if': {'stroke': RED},
        't-if2': {'text': bi(f'arrives: min {t_late} !', f'第 {t_late} 分到达 !'), 'fill': RED},
        'mot-ar': {'stroke': YELLOW},
        'b-pln': {'stroke': YELLOW}, 't-pln1': {'fill': YELLOW},
        't-pln2': {'text': bi('Move ✗', '误判前进 ✗'), 'fill': YELLOW},
        'note': {'text': bi(f'Arrival time ({t_late}m) ≠ scan time ({t_scan}m) ✗',
                            f'送达时间（{t_late}分）≠ 观测时间（{t_scan}分）✗'),
                 'fill': YELLOW},
    })

    # Step 4: Explicit interface contract checks scan age & coverage -> blocks stale report and re-scans ✓!
    sc.change(bi('Clear rules at the link can check how old a scan is and what it covers, so the stale one is rejected and a new scan is requested.',
                 '传话环节若有明确规则，就能检查扫描有多旧、覆盖了哪里，拒收过期的那份，并要求重新扫描。'), {
        'mot-ar': {'o': 0.2, 'stroke': GREY},
        'b-if': {'stroke': YELLOW}, 't-if1': {'fill': YELLOW},
        't-if2': {'text': bi('Stale → reject', '过期 → 拦截'), 'fill': YELLOW},
        'ar-2': {'stroke': YELLOW},
        'b-pln': {'stroke': YELLOW}, 't-pln1': {'fill': YELLOW},
        't-pln2': {'text': bi('Re-scan ✓', '请求重扫 ✓'), 'fill': YELLOW},
        'note': {'text': bi('Check coverage, scan age and missing entries ✓',
                            '明确核对视野覆盖、观测时效与缺失条目含义 ✓'),
                 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this teaching example, the link between sensing and planning needs clear rules about what a scan covers and how old it is.',
                 '在这个教学例子里，感知和规划之间的传话环节，需要写清扫描覆盖了哪里、有多旧。'), {
        'b-if': {'stroke': TEAL}, 't-if1': {'fill': TEAL}, 't-if2': {'fill': TEAL},
        'ar-2': {'stroke': TEAL},
        'b-pln': {'stroke': TEAL}, 't-pln1': {'fill': TEAL}, 't-pln2': {'fill': TEAL},
        'note': {'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['perception-planning-interface'] = scene_perception_planning_interface().write(OUT, 'perception-planning-interface')
print(json.dumps(dims))
