import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

# Worked three-stage service reliability chain from the article
p_in = 0.99
a_rec, b_rec = 0.95, 0.97
a_up, b_up = 0.99, 0.90

pct_in = int(round(p_in * 100))               # 99
pct_a_rec = int(round(a_rec * 100))           # 95
pct_b_rec = int(round(b_rec * 100))           # 97
pct_a_up = int(round(a_up * 100))             # 99
pct_b_up = int(round(b_up * 100))             # 90

a_s2 = p_in * a_rec * 100                     # 94.05
b_s2 = p_in * b_rec * 100                     # 96.03
a_tot = round(p_in * a_rec * a_up * 100, 1)   # 93.1
b_tot = round(p_in * b_rec * b_up * 100, 1)   # 86.4
assert (a_tot, b_tot) == (93.1, 86.4)

OUT = R / 'public' / 'anim' / 'bell-labs-ai'
dims = {}


def scene_recognizer_vs_service_reliability():
    sc = Scene(bi('Why the better recognizer loses as a service',
                  '为什么识别率更高的设计在整套服务上反而落后'), h=262)

    # Custom stage chart with explicit y-scale 80%..100% and named x-stages
    x0, x1, x2 = 80, 200, 320
    y_top, y_bot = 34, 194   # 100% -> 34, 80% -> 194 (8 px per percentage point)

    def Y(pct):
        return y_bot - (pct - 80.0) / 20.0 * (y_bot - y_top)

    for yv in (80, 90, 100):
        sc.line(f'grid-{yv}', 60, Y(yv), 346, Y(yv), stroke=DIM, width=1.2, dash='3 3', o=0)
        sc.text(f'yt-{yv}', 52, Y(yv) + 4, f'{yv}%', size=13, color=GREY, anchor='end', o=0)

    for idx, (xp, lbl) in enumerate([
        (x0, bi('1. input', '1. 输入送达')),
        (x1, bi('2. recognize', '2. 模型识别')),
        (x2, bi('3. available', '3. 服务可用')),
    ]):
        sc.text(f'xt-{idx}', xp, y_bot + 24, lbl, size=13, color=GREY, weight=600, o=0)

    # Stage 1 shared dot at 99%
    sc.circle('p-start', x0, Y(pct_in), 5.0, fill=BLUE, o=0)
    sc.text('lbl-start', x0 + 6, Y(pct_in) - 10, f'{pct_in}%', size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Stage 1 -> Stage 2 segments (B's 97% recognizer sits ABOVE A's 95% recognizer)
    sc.line('a-seg1', x0, Y(pct_in), x1, Y(a_s2), stroke=TEAL, width=2.5, o=0)
    sc.circle('a-p2', x1, Y(a_s2), 4.6, fill=TEAL, o=0)
    sc.text('a-lbl2', x1 - 8, Y(a_s2) + 19, bi(f'A: {pct_a_rec}%', f'A：{pct_a_rec}%'),
            size=13, color=TEAL, anchor='end', weight=700, o=0)

    sc.line('b-seg1', x0, Y(pct_in), x1, Y(b_s2), stroke=RED, width=2.5, o=0)
    sc.circle('b-p2', x1, Y(b_s2), 4.6, fill=RED, o=0)
    sc.text('b-lbl2', x1 + 8, Y(b_s2) - 9, bi(f'B: {pct_b_rec}%', f'B：{pct_b_rec}%'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Stage 2 -> Stage 3 segments (crossover! A stays at 93.1%, B drops to 86.4%)
    sc.line('a-seg2', x1, Y(a_s2), x2, Y(a_tot), stroke=TEAL, width=2.6, o=0)
    sc.circle('a-p3', x2, Y(a_tot), 5.2, fill=TEAL, o=0)
    sc.text('a-lbl3', x2 - 6, Y(a_tot) - 11, f'A: {a_tot}% ✓',
            size=13, color=TEAL, anchor='end', weight=700, o=0)

    sc.line('b-seg2', x1, Y(b_s2), x2, Y(b_tot), stroke=RED, width=2.6, o=0)
    sc.circle('b-p3', x2, Y(b_tot), 5.2, fill=RED, o=0)
    sc.text('b-lbl3', x2 - 6, Y(b_tot) + 19, f'B: {b_tot}% ✗',
            size=13, color=RED, anchor='end', weight=700, o=0)

    # Step 1: Both designs start at 99% input arrival
    s1 = {f'grid-{yv}': {'o': 1} for yv in (80, 90, 100)}
    s1.update({f'yt-{yv}': {'o': 1} for yv in (80, 90, 100)})
    s1.update({f'xt-{i}': {'o': 1} for i in range(3)})
    s1.update({'p-start': {'o': 1, 'fill': YELLOW}, 'lbl-start': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Invented example: a service works only if the input arrives, it is recognized, and the service is up. Both designs: input arrives {pct_in}%.',
                 f'虚构例子：服务成功要同时满足输入送达、识别正确、服务可用。两个设计的输入送达率都是 {pct_in}%。'), s1)

    # Step 2: At recognition stage, B leads (97% vs A's 95%)
    sc.step(bi(f'Then recognition: design B is right {pct_b_rec}% of the time, A only {pct_a_rec}%. Judged on recognition alone, B is better.',
               f'再看识别：设计 B 识别正确的比例是 {pct_b_rec}%，A 只有 {pct_a_rec}%。只比识别的话，B 更好。'),
            p__start={'fill': BLUE}, lbl__start={'fill': BLUE},
            a__seg1={'o': 1}, a__p2={'o': 1}, a__lbl2={'o': 1},
            b__seg1={'o': 1, 'stroke': YELLOW},
            b__p2={'o': 1, 'fill': YELLOW},
            b__lbl2={'o': 1, 'fill': YELLOW})

    # Step 3: Design A's 99% availability holds whole-service success at 93.1%
    sc.step(bi(f'Last, the service must be up. Design A is up {pct_a_up}% of the time, so about {a_tot}% of attempts succeed from start to finish.',
               f'最后，服务还得在线。设计 A 在线的时间占 {pct_a_up}%，从头到尾成功的比例约为 {a_tot}%。'),
            b__seg1={'stroke': RED}, b__p2={'fill': RED}, b__lbl2={'fill': RED},
            a__seg2={'o': 1, 'stroke': YELLOW},
            a__p3={'o': 1, 'fill': YELLOW},
            a__lbl3={'o': 1, 'fill': YELLOW})

    # Step 4: Design B's 90% availability drops whole-service success across A down to 86.4%
    sc.step(bi(f'Design B is up only {pct_b_up}% of the time, so its start-to-finish success drops to about {b_tot}%, below A.',
               f'设计 B 在线的时间只有 {pct_b_up}%，从头到尾的成功率降到约 {b_tot}%，低于 A。'),
            a__seg2={'stroke': TEAL}, a__p3={'fill': TEAL}, a__lbl3={'fill': TEAL},
            b__seg2={'o': 1, 'stroke': YELLOW},
            b__p3={'o': 1, 'fill': YELLOW},
            b__lbl3={'o': 1, 'fill': YELLOW})

    # Step 5: Final takeaway frame
    sc.step(bi('In this invented example, the design with the better recognizer loses overall, because the service is down more often.',
               '在这个虚构的例子里，识别更准的设计总体反而更差，因为它的服务更常不在线。'),
            b__seg2={'stroke': RED}, b__p3={'fill': RED}, b__lbl3={'fill': RED})

    return sc


dims['recognizer-vs-service-reliability'] = scene_recognizer_vs_service_reliability().write(
    OUT, 'recognizer-vs-service-reliability')
print(json.dumps(dims))
