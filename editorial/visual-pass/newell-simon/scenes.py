import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'newell-simon'
dims = {}


def scene_route_process_models():
    limit_min = 30
    max_transfers = 1
    t_a, t_b, t_c = 35, 28, 24

    sc = Scene(bi('Why final answers hide the search process',
                  '为什么最终答案掩盖了搜索过程'), h=246)

    x0 = 58
    scale = 4.1
    x_lim = x0 + limit_min * scale

    y1, y2, y3 = 46, 90, 134   # three bar top-y slots (height 22 -> centers 57, 101, 145)

    # 30-minute acceptability threshold
    sc.text('t-lim', x_lim, 26,
            bi(f'≤ {limit_min} min limit', f'≤ {limit_min} 分钟上限'),
            size=13, color=YELLOW, weight=600, o=0)
    sc.line('v-lim', x_lim, 36, x_lim, 166, color=YELLOW, sw=1.5, dash='4 3', o=0)

    # Three route time bars + labels
    sc.rect('bar-a', x0, y1, 0, 22, fill=RED, fill_opacity=0.65, rx=4, o=0)
    sc.text('l-a', 214, y1 + 16,
            bi(f'✕ A: {t_a} min', f'✕ A：{t_a}分钟'),
            size=13, color=RED, anchor='start', weight=600, o=0)

    sc.rect('bar-b', x0, y2, 0, 22, fill=BLUE, fill_opacity=0.75, rx=4, o=0)
    sc.text('l-b', 214, y2 + 16,
            bi(f'✓ B: {t_b} min', f'✓ B：{t_b}分钟'),
            size=13, color=BLUE, anchor='start', weight=600, o=0)

    sc.rect('bar-c', x0, y3, 0, 22, fill=TEAL, fill_opacity=0.75, rx=4, o=0)
    sc.text('l-c', 214, y3 + 16,
            bi(f'✓ C: {t_c} min', f'✓ C：{t_c}分钟'),
            size=13, color=TEAL, anchor='start', weight=600, o=0)

    # Two process scan lines and stopping pointers on the left
    sc.line('sc1', 22, 57, 22, 57, color=YELLOW, sw=2.2, o=0)
    sc.circle('p1', 22, 57, 5.5, fill=YELLOW, o=0)

    sc.line('sc2', 40, 57, 40, 57, color=YELLOW, sw=2.2, o=0)
    sc.circle('p2', 40, 57, 5.5, fill=YELLOW, o=0)

    # Bottom process badges
    sc.text('t-m1', 102, 194,
            bi('First OK → B (2 looks)', '首条合格 → B（查2条）'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('t-m2', 298, 194,
            bi('Shortest → C (3 looks)', '全程最短 → C（查3条）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Takeaway
    sc.text('t-end', 200, 230,
            bi('Same answer ≠ same process: track steps & stops',
               '答案相同不代表过程相同：要看查看顺序与停止点'),
            size=13, color=WHITE, anchor='middle', weight=700, o=0)

    # Step 1: Three routes against the 30-minute threshold
    sc.step(bi(f'In a made-up trip choice (at most {limit_min} minutes and {max_transfers} transfer), B and C qualify while A is too long.',
               f'在虚构路线选择中（不超过 {limit_min} 分钟且至多换乘 {max_transfers} 次），B 和 C 合格，A 超时。'),
            t__lim={'o': 1, 'fill': YELLOW},
            v__lim={'o': 1, 'stroke': YELLOW},
            bar__a={'o': 1, 'width': t_a * scale}, l__a={'o': 1},
            bar__b={'o': 1, 'width': t_b * scale}, l__b={'o': 1},
            bar__c={'o': 1, 'width': t_c * scale}, l__c={'o': 1})

    # Step 2: First-acceptable procedure checks A, accepts B, and stops (2 looks)
    sc.step(bi(f'A “first acceptable” rule rejects A, accepts B at {t_b} minutes and stops—never inspecting C.',
               f'“遇到首条合格即停”的规则拒绝 A 后接受 {t_b} 分钟的 B 并停止，根本不查看 C。'),
            t__lim={'fill': GREY}, v__lim={'stroke': GREY},
            sc1={'o': 1, 'y2': 101, 'stroke': YELLOW},
            p1={'o': 1, 'cy': 101, 'fill': YELLOW},
            bar__b={'fill': YELLOW}, l__b={'fill': YELLOW},
            t__m1={'o': 1, 'fill': YELLOW})

    # Step 3: Exhaustive minimum-time procedure inspects all three and picks C (3 looks)
    sc.step(bi(f'An exhaustive rule inspects all three routes and selects C at {t_c} minutes.',
               f'穷尽比较规则则会查完全部三条路线，选出 {t_c} 分钟的 C。'),
            sc1={'stroke': PURPLE}, p1={'fill': PURPLE},
            bar__b={'fill': BLUE}, l__b={'fill': BLUE},
            t__m1={'fill': PURPLE},
            sc2={'o': 1, 'y2': 145, 'stroke': YELLOW},
            p2={'o': 1, 'cy': 145, 'fill': YELLOW},
            bar__c={'fill': YELLOW}, l__c={'fill': YELLOW},
            t__m2={'o': 1, 'fill': YELLOW})

    # Step 4: Present C first -> both pick C, yet 1 look vs 3 looks distinguishes the processes
    sc.step(bi('List C first and both rules pick C—yet one stops after 1 look while the other still checks all 3.',
               '若把 C 排在第一位，两条规则都选 C——但一个只查 1 条就停，另一个仍查满 3 条。'),
            bar__c={'y': y1, 'fill': TEAL}, l__c={'y': y1 + 16, 'fill': TEAL},
            bar__a={'y': y3}, l__a={'y': y3 + 16},
            sc1={'y2': 57, 'stroke': YELLOW},
            p1={'cy': 57, 'fill': YELLOW},
            sc2={'y2': 145, 'stroke': YELLOW},
            p2={'cy': 57, 'fill': YELLOW},
            t__m1={'fill': YELLOW, 'text': bi('First OK → C (1 look)', '首条合格 → C（查1条）')},
            t__m2={'fill': YELLOW})

    # Step 5: Takeaway
    sc.step(bi('Newell and Simon used programs as process models: record what was inspected and why search stopped, not just the answer.',
               '纽厄尔与西蒙把程序当作过程模型：不只看最终答案，还要记录查看了哪些选项、在哪里停止。'),
            sc1={'stroke': PURPLE}, p1={'fill': PURPLE}, t__m1={'fill': PURPLE},
            sc2={'stroke': TEAL}, p2={'fill': TEAL}, t__m2={'fill': TEAL},
            t__end={'o': 1})

    return sc


dims['route-process-models'] = scene_route_process_models().write(OUT, 'route-process-models')
print(json.dumps(dims))
