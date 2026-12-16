import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

# Counts from the 1955 Dartmouth proposal and Trenchard More's July 31, 1956 report (IR-00057)
n_planned_1955 = 10
n_week5 = 4       # July 16-20, 1956
n_mon_jul23 = 5   # Monday, July 23, 1956
n_fri_jul27 = 3   # Friday, July 27, 1956

OUT = R / 'public' / 'anim' / 'dartmouth'
dims = {}


def scene_proposal_vs_recorded_attendance():
    sc = Scene(bi('1955 plan vs 1956 attendance records',
                  '1955 年计划与 1956 年出席记录'), h=252)

    bx = 132
    unit = 21.0   # 10 people -> 210 px (132..342)
    bh = 28
    rows = [
        ('plan', 34, n_planned_1955, BLUE,
         bi('1955 proposal', '1955 提案计划'),
         bi(f'{n_planned_1955} planned', f'计划 {n_planned_1955} 人')),
        ('w5', 88, n_week5, TEAL,
         bi('Jul 16–20', '7月16–20日'),
         f'{n_week5}'),
        ('mon', 136, n_mon_jul23, TEAL,
         bi('Mon Jul 23', '7月23日 周一'),
         f'{n_mon_jul23}'),
        ('fri', 184, n_fri_jul27, TEAL,
         bi('Fri Jul 27', '7月27日 周五'),
         f'{n_fri_jul27}'),
    ]

    # Vertical dashed reference line at the 1955 planned count of 10
    x_ten = bx + n_planned_1955 * unit
    sc.line('ref-10', x_ten, 28, x_ten, 222, color=DIM, sw=1.4, dash='4 3', o=0)

    for rid, ry, cnt, col, left_lbl, val_lbl in rows:
        sc.text(f'{rid}-lbl', bx - 10, ry + bh / 2 + 5, left_lbl,
                size=13, color=GREY, anchor='end', weight=600, o=0)
        if rid == 'plan':
            sc.rect('plan-bar', bx, ry, cnt * unit, bh,
                    fill='#172136', stroke=BLUE, sw=1.8, dash='5 3', rx=5, o=0)
            sc.text('plan-val', bx + cnt * unit / 2, ry + bh / 2 + 5, val_lbl,
                    size=13, color=BLUE, weight=700, o=0)
        else:
            sc.rect(f'{rid}-bar', bx, ry, 2, bh, fill=col, rx=5, o=0)
            sc.text(f'{rid}-val', bx + cnt * unit + 10, ry + bh / 2 + 5, val_lbl,
                    size=14, color=col, anchor='start', weight=700, o=0)

    # Step 1: 1955 proposal planned 10 people for two months
    sc.step(bi(f'The August 1955 proposal named artificial intelligence and planned a two-month study for {n_planned_1955} people.',
               f'1955 年 8 月的提案使用了“人工智能”一词，并计划组织 {n_planned_1955} 人研究两个月。'),
            plan__lbl={'o': 1, 'fill': YELLOW},
            plan__bar={'o': 1, 'stroke': YELLOW},
            plan__val={'o': 1, 'fill': YELLOW},
            ref__10={'o': 1})

    # Step 2: Week five (July 16-20, 1956) lists 4 names in More's report
    sc.step(bi(f'Records from 1956 look different. In one attendee’s report (by Trenchard More), the week-five entry lists {n_week5} names.',
               f'1956 年的记录却不同。一位参与者（莫尔）的报告里，第五周的条目记了 {n_week5} 个名字。'),
            plan__lbl={'fill': GREY},
            plan__bar={'stroke': BLUE},
            plan__val={'fill': BLUE},
            w5__lbl={'o': 1, 'fill': YELLOW},
            w5__bar={'o': 1, 'width': n_week5 * unit, 'fill': YELLOW},
            w5__val={'o': 1, 'fill': YELLOW})

    # Step 3: Monday, July 23 lists 5 names
    sc.step(bi(f'On Monday, July 23, More’s entry grows to {n_mon_jul23} names—a changing group rather than one fixed roster.',
               f'到了 7 月 23 日星期一，莫尔记录的人数变为 {n_mon_jul23} 人——成员在流动，并非固定名单。'),
            w5__lbl={'fill': GREY},
            w5__bar={'fill': TEAL},
            w5__val={'fill': TEAL},
            mon__lbl={'o': 1, 'fill': YELLOW},
            mon__bar={'o': 1, 'width': n_mon_jul23 * unit, 'fill': YELLOW},
            mon__val={'o': 1, 'fill': YELLOW})

    # Step 4: Friday, July 27 lists 3 names
    sc.step(bi(f'By Friday, July 27, that day’s entry lists {n_fri_jul27} names—recording one day’s attendance, not every visitor.',
               f'到 7 月 27 日星期五，当天记录只有 {n_fri_jul27} 人——仅代表单日出席，而非全部访客。'),
            mon__lbl={'fill': GREY},
            mon__bar={'fill': TEAL},
            mon__val={'fill': TEAL},
            fri__lbl={'o': 1, 'fill': YELLOW},
            fri__bar={'o': 1, 'width': n_fri_jul27 * unit, 'fill': YELLOW},
            fri__val={'o': 1, 'fill': YELLOW})

    # Step 5: Final takeaway frame
    sc.step(bi('The 1955 proposal was a plan. The 1956 entries show a group that changed from day to day.',
               '1955 年的提案只是计划；1956 年的记录显示，参加的人每天都在变。'),
            fri__lbl={'fill': GREY},
            fri__bar={'fill': TEAL},
            fri__val={'fill': TEAL})

    return sc


dims['proposal-vs-recorded-attendance'] = scene_proposal_vs_recorded_attendance().write(
    OUT, 'proposal-vs-recorded-attendance')
print(json.dumps(dims))
