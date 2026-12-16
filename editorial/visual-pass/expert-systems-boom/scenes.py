import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'expert-systems-boom'
dims = {}

# Article's configuration & rule-maintenance example
max_slots, max_pwr = 4, 100
p_a, p_b1, p_b2 = 30, 50, 35
s_1a1b, p_1a1b = 1 + 2, p_a + p_b1            # 3, 80
s_2a1b, p_2a1b_old = 2 + 2, 2 * p_a + p_b1    # 4, 110
p_2a1b_new = 2 * p_a + p_b2                   # 95
xcon_rules = 6200


def scene_rule_maintenance():
    sc = Scene(bi('Keeping production rules in step with reality',
                  '让生产规则跟上不断变化的现实部件'), h=262)

    # Row 1: 4 chassis slots (y = 26..54)
    sc.text('sl-l', 94, 45, bi('Slots', '机箱槽位'), size=13, color=WHITE, anchor='end', weight=600, o=0)
    for i in range(max_slots):
        sc.rect(f'sl{i}', 104 + i * 48, 26, 44, 28, fill='#172136', stroke=DIM, sw=1.4, rx=4, o=0)
    sc.text('sl-v', 302, 45, f'{s_1a1b}/{max_slots} ✓', size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Row 2: Power meter (0..120 -> 188 px; limit 100 at x = 260.67)
    u = 188.0 / 120.0
    x_lim = 104 + max_pwr * u
    sc.text('lim-t', x_lim, 72, bi(f'limit {max_pwr}', f'上限 {max_pwr}'),
            size=13, color=GREY, weight=600, o=0)
    sc.text('pw-l', 94, 105, bi('Power', '总功率'), size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('pw-bg', 104, 84, 188, 30, fill='#172136', stroke=DIM, sw=1.4, rx=5, o=0)
    sc.rect('pw-bar', 104, 84, p_1a1b * u, 30, fill=TEAL, rx=5, o=0)
    sc.line('pw-lim', x_lim, 78, x_lim, 120, color=WHITE, sw=1.6, dash='3 3', o=0)
    sc.text('pw-v', 302, 105, f'{p_1a1b}/{max_pwr} ✓', size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Row 3: Rule verdict card
    sc.rect('ver-b', 22, 142, 356, 38, fill='#172136', stroke=TEAL, sw=1.6, rx=6, o=0)
    sc.text('ver-t', 200, 166,
            bi('Order 1A + 1B → ✓ Both rules approve',
               '订单 1A + 1B → ✓ 槽位与功率规则均通过'),
            size=13, color=TEAL, weight=700, o=0)

    # Row 4: Takeaway bar
    sc.rect('bar', 20, 202, 360, 38, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('bt', 200, 226,
            bi('Production rules work only while kept up to date',
               '规则能解决生产问题，但能力依赖持续更新维护'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 1A + 1B -> 3/4 slots, 80/100 power
    s1 = {
        'sl-l': {'o': 1}, 'sl-v': {'o': 1, 'fill': YELLOW},
        'sl0': {'o': 1, 'fill': BLUE, 'stroke': YELLOW},
        'sl1': {'o': 1, 'fill': PURPLE, 'stroke': YELLOW},
        'sl2': {'o': 1, 'fill': PURPLE, 'stroke': YELLOW},
        'sl3': {'o': 1},
        'lim-t': {'o': 1}, 'pw-l': {'o': 1}, 'pw-bg': {'o': 1}, 'pw-lim': {'o': 1},
        'pw-bar': {'o': 1, 'fill': YELLOW}, 'pw-v': {'o': 1, 'fill': YELLOW},
        'ver-b': {'o': 1, 'stroke': YELLOW}, 'ver-t': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'In this invented chassis ({max_slots} slots, power limit {max_pwr}), one A plus one B uses {s_1a1b} slots and {p_1a1b} power—both rules pass.',
                 f'在这个虚构机箱（{max_slots} 槽、功率上限 {max_pwr}）中，一 A 加一 B 占 {s_1a1b} 槽、耗电 {p_1a1b}，两项均合规。'), s1)

    # Step 2: 2A + 1B -> 4/4 slots, 110/100 power -> fails power rule
    sc.change(bi(f'Two A devices plus one B fit in {s_2a1b} slots, yet power reaches {p_2a1b_old}—exceeding {max_pwr}, so the power rule rejects it.',
                 f'两 A 加一 B 虽能装进 {s_2a1b} 槽，功率却达 {p_2a1b_old}，超过 {max_pwr} 上限，被功率规则拒绝。'), {
        'sl0': {'stroke': BLUE}, 'sl1': {'fill': BLUE, 'stroke': BLUE},
        'sl2': {'fill': PURPLE, 'stroke': PURPLE}, 'sl3': {'fill': PURPLE, 'stroke': PURPLE},
        'sl-v': {'text': f'{s_2a1b}/{max_slots} ✓', 'fill': TEAL},
        'pw-bar': {'width': p_2a1b_old * u, 'fill': YELLOW},
        'pw-v': {'text': f'{p_2a1b_old}/{max_pwr} ✗', 'fill': YELLOW},
        'ver-b': {'stroke': YELLOW},
        'ver-t': {'text': bi(f'Order 2A + 1B → ✗ Power exceeds {max_pwr}', f'订单 2A + 1B → ✗ 功率超限被拒 ({p_2a1b_old})'), 'fill': YELLOW},
    })

    # Step 3: Part B revised from 50 -> 35 (power 95), stale rule still rejects
    sc.change(bi(f'Now a revised B uses {p_b2} power instead of {p_b1}: actual power drops to {p_2a1b_new}, yet a stale rule can still reject a valid order.',
                 f'若新版 B 耗电从 {p_b1} 降为 {p_b2}，实际功率降至 {p_2a1b_new}，未更新的旧规则可能误拒合规订单。'), {
        'pw-bar': {'width': p_2a1b_new * u, 'fill': TEAL},
        'pw-v': {'text': f'{p_2a1b_new}/{max_pwr} ✓', 'fill': TEAL},
        'ver-b': {'stroke': YELLOW},
        'ver-t': {'text': bi(f'New B={p_b2} (power {p_2a1b_new}) → ✗ Stale rule rejects!', f'新版 B={p_b2}（总功率 {p_2a1b_new}）→ ✗ 旧规则误拒！'), 'fill': YELLOW},
    })

    # Step 4: Update the rule base (connect to XCON's ~6,200 rules changing ~50%/yr)
    sc.change(bi(f"Updating the rule restores agreement—and in DEC's XCON (about {xcon_rules:,} rules), roughly half changed every year.",
                 f'同步更新规则才能恢复准确——而在 DEC 的 XCON（约 {xcon_rules:,} 条规则）中，每年约半数规则需修改。'), {
        'ver-b': {'stroke': YELLOW},
        'ver-t': {'text': bi(f'Rule updated to B={p_b2} → ✓ Valid order passes', f'同步更新规则 B={p_b2} → ✓ 合规订单通过'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Expert systems brought domain knowledge into daily production, showing that ongoing maintenance is part of AI capability.',
                 '专家系统把领域知识带进日常生产，也表明持续维护本身就是 AI 实用能力的一部分。'), {
        'ver-b': {'stroke': TEAL}, 'ver-t': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['rule-maintenance'] = scene_rule_maintenance().write(OUT, 'rule-maintenance')
print(json.dumps(dims))
