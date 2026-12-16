import itertools, json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('propositional-logic')
S, P, A = ns['S'], ns['P'], ns['A']
rule = ns['rule']
value = ns['value']
analyze = ns['analyze']

fwd = analyze((rule, S, P), A)
rev = analyze((rule, A, P), S)
assert fwd['entailed'] and fwd['premise_models'] == 1
assert not rev['entailed'] and rev['premise_models'] == 2
cm = rev['countermodel']
assert (int(cm['S']), int(cm['P']), int(cm['A'])) == (0, 1, 1)

worlds = list(itertools.product((0, 1), repeat=3))  # (S, P, A)
rule_ok = {w: value(rule, {'S': bool(w[0]), 'P': bool(w[1]), 'A': bool(w[2])}) for w in worlds}
assert [w for w, ok in rule_ok.items() if not ok] == [(1, 1, 0)]

OUT = R / 'public' / 'anim' / 'propositional-logic'


def scene_entailment_and_countermodel():
    sc = Scene(bi('Testing a conclusion across possible worlds',
                  '在全部可能世界中检验逻辑蕴含'), h=268)

    # 2x4 grid of (S, P, A) world cards: row 0 = S=0, row 1 = S=1
    gx = [24, 116, 208, 300]
    gy = [60, 122]

    # All rects before all texts
    for idx, w in enumerate(worlds):
        r, c = idx // 4, idx % 4
        sc.rect(f'w-{idx}', gx[c], gy[r], 76, 42,
                fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)

    sc.rect('bar', 20, 206, 360, 38, fill='#172136', stroke=DIM, sw=1.6, rx=7, o=0)

    # Texts
    sc.text('hdr', 200, 34,
            bi('Rule: (S ∧ P) → A   |   worlds (S, P, A)',
               '规则：(S ∧ P) → A   |   世界 (S, P, A)'),
            size=13, fill=GREY, weight=700, o=0)

    for idx, w in enumerate(worlds):
        r, c = idx // 4, idx % 4
        sc.text(f'wt-{idx}', gx[c] + 38, gy[r] + 26,
                f'{w[0]}, {w[1]}, {w[2]}', size=14, fill=WHITE, weight=700, o=0)

    sc.text('bar-txt', 200, 230,
            bi('Rule excludes only (1, 1, 0) ✗',
               '规则仅排除 (1, 1, 0) ✗'),
            size=13, fill=WHITE, weight=700, o=0)

    # Step 1: 8 worlds; rule (S ^ P) -> A rules out only (1, 1, 0) (index 6)
    s1 = {'hdr': {'o': 1}, 'bar': {'o': 1}, 'bar-txt': {'o': 1}}
    for idx in range(len(worlds)):
        s1[f'w-{idx}'] = {'o': 1}
        s1[f'wt-{idx}'] = {'o': 1}
    s1['w-6'] = {'o': 1, 'fill': '#2a1a22', 'stroke': YELLOW, 'dash': '4 3'}
    s1['wt-6'] = {'o': 1, 'text': '1, 1, 0 ✗', 'fill': YELLOW}
    sc.change(bi(f'Across {fwd["assignments"]} worlds of (S, P, A), rule (S ∧ P) → A excludes only (1, 1, 0): sensor and power on, alarm off.',
                 f'在 (S, P, A) 的 {fwd["assignments"]} 种可能世界中，规则 (S ∧ P) → A 只排除 (1, 1, 0) 这一种情况。'), s1)

    # Step 2: Forward inference: given S=1 and P=1, only world (1,1,1) (index 7) survives -> A=1 entailed
    s2 = {
        'w-6': {'stroke': RED, 'o': 0.3}, 'wt-6': {'fill': RED, 'o': 0.3},
        'bar': {'stroke': YELLOW},
        'bar-txt': {'text': bi('Given S=1, P=1 → only (1, 1, 1) → A follows ✓',
                               '已知 S=1, P=1 → 仅剩 (1, 1, 1) → 蕴含 A ✓'), 'fill': YELLOW},
    }
    for idx, w in enumerate(worlds):
        if idx == 6:
            continue
        if w[0] == 1 and w[1] == 1:
            s2[f'w-{idx}'] = {'o': 1, 'stroke': YELLOW, 'fill': '#28261a'}
            s2[f'wt-{idx}'] = {'o': 1, 'text': '1, 1, 1 ✓', 'fill': YELLOW}
        else:
            s2[f'w-{idx}'] = {'o': 0.28, 'stroke': DIM}
            s2[f'wt-{idx}'] = {'o': 0.28, 'fill': GREY}
    sc.change(bi(f'Given sensor S and power P both on, only {fwd["premise_models"]} world survives: (1, 1, 1). Alarm A is on there, so A follows.',
                 f'已知传感器 S 与电源 P 都开启时，只剩 {fwd["premise_models"]} 个世界 (1, 1, 1)，其中 A 为真，故可推出 A。'), s2)

    # Step 3: Reverse inference: given A=1 and P=1, TWO worlds survive: (0,1,1) (idx 3) and (1,1,1) (idx 7)
    s3 = {
        'bar': {'stroke': YELLOW},
        'bar-txt': {'text': bi(f'Given A=1, P=1 → {rev["premise_models"]} worlds match premises',
                               f'反问已知 A=1, P=1 → 仍有 {rev["premise_models"]} 个世界满足前提'), 'fill': YELLOW},
    }
    for idx, w in enumerate(worlds):
        if idx == 6:
            continue
        if w[1] == 1 and w[2] == 1:
            s3[f'w-{idx}'] = {'o': 1, 'stroke': YELLOW, 'fill': '#172136'}
            s3[f'wt-{idx}'] = {'o': 1, 'text': f'{w[0]}, {w[1]}, {w[2]}', 'fill': YELLOW}
        else:
            s3[f'w-{idx}'] = {'o': 0.28, 'stroke': DIM}
            s3[f'wt-{idx}'] = {'o': 0.28, 'fill': GREY}
    sc.change(bi(f'Flip the question: given alarm A and power P on, {rev["premise_models"]} worlds still satisfy every premise.',
                 f'反过来问：已知警报 A 与电源 P 都开启，仍有 {rev["premise_models"]} 个可能世界满足全部前提。'), s3)

    # Step 4: Highlight countermodel (0, 1, 1) (idx 3) where premises hold and S = 0!
    sc.change(bi('In world (0, 1, 1), all premises hold while sensor S is off: one countermodel proves S does not follow.',
                 '在世界 (0, 1, 1) 中，前提全都为真但 S 为假：一个反模型就证明不能反推出 S。'), {
        'w-7': {'stroke': TEAL}, 'wt-7': {'fill': TEAL},
        'w-3': {'fill': '#2a1a22', 'stroke': YELLOW},
        'wt-3': {'text': '0, 1, 1 ✗', 'fill': YELLOW},
        'bar': {'stroke': YELLOW},
        'bar-txt': {'text': bi('Countermodel (0, 1, 1): S is false → S not entailed ✗',
                               '反模型 (0, 1, 1) 中 S 为假 → 不能推出 S ✗'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('A conclusion follows only if every world matching the premises makes it true; one countermodel refutes it.',
                 '只有满足前提的每个世界都使结论为真才构成蕴含；只要存在一个反模型，结论就不成立。'), {
        'w-3': {'stroke': RED}, 'wt-3': {'fill': RED},
        'bar': {'stroke': RED}, 'bar-txt': {'fill': RED},
    })

    return sc


dims = {'entailment-and-countermodel': scene_entailment_and_countermodel().write(OUT, 'entailment-and-countermodel')}
print(json.dumps(dims))
