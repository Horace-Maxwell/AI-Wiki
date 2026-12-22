import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('gpt')
condition = ns['condition']

examples = [(0, 1), (1, 0)]
p0, post0 = condition([], 0)
p1, post1 = condition(examples[:1], 0)
p2, post2 = condition(examples, 0)

OUT = R / 'public' / 'anim' / 'gpt'


def scene_context_shifts_belief():
    sc = Scene(bi('How context examples shift belief',
                  '示例如何不改规则就改变预测'), h=284)

    BAR_X, BAR_W = 82, 220

    # Context prompt box
    sc.rect('ctx-box', 18, 14, 364, 40, fill='#172136', stroke=DIM, sw=1.3, rx=7, o=0)
    sc.text('ctx-txt', 30, 39,
            bi('Context: no examples yet', '上下文：暂无示例'),
            size=13, fill=WHITE, anchor='start', weight=700, o=0)

    # Belief bars for the two fixed rules
    sc.text('b-hdr', 18, 80,
            bi('Belief in each fixed rule (rules stay 0.9 / 0.1)',
               '对两条固定规则的信任（规则固定为 0.9 / 0.1）'),
            size=13, fill=GREY, anchor='start', o=0)

    sc.text('lbl-k', 18, 111, bi('Keep', '保持'), size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.rect('tr-k', BAR_X, 95, BAR_W, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('bar-k', BAR_X, 95, BAR_W * post0[0], 22, fill=BLUE, rx=4, o=0)
    sc.text('val-k', BAR_X + BAR_W + 10, 111, f'{post0[0]:.2f}', size=13, fill=BLUE, anchor='start', weight=700, o=0)

    sc.text('lbl-f', 18, 145, bi('Flip', '取反'), size=13, fill=PURPLE, anchor='start', weight=700, o=0)
    sc.rect('tr-f', BAR_X, 129, BAR_W, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('bar-f', BAR_X, 129, BAR_W * post0[1], 22, fill=PURPLE, rx=4, o=0)
    sc.text('val-f', BAR_X + BAR_W + 10, 145, f'{post0[1]:.2f}', size=13, fill=PURPLE, anchor='start', weight=700, o=0)

    # Prediction bar for query 0 -> 1
    sc.text('p-hdr', 18, 184,
            bi('Chance of output 1 when input is 0',
               '输入为 0 时预测输出 1 的概率'),
            size=13, fill=GREY, anchor='start', o=0)
    sc.rect('tr-p', BAR_X, 195, BAR_W, 24, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('bar-p', BAR_X, 195, BAR_W * p0, 24, fill=TEAL, rx=4, o=0)
    sc.text('val-p', BAR_X + BAR_W + 10, 212, f'{p0:.2f}', size=13, fill=TEAL, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 236, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 258,
            bi('Context shifts belief; rule parameters stay fixed',
               '上下文改变信任分配，规则参数始终不变'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Equal prior, no examples
    sc.change(
        bi(f'Made-up example: one rule copies the input, one flips it. Each starts with half the belief, so output 1 has chance {p0:.2f}.',
           f'虚构例子：一条规则照抄输入，另一条把它取反。两者一开始各信一半，所以输出 1 的概率是 {p0:.2f}。'),
        {
            'ctx-box': {'o': 1}, 'ctx-txt': {'o': 1},
            'b-hdr': {'o': 1},
            'lbl-k': {'o': 1}, 'tr-k': {'o': 1}, 'bar-k': {'o': 1, 'fill': YELLOW}, 'val-k': {'o': 1, 'fill': YELLOW},
            'lbl-f': {'o': 1}, 'tr-f': {'o': 1}, 'bar-f': {'o': 1, 'fill': YELLOW}, 'val-f': {'o': 1, 'fill': YELLOW},
            'p-hdr': {'o': 1}, 'tr-p': {'o': 1}, 'bar-p': {'o': 1}, 'val-p': {'o': 1},
        },
    )

    # Step 2: Add first example (0 -> 1) -> belief shifts to 0.10 / 0.90
    sc.change(
        bi(f'Add example (0 → 1) to the context. It fits Flip much better, so Flip rises to {post1[1]:.2f} and Keep drops to {post1[0]:.2f}.',
           f'在上下文中加入示例 (0 → 1)。它更符合取反规则，于是取反升到 {post1[1]:.2f}，保持降到 {post1[0]:.2f}。'),
        {
            'ctx-box': {'stroke': YELLOW},
            'ctx-txt': {'text': bi('Context: (0 → 1)', '上下文：(0 → 1)'), 'fill': YELLOW},
            'bar-k': {'width': BAR_W * post1[0], 'fill': BLUE},
            'val-k': {'text': f'{post1[0]:.2f}', 'fill': BLUE},
            'bar-f': {'width': BAR_W * post1[1], 'fill': YELLOW},
            'val-f': {'text': f'{post1[1]:.2f}', 'fill': YELLOW},
        },
    )

    # Step 3: Prediction updates to 0.82
    sc.change(
        bi(f'Blending the two unchanged rules with this new belief lifts the prediction for input 0 from {p0:.2f} to {p1:.2f}.',
           f'按新的信任比例平均两条未改动的规则，对输入 0 的预测概率从 {p0:.2f} 升到 {p1:.2f}。'),
        {
            'ctx-box': {'stroke': DIM}, 'ctx-txt': {'fill': WHITE},
            'bar-f': {'fill': PURPLE}, 'val-f': {'fill': PURPLE},
            'bar-p': {'width': BAR_W * p1, 'fill': YELLOW},
            'val-p': {'text': f'{p1:.2f}', 'fill': YELLOW},
        },
    )

    # Step 4: Add second example (1 -> 0) -> Flip 0.99, prediction 0.89
    sc.change(
        bi(f'Add the second example (1 → 0). Flip climbs to {post2[1]:.2f}, and the prediction reaches {p2:.2f}.',
           f'再加入示例 (1 → 0)。取反升至 {post2[1]:.2f}，预测概率升到 {p2:.2f}。'),
        {
            'ctx-box': {'stroke': YELLOW},
            'ctx-txt': {'text': bi('Context: (0 → 1), (1 → 0)', '上下文：(0 → 1)、(1 → 0)'), 'fill': YELLOW},
            'bar-k': {'width': BAR_W * post2[0], 'fill': BLUE},
            'val-k': {'text': f'{post2[0]:.2f}', 'fill': BLUE},
            'bar-f': {'width': BAR_W * post2[1], 'fill': YELLOW},
            'val-f': {'text': f'{post2[1]:.2f}', 'fill': YELLOW},
            'bar-p': {'width': BAR_W * p2, 'fill': YELLOW},
            'val-p': {'text': f'{p2:.2f}', 'fill': YELLOW},
        },
    )

    # Step 5: Takeaway
    sc.change(
        bi(f'In this small example, context examples move the prediction from {p0:.2f} to {p2:.2f} while the stored rules never change.',
           f'在这个小例子里，上下文示例把预测从 {p0:.2f} 推到 {p2:.2f}，而存储的规则始终没有更新。'),
        {
            'ctx-box': {'stroke': DIM}, 'ctx-txt': {'fill': WHITE},
            'bar-f': {'fill': PURPLE}, 'val-f': {'fill': PURPLE},
            'bar-p': {'fill': TEAL}, 'val-p': {'fill': TEAL},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'context-shifts-belief': scene_context_shifts_belief().write(OUT, 'context-shifts-belief')}
print(json.dumps(dims))
