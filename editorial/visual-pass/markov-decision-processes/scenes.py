import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('markov-decision-processes')
model = ns['model']
outcomes = ns['outcomes']

p_s1, _, r_s1 = model['pending']['standard'][0]       # 0.75, 'done', 4
p_f1, _, r_f1 = model['pending']['standard'][1]       # 0.25, 'pending', -1
ev1 = sum(p * r for p, _, r in model['pending']['standard'])  # 2.75

p_leaf_stop, _, r_leaf_stop = outcomes[0]             # 0.75, 'done', 4
p_leaf_ok2, _, r_leaf_ok2 = outcomes[1]               # 0.1875, 'done', 3
p_leaf_fail2, _, r_leaf_fail2 = outcomes[2]           # 0.0625, 'pending', -2

ev2 = sum(p * r for p, _, r in outcomes)              # 3.4375
p_done = sum(p for p, s, _ in outcomes if s == 'done')  # 0.9375

OUT = R / 'public' / 'anim' / 'markov-decision-processes'
dims = {}


def scene_two_attempt_delivery_tree():
    sc = Scene(bi('Planning for what happens after a failure',
                  '把失败后的下一步也写进计划'), h=296)

    # Column headers
    sc.text('h0', 44, 22, bi('start', '起点'), size=13, color=GREY, weight=700, o=0)
    sc.text('h1', 162, 22, bi('try 1', '第 1 次'), size=13, color=GREY, weight=700, o=0)
    sc.text('h2', 318, 22, bi('after try 2', '第 2 次后'), size=13, color=GREY, weight=700, o=0)

    # Arrows between columns (drawn before boxes)
    sc.arrow('a-1ok', 76, 118, 112, 72, color=TEAL, width=2.4, o=0)
    sc.arrow('a-1fail', 76, 130, 112, 168, color=BLUE, width=2.0, o=0)
    sc.arrow('a-stop', 212, 66, 248, 56, color=TEAL, width=2.4, o=0)
    sc.arrow('a-2ok', 212, 166, 248, 130, color=TEAL, width=2.2, o=0)
    sc.arrow('a-2fail', 212, 178, 248, 198, color=RED, width=1.8, dash='4 3', o=0)

    # Start box (x=12..76, center=44, y=106..142)
    sc.rect('b0', 12, 106, 64, 36, fill='#172136', stroke=BLUE, sw=1.6, rx=7, o=0)
    sc.text('t0', 44, 106 + 18 + 5, bi('pending', '待递送'),
            size=13, color=BLUE, weight=700, o=0)

    # Try 1 boxes (x=114..210, center=162, w=96)
    sc.rect('b1-ok', 114, 48, 96, 36, fill='#172136', stroke=TEAL, sw=1.6, rx=7, o=0)
    sc.text('t1-ok', 162, 48 + 18 + 5, f'✓ {p_s1} (+{r_s1})',
            size=13, color=TEAL, weight=700, o=0)

    sc.rect('b1-fail', 114, 154, 96, 36, fill='#172136', stroke=BLUE, sw=1.6, rx=7, o=0)
    sc.text('t1-fail', 162, 154 + 18 + 5, f'{p_f1} ({r_f1})',
            size=13, color=BLUE, weight=700, o=0)

    # Final leaf boxes (x=250..386, center=318, w=136)
    sc.rect('b2-stop', 250, 36, 136, 36, fill='#172136', stroke=TEAL, sw=1.6, rx=7, o=0)
    sc.text('t2-stop', 318, 36 + 18 + 5,
            bi(f'✓ {p_leaf_stop}: +{r_leaf_stop}', f'✓ {p_leaf_stop}：+{r_leaf_stop}'),
            size=13, color=TEAL, weight=700, o=0)

    sc.rect('b2-ok', 250, 110, 136, 36, fill='#172136', stroke=TEAL, sw=1.6, rx=7, o=0)
    sc.text('t2-ok', 318, 110 + 18 + 5,
            bi(f'✓ {p_leaf_ok2}: +{r_leaf_ok2}', f'✓ {p_leaf_ok2}：+{r_leaf_ok2}'),
            size=13, color=TEAL, weight=700, o=0)

    sc.rect('b2-fail', 250, 184, 136, 36, fill='#172136', stroke=RED, sw=1.6, rx=7, o=0)
    sc.text('t2-fail', 318, 184 + 18 + 5,
            bi(f'✕ {p_leaf_fail2}: {r_leaf_fail2}', f'✕ {p_leaf_fail2}：{r_leaf_fail2}'),
            size=13, color=RED, weight=700, o=0)

    # Bottom summary / takeaway banner
    sc.rect('bar', 14, 244, 372, 36, fill='#172136', stroke=TEAL, sw=1.4, rx=7, o=0)
    sc.text('bar-txt', 200, 244 + 18 + 5,
            bi(f'expected reward {ev2}  ·  delivered {p_done}',
               f'期望回报 {ev2}  ·  送达概率 {p_done}'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Pending package
    sc.change(bi('In this made-up example, a package starts pending. A standard delivery try costs 1 and earns 5 if it arrives.',
                 '在这个虚构例子里，包裹起初待递送：标准尝试花费 1，送达可获得奖励 5。'), {
        'h0': {'o': 1},
        'b0': {'o': 1, 'stroke': YELLOW},
        't0': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: First attempt branches
    sc.change(bi(f'The first try delivers with chance {p_s1} (net +{r_s1}) or fails with chance {p_f1} (net {r_f1}).',
                 f'第一次尝试有 {p_s1} 概率送达（净得 +{r_s1}），或 {p_f1} 概率失败（净得 {r_f1}）。'), {
        'b0': {'stroke': BLUE}, 't0': {'fill': BLUE},
        'h1': {'o': 1},
        'a-1ok': {'o': 1, 'stroke': YELLOW}, 'a-1fail': {'o': 1, 'stroke': YELLOW},
        'b1-ok': {'o': 1, 'stroke': YELLOW}, 't1-ok': {'o': 1, 'fill': YELLOW},
        'b1-fail': {'o': 1, 'stroke': YELLOW}, 't1-fail': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Policy stops on 'done'
    sc.change(bi(f'A policy depends on the state: once delivered, it stops and keeps +{r_leaf_stop} with chance {p_leaf_stop}.',
                 f'策略看状态行动：一旦已送达就停下，以 {p_leaf_stop} 概率保留 +{r_leaf_stop}。'), {
        'a-1ok': {'stroke': TEAL}, 'a-1fail': {'stroke': BLUE},
        'b1-ok': {'stroke': TEAL}, 't1-ok': {'fill': TEAL},
        'b1-fail': {'stroke': BLUE}, 't1-fail': {'fill': BLUE},
        'h2': {'o': 1},
        'a-stop': {'o': 1, 'stroke': YELLOW},
        'b2-stop': {'o': 1, 'stroke': YELLOW}, 't2-stop': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Policy retries only on 'pending'
    sc.change(bi(f'Only after a failure does it retry, ending at +{r_leaf_ok2} (chance {p_leaf_ok2}) or {r_leaf_fail2} (chance {p_leaf_fail2}).',
                 f'只有失败后才再试一次，结局为 +{r_leaf_ok2}（概率 {p_leaf_ok2}）或 {r_leaf_fail2}（概率 {p_leaf_fail2}）。'), {
        'a-stop': {'stroke': TEAL}, 'b2-stop': {'stroke': TEAL}, 't2-stop': {'fill': TEAL},
        'a-2ok': {'o': 1, 'stroke': YELLOW}, 'a-2fail': {'o': 1, 'stroke': YELLOW},
        'b2-ok': {'o': 1, 'stroke': YELLOW}, 't2-ok': {'o': 1, 'fill': YELLOW},
        'b2-fail': {'o': 1, 'stroke': YELLOW}, 't2-fail': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Total expected return vs success probability
    sc.change(bi(f'Across all three endings, average reward rises from {ev1} to {ev2}, while delivery chance is {p_done}.',
                 f'汇总三种结局，期望回报从单次尝试的 {ev1} 升至 {ev2}，送达概率为 {p_done}。'), {
        'a-2ok': {'stroke': TEAL}, 'b2-ok': {'stroke': TEAL}, 't2-ok': {'fill': TEAL},
        'a-2fail': {'stroke': RED}, 'b2-fail': {'stroke': RED}, 't2-fail': {'fill': RED},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bar-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi('A policy chooses actions based on the state you reach, so a backup try changes total value.',
                 '策略根据所处状态选择动作，失败后的补救机会会改变整体的期望价值。'), {
        'bar': {'stroke': TEAL}, 'bar-txt': {'fill': TEAL},
    })

    return sc


dims['two-attempt-delivery-tree'] = scene_two_attempt_delivery_tree().write(OUT, 'two-attempt-delivery-tree')
print(json.dumps(dims))
