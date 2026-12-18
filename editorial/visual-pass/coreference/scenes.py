import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('coreference')
info = ns['demo']()

init_rows = info['initial']['rows']
tr_rows = info['trained']['rows']
l_start = float(info['loss_trace'][0])
l_end = float(info['loss_trace'][-1])
n_steps = len(info['loss_trace']) - 1

p2_init = float(init_rows[2]['probabilities'][0])     # 1/3 = 0.33
p2_link0 = float(tr_rows[2]['probabilities'][1])      # P(y_2 = 0) ~ 0.98
p3_link1 = float(tr_rows[3]['probabilities'][2])      # P(y_3 = 1) ~ 0.98
p1_new = float(tr_rows[1]['probabilities'][0])        # P(y_1 = dummy) ~ 0.98

OUT = R / 'public' / 'anim' / 'coreference'
dims = {}


def scene_backward_links():
    sc = Scene(bi('Linking mentions backward into entity groups',
                  '把提及向前回指连成实体分组'), h=292)

    p_tie = p2_init
    p_a = p2_link0
    p_b = p3_link1
    p_n = p1_new
    ls, le = l_start, l_end

    # Top loss & stage banner
    sc.rect('sbg', 42, 12, 316, 28, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('stx', 200, 31,
            bi('4 mentions in text order (backward links only)', '按文本顺序排列的 4 个提及（只能向前连）'),
            size=13, fill=WHITE, weight=700, o=0)

    # Four mention boxes across x = [56, 152, 248, 344], y = 136..174
    cols = [56, 152, 248, 344]
    by, bw, bh = 138, 72, 36
    m_names = [
        bi('M0 (A)', '提及 0'),
        bi('M1 (B)', '提及 1'),
        bi('M2 (A)', '提及 2'),
        bi('M3 (B)', '提及 3'),
    ]
    for i, cx in enumerate(cols):
        sc.rect(f'mb-{i}', cx - bw / 2, by, bw, bh, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
        sc.text(f'mt-{i}', cx, by + 23, m_names[i], size=13, fill=WHITE, weight=700, o=0)
        sc.text(f'ms-{i}', cx, by + 56,
                bi('new ∅', '新建 ∅'), size=13, fill=GREY, weight=600, o=0)

    # Curved backward link arcs above boxes (from M2 -> M0, and from M3 -> M1)
    # M2 (248) -> M0 (56): peak around y=68
    sc.path('arc-20', f'M {cols[2]} {by} Q {(cols[2]+cols[0])/2} 54 {cols[0]} {by}',
            stroke=TEAL, width=2.5, o=0)
    sc.text('lbl-20', (cols[2] + cols[0]) / 2, 76, f'{p_tie:.2f}', size=13, fill=GREY, weight=700, o=0)

    # Weak wrong arc M2 (248) -> M1 (152) during untrained step
    sc.path('arc-21', f'M {cols[2]-8} {by} Q {(cols[2]+cols[1])/2} 98 {cols[1]+8} {by}',
            stroke=DIM, width=1.6, dash='3 3', o=0)

    # M3 (344) -> M1 (152): curve BELOW boxes (from y=by+bh=174 down to peak y=248) so arcs never cross labels!
    sc.path('arc-31', f'M {cols[3]} {by+bh} Q {(cols[3]+cols[1])/2} 252 {cols[1]} {by+bh}',
            stroke=PURPLE, width=2.5, o=0)
    sc.text('lbl-31', (cols[3] + cols[1]) / 2, 232, f'{p_b:.2f}', size=13, fill=PURPLE, weight=700, o=0)

    # Final two cluster badges at bottom (y = 250..280)
    sc.rect('cl-a', 32, 250, 156, 30, fill='#172136', stroke=TEAL, sw=1.5, rx=6, o=0)
    sc.text('ct-a', 110, 270, bi('Group A: {0, 2} ✓', '实体组 A: {0, 2} ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    sc.rect('cl-b', 212, 250, 156, 30, fill='#172136', stroke=PURPLE, sw=1.5, rx=6, o=0)
    sc.text('ct-b', 290, 270, bi('Group B: {1, 3} ✓', '实体组 B: {1, 3} ✓'),
            size=13, fill=PURPLE, weight=700, o=0)

    # Step 1: Four ordered mentions; M0 must pick new entity ∅ (1.00)
    sc.change(bi('In this made-up four-mention example, each mention looks only backward or starts a new group (∅); mention 0 must start new.',
                 '在这个四提及虚构例子里，每个提及只能向前回指或新建实体组（∅）；排第一的提及 0 只能新建。'), {
        'sbg': {'o': 1}, 'stx': {'o': 1},
        'mb-0': {'o': 1, 'stroke': YELLOW}, 'mt-0': {'o': 1, 'fill': YELLOW}, 'ms-0': {'o': 1, 'fill': YELLOW},
        'mb-1': {'o': 1}, 'mt-1': {'o': 1},
        'mb-2': {'o': 1}, 'mt-2': {'o': 1},
        'mb-3': {'o': 1}, 'mt-3': {'o': 1},
    })

    # Step 2: Untrained scores = 0 -> M2 splits 0.33 across ∅, M0, M1 (loss 3.18)
    sc.change(bi(f'With untrained 0 scores (loss {ls:.2f}), mention 2 splits probability evenly ({p_tie:.2f} each) across ∅ and earlier mentions.',
                 f'未训练时所有分数为 0（损失 {ls:.2f}），提及 2 在新建 ∅ 与前两个提及之间平分概率（各 {p_tie:.2f}）。'), {
        'mb-0': {'stroke': BLUE}, 'mt-0': {'fill': WHITE}, 'ms-0': {'fill': GREY},
        'mb-2': {'stroke': YELLOW}, 'mt-2': {'fill': YELLOW},
        'ms-2': {'o': 1, 'text': bi(f'∅: {p_tie:.2f}', f'∅: {p_tie:.2f}'), 'fill': YELLOW},
        'arc-20': {'o': 1, 'stroke': YELLOW}, 'lbl-20': {'o': 1, 'fill': YELLOW},
        'arc-21': {'o': 1, 'stroke': YELLOW},
    })

    # Step 3: 50 fitting steps -> loss drops to 0.05; M2->M0 (0.98) and M3->M1 (0.98) lock in!
    sc.change(bi(f'After {n_steps} fitting steps, loss drops to {le:.2f}: both matching backward links rise to {p_a:.2f} probability.',
                 f'经过 {n_steps} 步拟合，损失降至 {le:.2f}：两条指向同一人物的回指连线概率双双升至 {p_a:.2f}。'), {
        'sbg': {'stroke': YELLOW},
        'stx': {'text': bi(f'Trained links: loss {ls:.2f} → {le:.2f}', f'训练后连线：损失 {ls:.2f} → {le:.2f}'), 'fill': YELLOW},
        'arc-21': {'o': 0},
        'ms-2': {'o': 0},
        'ms-1': {'o': 1, 'text': bi(f'new ∅ ({p_n:.2f})', f'新建 ∅ ({p_n:.2f})'), 'fill': PURPLE},
        'mb-2': {'stroke': TEAL}, 'mt-2': {'fill': WHITE},
        'arc-20': {'stroke': YELLOW, 'sw': 2.8},
        'lbl-20': {'text': f'{p_a:.2f} ✓', 'fill': YELLOW},
        'arc-31': {'o': 1, 'stroke': YELLOW, 'sw': 2.8},
        'lbl-31': {'o': 1, 'text': f'{p_b:.2f} ✓', 'fill': YELLOW},
    })

    # Step 4: Connected components form two entity clusters {0, 2} and {1, 3}
    sc.change(bi('Following those connected links groups mentions 0 and 2 into one entity, and mentions 1 and 3 into a second entity.',
                 '顺着选中的回指连线合并连通分量，提及 0 与 2 归为同一实体，提及 1 与 3 归为另一实体。'), {
        'sbg': {'stroke': DIM}, 'stx': {'fill': WHITE},
        'arc-20': {'stroke': TEAL}, 'lbl-20': {'fill': TEAL},
        'arc-31': {'stroke': PURPLE}, 'lbl-31': {'fill': PURPLE},
        'ms-0': {'o': 0}, 'ms-1': {'o': 0},
        'mb-0': {'stroke': TEAL}, 'mt-0': {'fill': TEAL},
        'mb-2': {'stroke': TEAL}, 'mt-2': {'fill': TEAL},
        'mb-1': {'stroke': PURPLE}, 'mt-1': {'fill': PURPLE},
        'mb-3': {'stroke': PURPLE}, 'mt-3': {'fill': PURPLE},
        'cl-a': {'o': 1, 'stroke': YELLOW}, 'ct-a': {'o': 1, 'fill': YELLOW},
        'cl-b': {'o': 1, 'stroke': YELLOW}, 'ct-b': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, backward-only links plus a new-entity option recover clean groups without ever forming loops.',
                 '在这个小例子里，只向前回指加上“新建实体”选项，既能把分散提及归组，又绝不会产生环路。'), {
        'cl-a': {'stroke': TEAL}, 'ct-a': {'fill': TEAL},
        'cl-b': {'stroke': PURPLE}, 'ct-b': {'fill': PURPLE},
    })

    return sc


dims['backward-links'] = scene_backward_links().write(OUT, 'backward-links')
print(json.dumps(dims))
