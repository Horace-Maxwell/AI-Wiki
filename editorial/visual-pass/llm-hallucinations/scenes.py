import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('llm-hallucinations')
demo = ns['demo']()
claims = demo['claims']
det = demo['detection']

scores = [c['inconsistency'] for c in claims]
fracs = [str(F(s).limit_denominator(12)) for s in scores]
truths = [c['world'] == 'supported' for c in claims]
tp, fp, fn, tn = det['tp'], det['fp'], det['fn'], det['tn']
prec_f = F(det['precision']).limit_denominator(12)
rec_f = F(det['recall']).limit_denominator(12)

OUT = R / 'public' / 'anim' / 'llm-hallucinations'
dims = {}


def scene_consistency_vs_truth():
    sc = Scene(bi('When agreement misses false claims',
                  '一致性检测为何漏错又误报'), h=308)

    # Column headers
    sc.text('h-cl', 18, 26, bi('Claim', '断言'), size=13, color=GREY, anchor='start', weight=700, o=0)
    sc.text('h-sc', 202, 26, bi('Inconsistency', '不一致度'), size=13, color=GREY, weight=700, o=0)
    sc.text('h-tr', 332, 26, bi('Result', '核验结果'), size=13, color=GREY, weight=700, o=0)

    labels = [
        bi('year: 1921', '年份：1921'),
        bi('city: Linden', '城市：Linden'),
        bi('founder: Mara', '创办人：Mara'),
        bi('items: coins', '藏品：coins'),
        bi('year: 1920', '年份：1920'),
    ]
    ys = [60, 96, 132, 168, 204]
    bx0, bw = 138, 128

    # Threshold line at 0.5
    tx = bx0 + bw * 0.5
    sc.line('thr', tx, 40, tx, 218, color=YELLOW, sw=1.6, dash='3 3', o=0)
    sc.text('thr-lbl', tx, 232, bi('flag ≥ 0.5', '标记 ≥ 0.5'), size=13, color=YELLOW, weight=700, o=0)

    # Per-row elements
    outcomes = [
        bi('missed ✗', '漏检 ✗'),
        bi('ok ✓', '正确放行 ✓'),
        bi('false alarm', '误报'),
        bi('caught ✓', '成功拦下 ✓'),
        bi('false alarm', '误报'),
    ]
    out_cols = [RED, TEAL, RED, TEAL, RED]

    for i, (lab, y, sc_v, fr) in enumerate(zip(labels, ys, scores, fracs)):
        sc.text(f'cl-{i}', 18, y + 4, lab, size=13, color=WHITE, anchor='start', o=0)
        sc.rect(f'bg-{i}', bx0, y - 9, bw, 18, fill='#172136', stroke=DIM, sw=1.0, rx=3, o=0)
        w = max(4.0, bw * sc_v)
        sc.rect(f'br-{i}', bx0, y - 9, w, 18, fill=BLUE, rx=3, o=0)
        sc.text(f'sv-{i}', bx0 + bw + 8, y + 4, fr, size=13, color=GREY, anchor='start', o=0)
        sc.text(f'rs-{i}', 340, y + 4, outcomes[i], size=13, color=out_cols[i], weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 19 + 5,
            bi(f'Precision {prec_f}, recall {rec_f}: agreement is not truth',
               f'精确率 {prec_f}、召回率 {rec_f}：一致不等于真实'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show 5 claims and their inconsistency scores across 6 samples
    s1 = {'h-cl': {'o': 1}, 'h-sc': {'o': 1}}
    for i in range(5):
        s1[f'cl-{i}'] = {'o': 1}
        s1[f'bg-{i}'] = {'o': 1}
        s1[f'br-{i}'] = {'o': 1, 'fill': YELLOW}
        s1[f'sv-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('In this fictional archive, we score 5 claims by how often 6 samples fail to support each one.',
                 '在这个虚构档案例子里，我们按 6 个样本未支持的比例给 5 个断言打分。'), s1)

    # Step 2: Threshold at 0.5 flags the bottom 3 claims
    s2 = {'thr': {'o': 1}, 'thr-lbl': {'o': 1}}
    for i in range(5):
        flagged = scores[i] >= 0.5
        s2[f'br-{i}'] = {'fill': YELLOW if flagged else BLUE}
        s2[f'sv-{i}'] = {'fill': YELLOW if flagged else GREY}
    sc.change(bi('Flagging scores of 0.5 or higher passes the first two claims and flags the bottom three.',
                 '按 0.5 阈值标记：前两条（均为 0）放行，后三条被标为可疑。'), s2)

    # Step 3: Check passed claims against truth -> year: 1921 is missed!
    s3 = {
        'thr': {'stroke': GREY}, 'thr-lbl': {'fill': GREY},
        'h-tr': {'o': 1},
        'br-0': {'fill': YELLOW}, 'rs-0': {'o': 1, 'fill': YELLOW},
        'br-1': {'fill': TEAL}, 'rs-1': {'o': 1, 'fill': TEAL},
        'br-2': {'fill': BLUE}, 'br-3': {'fill': BLUE}, 'br-4': {'fill': BLUE},
        'sv-2': {'fill': GREY}, 'sv-3': {'fill': GREY}, 'sv-4': {'fill': GREY},
    }
    sc.change(bi('Checking true facts: the false year 1921 slips past (missed) because all 6 samples repeated the typo.',
                 '对照世界真相：所有样本都重复了 1921 笔误，导致错误年份漏检。'), s3)

    # Step 4: Check flagged claims against truth -> 1 caught, 2 false alarms
    s4 = {
        'br-0': {'fill': RED}, 'rs-0': {'fill': RED},
        'br-2': {'fill': YELLOW}, 'rs-2': {'o': 1, 'fill': YELLOW},
        'br-3': {'fill': TEAL}, 'rs-3': {'o': 1, 'fill': TEAL},
        'br-4': {'fill': YELLOW}, 'rs-4': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Of the flagged claims, {tp} is false and {fp} true facts are false alarms (precision {prec_f}, recall {rec_f}).',
                 f'被标记的断言中仅 {tp} 条为假，另有 {fp} 条真事实误报（精确率 {prec_f}，召回率 {rec_f}）。'), s4)

    # Step 5: Takeaway
    s5 = {
        'br-2': {'fill': RED}, 'rs-2': {'fill': RED},
        'br-4': {'fill': RED}, 'rs-4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    }
    sc.change(bi('In this small example, sample agreement misses a shared error and flags true facts the samples omit or contradict—agreement is not evidence.',
                 '在这个小例子里，一致性会漏掉共同笔误，又误报被样本遗漏或说错的真事实：一致不等于证据。'), s5)

    return sc


for name, fn in [('consistency-vs-truth', scene_consistency_vs_truth)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
