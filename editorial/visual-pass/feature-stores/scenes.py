import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('feature-stores')
np = ns['np']
E = ns['E']
cust = ns['cust']
tday = ns['tday']
y = ns['y']
churn_day = ns['churn_day']
test = ns['test']
auc = ns['auc']
predict = ns['predict']
features_as_of = ns['features_as_of']
w_naive = ns['w_naive']
w_pit = ns['w_pit']
X_naive = ns['X_naive']
X_pit = ns['X_pit']

auc_nv_off = float(auc(predict(w_naive, X_naive[test]), y[test]))
auc_nv_live = float(auc(predict(w_naive, X_pit[test]), y[test]))
auc_pit_off = float(auc(predict(w_pit, X_pit[test]), y[test]))
auc_pit_live = float(auc(predict(w_pit, X_pit[test]), y[test]))

k_stale = 14
served_14 = (tday // k_stale) * k_stale
stale_14 = float((tday - served_14)[test].mean())
auc_k14 = float(auc(predict(w_pit, features_as_of(cust, served_14)[test]), y[test]))

# Pick a real positive row with a clear stale lag for the customer timeline
cand = np.where((y == 1) & (tday >= 50) & (tday <= 190) & ((tday - served_14) >= 9))[0]
idx_ex = int(cand[0])
c_ex = int(cust[idx_ex])
t_ex = int(tday[idx_ex])
ch_ex = int(churn_day[c_ex])
lag_ex = int(t_ex - served_14[idx_ex])

rel_days = list(range(-20, 21))
eng_vals = [float(E[c_ex, t_ex + d]) for d in rel_days]
d_future = 18
v_future = float(E[c_ex, t_ex + d_future])
v_pit = float(E[c_ex, t_ex])
v_stale = float(E[c_ex, t_ex - lag_ex])

OUT = R / 'public' / 'anim' / 'feature-stores'
dims = {}


def auc_bar(val, y_base=194.0, h_full=144.0):
    # Scale AUC from 0.50 (baseline) to 1.00
    frac = max(0.03, (val - 0.50) / 0.50)
    bh = frac * h_full
    return y_base - bh, bh


def scene_point_in_time_and_freshness():
    sc = Scene(bi('Stopping future leaks and stale features',
                  '防止未来信息泄漏与线上特征陈旧'), h=296)

    ax = Axes(sc, 'ax', x=38, y=24, w=186, h=170,
              xlim=(-20, 20), ylim=(-0.4, 8.0),
              xticks=[-20, 0, 20], yticks=[0, 4, 8],
              xlabel=bi('days from query', '距预测日天数'),
              ylabel=bi('score', '活跃分'),
              shown=False)

    # Day 0 prediction boundary
    sc.line('day0', ax.X(0), ax.Y(-0.2), ax.X(0), ax.Y(7.6),
            color=GREY, sw=1.4, dash='4 3', o=0)

    # Customer engagement curve across [-20, +20] days around prediction day 0
    sc.polyline('eng-c', ax.pts(rel_days, eng_vals), color=BLUE, sw=2.1, o=0)

    # Moving lookup cursor & dot (starts at future +18, moves to 0, then to -lag_ex)
    sc.line('cur-line', ax.X(d_future), ax.Y(-0.2), ax.X(d_future), ax.Y(7.6),
            color=RED, sw=2.0, o=0)
    sc.circle('cur-dot', ax.X(d_future), ax.Y(v_future), 4.6, fill=RED, o=0)

    # Right panel (x = 250..384): Offline vs Live AUC bars (scale 0.50 to 1.00)
    y_base = 194.0
    sc.text('p-head', 322, 22, bi('ranking AUC', '排序 AUC'), size=13, color=GREY, weight=700, o=0)
    sc.line('p-base', 262, y_base, 382, y_base, color=GREY, sw=1.5, o=0)

    yo_nv, ho_nv = auc_bar(auc_nv_off, y_base)
    yl_nv, hl_nv = auc_bar(auc_nv_live, y_base)
    sc.rect('b-off', 278, yo_nv, 32, ho_nv, fill=BLUE, rx=4, o=0)
    sc.rect('b-live', 334, yl_nv, 32, hl_nv, fill=RED, rx=4, o=0)

    sc.text('l-off', 294, 212, bi('offline', '离线'), size=13, color=GREY, o=0)
    sc.text('l-live', 350, 212, bi('live', '线上'), size=13, color=GREY, o=0)

    sc.text('v-off', 294, yo_nv - 8, f'{auc_nv_off:.3f}', size=13, color=BLUE, weight=700, o=0)
    sc.text('v-live', 350, yl_nv - 8, f'{auc_nv_live:.3f}', size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi('Match each row in time and keep serving fresh',
               '训练按历史时点取值防泄漏，线上勤刷新防陈旧'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Customer engagement curve up to day 0 vs post-churn 0
    s1 = ax.show(1)
    s1.update({
        'day0': {'o': 1, 'stroke': YELLOW},
        'eng-c': {'o': 1, 'stroke': YELLOW},
    })
    sc.change(bi('Synthetic example: on day 0 we predict who will cancel, using only engagement up to day 0. Cancelling later writes a 0.',
                 '合成例子：第 0 天预测谁会流失，只能用第 0 天及之前的活跃度；之后关户才会记成 0。'), s1)

    # Step 2: Naive latest-value lookup grabs future 0 -> inflated 0.926 offline, 0.747 live
    s2 = {
        'day0': {'stroke': GREY},
        'eng-c': {'stroke': BLUE},
        'cur-line': {'o': 1, 'stroke': YELLOW},
        'cur-dot': {'o': 1, 'fill': YELLOW},
        'p-head': {'o': 1}, 'p-base': {'o': 1},
        'l-off': {'o': 1}, 'l-live': {'o': 1},
        'b-off': {'o': 1, 'fill': YELLOW},
        'b-live': {'o': 1, 'fill': RED},
        'v-off': {'o': 1, 'fill': YELLOW},
        'v-live': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Reading the latest value leaks that future 0: offline ranking score looks like {auc_nv_off:.3f}, but live drops to {auc_nv_live:.3f}.',
                 f'直接取最新值会偷看到未来的 0：离线排序分虚高到 {auc_nv_off:.3f}，真上线却跌到 {auc_nv_live:.3f}。'), s2)

    # Step 3: Slide lookup back to day 0 (point-in-time join) -> 0.906 offline & 0.906 live
    yo_pit, ho_pit = auc_bar(auc_pit_off, y_base)
    yl_pit, hl_pit = auc_bar(auc_pit_live, y_base)
    s3 = {
        'cur-line': {'x1': ax.X(0), 'x2': ax.X(0), 'stroke': YELLOW},
        'cur-dot': {'cx': ax.X(0), 'cy': ax.Y(v_pit), 'fill': YELLOW},
        'b-off': {'y': yo_pit, 'height': ho_pit, 'fill': TEAL},
        'b-live': {'y': yl_pit, 'height': hl_pit, 'fill': YELLOW},
        'v-off': {'y': yo_pit - 8, 'text': f'{auc_pit_off:.3f}', 'fill': TEAL},
        'v-live': {'y': yl_pit - 8, 'text': f'{auc_pit_live:.3f}', 'fill': YELLOW},
    }
    sc.change(bi(f'A point-in-time join stops at day 0: offline and live scores match at {auc_pit_off:.3f}, beating the leaky model live ({auc_nv_live:.3f}).',
                 f'时点连接停在第 0 天：离线与线上得分一致为 {auc_pit_off:.3f}，远好于泄漏模型的线上 {auc_nv_live:.3f}。'), s3)

    # Step 4: Slow 14-day refresh makes served value stale (-lag_ex days) -> live drops to 0.752
    yl_k14, hl_k14 = auc_bar(auc_k14, y_base)
    s4 = {
        'cur-line': {'x1': ax.X(-lag_ex), 'x2': ax.X(-lag_ex), 'stroke': YELLOW},
        'cur-dot': {'cx': ax.X(-lag_ex), 'cy': ax.Y(v_stale), 'fill': YELLOW},
        'b-live': {'y': yl_k14, 'height': hl_k14, 'fill': YELLOW},
        'v-live': {'y': yl_k14 - 8, 'text': f'{auc_k14:.3f}', 'fill': YELLOW},
    }
    sc.change(bi(f'Refreshing the online store only every 14 days makes values {stale_14:.1f} days old on average, dropping live score to {auc_k14:.3f}.',
                 f'若在线存储每 14 天才刷新一次，特征平均陈旧 {stale_14:.1f} 天，线上得分跌至 {auc_k14:.3f}。'), s4)

    # Step 5: Takeaway (settle on fresh point-in-time vs stale reminder)
    s5 = {
        'cur-line': {'x1': ax.X(0), 'x2': ax.X(0), 'stroke': TEAL},
        'cur-dot': {'cx': ax.X(0), 'cy': ax.Y(v_pit), 'fill': TEAL},
        'b-live': {'y': yl_pit, 'height': hl_pit, 'fill': TEAL},
        'v-live': {'y': yl_pit - 8, 'text': f'{auc_pit_live:.3f} ✓', 'fill': TEAL},
        'bar': {'o': 1},
        'bt': {'o': 1},
    }
    sc.change(bi('Feature stores pair point-in-time history for honest training with scheduled refreshes for fresh live lookups.',
                 '特征存储用按时点回溯的历史保证训练诚实，再用定期刷新的在线表保证查询新鲜。'), s5)

    return sc


dims['point-in-time-and-freshness'] = scene_point_in_time_and_freshness().write(OUT, 'point-in-time-and-freshness')
print(json.dumps(dims))
