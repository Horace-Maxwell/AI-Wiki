import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('python-ai')
rows = ns['_parse'](ns['DEMO'])
report = ns['report']

train_rows = [r for r in rows if r.split == 'train']
test_rows = [r for r in rows if r.split == 'test']
cand_errs = dict(report['candidate_errors'])
thresholds = report['configuration']['thresholds']
t_first = thresholds[0]
t_last = thresholds[-1]
best_t = report['model']['threshold']
base_lbl = report['model']['baseline_label']
tr_n = report['train']['count']
tr_err = report['train']['errors']
te_n = report['test']['count']
te_err = report['test']['errors']
base_te_err = report['baseline_test']['errors']
fit_tag = report['fit_sha256'][:10]

tr_miss_t2 = next(r for r in train_rows if int(r.x >= t_first) != r.label)
te_miss = next(r for r in test_rows if int(r.x >= best_t) != r.label)

OUT = R / 'public' / 'anim' / 'python-ai'
dims = {}


def scene_threshold_audit_boundary():
    sc = Scene(bi('Keep test data separate when picking a rule',
                  '选规则时把测试数据隔开'), h=296)

    ax = Axes(sc, 'ax', x=36, y=50, w=190, h=140,
              xlim=(-0.6, 9.6), ylim=(-0.25, 1.35),
              xticks=[0, 3, 6, 9], yticks=[0, 1],
              xlabel=bi('reading x', '读数 x'), ylabel='y', shown=False)

    # Candidate / fitted threshold vertical line
    y_top = ax.Y(1.22)
    y_bot = ax.Y(-0.15)
    sc.line('th-line', ax.X(t_first), y_bot, ax.X(t_first), y_top,
            color=YELLOW, sw=2.2, dash='4 3', o=0)
    sc.text('th-lbl', ax.X(t_first), 34,
            bi(f'cutoff {t_first}', f'阈值 {t_first}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Training points (6 records)
    for r in train_rows:
        sc.circle(f'tr-{r.identity}', ax.X(r.x), ax.Y(r.label), 4.5, fill=BLUE, o=0)

    # Highlight ring for training error at t = 2 (x = 3, y = 0)
    sc.circle('err-tr', ax.X(tr_miss_t2.x), ax.Y(tr_miss_t2.label), 8.0,
              fill='none', stroke=YELLOW, sw=2.0, o=0)

    # Held-out test points (4 records)
    for r in test_rows:
        sc.circle(f'te-{r.identity}', ax.X(r.x), ax.Y(r.label), 5.2,
                  fill=TEAL, stroke=WHITE, sw=1.3, o=0)

    # False-positive marker on test reading x = 6
    sc.circle('fp-ring', ax.X(te_miss.x), ax.Y(te_miss.label), 8.6,
              fill='none', stroke=RED, sw=2.0, o=0)
    sc.text('fp-lbl', ax.X(te_miss.x), ax.Y(te_miss.label) - 15,
            f'x={te_miss.x} ✗', size=13, color=RED, weight=700, o=0)

    # Right audit card
    sc.rect('card', 234, 50, 152, 140, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('r1', 310, 76,
            bi(f'train: {tr_n} records', f'训练: {tr_n} 条记录'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 310, 104,
            bi(f'ID: {fit_tag}', f'指纹: {fit_tag}'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r3', 310, 134,
            bi(f'test: {te_err}/{te_n} wrong', f'测试: 错 {te_err}/{te_n}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 310, 162,
            bi(f'always {base_lbl}: {base_te_err}/{te_n} wrong', f'全猜 {base_lbl}: 错 {base_te_err}/{te_n}'),
            size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 242, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 242 + 18 + 5,
            bi('Choose on training data; save counts and IDs',
               '只用训练数据选规则，并保存计数与指纹'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Parse and show only the 6 training inspections
    s1 = ax.show(1)
    for r in train_rows:
        s1[f'tr-{r.identity}'] = {'o': 1, 'fill': YELLOW}
    s1.update({'card': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Start with the {tr_n} training records (0 = ok, 1 = needs maintenance) and keep the test records set aside.',
                 f'先看 {tr_n} 条训练记录（0 表示正常，1 表示需维护），把测试记录留在一旁。'), s1)

    # Step 2: Candidate threshold t = 2 makes 1 training error at x = 3
    s2 = {f'tr-{r.identity}': {'fill': BLUE} for r in train_rows}
    s2.update({
        'th-line': {'o': 1, 'stroke': YELLOW},
        'th-lbl': {'o': 1, 'fill': YELLOW},
        'err-tr': {'o': 1, 'stroke': YELLOW},
        'r1': {'fill': YELLOW,
               'text': bi(f'cutoff {t_first}: {cand_errs[t_first]}/{tr_n} wrong',
                          f'阈值 {t_first}: 错 {cand_errs[t_first]}/{tr_n}')},
    })
    sc.change(bi(f'Try cutoff {t_first}: readings on or right of the line are flagged, getting reading {tr_miss_t2.x} wrong ({cand_errs[t_first]}/{tr_n}).',
                 f'试一下阈值 {t_first}：线及右侧都判为需维护，结果把读数 {tr_miss_t2.x} 判错了（错 {cand_errs[t_first]}/{tr_n}）。'), s2)

    # Step 3: Slide threshold to t = 4 -> 0 training errors, lock fit hash
    sc.change(bi(f'Move the cutoff to {best_t}: it gets {tr_err}/{tr_n} wrong on training data, so lock the rule and record its setup ID.',
                 f'移到阈值 {best_t}：训练数据错 {tr_err}/{tr_n}，于是锁定这条规则并记下训练指纹。'), {
        'th-line': {'x1': ax.X(best_t), 'x2': ax.X(best_t), 'stroke': YELLOW},
        'th-lbl': {'x': ax.X(best_t), 'text': bi(f'cutoff {best_t}', f'阈值 {best_t}'), 'fill': YELLOW},
        'err-tr': {'o': 0},
        'r1': {'fill': YELLOW,
               'text': bi(f'train: {tr_err}/{tr_n} wrong', f'训练: 错 {tr_err}/{tr_n}')},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Reveal untouched test set against locked t = 4
    s4 = {
        'th-line': {'stroke': PURPLE},
        'th-lbl': {'fill': PURPLE},
        'r1': {'fill': BLUE},
        'r2': {'fill': GREY},
        'fp-ring': {'o': 1, 'stroke': YELLOW},
        'fp-lbl': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    }
    for r in test_rows:
        s4[f'te-{r.identity}'] = {'o': 1, 'fill': YELLOW if r.identity == te_miss.identity else TEAL}
    sc.change(bi(f'Now check the untouched test data: reading {te_miss.x} is a false alarm ({te_err}/{te_n} wrong, versus {base_te_err}/{te_n} if we always guess {base_lbl}).',
                 f'再拿未碰过的测试数据检验：只有读数 {te_miss.x} 误报（错 {te_err}/{te_n}，而全猜 {base_lbl} 会错 {base_te_err}/{te_n}）。'), s4)

    # Step 5: Final takeaway frame
    sc.change(bi('Keep test answers hidden while picking a rule, and save the exact counts and setup so anyone can check the score.',
                 '选规则时别看测试答案，把真实计数和设置存下来，别人才能核对这个分数。'), {
        f'te-{te_miss.identity}': {'fill': RED},
        'fp-ring': {'stroke': RED},
        'fp-lbl': {'fill': RED},
        'r3': {'fill': TEAL},
        'r4': {'fill': GREY},
        'bar': {'o': 1},
        'bt': {'o': 1},
    })

    return sc


dims['threshold-audit-boundary'] = scene_threshold_audit_boundary().write(OUT, 'threshold-audit-boundary')
print(json.dumps(dims))
