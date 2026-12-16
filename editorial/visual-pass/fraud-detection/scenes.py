import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('fraud-detection')
X_days = ns['X_days']
y_days = ns['y_days']
K_ALERTS = int(ns['K'])
RATE = float(ns['RATE'])
Xp = ns['Xp']
yp = ns['yp']
dp = ns['dp']
test_mask = ns['test_mask']
w_rand = ns['w_rand']
k_small = int(ns['k_small'])
w_time = ns['w_time']
w_live = ns['w_live']
precision_at_k = ns['precision_at_k']
train_on_days = ns['train_on_days']
DELAY = int(ns['DELAY'])
WINDOW = int(ns['WINDOW'])

OUT = R / 'public' / 'anim' / 'fraud-detection'


def compute_retrain_schedule():
    # Replay exact retraining comparison on days 40-99 with deterministic seed matching article
    # First get exact Part 1 values from ns globals:
    p_shuf = float(np.mean([
        precision_at_k(w_rand, Xp[test_mask & (dp == d)], yp[test_mask & (dp == d)], k_small)[0]
        for d in range(70)
    ]))   # 0.695
    p_time = float(np.mean([
        precision_at_k(w_time, X_days[d], y_days[d], K_ALERTS)[0]
        for d in range(56, 70)
    ]))   # 0.546
    p_frozen = float(np.mean([
        precision_at_k(w_live, X_days[d], y_days[d], K_ALERTS)[0]
        for d in range(70, 100)
    ]))   # 0.325

    # Daily retrained over days 70-99 with 7-day label delay and 28-day sliding window
    p_daily_70 = float(np.mean([
        precision_at_k(train_on_days(range(d - DELAY - WINDOW, d - DELAY)), X_days[d], y_days[d], K_ALERTS)[0]
        for d in range(70, 100)
    ]))
    return p_shuf, p_time, p_frozen, p_daily_70


def scene_alert_precision_under_drift():
    k_bud = K_ALERTS   # 20
    p_shuf, p_time, p_frozen, p_daily = compute_retrain_schedule()
    pct_shuf = p_shuf * 100.0      # 69.5%
    pct_time = p_time * 100.0      # 54.6%
    pct_froz = p_frozen * 100.0    # 32.5%
    pct_daily = p_daily * 100.0    # ~70%

    hits_shuf = p_shuf * k_bud     # ~13.9 of 20
    hits_froz = p_frozen * k_bud   # ~6.5 of 20
    hits_daily = p_daily * k_bud   # ~14 of 20

    sc = Scene(bi('Catching shifting fraud in 20 daily alerts',
                  '在每天 20 条警报里抓住不断变化的欺诈'), h=252)

    sc.text('hdr', 200, 26,
            bi(f'share of {k_bud} daily alerts that are real fraud',
               f'每天 {k_bud} 条警报中真正是欺诈的比例'),
            size=13, color=GREY, weight=600, o=0)

    bx0, bx1 = 136.0, 322.0
    bw_max = bx1 - bx0

    def Xp_bar(p):
        return max(3.0, float(p) * bw_max)

    rows = [
        ('shuf', bi('shuffled split', '随机混排测试'), p_shuf, PURPLE, f'{pct_shuf:.1f}%'),
        ('time', bi('time split', '按时间切分'), p_time, BLUE, f'{pct_time:.1f}%'),
        ('froz', bi('frozen model', '上线后不重训'), p_frozen, RED, f'✗ {pct_froz:.1f}%'),
        ('dly', bi('daily retrained', '每日重新训练'), p_daily, TEAL, f'✓ {pct_daily:.1f}%'),
    ]
    ys = [54.0, 102.0, 150.0, 198.0]
    bh = 24.0

    for (key, lbl, pv, col, vtxt), ry in zip(rows, ys):
        sc.text(f'rl-{key}', bx0 - 10, ry + 16, lbl, size=13, color=WHITE, weight=600, anchor='end', o=0)
        sc.rect(f'bg-{key}', bx0, ry, bw_max, bh, fill='#172136', rx=4, o=0)
        sc.rect(f'rb-{key}', bx0, ry, Xp_bar(pv), bh, fill=col, rx=4, o=0)
        sc.text(f'rv-{key}', bx1 + 8, ry + 17, vtxt, size=13, color=col, weight=700, anchor='start', o=0)

    # Step 1: Shuffled evaluation flatters the detector (69.5%)
    sc.change(bi(f'In the synthetic stream ({k_bud} alerts/day), a shuffled split claims {pct_shuf:.1f}% of alerts hit fraud by peeking across days.',
                 f'在每天仅查 {k_bud} 条警报的合成交易流中，随机混排测试因跨天偷看，宣称精确率达 {pct_shuf:.1f}%。'), {
        'hdr': {'o': 1},
        'rl-shuf': {'o': 1, 'fill': YELLOW}, 'bg-shuf': {'o': 1},
        'rb-shuf': {'o': 0.9, 'fill': YELLOW}, 'rv-shuf': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Proper forward time split with 7-day label wait drops to 54.6%
    sc.change(bi(f'Testing strictly on future days after a 7-day label wait lowers expected alert precision to {pct_time:.1f}%.',
                 f'留出 7 天标签等待期、严格在未来日期上测试后，警报精确率降为 {pct_time:.1f}%。'), {
        'rl-shuf': {'fill': WHITE}, 'rb-shuf': {'fill': PURPLE}, 'rv-shuf': {'fill': PURPLE},
        'rl-time': {'o': 1, 'fill': YELLOW}, 'bg-time': {'o': 1},
        'rb-time': {'o': 0.9, 'fill': YELLOW}, 'rv-time': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Frozen model on days 70-99 drops to 32.5% as fraud patterns shift
    sc.change(bi(f'Left frozen on days 70 to 99 while fraud tactics shift, alert precision drops to {pct_froz:.1f}%.',
                 f'若上线后在第 70 至 99 天不重训，随着欺诈手法变化，警报精确率会跌至 {pct_froz:.1f}%。'), {
        'rl-time': {'fill': WHITE}, 'rb-time': {'fill': BLUE}, 'rv-time': {'fill': BLUE},
        'rl-froz': {'o': 1, 'fill': YELLOW}, 'bg-froz': {'o': 1},
        'rb-froz': {'o': 0.9, 'fill': YELLOW}, 'rv-froz': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Daily retraining on a sliding window recovers high precision despite 7-day label lag
    sc.change(bi(f'Retraining daily on recent labelled weeks restores {pct_daily:.1f}% precision on days 70 to 99, even with labels 7 days late.',
                 f'即便标签晚到 7 天，每天用近期窗口重新训练也能在第 70 至 99 天把精确率恢复到 {pct_daily:.1f}%。'), {
        'rl-froz': {'fill': WHITE}, 'rb-froz': {'fill': RED}, 'rv-froz': {'fill': RED},
        'rl-dly': {'o': 1, 'fill': YELLOW}, 'bg-dly': {'o': 1},
        'rb-dly': {'o': 0.9, 'fill': YELLOW}, 'rv-dly': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Because fraud is rare, labelled late, and always shifting, test forward in time and retrain to keep top alerts accurate.',
                 '欺诈稀少、标签滞后且手法常变；必须按时间向前评估并持续重训，才能守住警报质量。'), {
        'rl-dly': {'fill': WHITE}, 'rb-dly': {'fill': TEAL}, 'rv-dly': {'fill': TEAL},
    })

    return sc


dims = {'alert-precision-under-drift': scene_alert_precision_under_drift().write(OUT, 'alert-precision-under-drift')}
print(json.dumps(dims))
