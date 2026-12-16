import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'ai-china-history'
dims = {}


def scene_layered_timeline():
    y_ax0, y_ax1, y_ax2 = 1950, 1990, 2030
    y_book = 1954
    y_lab0, y_lab1 = 1984, 1987
    y_plan = 2017
    y_g1, y_g2, y_g3 = 2020, 2025, 2030

    sc = Scene(bi('Three kinds of evidence in China AI history',
                  '中国AI史中的三类不同证据'), h=250)

    def X(yr):
        return 32 + (yr - y_ax0) / (y_ax2 - y_ax0) * 336

    ya = 192
    # True-distance time axis 1950-2030
    sc.line('tl', X(y_ax0), ya, X(y_ax2), ya, color=GREY, sw=1.6, o=0)
    for i, yr in enumerate((y_ax0, y_ax1, y_ax2)):
        sc.line(f'tk{i}', X(yr), ya, X(yr), ya + 5, color=GREY, sw=1.5, o=0)
        sc.text(f'tlb{i}', X(yr), ya + 20, str(yr), size=13, color=GREY, o=0)

    # Layer 1: 1954 cybernetics book (ideas)
    y1 = 42
    sc.line('st-book', X(y_book), ya, X(y_book), ya, color=YELLOW, sw=1.4, dash='3 3', o=0)
    sc.circle('d-book', X(y_book), y1, 5.5, fill=YELLOW, o=0)
    sc.text('l-book', X(y_book) + 12, y1 + 5,
            bi(f'{y_book}: Tsien cybernetics book', f'{y_book}：钱学森控制论著作'),
            size=13, color=YELLOW, anchor='start', weight=600, o=0)

    # Layer 2: 1984-1987 pattern recognition lab (institution)
    y2 = 96
    sc.line('st-lab', X(y_lab0), ya, X(y_lab0), ya, color=YELLOW, sw=1.4, dash='3 3', o=0)
    sc.rect('b-lab', X(y_lab0), y2 - 6, 0, 12, fill=YELLOW, rx=3, o=0)
    sc.line('c-lab', X(y_lab1), y2, X(y_lab1), y2, color=YELLOW, sw=2.2, dash='4 3', o=0)
    sc.text('l-lab', X(y_lab0), y2 - 14,
            bi(f'{y_lab0}–{y_lab1}: Pattern lab', f'{y_lab0}–{y_lab1}：模式识别实验室'),
            size=13, color=YELLOW, anchor='middle', weight=600, o=0)

    # Layer 3: 2017 plan + staged future goals (2020, 2025, 2030)
    y3 = 148
    sc.line('st-plan', X(y_plan), ya, X(y_plan), ya, color=YELLOW, sw=1.4, dash='3 3', o=0)
    sc.circle('d-plan', X(y_plan), y3, 5.5, fill=YELLOW, o=0)
    sc.text('l-plan', X(y_plan) - 12, y3 + 5,
            bi(f'{y_plan}: AI plan', f'{y_plan}：发展规划'),
            size=13, color=YELLOW, anchor='end', weight=600, o=0)

    p0 = [(X(y_plan), y3), (X(y_plan), y3), (X(y_plan), y3), (X(y_plan), y3)]
    p1 = [(X(y_plan), y3), (X(y_g1), 138), (X(y_g2), 124), (X(y_g3), 106)]
    sc.polyline('g-ramp', p0, color=YELLOW, sw=2.0, dash='4 3', o=0)
    for tag, gx, gy in (('g1', X(y_g1), 138), ('g2', X(y_g2), 124), ('g3', X(y_g3), 106)):
        sc.circle(tag, gx, gy, 4.0, fill=BG, stroke=YELLOW, sw=2.0, o=0)
    sc.text('l-goals', X(y_g3) + 6, 93,
            bi(f'{y_g1}–{y_g3} goals', f'{y_g1}–{y_g3} 阶段目标'),
            size=13, color=YELLOW, anchor='end', weight=600, o=0)

    # Takeaway
    sc.text('t-end', 200, 236,
            bi('Ideas, labs and policy targets sit on separate layers',
               '思想传播、研究机构与规划目标属于不同证据层'),
            size=13, color=WHITE, anchor='middle', weight=700, o=0)

    # Step 1: 1954 book
    sc.step(bi(f'On a true timeline, Qian Xuesen’s {y_book} cybernetics book marks control-theory ideas, not a domestic AI lab.',
               f'按真实时间距，{y_book} 年钱学森控制论著作代表国际思想背景，而非国内 AI 实验室。'),
            tl={'o': 1}, tk0={'o': 1}, tk1={'o': 1}, tk2={'o': 1},
            tlb0={'o': 1}, tlb1={'o': 1}, tlb2={'o': 1},
            st__book={'o': 1, 'y2': y1 + 7, 'stroke': YELLOW},
            d__book={'o': 1, 'fill': YELLOW},
            l__book={'o': 1, 'fill': YELLOW})

    # Step 2: 1984-1987 laboratory
    sc.step(bi(f'Thirty years later, a national pattern-recognition lab began preparation in {y_lab0} and reached opening or acceptance milestones in {y_lab1}.',
               f'三十年后，模式识别国家重点实验室于 {y_lab0} 年筹建，{y_lab1} 年迎来开放或验收节点。'),
            st__book={'stroke': BLUE}, d__book={'fill': BLUE}, l__book={'fill': BLUE},
            st__lab={'o': 1, 'y2': y2 + 7, 'stroke': YELLOW},
            b__lab={'o': 1, 'width': X(y_lab1) - X(y_lab0), 'fill': YELLOW},
            c__lab={'o': 1, 'x2': X(y_lab1) + 46, 'stroke': YELLOW},
            l__lab={'o': 1, 'fill': YELLOW})

    # Step 3: 2017 national plan
    sc.step(bi(f'Another thirty years on, the July {y_plan} national plan coordinates policy—without creating earlier research.',
               f'又过三十年，{y_plan} 年 7 月的国家规划协调政策，但并未创造此前的全部研究。'),
            st__lab={'stroke': TEAL}, b__lab={'fill': TEAL}, c__lab={'stroke': TEAL}, l__lab={'fill': TEAL},
            st__plan={'o': 1, 'y2': y3 + 7, 'stroke': YELLOW},
            d__plan={'o': 1, 'fill': YELLOW},
            l__plan={'o': 1, 'fill': YELLOW})

    # Step 4: 2020, 2025, 2030 staged goals
    sc.step(bi(f'From {y_plan}, the plan projects staged industry goals for {y_g1}, {y_g2} and {y_g3}—targets, not completed results.',
               f'规划从 {y_plan} 年向 {y_g1}、{y_g2}、{y_g3} 延伸阶段目标——它们是目标而非既成结果。'),
            st__plan={'stroke': PURPLE}, d__plan={'fill': PURPLE}, l__plan={'fill': PURPLE},
            g__ramp={'o': 1, 'points': pts_str(p1), 'stroke': YELLOW},
            g1={'o': 1, 'stroke': YELLOW}, g2={'o': 1, 'stroke': YELLOW}, g3={'o': 1, 'stroke': YELLOW},
            l__goals={'o': 1, 'fill': YELLOW})

    # Step 5: Takeaway
    sc.step(bi('Keep transnational ideas, domestic labs and future policy targets distinct instead of merging them into one story.',
               '把跨国思想、国内机构与政策目标分开阅读，不要混成同一条单线叙事。'),
            g__ramp={'stroke': PURPLE},
            g1={'stroke': PURPLE}, g2={'stroke': PURPLE}, g3={'stroke': PURPLE},
            l__goals={'fill': PURPLE},
            t__end={'o': 1})

    return sc


dims['layered-timeline'] = scene_layered_timeline().write(OUT, 'layered-timeline')
print(json.dumps(dims))
