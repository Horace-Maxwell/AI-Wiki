import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('data-pipelines')
np = ns['np']
accuracy = ns['accuracy']
bucket_shares = ns['bucket_shares']
w = ns['w']
km = ns['km']
train = ns['train']
test = ns['test']
late = ns['late']
offline_feature = ns['offline_feature']
served_feature = ns['served_feature']
failed = ns['failed']

acc_off = float(accuracy(w, offline_feature, late[test]))
acc_srv = float(accuracy(w, served_feature, late[test]))
acc_sl_off = float(accuracy(w, offline_feature[failed], late[test][failed]))
acc_sl_srv = float(accuracy(w, served_feature[failed], late[test][failed]))

fail_pct = 25.0
mm_pct = 100.0 * float(ns['mismatch'])
dist_skew = float(ns['dist'])
dist_ok = float(ns['dist2'])

buckets = ['<0', '0-5', '5-10', '10-15', '15-20', '>=20']
sh_train = bucket_shares(km[train])
sh_served = bucket_shares(served_feature)

OUT = R / 'public' / 'anim' / 'data-pipelines'
dims = {}


def scene_skew_bucket_check():
    sc = Scene(bi('Catching silent data skew in serving',
                  '揪出线上服务里悄无声息的数据偏差'), h=296)

    # Left chart: 6 distance bucket bars (x = 34..244, baseline y0 = 194, max share 0.46 -> 150px)
    x_left, x_right, y0, h_max, s_max = 16.0, 262.0, 194.0, 152.0, 0.46
    sc.line('b-base', x_left, y0, x_right, y0, color=GREY, sw=1.5, o=0)
    sc.text('b-title', (x_left + x_right) / 2, 22,
            bi('distance buckets (km)', '行程距离分桶 (km)'),
            size=13, color=GREY, weight=700, o=0)

    short_lbls = ['<0', '0–5', '5–10', '10–15', '15–20', '20+']
    bw, gap = 22.0, 19.0
    for i, bkey in enumerate(buckets):
        bx = 22.0 + i * (bw + gap)
        v_tr = float(sh_train[bkey])
        bh = max(2.0, (v_tr / s_max) * h_max) if v_tr > 0 else 2.0
        sc.rect(f'bar-{i}', bx, y0 - bh, bw, bh,
                fill=BLUE if v_tr > 0 else DIM, rx=3, o=0)
        sc.text(f'bl-{i}', bx + bw / 2, 212, short_lbls[i], size=13, color=GREY, o=0)

    # Culprit readout directly above the <0 bar
    h_culp = (float(sh_served['<0']) / s_max) * h_max
    sc.text('culp-v', 22.0 + bw / 2, y0 - h_culp - 10,
            f'+{dist_skew:.2f}', size=13, color=RED, weight=700, o=0)

    # Right side (x = 278..388): accuracy & pipeline check readouts
    sc.text('r-1', 336, 56,
            bi(f'all: {acc_off:.3f}', f'总体: {acc_off:.3f}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r-2', 336, 96,
            bi(f'25% slice: {acc_sl_off:.3f}', f'故障切片: {acc_sl_off:.3f}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r-3', 336, 136,
            bi(f'shift {dist_skew:.3f} ✗', f'桶差 {dist_skew:.3f} ✗'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r-4', 336, 176,
            bi(f'keys off: {mm_pct:.1f}%', f'键不符: {mm_pct:.1f}%'),
            size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi('Models hide bad data; check buckets and keys',
               '模型不会因脏数据报错；要用分桶和键连接主动校验'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Clean offline training bucket shares
    s1 = {'b-base': {'o': 1}, 'b-title': {'o': 1}, 'r-1': {'o': 1, 'fill': YELLOW}}
    for i, bkey in enumerate(buckets):
        s1[f'bl-{i}'] = {'o': 1}
        s1[f'bar-{i}'] = {'o': 1, 'fill': YELLOW if sh_train[bkey] > 0 else DIM}
    sc.change(bi(f'In clean synthetic training data, every trip distance is positive (0 in the below-zero bucket) and test accuracy reaches {acc_off:.3f}.',
                 f'在干净的合成训练数据里行程距离全为正数（小于 0 桶占 0），离线测试准确率为 {acc_off:.3f}。'), s1)

    # Step 2: Broken online lookup puts 25% into -1 (<0 bucket), overall accuracy dips mildly
    s2 = {}
    for i, bkey in enumerate(buckets):
        v_sv = float(sh_served[bkey])
        bh = max(2.0, (v_sv / s_max) * h_max)
        s2[f'bar-{i}'] = {'y': y0 - bh, 'height': bh, 'fill': YELLOW if i == 0 else BLUE}
    s2['r-1'] = {'text': bi(f'all: {acc_srv:.3f}', f'总体: {acc_srv:.3f}'), 'fill': YELLOW}
    sc.change(bi(f'Online, a broken lookup returns −1 on {fail_pct:.0f}% of requests, yet overall accuracy dips only slightly from {acc_off:.3f} to {acc_srv:.3f}.',
                 f'线上一次查询故障对 {fail_pct:.0f}% 请求返回 −1，但总体准确率仅从 {acc_off:.3f} 微降到 {acc_srv:.3f}。'), s2)

    # Step 3: Spotlight severe accuracy drop on the affected 25% slice
    s3 = {
        'bar-0': {'fill': RED},
        'r-1': {'fill': GREY},
        'r-2': {'o': 1, 'fill': YELLOW,
                'text': bi(f'slice: {acc_sl_srv:.3f} ✗', f'切片: {acc_sl_srv:.3f} ✗')},
    }
    sc.change(bi(f'Overall averages hide the damage: on the affected {fail_pct:.0f}% slice, accuracy plunges from {acc_sl_off:.3f} down to {acc_sl_srv:.3f}.',
                 f'总体均值掩盖了局部重创：在受影响的 {fail_pct:.0f}% 请求上，准确率从 {acc_sl_off:.3f} 跌到 {acc_sl_srv:.3f}。'), s3)

    # Step 4: Bucket distance d_inf and key-join flag the exact culprit
    s4 = {
        'r-2': {'fill': RED},
        'bar-0': {'fill': YELLOW},
        'culp-v': {'o': 1, 'fill': YELLOW},
        'r-3': {'o': 1, 'fill': YELLOW},
        'r-4': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Pipeline checks spot it immediately: the below-zero bucket jumps by {dist_skew:.3f} (healthy {dist_ok:.3f}) and {mm_pct:.1f}% of joined keys differ.',
                 f'流水线检查一眼揪出原因：小于零桶突增 {dist_skew:.3f}（正常仅 {dist_ok:.3f}），按键比对有 {mm_pct:.1f}% 不符。'), s4)

    # Step 5: Takeaway
    s5 = {
        'bar-0': {'fill': RED},
        'culp-v': {'fill': RED},
        'r-3': {'fill': RED},
        'r-4': {'fill': RED},
        'bar': {'o': 1},
        'bt': {'o': 1},
    }
    sc.change(bi('Models absorb bad inputs without crashing; compare feature buckets and join serving logs to catch silent bugs.',
                 '模型收到坏输入也不会崩溃报错；对比特征分桶并核对服务日志，才能挡住无声故障。'), s5)

    return sc


dims['skew-bucket-check'] = scene_skew_bucket_check().write(OUT, 'skew-bucket-check')
print(json.dumps(dims))
