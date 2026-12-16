import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('traffic-optimization')
path_times = ns['path_times']

f_two = {'s-v-t': 0.5, 's-w-t': 0.5}
t_two = path_times(f_two, ['s-v-t', 's-w-t'])
t_opt = sum(f_two[p] * t_two[p] for p in f_two)         # 1.5
e_half = 0.5
t_try = e_half + 0.0 + e_half                           # 1.0

f_three = {'s-v-t': 0.0, 's-w-t': 0.0, 's-v-w-t': 1.0}
t_three = path_times(f_three, ['s-v-t', 's-w-t', 's-v-w-t'])
t_eq = t_three['s-v-w-t']                               # 2.0

OUT = R / 'public' / 'anim' / 'traffic-optimization'
dims = {}


def scene_braess_paradox():
    sc = Scene(bi('Why a new shortcut can slow every driver',
                  '为什么新捷径会让所有车变慢'), h=296)

    # Nodes of the diamond network: s (left), v (top), w (bottom), t (right)
    sc.circle('ns', 56, 102, 10, fill='#172136', stroke=WHITE, sw=1.8, o=0)
    sc.text('ls', 36, 107, 's', size=14, color=WHITE, weight=700, o=0)

    sc.circle('nv', 200, 40, 10, fill='#172136', stroke=WHITE, sw=1.8, o=0)
    sc.text('lv', 200, 21, 'v', size=14, color=WHITE, weight=700, o=0)

    sc.circle('nw', 200, 164, 10, fill='#172136', stroke=WHITE, sw=1.8, o=0)
    sc.text('lw', 200, 189, 'w', size=14, color=WHITE, weight=700, o=0)

    sc.circle('nt', 344, 102, 10, fill='#172136', stroke=WHITE, sw=1.8, o=0)
    sc.text('lt', 364, 107, 't', size=14, color=WHITE, weight=700, o=0)

    # Directed road links (endpoints cleared from circles and labels)
    sc.arrow('e-sv', 68, 96, 187, 46, color=BLUE, width=2.6, o=0)
    sc.arrow('e-vt', 213, 46, 332, 96, color=BLUE, width=2.6, o=0)
    sc.arrow('e-sw', 68, 108, 187, 158, color=BLUE, width=2.6, o=0)
    sc.arrow('e-wt', 213, 158, 332, 108, color=BLUE, width=2.6, o=0)
    sc.arrow('e-vw', 200, 54, 200, 150, color=YELLOW, width=2.6, dash='4 3', o=0)

    # Edge travel-time labels positioned well clear of the edge segments
    sc.text('t-sv', 114, 54, bi(f'x = {e_half:.1f} h', f'x = {e_half:.1f} 小时'),
            size=13, color=BLUE, anchor='end', weight=700, o=0)
    sc.text('t-vt', 286, 54, bi('1.0 h', '1.0 小时'),
            size=13, color=GREY, anchor='start', o=0)
    sc.text('t-sw', 114, 158, bi('1.0 h', '1.0 小时'),
            size=13, color=GREY, anchor='end', o=0)
    sc.text('t-wt', 286, 158, bi(f'x = {e_half:.1f} h', f'x = {e_half:.1f} 小时'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('t-vw', 212, 107, bi('0 h', '0 小时'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Bottom travel-time bar (scale: 92 px per hour)
    bx, scale = 100, 92.0
    w_opt = t_opt * scale
    w_eq = t_eq * scale
    sc.text('blbl', 18, 226, bi('Trip time', '行程时间'),
            size=13, color=GREY, anchor='start', o=0)
    sc.rect('tbar', bx, 213, w_opt, 17, fill=TEAL, rx=4, o=0)
    sc.line('opt-mark', bx + w_opt, 207, bx + w_opt, 236,
            color=TEAL, width=1.8, dash='3 2', o=0)
    sc.text('opt-lbl', bx + w_opt, 203, bi(f'✓ {t_opt:.1f} h', f'✓ {t_opt:.1f} 小时'),
            size=13, color=TEAL, anchor='middle', weight=700, o=0)
    sc.text('tval', bx + w_opt + 8, 226, bi(f'{t_opt:.1f} h', f'{t_opt:.1f} 小时'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 250, 368, 34, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi('New roads shift routes; drivers re-optimize',
               '改动道路会改变选路，假定路线固定可能误导'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Two symmetric routes, 0.5 flow each -> 1.5 h
    sc.step(bi(f'With two routes, traffic splits evenly. Each variable road takes {e_half:.1f} hours plus a 1.0-hour road, so every trip takes {t_opt:.1f} hours.',
               f'只有上下两条路时，车流对半分：可变路段耗时 {e_half:.1f} 小时，加上 1.0 小时路段，全程 {t_opt:.1f} 小时。'),
            ns={'o': 1}, ls={'o': 1}, nv={'o': 1}, lv={'o': 1},
            nw={'o': 1}, lw={'o': 1}, nt={'o': 1}, lt={'o': 1},
            e__sv={'o': 1, 'stroke': YELLOW}, e__vt={'o': 1, 'stroke': BLUE},
            e__sw={'o': 1, 'stroke': BLUE}, e__wt={'o': 1, 'stroke': YELLOW},
            t__sv={'o': 1, 'fill': YELLOW}, t__vt={'o': 1},
            t__sw={'o': 1}, t__wt={'o': 1, 'fill': YELLOW},
            blbl={'o': 1}, tbar={'o': 1, 'fill': YELLOW}, tval={'o': 1, 'fill': YELLOW})

    # Step 2: Add free 0-hour link v -> w
    sc.step(bi(f'Add a free 0-hour link from v to w. To a single driver, the zigzag route looks faster at {t_try:.1f} hour instead of {t_opt:.1f} hours.',
               f'在 v 和 w 之间加一条 0 小时免费新路。对单个司机来说，折线捷径似乎只需 {t_try:.1f} 小时，比 {t_opt:.1f} 小时快。'),
            e__sv={'stroke': BLUE}, e__wt={'stroke': BLUE},
            t__sv={'fill': BLUE}, t__wt={'fill': BLUE},
            tbar={'fill': TEAL}, tval={'fill': TEAL},
            e__vw={'o': 1, 'stroke': YELLOW}, t__vw={'o': 1, 'fill': YELLOW})

    # Step 3: All traffic shifts onto s -> v -> w -> t; variable edges double to 1.0 h, trip grows to 2.0 h
    sc.step(bi(f'Every driver switches to the shortcut. Both variable roads now carry all traffic and take 1.0 hour each, pushing trips to {t_eq:.1f} hours.',
               f'所有司机都改走捷径，两条可变路段都挤满全部车流、各需 1.0 小时，全程反而升到 {t_eq:.1f} 小时。'),
            e__vt={'stroke': DIM, 'sw': 1.4}, e__sw={'stroke': DIM, 'sw': 1.4},
            t__vt={'fill': DIM}, t__sw={'fill': DIM},
            e__sv={'stroke': YELLOW, 'sw': 4.2},
            e__vw={'stroke': YELLOW, 'sw': 4.2, 'dash': 'none'},
            e__wt={'stroke': YELLOW, 'sw': 4.2},
            t__sv={'text': bi('x = 1.0 h', 'x = 1.0 小时'), 'fill': YELLOW},
            t__wt={'text': bi('x = 1.0 h', 'x = 1.0 小时'), 'fill': YELLOW},
            tbar={'width': w_eq, 'fill': YELLOW},
            tval={'x': bx + w_eq + 8, 'text': bi(f'✗ {t_eq:.1f} h', f'✗ {t_eq:.1f} 小时'), 'fill': YELLOW})

    # Step 4: Compare against optimal 1.5 h benchmark (4/3 price of anarchy)
    sc.step(bi(f'Selfish routing settles at {t_eq:.1f} hours even though closing the new link keeps {t_opt:.1f} hours—a 4/3 slowdown.',
               f'自私选路停在 {t_eq:.1f} 小时，而封闭新路本可保持 {t_opt:.1f} 小时——所有人都慢了三分之一（4/3 倍）。'),
            e__sv={'stroke': RED}, e__vw={'stroke': RED}, e__wt={'stroke': RED},
            t__sv={'fill': RED}, t__vw={'fill': RED}, t__wt={'fill': RED},
            tbar={'fill': RED}, tval={'fill': RED},
            opt__mark={'o': 1, 'stroke': YELLOW}, opt__lbl={'o': 1, 'fill': YELLOW})

    # Step 5: Takeaway
    sc.step(bi('Changing roads or signals changes where drivers go, so optimizing traffic assuming fixed routes can backfire.',
               '改动道路或信号灯会改变司机的路线选择，假定路线不变的优化可能适得其反。'),
            opt__mark={'stroke': TEAL}, opt__lbl={'fill': TEAL},
            bar={'o': 1}, bt={'o': 1})

    return sc


dims['braess-paradox'] = scene_braess_paradox().write(OUT, 'braess-paradox')
print(json.dumps(dims))
