import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('constraint-satisfaction')
domains = ns['domains']
model = ns['model']
feasible = ns['feasible']

first = feasible[0]
assert (first['A'], first['B'], first['C'], first['D']) == (0, 1, 1, 0)
assert model.status(first) == 'solution'

bad = {'A': first['A'], 'B': first['B'], 'C': first['C'], 'D': 1}
assert model.status(bad) == 'violated'

max_cap = 2
bad_cnt = sum(1 for v in bad.values() if v == 1)
good_s0 = sum(1 for v in first.values() if v == 0)
good_s1 = sum(1 for v in first.values() if v == 1)
total_combos = math.prod(len(d) for d in domains.values())
n_feas = len(feasible)

OUT = R / 'public' / 'anim' / 'constraint-satisfaction'


def scene_four_activities_schedule():
    sc = Scene(bi('Scheduling four tasks under rules',
                  '在多重约束下安排四项活动'), h=272)

    col_x = [28, 150, 272]
    col_cx = [x + 50 for x in col_x]

    # Slot columns and 2 desk outlines per slot (drawn before all text)
    for s in range(3):
        sc.rect(f'col-{s}', col_x[s], 36, 100, 104,
                fill='#141d30', stroke=DIM, sw=1.5, rx=8, o=0)
        sc.rect(f'd0-{s}', col_x[s] + 12, 48, 76, 34,
                fill='none', stroke=DIM, sw=1.2, dash='3 3', rx=6, o=0)
        sc.rect(f'd1-{s}', col_x[s] + 12, 94, 76, 34,
                fill='none', stroke=DIM, sw=1.2, dash='3 3', rx=6, o=0)

    # Activity cards
    sc.rect('a-box', col_x[0] + 12, 48, 76, 34, fill='#1b2944', stroke=BLUE, sw=2, rx=6, o=0)
    sc.rect('c-box', col_x[1] + 12, 48, 76, 34, fill='#1b2944', stroke=BLUE, sw=2, rx=6, o=0)
    sc.rect('b-box', col_x[1] + 12, 94, 76, 34, fill='#1b2944', stroke=BLUE, sw=2, rx=6, o=0)
    # D starts in overflow below Slot 1, then moves into Desk 2 of Slot 0
    sc.rect('d-box', col_x[1] + 12, 148, 76, 34, fill='#2a1d28', stroke=YELLOW, sw=2, rx=6, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 224, 360, 34, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)

    # Labels
    for s in range(3):
        sc.text(f'hdr-{s}', col_cx[s], 26,
                bi(f'Slot {s}', f'时段 {s}'), size=14, fill=GREY, weight=700, o=0)

    sc.text('a-txt', col_cx[0], 70, 'A', size=15, fill=WHITE, weight=700, o=0)
    sc.text('c-txt', col_cx[1], 70, 'C', size=15, fill=WHITE, weight=700, o=0)
    sc.text('b-txt', col_cx[1], 116, 'B', size=15, fill=WHITE, weight=700, o=0)
    sc.text('d-txt', col_cx[1], 170, 'D', size=15, fill=YELLOW, weight=700, o=0)

    sc.text('status', 200, 206,
            bi('Order rule: A before C ✓', '顺序规则：A 早于 C ✓'),
            size=13, fill=YELLOW, weight=700, o=0)

    sc.text('bar-txt', 200, 246,
            bi(f'{total_combos} combinations → {n_feas} pass all rules ✓',
               f'{total_combos} 种取值组合 → {n_feas} 个满足全部约束 ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Slots + A in slot 0, C in slot 1 (A < C)
    s1 = {f'col-{s}': {'o': 1} for s in range(3)}
    s1.update({f'd0-{s}': {'o': 1} for s in range(3)})
    s1.update({f'd1-{s}': {'o': 1} for s in range(3)})
    s1.update({f'hdr-{s}': {'o': 1} for s in range(3)})
    s1.update({
        'a-box': {'o': 1, 'stroke': YELLOW}, 'a-txt': {'o': 1, 'fill': YELLOW},
        'c-box': {'o': 1, 'stroke': YELLOW}, 'c-txt': {'o': 1, 'fill': YELLOW},
        'status': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Each slot holds {max_cap} desks. Put A in slot {first["A"]} and C in slot {first["C"]} so A finishes before C.',
                 f'每个时段有 {max_cap} 张工位。把 A 放进时段 {first["A"]}、C 放进时段 {first["C"]}，满足 A 早于 C。'), s1)

    # Step 2: B cannot share slot 0 with A, takes second desk in slot 1
    sc.change(bi(f'B shares a presenter with A, so B cannot use slot {first["A"]} and takes the second desk in slot {first["B"]}.',
                 f'B 与 A 共用主持人，不能选时段 {first["A"]}，于是占时段 {first["B"]} 的第二张工位。'), {
        'a-box': {'stroke': BLUE}, 'a-txt': {'fill': WHITE},
        'c-box': {'stroke': BLUE}, 'c-txt': {'fill': WHITE},
        'b-box': {'o': 1, 'stroke': YELLOW}, 'b-txt': {'o': 1, 'fill': YELLOW},
        'status': {'text': bi('Presenter rule: A ≠ B ✓', '主持人规则：A ≠ B ✓'), 'fill': YELLOW},
    })

    # Step 3: Trying D in slot 1 overflows 2-desk capacity (3 > 2)
    sc.change(bi(f'Trying D in slot {bad["D"]} crowds {bad_cnt} tasks into {max_cap} desks, breaking the capacity rule.',
                 f'若把 D 也放进时段 {bad["D"]}，{bad_cnt} 项活动挤占 {max_cap} 张工位，违反容量约束。'), {
        'b-box': {'stroke': BLUE}, 'b-txt': {'fill': WHITE},
        'col-1': {'stroke': RED},
        'd-box': {'o': 1, 'stroke': YELLOW},
        'd-txt': {'o': 1, 'fill': YELLOW},
        'status': {
            'text': bi(f'Slot 1 overflow: {bad_cnt} > {max_cap} desks ✗',
                       f'时段 1 超载：{bad_cnt} > {max_cap} 工位 ✗'),
            'fill': RED,
        },
    })

    # Step 4: Move D to open desk in slot 0 -> (0, 1, 1, 0) passes everything
    sc.change(bi(f'Moving D to the open desk in slot {first["D"]} keeps at most {max_cap} tasks per slot: every rule now holds.',
                 f'把 D 移到时段 {first["D"]} 的空工位后，每时段都不超过 {max_cap} 项活动，全部规则同时满足。'), {
        'col-1': {'stroke': TEAL}, 'col-0': {'stroke': TEAL},
        'd-box': {'x': col_x[0] + 12, 'y': 94, 'fill': '#1b2944', 'stroke': YELLOW},
        'd-txt': {'x': col_cx[0], 'y': 116, 'fill': YELLOW},
        'status': {
            'text': bi(f'All rules pass: ≤ {max_cap} per slot ✓',
                       f'全部规则通过：每时段 ≤ {max_cap} 项 ✓'),
            'fill': YELLOW,
        },
    })

    # Step 5: Takeaway
    sc.change(bi(f'Of {total_combos} domain combinations, {n_feas} satisfy every constraint at once—a solution must pass them all.',
                 f'在 {total_combos} 种取值组合中，共 {n_feas} 个能同时满足所有约束——少过一条也不是解。'), {
        'a-box': {'stroke': TEAL}, 'c-box': {'stroke': TEAL},
        'b-box': {'stroke': TEAL}, 'd-box': {'stroke': TEAL},
        'a-txt': {'fill': TEAL}, 'c-txt': {'fill': TEAL},
        'b-txt': {'fill': TEAL}, 'd-txt': {'fill': TEAL},
        'status': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims = {'four-activities-schedule': scene_four_activities_schedule().write(OUT, 'four-activities-schedule')}
print(json.dumps(dims))
