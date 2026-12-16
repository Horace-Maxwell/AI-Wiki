import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('cybersecurity-ai')
EVENTS_PER_DAY = ns['EVENTS_PER_DAY']
PREVALENCE = ns['PREVALENCE']
TPR = ns['TPR']
daily_counts = ns['daily_counts']

fprs = [1e-3, 1e-4, 1e-5, 1e-6]
stats = [daily_counts(TPR, f, PREVALENCE, EVENTS_PER_DAY) for f in fprs]
tp_n = round(stats[0][1])
fp1, fp2, fp3, fp4 = [round(s[2]) for s in stats]
p1, p2, p3, p4 = [s[3] * 100 for s in stats]
n1, n2, n3, n4 = [round(s[3] * 100) for s in stats]   # 1, 9, 50, 91 out of 100 alerts
fpr1_pct, fpr2_pct, fpr3_pct, fpr4_pct = [f * 100 for f in fprs]

OUT = R / 'public' / 'anim' / 'cybersecurity-ai'
dims = {}


def scene_base_rate_alert_inbox():
    sc = Scene(bi('Why tiny false-alarm rates still flood analysts',
                  '为什么极低误报率仍会淹没分析员'), h=256)

    # Left: 10x10 grid representing 100 alerts arriving in the analyst's inbox
    sc.text('gh', 98, 22, bi('100 alerts in inbox', '队列中的 100 条告警'),
            size=13, color=GREY, weight=700, o=0)

    for idx in range(100):
        col, row = idx % 10, idx // 10
        cx, cy = 35 + col * 14, 42 + row * 14
        sc.circle(f'd-{idx}', cx, cy, 3.6, fill='#2b1d28', stroke=RED, sw=1.1, o=0)

    # Right: false-alarm rate, daily true vs false counts, and precision bar
    rx, bw = 194, 178
    sc.text('flbl', rx, 44, bi('False-alarm rate', '对正常流量的误报率'),
            size=13, color=GREY, anchor='start', o=0)
    sc.text('fval', rx, 67, f'{fpr1_pct:.1f}%',
            size=16, color=YELLOW, anchor='start', weight=700, o=0)

    sc.text('tcnt', rx, 98,
            bi(f'✓ Real alerts: {tp_n}/day', f'✓ 真告警：{tp_n} 条/天'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('fcnt', rx, 122,
            bi(f'✗ False alerts: {fp1:,}/day', f'✗ 误报：{fp1:,} 条/天'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    sc.text('plbl', rx, 154,
            bi(f'Real share: {p1:.1f}%', f'真告警占比：{p1:.1f}%'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)
    sc.rect('ptrack', rx, 163, bw, 14, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    sc.rect('pbar', rx, 163, max(2.5, bw * p1 / 100), 14, fill=YELLOW, rx=4, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 206, 368, 34, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 206 + 17 + 5,
            bi('When attacks are rare, cut false alarms first',
               '攻击越罕见，压低误报率就越关键'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: 0.1% FPR -> 10,000 false alerts vs 99 real alerts (1 dot of 100)
    s1 = {'gh': {'o': 1}, 'flbl': {'o': 1}, 'fval': {'o': 1},
          'tcnt': {'o': 1}, 'fcnt': {'o': 1, 'fill': YELLOW},
          'plbl': {'o': 1}, 'ptrack': {'o': 1}, 'pbar': {'o': 1}}
    for idx in range(100):
        if idx < n1:
            s1[f'd-{idx}'] = {'o': 1, 'r': 4.9, 'fill': YELLOW, 'stroke': YELLOW}
        else:
            s1[f'd-{idx}'] = {'o': 1}
    sc.change(bi(f'Imagine millions of events a day, rare attacks, 99% caught: a {fpr1_pct:.1f}% false-alarm rate adds {fp1:,} false alerts; {p1:.1f}% are real.',
                 f'设每天一千万次事件、攻击罕见、检出 99%：{fpr1_pct:.1f}% 的误报率就产生 {fp1:,} 条误报，真告警仅占 {p1:.1f}%。'), s1)

    # Step 2: 0.01% FPR -> 1,000 false alerts (9 dots of 100)
    s2 = {
        'fval': {'text': f'{fpr2_pct:.2f}%', 'fill': YELLOW},
        'fcnt': {'text': bi(f'✗ False alerts: {fp2:,}/day', f'✗ 误报：{fp2:,} 条/天'), 'fill': RED},
        'plbl': {'text': bi(f'Real share: {p2:.1f}%', f'真告警占比：{p2:.1f}%'), 'fill': YELLOW},
        'pbar': {'width': bw * p2 / 100, 'fill': YELLOW},
    }
    for idx in range(n1):
        s2[f'd-{idx}'] = {'fill': TEAL, 'stroke': TEAL}
    for idx in range(n1, n2):
        s2[f'd-{idx}'] = {'r': 4.9, 'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'Cutting the false-alarm rate tenfold to {fpr2_pct:.2f}% drops false alerts to {fp2:,} a day, raising the real share to {p2:.1f}%.',
                 f'把误报率降到十分之一（{fpr2_pct:.2f}%），每天误报降为 {fp2:,} 条，真告警占比升至 {p2:.1f}%。'), s2)

    # Step 3: 0.001% FPR -> 100 false alerts vs 99 real (50 dots of 100)
    s3 = {
        'fval': {'text': f'{fpr3_pct:.3f}%', 'fill': YELLOW},
        'fcnt': {'text': bi(f'✗ False alerts: {fp3}/day', f'✗ 误报：{fp3} 条/天'), 'fill': RED},
        'plbl': {'text': bi(f'Real share: {p3:.1f}%', f'真告警占比：{p3:.1f}%'), 'fill': YELLOW},
        'pbar': {'width': bw * p3 / 100, 'fill': YELLOW},
    }
    for idx in range(n1, n2):
        s3[f'd-{idx}'] = {'fill': TEAL, 'stroke': TEAL}
    for idx in range(n2, n3):
        s3[f'd-{idx}'] = {'r': 4.9, 'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'At a {fpr3_pct:.3f}% false-alarm rate, false alerts fall to {fp3} against {tp_n} real ones, so {p3:.1f}% of alerts are real.',
                 f'误报率再降到 {fpr3_pct:.3f}%，每天 {fp3} 条误报配 {tp_n} 条真告警，真告警终于占到 {p3:.1f}%。'), s3)

    # Step 4: 0.0001% FPR -> 10 false alerts (91 dots of 100)
    s4 = {
        'fval': {'text': f'{fpr4_pct:.4f}%', 'fill': YELLOW},
        'fcnt': {'text': bi(f'✗ False alerts: {fp4}/day', f'✗ 误报：{fp4} 条/天'), 'fill': RED},
        'plbl': {'text': bi(f'Real share: {p4:.1f}%', f'真告警占比：{p4:.1f}%'), 'fill': YELLOW},
        'pbar': {'width': bw * p4 / 100, 'fill': YELLOW},
    }
    for idx in range(n2, n3):
        s4[f'd-{idx}'] = {'fill': TEAL, 'stroke': TEAL}
    for idx in range(n3, n4):
        s4[f'd-{idx}'] = {'r': 4.9, 'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'Only at a {fpr4_pct:.4f}% false-alarm rate—{fp4} false alerts a day—do real attacks reach {p4:.1f}% of the inbox.',
                 f'直到误报率压到 {fpr4_pct:.4f}%（每天仅 {fp4} 条误报），队列里的真攻击才达到 {p4:.1f}%。'), s4)

    # Step 5: Takeaway
    s5 = {
        'fval': {'fill': WHITE},
        'plbl': {'fill': TEAL},
        'pbar': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    }
    for idx in range(n3, n4):
        s5[f'd-{idx}'] = {'fill': TEAL, 'stroke': TEAL}
    sc.change(bi('Because harmless traffic vastly outnumbers attacks, cutting the false-alarm rate is what keeps the inbox usable.',
                 '正常流量远远多于攻击，压低误报率才能让队列保持可用。'), s5)

    return sc


dims['base-rate-alert-inbox'] = scene_base_rate_alert_inbox().write(OUT, 'base-rate-alert-inbox')
print(json.dumps(dims))
