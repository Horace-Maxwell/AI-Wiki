import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
from animkit import *
import numpy as np

TOPIC = 'ml-monitoring'


def build(out_dir):
    ns = article_ns(TOPIC)
    day_traffic = ns['day_traffic']
    metrics = ns['metrics']
    w = ns['w']
    mu = ns['mu']
    sd = ns['sd']
    START = ns['START']
    DELAY = ns['DELAY']

    def z_val(row, k):
        return (row[k] - mu[k]) / sd[k]

    # Advance a fresh seed-42 generator past the 5 training + 30 reference days
    rng = np.random.default_rng(42)
    for _ in range(35):
        day_traffic(-1, None, rng)

    events = ['missing values', 'sentinel bug', 'benign drift', 'slow dependency', 'relationship change']
    runs = {ev: [metrics(*day_traffic(t, ev, rng), w) for t in range(60)] for ev in events}

    def first_alarm(ev, key, thr=4.0):
        lag = DELAY if key == 'accuracy' else 0
        days = runs[ev]
        seen = [t + lag - START for t in range(START, 60) if abs(z_val(days[t], key)) > thr and t + lag < 60]
        return seen[0] if seen else None

    ref_acc = mu['accuracy']
    acc_sent = runs['sentinel bug'][START + 10]['accuracy']
    acc_ben = runs['benign drift'][START + 10]['accuracy']
    acc_rel = runs['relationship change'][START + 10]['accuracy']

    d_sent_shift = first_alarm('sentinel bug', 'mean x2')
    d_sent_acc = first_alarm('sentinel bug', 'accuracy')
    d_ben_shift = first_alarm('benign drift', 'mean x3')
    d_rel_acc = first_alarm('relationship change', 'accuracy')

    assert d_sent_shift == 0 and d_ben_shift == 3 and d_rel_acc == 7

    sc = Scene(bi('Each monitoring layer has blind spots', '每层监控信号都有各自的盲区'), h=246)

    # Column headers
    cx1, w1 = 169, 74
    cx2, w2 = 255, 82
    cx3, w3 = 347, 86

    sc.text('h-inc', 12, 24, bi('Incident', '故障类型'), size=13, fill=GREY, anchor='start')
    sc.text('h-c1', cx1, 24, bi('Missing', '缺失值'), size=13, fill=YELLOW, weight='600')
    sc.text('h-c2', cx2, 24, bi('Changes', '输入变化'), size=13, fill=YELLOW, weight='600')
    sc.text('h-c3', cx3, 24, bi(f'Late (+{DELAY}d)', f'晚到 (+{DELAY}天)'), size=13, fill=YELLOW, weight='600')
    sc.line('h-div', 10, 34, 390, 34, stroke=DIM, width=1)

    rows = [
        ('r1', 46,
         bi('-1 default', '哨兵值 -1'),
         bi(f'{ref_acc:.3f} → {acc_sent:.3f}', f'{ref_acc:.3f} → {acc_sent:.3f}'), RED,
         bi('blind ✗', '漏检 ✗'),
         bi(f'day {d_sent_shift} ✓', f'第 {d_sent_shift} 天 ✓'),
         bi(f'day {d_sent_acc}', f'第 {d_sent_acc} 天')),
        ('r2', 114,
         bi('x_3 drift', 'x_3 漂移'),
         bi(f'{ref_acc:.3f} → {acc_ben:.3f}', f'{ref_acc:.3f} → {acc_ben:.3f}'), TEAL,
         bi('quiet', '安静'),
         bi(f'day {d_ben_shift} ✗', f'第 {d_ben_shift} 天 ✗'),
         bi('quiet ✓', '无恙 ✓')),
        ('r3', 182,
         bi('rule shift', '关系改变'),
         bi(f'{ref_acc:.3f} → {acc_rel:.3f}', f'{ref_acc:.3f} → {acc_rel:.3f}'), RED,
         bi('blind ✗', '漏检 ✗'),
         bi('blind ✗', '漏检 ✗'),
         bi(f'day {d_rel_acc} ✓', f'第 {d_rel_acc} 天 ✓')),
    ]

    for rid, ry, title_lbl, acc_lbl, acc_col, t1, t2, t3 in rows:
        bh = 52
        sc.rect(f'{rid}-b1', cx1 - w1 / 2, ry, w1, bh, fill=BG, stroke=DIM, stroke_width=1.5, rx=6, o=0)
        sc.rect(f'{rid}-b2', cx2 - w2 / 2, ry, w2, bh, fill=BG, stroke=DIM, stroke_width=1.5, rx=6, o=0)
        sc.rect(f'{rid}-b3', cx3 - w3 / 2, ry, w3, bh, fill=BG, stroke=DIM, stroke_width=1.5, rx=6, o=0)

        sc.text(f'{rid}-nm', 12, ry + 21, title_lbl, size=14, fill=WHITE, anchor='start', weight='600', o=0)
        sc.text(f'{rid}-ac', 12, ry + 41, acc_lbl, size=13, fill=acc_col, anchor='start', o=0)

        sc.text(f'{rid}-t1', cx1, ry + 31, t1, size=13, fill=GREY, weight='600', o=0)
        sc.text(f'{rid}-t2', cx2, ry + 31, t2, size=13, fill=GREY, weight='600', o=0)
        sc.text(f'{rid}-t3', cx3, ry + 31, t3, size=13, fill=GREY, weight='600', o=0)

    # Step 1: 3 monitoring layers header + empty placeholder frame
    sc.step(bi(
        f'In a made-up service, three checks watch a model: missing values, changed inputs, and answers that arrive {DELAY} days late.',
        f'在一个虚构的服务里，三种检查盯着一个模型：缺失值、输入变化，以及晚 {DELAY} 天才到的正确答案。'
    ),
        h__c1={'fill': YELLOW},
        h__c2={'fill': YELLOW},
        h__c3={'fill': YELLOW},
    )

    # Step 2: Row 1 - Sentinel -1 bug
    sc.step(bi(
        f'If 40% of one input arrives as -1, the missing-value check sees nothing wrong, but the input-change check warns on day {d_sent_shift}.',
        f'如果某个输入有 40% 变成了 -1，缺失值检查看不出问题，但输入变化检查在第 {d_sent_shift} 天就报警。'
    ),
        h__c1={'fill': GREY},
        h__c2={'fill': GREY},
        h__c3={'fill': GREY},
        r1__nm={'o': 1},
        r1__ac={'o': 1},
        r1__b1={'o': 1, 'stroke': RED},
        r1__t1={'o': 1, 'fill': RED},
        r1__b2={'o': 1, 'stroke': YELLOW},
        r1__t2={'o': 1, 'fill': YELLOW},
        r1__b3={'o': 1, 'stroke': BLUE},
        r1__t3={'o': 1, 'fill': BLUE},
    )

    # Step 3: Row 2 - Benign drift on unused x_3
    sc.step(bi(
        f'An input the model ignores drifts. The change check warns on day {d_ben_shift}, yet accuracy stays {acc_ben:.3f}: a true alarm, but harmless.',
        f'模型没用到的一个输入发生漂移，变化检查第 {d_ben_shift} 天报警，但准确率仍是 {acc_ben:.3f}：警报属实，却没有危害。'
    ),
        r1__b2={'stroke': TEAL},
        r1__t2={'fill': TEAL},
        r2__nm={'o': 1},
        r2__ac={'o': 1},
        r2__b1={'o': 1},
        r2__t1={'o': 1},
        r2__b2={'o': 1, 'stroke': YELLOW},
        r2__t2={'o': 1, 'fill': YELLOW},
        r2__b3={'o': 1, 'stroke': TEAL},
        r2__t3={'o': 1, 'fill': TEAL},
    )

    # Step 4: Row 3 - Relationship change
    sc.step(bi(
        f'When the link between inputs and answers changes, both quick checks stay quiet. Only the late answers show the drop to {acc_rel:.3f}, on day {d_rel_acc}.',
        f'输入和答案之间的关系变了，两个快速检查都没动静；只有晚到的答案在第 {d_rel_acc} 天显示准确率跌到 {acc_rel:.3f}。'
    ),
        r2__b2={'stroke': RED},
        r2__t2={'fill': RED},
        r3__nm={'o': 1},
        r3__ac={'o': 1},
        r3__b1={'o': 1, 'stroke': RED},
        r3__t1={'o': 1, 'fill': RED},
        r3__b2={'o': 1, 'stroke': RED},
        r3__t2={'o': 1, 'fill': RED},
        r3__b3={'o': 1, 'stroke': YELLOW},
        r3__t3={'o': 1, 'fill': YELLOW},
    )

    # Step 5: Takeaway
    sc.step(bi(
        'In this made-up case, quick checks caught the data bug early, and only the late answers revealed the quiet quality loss.',
        '在这个虚构的例子里，快速检查及早发现了数据故障，只有晚到的答案才发现了悄悄的质量下降。'
    ),
        r3__b3={'stroke': TEAL},
        r3__t3={'fill': TEAL},
    )

    sc.write(out_dir, 'layered-signal-blind-spots')


if __name__ == '__main__':
    build(Path(__file__).resolve().parents[3] / 'public' / 'anim' / TOPIC)
