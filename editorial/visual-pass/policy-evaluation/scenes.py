import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('policy-evaluation')
P, r = ns['model']()
policy = ns['policy_matrix']([1, 1, 0], P)
exact = ns['exact_value'](P, r, policy, 0.9)
_, tr_sync = ns['iterative_evaluation'](P, r, policy, mode='synchronous')
_, tr_inp = ns['iterative_evaluation'](P, r, policy, mode='in-place')

sync_by = {row['sweep']: row['value'] for row in tr_sync}
inp_by = {row['sweep']: row['value'] for row in tr_inp}
ex_e, ex_r = float(exact[0]), float(exact[1])

OUT = R / 'public' / 'anim' / 'policy-evaluation'
dims = {}


def scene_sweep_race():
    sc = Scene(bi('Use new values now, or wait a round?',
                  '新算出的值，马上用还是下一轮用'), h=306)

    # Bar chart stage: y from 0 to 5.5
    base_y = 200
    top_y = 62
    max_v = 5.5

    def y_of(v):
        return base_y - (v / max_v) * (base_y - top_y)

    # Baseline and dashed exact-value targets
    sc.line('base', 30, base_y, 376, base_y, color=GREY, sw=1.5, o=0)
    sc.line('tgt-e', 30, y_of(ex_e), 192, y_of(ex_e), color=BLUE, sw=1.4, dash='4 3', o=0)
    sc.line('tgt-r', 214, y_of(ex_r), 376, y_of(ex_r), color=TEAL, sw=1.4, dash='4 3', o=0)
    sc.text('tl-e', 111, y_of(ex_e) - 26, bi(f'true {ex_e:.2f}', f'真值 {ex_e:.2f}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('tl-r', 295, y_of(ex_r) - 26, bi(f'true {ex_r:.2f}', f'真值 {ex_r:.2f}'),
            size=13, color=TEAL, weight=700, o=0)

    # Four animated bars: Entry (Sync, In-place) and Room (Sync, In-place)
    bw = 54
    xs = {'se': 46, 'ie': 122, 'sr': 230, 'ir': 306}
    for key, col in [('se', BLUE), ('ie', PURPLE), ('sr', BLUE), ('ir', PURPLE)]:
        sc.rect(f'b-{key}', xs[key], base_y, bw, 0, fill=col, rx=4, o=0)
        sc.text(f'v-{key}', xs[key] + bw / 2, base_y - 8, '0.00', size=13, color=WHITE, weight=700, o=0)

    # Sub-labels under bars
    sc.text('l-se', xs['se'] + bw / 2, base_y + 18, bi('wait', '下轮用'), size=13, color=GREY, o=0)
    sc.text('l-ie', xs['ie'] + bw / 2, base_y + 18, bi('use now', '马上用'), size=13, color=GREY, o=0)
    sc.text('l-sr', xs['sr'] + bw / 2, base_y + 18, bi('wait', '下轮用'), size=13, color=GREY, o=0)
    sc.text('l-ir', xs['ir'] + bw / 2, base_y + 18, bi('use now', '马上用'), size=13, color=GREY, o=0)

    sc.text('g-e', 111, base_y + 38, bi('Entry value', '入口价值'), size=13, color=WHITE, weight=700, o=0)
    sc.text('g-r', 295, base_y + 38, bi('Room value', '房间价值'), size=13, color=WHITE, weight=700, o=0)
    sc.text('sw-lbl', 200, 22, bi('Pass 0', '第 0 轮'), size=14, color=YELLOW, weight=700, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 254 + 19 + 5,
            bi('Here: same values, sooner if used at once',
               '本例中：结果相同，马上用更快到达'),
            size=13, color=YELLOW, weight=700, o=0)

    def bar_state(key, val, col):
        h = max(0, (val / max_v) * (base_y - top_y))
        return {
            f'b-{key}': {'o': 1, 'y': base_y - h, 'height': h, 'fill': col},
            f'v-{key}': {'o': 1, 'y': base_y - h - 8, 'text': f'{val:.2f}', 'fill': col if col == YELLOW else WHITE},
        }

    # Step 1: Sweep 0 (all zero)
    s1 = {
        'base': {'o': 1}, 'tgt-e': {'o': 1}, 'tgt-r': {'o': 1},
        'tl-e': {'o': 1}, 'tl-r': {'o': 1}, 'sw-lbl': {'o': 1},
        'l-se': {'o': 1}, 'l-ie': {'o': 1}, 'l-sr': {'o': 1}, 'l-ir': {'o': 1},
        'g-e': {'o': 1}, 'g-r': {'o': 1},
    }
    for k in ('se', 'ie', 'sr', 'ir'):
        s1.update(bar_state(k, 0.0, YELLOW))
    sc.change(bi(f'Made-up arcade game: estimate what two places are worth, pass by pass from zero. Dashed lines mark the true values.',
           f'虚构街机游戏：从零开始，一轮轮估算两个位置值多少分。虚线是真实价值。'), s1)

    # Step 2: Sweep 1 ([0, 1.6])
    s1_e, s1_r = sync_by[1][0], sync_by[1][1]
    s2 = {'sw-lbl': {'text': bi('Pass 1', '第 1 轮'), 'fill': YELLOW}}
    s2.update(bar_state('se', s1_e, BLUE))
    s2.update(bar_state('ie', inp_by[1][0], PURPLE))
    s2.update(bar_state('sr', s1_r, YELLOW))
    s2.update(bar_state('ir', inp_by[1][1], YELLOW))
    sc.change(bi(f'After pass 1 both ways match: entry {s1_e:.2f}, room {s1_r:.2f}, the points a spin pays at once.',
           f'第 1 轮两种做法相同：入口 {s1_e:.2f}，房间 {s1_r:.2f}，即转盘当场给的分。'), s2)

    # Step 3: Sweep 2 (Sync 2.18 vs In-place 2.69!)
    s2_se, s2_sr = sync_by[2][0], sync_by[2][1]
    s2_ie, s2_ir = inp_by[2][0], inp_by[2][1]
    s3 = {'sw-lbl': {'text': bi('Pass 2', '第 2 轮'), 'fill': YELLOW}}
    s3.update(bar_state('se', s2_se, BLUE))
    s3.update(bar_state('ie', s2_ie, PURPLE))
    s3.update(bar_state('sr', s2_sr, BLUE))
    s3.update(bar_state('ir', s2_ir, YELLOW))
    sc.change(bi(f'Pass 2: “use now” takes the new entry value at once, so its room reaches {s2_ir:.2f}. Waiting gives only {s2_sr:.2f}.',
           f'第 2 轮：“马上用”立刻采用入口新值，房间到 {s2_ir:.2f}；“下轮用”只有 {s2_sr:.2f}。'), s3)

    # Step 4: Sweep 5
    s5_se, s5_sr = sync_by[5][0], sync_by[5][1]
    s5_ie, s5_ir = inp_by[5][0], inp_by[5][1]
    s4 = {'sw-lbl': {'text': bi('Pass 5', '第 5 轮'), 'fill': YELLOW}}
    s4.update(bar_state('se', s5_se, BLUE))
    s4.update(bar_state('ie', s5_ie, YELLOW))
    s4.update(bar_state('sr', s5_sr, BLUE))
    s4.update(bar_state('ir', s5_ir, YELLOW))
    sc.change(bi(f'By pass 5 the room is at {s5_ir:.2f} when new values are used at once, and {s5_sr:.2f} when they wait.',
           f'到第 5 轮，房间值“马上用”是 {s5_ir:.2f}，“下轮用”是 {s5_sr:.2f}。'), s4)

    # Step 5: Sweep 15
    s15_se, s15_sr = sync_by[15][0], sync_by[15][1]
    s15_ie, s15_ir = inp_by[15][0], inp_by[15][1]
    s5 = {'sw-lbl': {'text': bi('Pass 15', '第 15 轮'), 'fill': YELLOW}}
    s5.update(bar_state('se', s15_se, BLUE))
    s5.update(bar_state('ie', s15_ie, YELLOW))
    s5.update(bar_state('sr', s15_sr, BLUE))
    s5.update(bar_state('ir', s15_ir, YELLOW))
    sc.change(bi(f'By pass 15, using new values at once is closer to the dashed line: {s15_ir:.2f} against {s15_sr:.2f}.',
           f'到第 15 轮，“马上用”更接近虚线：{s15_ir:.2f}，对比 {s15_sr:.2f}。'), s5)

    # Step 6: Final converged + Takeaway
    s6 = {'sw-lbl': {'text': bi('Converged', '收敛完成'), 'fill': TEAL},
          'tbar': {'o': 1}, 'ttxt': {'o': 1}}
    s6.update(bar_state('se', ex_e, BLUE))
    s6.update(bar_state('ie', ex_e, TEAL))
    s6.update(bar_state('sr', ex_r, BLUE))
    s6.update(bar_state('ir', ex_r, TEAL))
    sc.change(bi(f'In this small run both ways reach the same true values, and using new numbers at once gets there in fewer passes.',
           f'在这个小例子里，两种做法得到相同真值，马上用新数字所需轮数更少。'), s6)

    return sc


dims['sweep-race'] = scene_sweep_race().write(OUT, 'sweep-race')
print(json.dumps(dims))
