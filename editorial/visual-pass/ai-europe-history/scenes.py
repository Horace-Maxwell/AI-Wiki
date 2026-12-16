import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'ai-europe-history'
dims = {}


def scene_europe_scales_timeline():
    y_ax0, y_ax1, y_ax2 = 1970, 1995, 2020
    y_p0, y_p1 = 1971, 1972
    y_uk = 1972
    y_e0, y_e1 = 1984, 1988
    y_plan = 2018

    sc = Scene(bi('Different scales in European AI history',
                  '欧洲AI史中的不同尺度'), h=250)

    def X(yr):
        return 32 + (yr - y_ax0) / (y_ax2 - y_ax0) * 336

    ya = 192
    sc.line('tl', X(y_ax0), ya, X(y_ax2), ya, color=GREY, sw=1.6, o=0)
    for i, yr in enumerate((y_ax0, y_ax1, y_ax2)):
        sc.line(f'tk{i}', X(yr), ya, X(yr), ya + 5, color=GREY, sw=1.5, o=0)
        sc.text(f'tlb{i}', X(yr), ya + 20, str(yr), size=13, color=GREY, o=0)

    # Scale 1: Lab-to-lab exchange (1971-1972 Prolog: Marseille & Edinburgh)
    y1 = 42
    sc.line('st-72', X(y_p1), ya, X(y_p1), ya, color=YELLOW, sw=1.4, dash='3 3', o=0)
    sc.line('b-prolog', X(y_p0), y1, X(y_p0), y1, color=YELLOW, sw=4.0, o=0)
    sc.circle('d-p0', X(y_p0), y1, 4.5, fill=YELLOW, o=0)
    sc.circle('d-p1', X(y_p1), y1, 4.5, fill=YELLOW, o=0)
    sc.text('l-prolog', X(y_p1) + 13, y1 + 5,
            bi(f'{y_p0}–{y_p1}: Prolog exchange', f'{y_p0}–{y_p1}：Prolog跨组交流'),
            size=13, color=YELLOW, anchor='start', weight=600, o=0)

    # Scale 2: National policy debate (1972 British Lighthill debate)
    y2 = 90
    sc.circle('d-uk', X(y_uk), y2, 5.5, fill=YELLOW, o=0)
    sc.text('l-uk', X(y_uk) + 13, y2 + 5,
            bi(f'{y_uk}: UK Lighthill debate', f'{y_uk}：英国Lighthill争论'),
            size=13, color=YELLOW, anchor='start', weight=600, o=0)

    # Scale 3a: European Community IT program (1984-1988 first ESPRIT)
    y3 = 142
    sc.line('st-esp', X(y_e0), ya, X(y_e0), ya, color=YELLOW, sw=1.4, dash='3 3', o=0)
    sc.rect('b-esp', X(y_e0), y3 - 6, 0, 12, fill=YELLOW, rx=3, o=0)
    sc.text('l-esp', 80, 125,
            bi(f'{y_e0}–{y_e1}: ESPRIT IT program', f'{y_e0}–{y_e1}：ESPRIT信息技术计划'),
            size=13, color=YELLOW, anchor='start', weight=600, o=0)

    # Scale 3b: 2018 Coordinated Plan (proposed actions & goals)
    sc.line('st-plan', X(y_plan), ya, X(y_plan), ya, color=YELLOW, sw=1.4, dash='3 3', o=0)
    sc.circle('d-plan', X(y_plan), y3, 5.5, fill=BG, stroke=YELLOW, sw=2.2, o=0)
    sc.text('l-plan', X(y_plan) - 11, 168,
            bi(f'{y_plan}: Coordinated plan', f'{y_plan}：AI协调计划'),
            size=13, color=YELLOW, anchor='end', weight=600, o=0)

    # Takeaway
    sc.text('t-end', 200, 236,
            bi('Three scales: lab exchange, UK debate, European plans',
               '三种尺度：跨组交流、一国争论、欧洲层面计划'),
            size=13, color=WHITE, anchor='middle', weight=700, o=0)

    # Step 1: 1971-1972 Prolog exchange
    sc.step(bi(f'Marseille and Edinburgh exchanged ideas; the authors’ account dates early work to {y_p0} and Prolog’s naming to {y_p1}.',
               f'马赛与爱丁堡跨国界交流思想：作者回顾：前期工作在 {y_p0} 年，Prolog 命名在 {y_p1} 年。'),
            tl={'o': 1}, tk0={'o': 1}, tk1={'o': 1}, tk2={'o': 1},
            tlb0={'o': 1}, tlb1={'o': 1}, tlb2={'o': 1},
            st__72={'o': 1, 'y2': y1 + 6, 'stroke': YELLOW},
            b__prolog={'o': 1, 'x2': X(y_p1), 'stroke': YELLOW},
            d__p0={'o': 1, 'fill': YELLOW}, d__p1={'o': 1, 'fill': YELLOW},
            l__prolog={'o': 1, 'fill': YELLOW})

    # Step 2: 1972 UK Lighthill debate at the same date, different scale
    sc.step(bi(f'Around {y_uk}, Britain debated Lighthill’s report—a specific national dispute, not an end to research across Europe.',
               f'{y_uk} 年前后，英国围绕 Lighthill 报告展开争论——这是一国辩论，而非全欧研究停摆。'),
            st__72={'stroke': GREY},
            b__prolog={'stroke': BLUE}, d__p0={'fill': BLUE}, d__p1={'fill': BLUE}, l__prolog={'fill': BLUE},
            d__uk={'o': 1, 'fill': YELLOW},
            l__uk={'o': 1, 'fill': YELLOW})

    # Step 3: 1984-1988 ESPRIT program
    sc.step(bi(f'From {y_e0} to {y_e1}, ESPRIT funded cross-border shared-cost IT projects, a broader remit than AI alone.',
               f'{y_e0} 至 {y_e1} 年，ESPRIT 资助跨成员国共担成本的信息技术项目，范围比 AI 更广。'),
            d__uk={'fill': PURPLE}, l__uk={'fill': PURPLE},
            st__esp={'o': 1, 'y2': y3 + 7, 'stroke': YELLOW},
            b__esp={'o': 1, 'width': X(y_e1) - X(y_e0), 'fill': YELLOW},
            l__esp={'o': 1, 'fill': YELLOW})

    # Step 4: 2018 Coordinated Plan
    sc.step(bi(f'The {y_plan} coordinated plan proposed joint actions across countries—recording plans, not completed outcomes.',
               f'{y_plan} 年协调计划与多国共同拟定行动提议——它记录当时的计划，而非既成结果。'),
            st__esp={'stroke': TEAL}, b__esp={'fill': TEAL}, l__esp={'fill': TEAL},
            st__plan={'o': 1, 'y2': y3 + 7, 'stroke': YELLOW},
            d__plan={'o': 1, 'stroke': YELLOW},
            l__plan={'o': 1, 'fill': YELLOW})

    # Step 5: Takeaway
    sc.step(bi('Keep research exchanges, national debates and European programs distinct even when their timelines overlap.',
               '即使时间重叠，也应把研究交流、国家争论与欧洲层面计划的范围区分开来。'),
            st__plan={'stroke': GREY}, d__plan={'stroke': BLUE}, l__plan={'fill': BLUE},
            t__end={'o': 1})

    return sc


dims['europe-scales-timeline'] = scene_europe_scales_timeline().write(OUT, 'europe-scales-timeline')
print(json.dumps(dims))
