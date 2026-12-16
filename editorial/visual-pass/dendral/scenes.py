import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'dendral'
dims = {}

# Article's C4H10 valence calculation
n_carbons = 4
valence = 4
chain_deg = [1, 2, 2, 1]
branch_deg = [3, 1, 1, 1]
chain_h = [valence - d for d in chain_deg]
branch_h = [valence - d for d in branch_deg]
total_h = sum(chain_h)
assert total_h == 10 and sum(branch_h) == 10


def scene_constrained_generation():
    sc = Scene(bi('Chemical rules guide search—or prune too far',
                  '化学约束如何收窄候选，又可能误删答案'), h=274)

    # Top formula context
    sc.text('hdr', 200, 24,
            bi(f'Formula C₄H₁₀ ({n_carbons} carbons, {total_h} hydrogens)',
               f'分子式 C₄H₁₀（{n_carbons} 个碳，{total_h} 个氢）'),
            size=13, color=GREY, weight=600, o=0)

    # Left card: straight chain C-C-C-C
    sc.rect('c1-b', 22, 44, 168, 152, fill='#172136', stroke=BLUE, sw=1.6, rx=7, o=0)
    sc.text('c1-h', 106, 66, bi('Chain candidate', '链状候选结构'),
            size=13, color=WHITE, weight=700, o=0)

    cxs = [50, 87, 124, 161]
    for i in range(3):
        sc.line(f'l1-{i}', cxs[i] + 7, 108, cxs[i + 1] - 7, 108, color=BLUE, sw=2.4, o=0)
    for i, cx in enumerate(cxs):
        sc.circle(f'a1-{i}', cx, 108, 6.0, fill=BLUE, o=0)

    ch_sum = '+'.join(str(h) for h in chain_h)
    sc.text('c1-s', 106, 152,
            bi(f'✓ H: {ch_sum} = {total_h}', f'✓ 氢数: {ch_sum} = {total_h}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('c1-st', 106, 178,
            bi('Needs spectrum to rank', '需结合质谱证据排序'),
            size=13, color=TEAL, weight=600, o=0)

    # Right card: branched tree (central C bonded to 3 outer Cs)
    sc.rect('c2-b', 210, 44, 168, 152, fill='#172136', stroke=BLUE, sw=1.6, rx=7, o=0)
    sc.text('c2-h', 294, 66, bi('Branched candidate', '支链候选结构'),
            size=13, color=WHITE, weight=700, o=0)

    b_pts = [(294, 98), (252, 98), (336, 98), (294, 130)]
    sc.line('l2-0', 259, 98, 287, 98, color=BLUE, sw=2.4, o=0)
    sc.line('l2-1', 301, 98, 329, 98, color=BLUE, sw=2.4, o=0)
    sc.line('l2-2', 294, 105, 294, 123, color=BLUE, sw=2.4, o=0)
    for i, (bx, by) in enumerate(b_pts):
        sc.circle(f'a2-{i}', bx, by, 6.0, fill=BLUE, o=0)

    br_sum = '+'.join(str(h) for h in branch_h)
    sc.text('c2-s', 294, 156,
            bi(f'✓ H: {br_sum} = {total_h}', f'✓ 氢数: {br_sum} = {total_h}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('c2-st', 294, 180,
            bi('Tied on formula alone', '单看分子式与左图并列'),
            size=13, color=GREY, weight=600, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 214, 360, 38, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('bt', 200, 238,
            bi('Domain rules cut search; bad rules drop answers',
               '专业约束能收窄搜索，但错误约束也会提前漏掉真解'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: First carbon tree (chain) satisfies C4H10
    s1 = {'hdr': {'o': 1}, 'c1-b': {'o': 1, 'stroke': YELLOW}, 'c1-h': {'o': 1, 'fill': YELLOW},
          'c1-s': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s1[f'l1-{i}'] = {'o': 1, 'stroke': YELLOW}
    for i in range(4):
        s1[f'a1-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Start with C₄H₁₀: with carbon valence {valence}, a four-carbon chain holds {total_h} hydrogens and fits the formula.',
                 f'从 C₄H₁₀ 出发：碳价为 {valence} 时，四碳直链恰好连接 {total_h} 个氢原子，符合分子式。'), s1)

    # Step 2: Second carbon tree (branched) also fits C4H10
    s2 = {'c1-b': {'stroke': BLUE}, 'c1-h': {'fill': WHITE}, 'c1-s': {'fill': TEAL},
          'c2-b': {'o': 1, 'stroke': YELLOW}, 'c2-h': {'o': 1, 'fill': YELLOW},
          'c2-s': {'o': 1, 'fill': YELLOW}, 'c2-st': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s2[f'l1-{i}'] = {'stroke': BLUE}
        s2[f'l2-{i}'] = {'o': 1, 'stroke': YELLOW}
    for i in range(4):
        s2[f'a1-{i}'] = {'fill': BLUE}
        s2[f'a2-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'A branched four-carbon tree also holds {total_h} hydrogens, so atom counts alone cannot choose between the two shapes.',
                 f'带支链的四碳树同样连接 {total_h} 个氢原子，仅靠原子计数无法在两种形状间做选择。'), s2)

    # Step 3: Extra observations + model needed to rank candidates
    s3 = {'c2-b': {'stroke': TEAL}, 'c2-h': {'fill': WHITE}, 'c2-s': {'fill': TEAL},
          'c1-b': {'stroke': YELLOW}, 'c1-st': {'o': 1, 'fill': YELLOW},
          'c2-st': {'text': bi('Needs spectrum to rank', '同样需结合质谱排序'), 'fill': YELLOW}}
    for i in range(3):
        s3[f'l2-{i}'] = {'stroke': BLUE}
    for i in range(4):
        s3[f'a2-{i}'] = {'fill': BLUE}
    sc.change(bi('In generate-and-test search, extra evidence—such as mass-spectrum peaks and fragmentation rules—is needed to rank them.',
                 '在“生成—检验”组织下，还需质谱等额外证据及碎裂模型，才能对相容候选排序。'), s3)

    # Step 4: Mistaken pruning rule excludes branched graph before scoring
    s4 = {'c1-b': {'stroke': TEAL}, 'c1-st': {'fill': TEAL},
          'c2-b': {'stroke': YELLOW}, 'c2-h': {'fill': GREY}, 'c2-s': {'fill': GREY},
          'c2-st': {'text': bi('✗ Bad rule prunes early', '✗ 若误删则无法找回'), 'fill': YELLOW}}
    for i in range(3):
        s4[f'l2-{i}'] = {'stroke': RED, 'dash': '3 3'}
    for i in range(4):
        s4[f'a2-{i}'] = {'fill': RED}
    sc.change(bi('Constraints shape generation before scoring: if a mistaken rule bans branches, no final ranker can recover that molecule.',
                 '约束在评分前就限制生成：若错误规则提前排除支链，再好的排序器也找不回该结构。'), s4)

    # Step 5: Takeaway
    sc.change(bi('This small exercise (not DENDRAL itself) shows rules can focus search, but a ranking is only as sound as the rules before it.',
                 '这个小练习（并非 DENDRAL 本身）说明规则能聚焦搜索，但排序结果只和前面的规则一样可靠。'), {
        'c2-b': {'stroke': RED}, 'c2-st': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['constrained-generation'] = scene_constrained_generation().write(OUT, 'constrained-generation')
print(json.dumps(dims))
