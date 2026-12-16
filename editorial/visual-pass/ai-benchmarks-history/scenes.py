import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

# Worked two-task aggregation reversal from the article
n_small, n_large = 10, 90
n_total = n_small + n_large               # 100
a_small, a_large = 9, 45
b_small, b_large = 6, 54

a_pct_s = int(round(100 * a_small / n_small))   # 90
a_pct_l = int(round(100 * a_large / n_large))   # 50
b_pct_s = int(round(100 * b_small / n_small))   # 60
b_pct_l = int(round(100 * b_large / n_large))   # 60

a_task_mean = (a_pct_s + a_pct_l) // 2          # 70
b_task_mean = (b_pct_s + b_pct_l) // 2          # 60

a_pooled = int(round(100 * (a_small + a_large) / n_total))   # 54
b_pooled = int(round(100 * (b_small + b_large) / n_total))   # 60

assert (a_task_mean, b_task_mean, a_pooled, b_pooled) == (70, 60, 54, 60)

OUT = R / 'public' / 'anim' / 'ai-benchmarks-history'
dims = {}


def scene_aggregation_rank_reversal():
    sc = Scene(bi('How the scoring rule flips first place',
                  '不改一个答案，汇总规则如何反转排名'), h=258)

    # Top fixed-answers summary cards for Model A and Model B
    sc.rect('top-a', 20, 18, 174, 52, fill='#172136', stroke=BLUE, sw=1.6, rx=7, o=0)
    sc.text('ta-1', 107, 39, bi(f'Model A: {a_small}/{n_small} ({a_pct_s}%)', f'模型 A：小任务 {a_small}/{n_small} ({a_pct_s}%)'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('ta-2', 107, 59, bi(f'large: {a_large}/{n_large} ({a_pct_l}%)', f'大任务 {a_large}/{n_large} ({a_pct_l}%)'),
            size=13, color=BLUE, weight=600, o=0)

    sc.rect('top-b', 206, 18, 174, 52, fill='#172136', stroke=PURPLE, sw=1.6, rx=7, o=0)
    sc.text('tb-1', 293, 39, bi(f'Model B: {b_small}/{n_small} ({b_pct_s}%)', f'模型 B：小任务 {b_small}/{n_small} ({b_pct_s}%)'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('tb-2', 293, 59, bi(f'large: {b_large}/{n_large} ({b_pct_l}%)', f'大任务 {b_large}/{n_large} ({b_pct_l}%)'),
            size=13, color=PURPLE, weight=600, o=0)

    # Bottom two panels: vertical bars from baseline y_base = 228 (100% -> 100 px tall)
    y_base = 226
    scale = 1.05   # 70% -> 73.5 px

    # Left panel: Equal weight per task (A: 70% wins over B: 60%)
    sc.text('lh', 107, 102, bi('equal task weight', '按任务等权平均'),
            size=13, color=GREY, weight=700, o=0)
    sc.line('l-base', 34, y_base, 180, y_base, stroke=DIM, width=1.6, o=0)

    ha_t = round(a_task_mean * scale, 1)
    hb_t = round(b_task_mean * scale, 1)
    sc.rect('l-ba', 54, y_base - ha_t, 42, ha_t, fill=TEAL, rx=4, o=0)
    sc.text('l-ta', 75, y_base - ha_t - 8, f'A {a_task_mean}% ✓', size=13, color=TEAL, weight=700, o=0)

    sc.rect('l-bb', 118, y_base - hb_t, 42, hb_t, fill=PURPLE, rx=4, o=0)
    sc.text('l-tb', 139, y_base - hb_t - 8, f'B {b_task_mean}%', size=13, color=PURPLE, weight=700, o=0)

    # Right panel: Equal weight per question / all 100 pooled (B: 60% wins over A: 54%)
    sc.text('rh', 293, 102, bi(f'all {n_total} pooled', f'全部 {n_total} 题合并'),
            size=13, color=GREY, weight=700, o=0)
    sc.line('r-base', 220, y_base, 366, y_base, stroke=DIM, width=1.6, o=0)

    ha_p = round(a_pooled * scale, 1)
    hb_p = round(b_pooled * scale, 1)
    sc.rect('r-ba', 240, y_base - ha_p, 42, ha_p, fill=BLUE, rx=4, o=0)
    sc.text('r-ta', 261, y_base - ha_p - 8, f'A {a_pooled}%', size=13, color=BLUE, weight=700, o=0)

    sc.rect('r-bb', 304, y_base - hb_p, 42, hb_p, fill=TEAL, rx=4, o=0)
    sc.text('r-tb', 325, y_base - hb_p - 8, f'B {b_pooled}% ✓', size=13, color=TEAL, weight=700, o=0)

    # Step 1: Model A breakdown (90% on small 10-question task, 50% on large 90-question task)
    sc.step(bi(f'In this invented example with tasks of {n_small} and {n_large} questions, model A scores {a_pct_s}% on the small task and {a_pct_l}% on the large one.',
               f'在这个虚构的例子里，两个任务分别有 {n_small} 题与 {n_large} 题。模型 A 在小任务得 {a_pct_s}%，在大任务得 {a_pct_l}%。'),
            top__a={'o': 1, 'stroke': YELLOW},
            ta__1={'o': 1, 'fill': YELLOW},
            ta__2={'o': 1, 'fill': YELLOW})

    # Step 2: Model B breakdown (60% on both tasks)
    sc.step(bi(f'Model B answers {b_small} and {b_large} right on the two tasks, scoring a steady {b_pct_s}% on each.',
               f'模型 B 在两项任务中分别答对 {b_small} 题与 {b_large} 题，两项准确率都稳定在 {b_pct_s}%。'),
            top__a={'stroke': BLUE}, ta__1={'fill': BLUE}, ta__2={'fill': BLUE},
            top__b={'o': 1, 'stroke': YELLOW},
            tb__1={'o': 1, 'fill': YELLOW},
            tb__2={'o': 1, 'fill': YELLOW})

    # Step 3: Equal weight per task -> A leads 70% vs 60%
    sc.step(bi(f'Giving both tasks equal weight averages A to {a_task_mean}% and B to {b_task_mean}%, ranking model A first.',
               f'若按任务等权平均，A 得 {a_task_mean}%、B 得 {b_task_mean}%，模型 A 排在榜首。'),
            top__b={'stroke': PURPLE}, tb__1={'fill': PURPLE}, tb__2={'fill': PURPLE},
            lh={'o': 1, 'fill': YELLOW}, l__base={'o': 1},
            l__ba={'o': 1, 'fill': YELLOW}, l__ta={'o': 1, 'fill': YELLOW},
            l__bb={'o': 1}, l__tb={'o': 1})

    # Step 4: Pool all 100 questions equally -> B leads 60% vs 54%
    sc.step(bi(f'Pooling all {n_total} questions equally gives A {a_pooled}% and B {b_pooled}%—flipping first place to B with no new answers.',
               f'若把全部 {n_total} 题合并计分，A 变为 {a_pooled}%、B 为 {b_pooled}%——答案未变，榜首却换成 B。'),
            lh={'fill': GREY}, l__ba={'fill': TEAL}, l__ta={'fill': TEAL},
            rh={'o': 1, 'fill': YELLOW}, r__base={'o': 1},
            r__ba={'o': 1}, r__ta={'o': 1},
            r__bb={'o': 1, 'fill': YELLOW}, r__tb={'o': 1, 'fill': YELLOW})

    # Step 5: Final takeaway frame
    sc.step(bi('In this small example, one combined score hides per-task trade-offs, because the aggregation rule chooses what counts.',
               '在这个小例子里，单一总分会掩盖分项差异，因为汇总规则本身决定了谁占优。'),
            rh={'fill': GREY}, r__bb={'fill': TEAL}, r__tb={'fill': TEAL})

    return sc


dims['aggregation-rank-reversal'] = scene_aggregation_rank_reversal().write(
    OUT, 'aggregation-rank-reversal')
print(json.dumps(dims))
