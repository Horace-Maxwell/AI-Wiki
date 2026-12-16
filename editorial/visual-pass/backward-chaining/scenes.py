import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('backward-chaining')
result = ns['result']
proof_size = ns['proof_size']

assert result['status'] == 'ENTAILED'
n_pnodes = proof_size(result['proof'])
n_rules = result['rule_attempts']
n_cuts = result['cycle_cuts']
assert (n_pnodes, n_rules, n_cuts) == (6, 7, 2)

OUT = R / 'public' / 'anim' / 'backward-chaining'


def scene_goal_tree_and_cycle_cut():
    sc = Scene(bi('Proving a goal backward and cutting loops',
                  '从目标反向找证明并剪掉祖先循环'), h=272)

    # Goal-tree edges (drawn before boxes and texts)
    sc.arrow('e-ea', 172, 40, 118, 64, stroke=GREY, width=2.0, o=0)
    sc.arrow('e-ec', 228, 40, 282, 64, stroke=GREY, width=2.0, o=0)

    sc.arrow('e-ac1', 90, 92, 64, 118, stroke=GREY, width=1.9, o=0)
    sc.arrow('e-clp', 58, 146, 58, 168, stroke=RED, width=1.9, dash='3 3', o=0)
    sc.arrow('e-ab1', 122, 92, 148, 118, stroke=GREY, width=1.9, o=0)

    sc.arrow('e-ca2', 294, 92, 294, 118, stroke=GREY, width=1.9, o=0)
    sc.arrow('e-ab2', 294, 146, 294, 168, stroke=GREY, width=1.9, o=0)

    # Boxes (all rects before texts)
    sc.rect('b-ent', 152, 12, 96, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-ap1', 58, 64, 96, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-cl2', 246, 64, 96, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)

    sc.rect('b-cl1', 16, 118, 84, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-cyc', 12, 168, 92, 28, fill='#2a1a22', stroke=RED, sw=1.8, dash='4 3', rx=7, o=0)
    sc.rect('b-bg1', 112, 118, 80, 28, fill='#172136', stroke=TEAL, sw=1.8, rx=7, o=0)

    sc.rect('b-ap2', 246, 118, 96, 28, fill='#172136', stroke=TEAL, sw=1.8, rx=7, o=0)
    sc.rect('b-bg2', 254, 168, 80, 28, fill='#172136', stroke=TEAL, sw=1.8, rx=7, o=0)

    sc.rect('bar', 20, 218, 360, 34, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)

    # Texts
    sc.text('t-ent', 200, 31, bi('entry ?', '准入 ?'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-ap1', 106, 83, bi('approved', '已批准'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-cl2', 294, 83, bi('cleared', '已核验'), size=13, fill=WHITE, weight=700, o=0)

    sc.text('t-cl1', 58, 137, bi('cleared', '已核验'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-cyc', 58, 187, bi('loop ✗', '祖先环 ✗'), size=13, fill=RED, weight=700, o=0)
    sc.text('t-bg1', 152, 137, bi('badge ✓', '徽章 ✓'), size=13, fill=TEAL, weight=700, o=0)

    sc.text('t-ap2', 294, 137, bi('approved ✓', '已批准 ✓'), size=13, fill=TEAL, weight=700, o=0)
    sc.text('t-bg2', 294, 187, bi('badge ✓', '徽章 ✓'), size=13, fill=TEAL, weight=700, o=0)

    sc.text('bar-txt', 200, 240,
            bi(f'{n_pnodes}-node proof ({n_rules} rule tries, {n_cuts} cycle cuts) ✓',
               f'{n_pnodes} 节点证明树（{n_rules} 次试规则，{n_cuts} 次剪环）✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Start from query entry -> AND subgoals approved and cleared
    sc.change(bi('Start from the goal entry and work backward: rule 0 requires proving both subgoals, approved and cleared.',
                 '从目标“准入”反向出发：规则 0 要求同时证明“已批准”与“已核验”两个子目标。'), {
        'b-ent': {'o': 1, 'stroke': YELLOW}, 't-ent': {'o': 1, 'fill': YELLOW},
        'e-ea': {'o': 1, 'stroke': YELLOW}, 'e-ec': {'o': 1, 'stroke': YELLOW},
        'b-ap1': {'o': 1, 'stroke': YELLOW}, 't-ap1': {'o': 1},
        'b-cl2': {'o': 1, 'stroke': YELLOW}, 't-cl2': {'o': 1},
    })

    # Step 2: Try rule 1 for approved -> cleared -> revisits ancestor approved -> cycle cut!
    sc.change(bi('First try approved via cleared: cleared asks for approved again—an active ancestor—so cycle pruning cuts that loop.',
                 '先试从已核验推已批准，却回头要求正在证明的祖先“已批准”，祖先剪枝当场切断循环。'), {
        'b-ent': {'stroke': BLUE}, 't-ent': {'fill': WHITE},
        'e-ea': {'stroke': BLUE}, 'e-ec': {'stroke': GREY},
        'b-ap1': {'stroke': BLUE}, 'b-cl2': {'stroke': BLUE},
        'e-ac1': {'o': 1, 'stroke': YELLOW},
        'b-cl1': {'o': 1, 'stroke': YELLOW}, 't-cl1': {'o': 1, 'fill': YELLOW},
        'e-clp': {'o': 1, 'stroke': YELLOW},
        'b-cyc': {'o': 1, 'stroke': YELLOW}, 't-cyc': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Backtrack on approved to rule 2 -> hits given fact badge ✓
    sc.change(bi('Try the next rule for approved instead: it reaches the given fact badge, completing the first subgoal.',
                 '换试已批准的备选规则：直接命中已知事实“徽章”，顺利完成第一个子目标。'), {
        'e-ac1': {'stroke': RED, 'o': 0.45}, 'e-clp': {'stroke': RED, 'o': 0.55},
        'b-cl1': {'stroke': RED, 'o': 0.45}, 't-cl1': {'fill': RED, 'o': 0.45},
        'b-cyc': {'stroke': RED, 'o': 0.55}, 't-cyc': {'fill': RED, 'o': 0.55},
        'e-ab1': {'o': 1, 'stroke': YELLOW},
        'b-bg1': {'o': 1, 'stroke': YELLOW}, 't-bg1': {'o': 1, 'fill': YELLOW},
        'b-ap1': {'stroke': YELLOW},
        't-ap1': {'text': bi('approved ✓', '已批准 ✓'), 'fill': YELLOW},
    })

    # Step 4: Now prove sibling cleared (ancestors = (entry) only!) -> approved -> badge ✓
    sc.change(bi('Now prove sibling cleared: approved is not its ancestor, so cleared succeeds via approved and badge (a second, undrawn cut occurs inside).',
                 '再证兄弟子目标“已核验”：此时已批准不在其祖先链上，故能经已批准和徽章得证（内部还有第二次剪环，图中未画）。'), {
        'e-ea': {'stroke': TEAL}, 'e-ab1': {'stroke': TEAL},
        'b-ap1': {'stroke': TEAL}, 't-ap1': {'fill': TEAL},
        'b-bg1': {'stroke': TEAL}, 't-bg1': {'fill': TEAL},
        'e-ec': {'stroke': YELLOW}, 'e-ca2': {'o': 1, 'stroke': YELLOW}, 'e-ab2': {'o': 1, 'stroke': YELLOW},
        'b-cl2': {'stroke': YELLOW},
        't-cl2': {'text': bi('cleared ✓', '已核验 ✓'), 'fill': YELLOW},
        'b-ap2': {'o': 1, 'stroke': YELLOW}, 't-ap2': {'o': 1, 'fill': YELLOW},
        'b-bg2': {'o': 1, 'stroke': YELLOW}, 't-bg2': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'In {n_rules} rule tries and {n_cuts} cycle cuts, backward chaining builds a {n_pnodes}-node proof: a cut loop is not a global failure.',
                 f'经 {n_rules} 次试规则与 {n_cuts} 次剪环建成 {n_pnodes} 节点证明树：局部剪掉的分支不代表子目标永假。'), {
        'e-ec': {'stroke': TEAL}, 'e-ca2': {'stroke': TEAL}, 'e-ab2': {'stroke': TEAL},
        'b-cl2': {'stroke': TEAL}, 't-cl2': {'fill': TEAL},
        'b-ap2': {'stroke': TEAL}, 't-ap2': {'fill': TEAL},
        'b-bg2': {'stroke': TEAL}, 't-bg2': {'fill': TEAL},
        'b-ent': {'stroke': TEAL}, 't-ent': {'text': bi('entry ✓', '准入 ✓'), 'fill': TEAL},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims = {'goal-tree-and-cycle-cut': scene_goal_tree_and_cycle_cut().write(OUT, 'goal-tree-and-cycle-cut')}
print(json.dumps(dims))
