import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('text-classification')
d = ns['demo']()

maj = d['majority_metrics']
auto = d['automatic_metrics']
sel = d['selective_metrics']

# Exact percentages for the 3 metrics: coverage, accuracy_all, accuracy_accepted
m_maj = [maj['coverage'] * 100, maj['accuracy_all'] * 100, maj['accuracy_accepted'] * 100]
m_auto = [auto['coverage'] * 100, auto['accuracy_all'] * 100, auto['accuracy_accepted'] * 100]
m_sel = [sel['coverage'] * 100, sel['accuracy_all'] * 100, sel['accuracy_accepted'] * 100]

gold = [r['label'] for r in d['test']]
auto_pred = [r['label'] for r in d['automatic']]
sel_pred = [r['label'] for r in d['selective']]

OUT = R / 'public' / 'anim' / 'text-classification'


def scene_threshold_shifts_coverage_and_accuracy():
    sc = Scene(bi('When a sorter may answer “not sure”',
                  '允许分类器说“拿不准”之后'), h=304)

    # Top: 6 test ticket status pills (q1..q6)
    sc.text('t-hdr', 18, 22, bi('6 test tickets: ✓ right · ✗ wrong · — no answer',
                                '6 张测试工单：✓ 对 · ✗ 错 · — 不回答'),
            size=13, fill=GREY, anchor='start', weight=700, o=0)

    for i in range(6):
        cx = 48 + i * 60
        sc.rect(f'tk-{i}', cx - 24, 32, 48, 34, fill='#172136', stroke=DIM, sw=1.4, rx=5, o=0)
        sc.text(f'tt-{i}', cx, 54, f'q{i+1}', size=13, fill=WHITE, weight=700, o=0)

    # Middle: 3 live horizontal metric bars (Coverage, Full-set acc, Accepted acc)
    BX, BW = 148, 174
    ys = [96, 140, 184]
    lbls = [bi('Answered', '回答比例'), bi('Right, of all', '全部中答对'), bi('Right, of answered', '已答中答对')]
    cols = [BLUE, PURPLE, TEAL]

    for i, (ry, lbl, col) in enumerate(zip(ys, lbls, cols)):
        sc.text(f'ml-{i}', 18, ry + 17, lbl, size=13, fill=col, anchor='start', weight=700, o=0)
        sc.rect(f'mt-{i}', BX, ry, BW, 24, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
        sc.rect(f'mb-{i}', BX, ry, BW * (m_maj[i] / 100.0), 24, fill=col, rx=4, o=0)
        sc.text(f'mv-{i}', BX + BW + 10, ry + 17, f'{m_maj[i]:.0f}%',
                size=13, fill=col, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 246, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 269,
            bi('Say how many were answered, not only how many right',
               '不能只报答对率，还要报回答了多少'),
            size=13, fill=YELLOW, weight=700, o=0)

    def set_metrics(vals, bar_cols):
        u = {}
        for i in range(3):
            u[f'mb-{i}'] = {'o': 1, 'width': BW * (vals[i] / 100.0), 'fill': bar_cols[i]}
            u[f'mv-{i}'] = {'o': 1, 'text': f'{vals[i]:.0f}%', 'fill': bar_cols[i]}
        return u

    def set_tickets(preds):
        u = {}
        for i, (g, p) in enumerate(zip(gold, preds)):
            if p is None:
                st, col, sym = GREY, GREY, f'q{i+1} —'
            elif p == g:
                st, col, sym = TEAL, TEAL, f'q{i+1} ✓'
            else:
                st, col, sym = RED, RED, f'q{i+1} ✗'
            u[f'tk-{i}'] = {'o': 1, 'stroke': st}
            u[f'tt-{i}'] = {'o': 1, 'text': sym, 'fill': col}
        return u

    # Step 1: Majority baseline -> predicts 'billing' on all 6 (2 right, 4 wrong)
    s1 = {'t-hdr': {'o': 1}}
    for i in range(3):
        s1[f'ml-{i}'] = {'o': 1}
        s1[f'mt-{i}'] = {'o': 1}
    s1.update(set_tickets(['billing'] * 6))
    s1.update(set_metrics(m_maj, [BLUE, YELLOW, YELLOW]))
    sc.change(
        bi(f'6 made-up support tickets. Always guessing the same team answers all of them but gets only {m_maj[1]:.0f}% right.',
           f'6 张虚构客服工单。一律猜同一个部门，每张都答了，但只对了 {m_maj[1]:.0f}%。'),
        s1,
    )

    # Step 2: Automatic Naive Bayes (threshold 0) -> 4 of 6 right (67%)!
    s2 = set_tickets(auto_pred)
    s2.update(set_metrics(m_auto, [BLUE, YELLOW, YELLOW]))
    sc.change(
        bi(f'A simple word-counting model (Naive Bayes) also answers all 6, and gets {m_auto[1]:.0f}% right.',
           f'一个按词计数的简单模型（朴素贝叶斯）同样全部作答，答对 {m_auto[1]:.0f}%。'),
        s2,
    )

    # Step 3: Raise threshold to 0.7 -> 3 low-confidence tickets abstain! Coverage drops 100% -> 50%
    s3 = set_tickets(sel_pred)
    s3.update(set_metrics([m_sel[0], m_auto[1], m_auto[2]], [YELLOW, PURPLE, TEAL]))
    for i in (1, 2):
        s3[f'mb-{i}'] = {'o': 0}
        s3[f'mv-{i}'] = {'text': '?', 'fill': GREY}
    sc.change(
        bi(f'Now it answers only when it is at least 0.7 sure. 3 tickets get no answer, so just {m_sel[0]:.0f}% are answered.',
           f'现在只在把握不低于 0.7 时作答。3 张工单不回答，回答比例只剩 {m_sel[0]:.0f}%。'),
        s3,
    )

    # Step 4: Accepted accuracy shoots to 100% (3/3), while all-ticket accuracy drops to 50% (3/6)!
    s4 = set_metrics(m_sel, [BLUE, RED, YELLOW])
    sc.change(
        bi(f'Every answer given is right ({m_sel[2]:.0f}%), yet counted over all tickets only {m_sel[1]:.0f}% are right.',
           f'给出的答案全对（{m_sel[2]:.0f}%），可按全部工单算，只对了 {m_sel[1]:.0f}%。'),
        s4,
    )

    # Step 5: Takeaway
    s5 = set_metrics(m_sel, [BLUE, PURPLE, TEAL])
    s5.update({'take-box': {'o': 1}, 'take-txt': {'o': 1}})
    sc.change(
        bi('Here a perfect score covers only half the tickets, so report how many were answered along with it.',
           '这个例子里的“全对”只覆盖了一半工单，所以要把回答比例一起报出来。'),
        s5,
    )

    return sc


dims = {'threshold-shifts-coverage-and-accuracy': scene_threshold_shifts_coverage_and_accuracy().write(OUT, 'threshold-shifts-coverage-and-accuracy')}
print(json.dumps(dims))
