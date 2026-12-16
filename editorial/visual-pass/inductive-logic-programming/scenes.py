import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('inductive-logic-programming')
hypotheses = ns['hypotheses']
consequences = ns['consequences']
learn = ns['learn']
pairs = ns['pairs']

edges = [('a', 'b'), ('b', 'c'), ('c', 'd'), ('x', 'y')]
positive = [('a', 'c'), ('b', 'd')]
negative = [('a', 'b'), ('c', 'a'), ('a', 'd')]

all_h = hypotheses()
learned = learn(edges, positive, negative)
assert len(all_h) == 28 and len(learned) == 1
assert learned[0] == (('X', 'Y'), ('Y', 'Z'))

held_out = pairs([('p', 'q'), ('q', 'r'), ('r', 's')])
new_preds = sorted(consequences(learned[0], held_out, ('p', 'q', 'r', 's')))
assert new_preds == [('p', 'r'), ('q', 's')]

n_all = len(all_h)
n_keep = len(learned)
n_new = len(new_preds)

OUT = R / 'public' / 'anim' / 'inductive-logic-programming'
dims = {}


def scene_relational_rule_transfer():
    sc = Scene(bi('Learning a two-step rule that transfers',
                  '从样本学出可迁移的两步关系规则'), h=246)

    # Training chain: a -> b -> c -> d
    xs = [32, 118, 204, 290]
    nw, nh, y_tr = 38, 28, 62
    for i, ch in enumerate(('a', 'b', 'c', 'd')):
        sc.rect(f'tr-n{i}', xs[i], y_tr, nw, nh, fill='#182b49', stroke=BLUE, sw=1.5, rx=13, o=0)
        sc.text(f'tr-t{i}', xs[i] + nw / 2, y_tr + nh / 2 + 5, ch, size=14, color=BLUE, weight=700, o=0)
    for i in range(3):
        sc.arrow(f'tr-e{i}', xs[i] + nw + 2, y_tr + nh / 2, xs[i + 1] - 4, y_tr + nh / 2,
                 stroke=BLUE, width=1.8, o=0)

    # Positive 2-hop curved arcs on training chain: a -> c and b -> d
    c0, c1, c2, c3 = [x + nw / 2 for x in xs]
    sc.path('pos-ac', f'M {c0} {y_tr - 2} Q {(c0 + c2) / 2} 14 {c2} {y_tr - 2}',
            stroke=YELLOW, width=2.2, o=0)
    sc.path('pos-bd', f'M {c1} {y_tr + nh + 2} Q {(c1 + c3) / 2} 122 {c3} {y_tr + nh + 2}',
            stroke=YELLOW, width=2.2, o=0)

    # Rule filter badge in the middle
    sc.rect('rule-box', 32, 118, 336, 34, fill='#172136', stroke=DIM, sw=1.5, rx=7, o=0)
    sc.text('rule-txt', 200, 118 + 17 + 5,
            bi(f'candidates: {n_all} rules', f'候选规则：{n_all} 条'),
            size=13, color=WHITE, weight=700, o=0)

    # Held-out test chain: p -> q -> r -> s
    y_te = 186
    for i, ch in enumerate(('p', 'q', 'r', 's')):
        sc.rect(f'te-n{i}', xs[i], y_te, nw, nh, fill='#172136', stroke=GREY, sw=1.5, rx=13, o=0)
        sc.text(f'te-t{i}', xs[i] + nw / 2, y_te + nh / 2 + 5, ch, size=14, color=WHITE, weight=700, o=0)
    for i in range(3):
        sc.arrow(f'te-e{i}', xs[i] + nw + 2, y_te + nh / 2, xs[i + 1] - 4, y_te + nh / 2,
                 stroke=GREY, width=1.8, o=0)

    # Predicted 2-hop arcs on held-out chain: p -> r and q -> s
    sc.path('pred-pr', f'M {c0} {y_te - 2} Q {(c0 + c2) / 2} 150 {c2} {y_te - 2}',
            stroke=TEAL, width=2.3, o=0)
    sc.path('pred-qs', f'M {c1} {y_te + nh + 2} Q {(c1 + c3) / 2} 240 {c3} {y_te + nh + 2}',
            stroke=TEAL, width=2.3, o=0)

    # Step 1: Background chain a -> b -> c -> d and 28 candidate rules
    s1 = {f'tr-n{i}': {'o': 1} for i in range(4)}
    s1.update({f'tr-t{i}': {'o': 1} for i in range(4)})
    s1.update({f'tr-e{i}': {'o': 1} for i in range(3)})
    s1.update({
        'rule-box': {'o': 1, 'stroke': YELLOW},
        'rule-txt': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Start with background edges a → b → c → d. Without labels, all {n_all} candidate rules are open.',
                 f'给出背景边 a → b → c → d。在没有正反例标签时，全部 {n_all} 条候选规则都可能成立。'), s1)

    # Step 2: Positive 2-hop examples (a, c) and (b, d), negative 1-hop / 3-hop filter down to 1 rule
    sc.change(bi('Positive examples connect a to c and b to d, while negatives reject a direct edge, a reversed edge and a 3-step jump.',
                 '正例连接 a 到 c、b 到 d，反例则排除 1 步直连、反向边与 3 步跨越。'), {
        'rule-box': {'stroke': DIM}, 'rule-txt': {'fill': GREY},
        'pos-ac': {'o': 1, 'stroke': YELLOW},
        'pos-bd': {'o': 1, 'stroke': YELLOW},
    })

    # Step 3: Exactly 1 rule survives: X -> Y and Y -> Z
    sc.change(bi(f'Only {n_keep} of the {n_all} rules survives: X links to Z when a shared middle node Y joins 2 edges.',
                 f'{n_all} 条候选中仅剩 {n_keep} 条存活：通过共享中间节点 Y 把两条边首尾相连（X → Y → Z）。'), {
        'pos-ac': {'stroke': TEAL},
        'pos-bd': {'o': 0},
        'tr-n1': {'stroke': YELLOW}, 'tr-t1': {'fill': YELLOW},
        'rule-box': {'stroke': YELLOW, 'fill': '#2b2818'},
        'rule-txt': {'fill': YELLOW,
                     'text': bi(f'✓ {n_keep} rule: X → Y & Y → Z', f'✓ 唯一规则：X → Y 且 Y → Z')},
    })

    # Step 4: Introduce unseen graph p -> q -> r -> s
    s4 = {
        'tr-n1': {'stroke': BLUE}, 'tr-t1': {'fill': BLUE},
        'rule-box': {'stroke': TEAL, 'fill': '#142c2e'}, 'rule-txt': {'fill': TEAL},
    }
    for i in range(4):
        s4[f'te-n{i}'] = {'o': 1, 'stroke': YELLOW}
        s4[f'te-t{i}'] = {'o': 1, 'fill': YELLOW}
    for i in range(3):
        s4[f'te-e{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Now test on a brand-new chain p → q → r → s whose names never appeared during learning.',
                 '现在换一条训练中从未见过的新链 p → q → r → s 进行测试。'), s4)

    # Step 5: Learned rule derives (p, r) and (q, s) directly; takeaway
    s5 = {'pred-pr': {'o': 1, 'stroke': TEAL}, 'pred-qs': {'o': 1, 'stroke': TEAL}}
    for i in range(4):
        s5[f'te-n{i}'] = {'stroke': TEAL}
        s5[f'te-t{i}'] = {'fill': TEAL}
    for i in range(3):
        s5[f'te-e{i}'] = {'stroke': GREY}
    sc.change(bi(f'The rule immediately predicts {n_new} pairs (p→r, q→s): learning a relation transfers to new entities.',
                 f'规则立即推出 {n_new} 组新关系（p→r 与 q→s）：学到的是关系结构，因此能直接迁移到新实体。'), s5)

    return sc


dims['relational-rule-transfer'] = scene_relational_rule_transfer().write(OUT, 'relational-rule-transfer')
print(json.dumps(dims))
