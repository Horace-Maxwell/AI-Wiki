import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'ai-origins'
dims = {}

# Exact dates stated in the article:
# - 1950 (Turing paper)
# - August 31, 1955 (Dartmouth proposal: day 243 of 365)
# - Summer 1956 (planned period: June-August window, no invented exact start date)
YR_TURING = 1950
YR_PROP_YEAR = 1955
PROP_DAY = 31
PROP_MONTH = 8
YR_PROPOSAL = YR_PROP_YEAR + (31 + 28 + 31 + 30 + 31 + 30 + 31 + PROP_DAY) / 365.0
YR_MARKER = 1956
YR_SUMMER_START = YR_MARKER + (31 + 28 + 31 + 30 + 31) / 365.0
YR_SUMMER_END = YR_MARKER + (31 + 28 + 31 + 30 + 31 + 30 + 31 + 31) / 365.0


def X(yr):
    return 40.0 + (yr - 1950.0) * 50.0


def scene_timeline_and_evidence():
    sc = Scene(bi('Was AI invented on one day in 1956?',
                  '人工智能是在 1956 年某天发明的吗？'), h=274)

    y_tl = 172
    x_50 = X(YR_TURING)
    x_55_aug = X(YR_PROPOSAL)
    x_56 = X(YR_MARKER)
    x_sum0, x_sum1 = X(YR_SUMMER_START), X(YR_SUMMER_END)
    x_sum_mid = 0.5 * (x_sum0 + x_sum1)

    # True-scale timeline 1950..1956.8
    sc.line('tl', 34, y_tl, 382, y_tl, color=GREY, sw=2, o=0)
    for yr in range(1950, 1957):
        xv = X(yr)
        major = yr in (1950, 1955, 1956)
        sc.line(f'tk-{yr}', xv, y_tl - (6 if major else 4), xv, y_tl + (6 if major else 4),
                color=GREY if major else DIM, sw=1.8 if major else 1.3, o=0)

    sc.text('yl-50', x_50, y_tl + 22, f'{YR_TURING}', size=13, color=GREY, o=0)
    sc.text('yl-55', X(YR_PROP_YEAR), y_tl + 22, f'{YR_PROP_YEAR}', size=13, color=GREY, o=0)
    sc.text('yl-56', x_56, y_tl + 22, f'{YR_MARKER}', size=13, color=GREY, o=0)

    # Vertical leader stems from timeline up to event cards (no line crosses any card or text)
    sc.line('st-50', x_50, y_tl - 8, x_50, 68, color=BLUE, sw=1.6, dash='3 3', o=0)
    sc.line('st-55', x_55_aug, y_tl - 8, x_55_aug, 132, color=PURPLE, sw=1.6, dash='3 3', o=0)
    sc.line('st-56', x_sum_mid, y_tl - 10, x_sum_mid, 68, color=TEAL, sw=1.6, dash='3 3', o=0)

    # Arrow showing 1955 proposal plans forward to summer 1956
    sc.arrow('plan-arr', x_55_aug + 4, y_tl - 18, x_sum0 - 2, y_tl - 18, color=YELLOW, sw=1.8, o=0)

    # Event 1 card: 1950 Turing paper (top-left, x=14..186, y=30..68)
    sc.rect('c-50', 14, 30, 172, 38, fill='#172136', stroke=BLUE, sw=1.4, rx=7, o=0)
    sc.text('t-50', 100, 30 + 19 + 5,
            bi(f'✓ {YR_TURING}: Turing’s paper', f'✓ {YR_TURING}：图灵提出问题'),
            size=13, color=BLUE, weight=700, o=0)

    # Event 2 card: 31 Aug 1955 proposal (middle, x=130..342, y=94..132)
    sc.rect('c-55', 130, 94, 212, 38, fill='#172136', stroke=PURPLE, sw=1.4, rx=7, o=0)
    sc.text('t-55', 236, 94 + 19 + 5,
            bi(f'✓ {PROP_DAY} Aug {YR_PROP_YEAR}: Proposal',
               f'✓ {YR_PROP_YEAR}年{PROP_MONTH}月{PROP_DAY}日：达特茅斯提案'),
            size=13, color=PURPLE, weight=700, o=0)

    # Event 3 card: Summer 1956 planned study (top-right, x=192..386, y=30..68)
    sc.rect('c-56', 192, 30, 194, 38, fill='#172136', stroke=TEAL, sw=1.4, rx=7, o=0)
    sc.text('t-56', 289, 30 + 19 + 5,
            bi(f'✓ Summer {YR_MARKER}: Study plan', f'✓ {YR_MARKER}年夏：计划研究期'),
            size=13, color=TEAL, weight=700, o=0)

    # Timeline markers: start collapsed together at 1956 in step 1, then separate to true dates
    sc.rect('win-56', x_56 - 2, y_tl - 7, 4, 14, fill=YELLOW, rx=2, o=0)
    sc.circle('d-50', x_56, y_tl, 5.5, fill=YELLOW, o=0)
    sc.circle('d-55', x_56, y_tl, 5.5, fill=YELLOW, o=0)

    # Bottom claim bar: starts as the one-date myth, transforms into the takeaway boundary
    sc.rect('bar', 16, 216, 368, 40, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('bt', 200, 216 + 20 + 5,
            bi(f'? "AI was invented in {YR_MARKER}"', f'？“人工智能是在 {YR_MARKER} 年发明的”'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show true-scale timeline with everything collapsed onto 1956
    s1 = {f'tk-{yr}': {'o': 1} for yr in range(1950, 1957)}
    s1.update({
        'tl': {'o': 1}, 'yl-50': {'o': 1}, 'yl-55': {'o': 1}, 'yl-56': {'o': 1, 'fill': YELLOW},
        'win-56': {'o': 1, 'fill': YELLOW}, 'd-50': {'o': 1, 'fill': YELLOW}, 'd-55': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'People often say "AI was invented in {YR_MARKER}," squeezing years of separate questions and plans onto a single date.',
                 f'人们常说“人工智能是在 {YR_MARKER} 年发明的”，这把相隔数年的问题与计划挤成了一个点。'), s1)

    # Step 2: 1950 dot slides back 6 years to 1950
    sc.change(bi(f'Six years earlier, in {YR_TURING}, Turing used the imitation game to turn "Can machines think?" into a clearer question to discuss.',
                 f'早在六年前的 {YR_TURING} 年，图灵就借模仿游戏，把“机器能否思考”变成了一个可讨论的检验问题。'), {
        'yl-56': {'fill': GREY}, 'bar': {'stroke': DIM}, 'bt': {'fill': GREY},
        'win-56': {'fill': DIM}, 'd-55': {'fill': DIM},
        'd-50': {'cx': x_50, 'fill': YELLOW},
        'yl-50': {'fill': YELLOW},
        'st-50': {'o': 1, 'stroke': YELLOW},
        'c-50': {'o': 1, 'stroke': YELLOW}, 't-50': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Aug 31, 1955 proposal dot slides back to its true position in late August 1955
    sc.change(bi(f'On {PROP_DAY} August {YR_PROP_YEAR}, four researchers signed the Dartmouth proposal, which already used the name "artificial intelligence."',
                 f'{YR_PROP_YEAR} 年 {PROP_MONTH} 月 {PROP_DAY} 日，四位研究者签署达特茅斯提案，里面已经使用了“人工智能”这个名字。'), {
        'd-50': {'fill': BLUE}, 'yl-50': {'fill': GREY}, 'st-50': {'stroke': BLUE},
        'c-50': {'stroke': BLUE}, 't-50': {'fill': BLUE},
        'd-55': {'cx': x_55_aug, 'fill': YELLOW},
        'st-55': {'o': 1, 'stroke': YELLOW},
        'c-55': {'o': 1, 'stroke': YELLOW}, 't-55': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Summer 1956 moves forward from Jan 1956 and widens into the planned summer window
    sc.change(bi(f'That {YR_PROP_YEAR} proposal planned a summer {YR_MARKER} study period: a list of open research questions and hopes, not problems already solved.',
                 f'这份 {YR_PROP_YEAR} 年的提案计划在 {YR_MARKER} 年夏天开展研究：它列的是待探索的问题清单，不是已做出的成果。'), {
        'd-55': {'fill': PURPLE}, 'st-55': {'stroke': PURPLE},
        'c-55': {'stroke': PURPLE}, 't-55': {'fill': PURPLE},
        'win-56': {'x': x_sum0, 'width': x_sum1 - x_sum0, 'fill': YELLOW},
        'plan-arr': {'o': 1, 'stroke': YELLOW},
        'st-56': {'o': 1, 'stroke': YELLOW},
        'c-56': {'o': 1, 'stroke': YELLOW}, 't-56': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway — reject the single-invention myth in place
    sc.change(bi(f'AI was never invented on one day: {YR_MARKER} marks a field coming together, so keep early questions, plans, and working results separate.',
                 f'人工智能不是某天突然发明的：{YR_MARKER} 年只是学科成形的标志，看历史要把提出问题、拟定计划和真正做出结果分开。'), {
        'win-56': {'fill': TEAL}, 'plan-arr': {'stroke': TEAL}, 'st-56': {'stroke': TEAL},
        'c-56': {'stroke': TEAL}, 't-56': {'fill': TEAL},
        'bar': {'stroke': YELLOW},
        'bt': {'fill': YELLOW,
               'text': bi('✗ Not invented on one day: separate ideas & plans',
                          '✗ 并非某天突然发明：分开问题、计划与成果')},
    })

    return sc


dims['timeline-and-evidence'] = scene_timeline_and_evidence().write(OUT, 'timeline-and-evidence')
print(json.dumps(dims))
