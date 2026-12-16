import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
from animkit import *
import numpy as np

TOPIC = 'model-rollback'


def build(out_dir):
    ns = article_ns(TOPIC)
    evaluate = ns['evaluate']
    valid = ns['valid']
    live = ns['live']
    v1 = ns['v1']
    v2 = ns['v2']
    bad_minutes = int(ns['bad_minutes'])

    _, m_val2 = evaluate(valid, v2['transform'], v2['stats'], v2['w'], v2['threshold'])
    _, m_v2_live = evaluate(live, v2['transform'], v2['stats'], v2['w'], v2['threshold'])
    _, m_w_only = evaluate(live, v2['transform'], v2['stats'], v1['w'], v2['threshold'])
    _, m_no_th = evaluate(live, v1['transform'], v1['stats'], v1['w'], v2['threshold'])
    _, m_v1_full = evaluate(live, v1['transform'], v1['stats'], v1['w'], v1['threshold'])

    val_rec2 = float(m_val2['recall'])
    r_v2 = float(m_v2_live['recall'])
    r_w = float(m_w_only['recall'])
    r_th = float(m_no_th['recall'])
    fl_th = float(m_no_th['flag rate'])
    r_full = float(m_v1_full['recall'])
    th1 = float(v1['threshold'])
    th2 = float(v2['threshold'])

    pos = ns['pos']
    f1, f2 = ns['f1'], ns['f2']
    net_missed = int(np.sum(pos & f1) - np.sum(pos & f2))

    sc = Scene(bi('Roll back the whole bundle, not one part', '回滚必须恢复整个发布包，而非单个部件'), h=248)

    # Top bundle pipeline boxes
    b1x, b1w = 14, 110
    b2x, b2w = 146, 104
    b3x, b3w = 272, 114
    by, bh = 22, 50

    sc.rect('b-tr', b1x, by, b1w, bh, fill=BG, stroke=YELLOW, stroke_width=1.8, rx=6)
    sc.text('b-tr-h', b1x + b1w / 2, by + 19, bi('Transform', '特征变换'), size=13, fill=GREY)
    sc.text('b-tr-v', b1x + b1w / 2, by + 39, bi('v2: log + dev', 'v2: 对数+设备'), size=13, fill=YELLOW, weight='600')

    sc.arrow('ar-1', b1x + b1w + 3, by + bh / 2, b2x - 3, by + bh / 2, stroke=GREY, width=1.8)

    sc.rect('b-wt', b2x, by, b2w, bh, fill=BG, stroke=BLUE, stroke_width=1.8, rx=6)
    sc.text('b-wt-h', b2x + b2w / 2, by + 19, bi('Weights', '模型权重'), size=13, fill=GREY)
    sc.text('b-wt-v', b2x + b2w / 2, by + 39, bi('v2 weights', 'v2 权重'), size=13, fill=BLUE, weight='600')

    sc.arrow('ar-2', b2x + b2w + 3, by + bh / 2, b3x - 3, by + bh / 2, stroke=GREY, width=1.8)

    sc.rect('b-th', b3x, by, b3w, bh, fill=BG, stroke=BLUE, stroke_width=1.8, rx=6)
    sc.text('b-th-h', b3x + b3w / 2, by + 19, bi('Threshold', '决策阈值'), size=13, fill=GREY)
    sc.text('b-th-v', b3x + b3w / 2, by + 39, bi(f'v2: {th2:.3f}', f'v2 阈值 {th2:.3f}'), size=13, fill=BLUE, weight='600')

    # Bottom bar chart of live fraud recall
    sc.text('sub-h', 150, 92, bi('Live recall', '线上召回率'),
            size=13, fill=GREY, anchor='start')

    x0, max_w, scale = 150, 175, 0.43

    def bw(r):
        return r / scale * max_w

    bars = [
        ('k1', 104, bi('Broken v2', '故障中的 v2'), r_v2, bi(f'{r_v2:.3f}', f'{r_v2:.3f}')),
        ('k2', 138, bi('Weights only', '仅回滚权重'), r_w, bi(f'{r_w:.3f} ✗', f'{r_w:.3f} ✗')),
        ('k3', 172, bi(f'Keep {th2:.3f} bar', f'保留 {th2:.3f} 阈值'), r_th, bi(f'{r_th:.3f} ✗', f'{r_th:.3f} ✗')),
        ('k4', 206, bi('Full v1 bundle', '完整 v1 发布包'), r_full, bi(f'{r_full:.3f} ✓', f'{r_full:.3f} ✓')),
    ]

    for kid, ky, lbl, val, vtxt in bars:
        w = bw(val)
        sc.text(f'{kid}-l', x0 - 10, ky + 16, lbl, size=13, fill=WHITE, anchor='end', o=0)
        sc.rect(f'{kid}-r', x0, ky + 2, w, 20, fill=YELLOW, rx=4, o=0)
        sc.text(f'{kid}-v', x0 + w + 7, ky + 16, vtxt, size=13, fill=YELLOW, anchor='start', weight='600', o=0)

    # Validation reference mark on v2's row (0.419 before outage)
    xv = x0 + bw(val_rec2)
    sc.line('ln-val', xv, 102, xv, 128, stroke=GREY, width=1.6, dash='3 2', o=0)
    sc.text('lbl-val', xv, 92, bi(f'clean v2: {val_rec2:.3f}', f'正常 v2: {val_rec2:.3f}'),
            size=13, fill=GREY, anchor='middle', o=0)

    # Step 1: Outage hits v2
    sc.step(bi(
        f'In a toy fraud detector, one input breaks for 40% of requests, so v2 catches only {r_v2:.3f} of fraud, down from {val_rec2:.3f} in testing.',
        f'在一个玩具欺诈检测器里，有一项输入在 40% 的请求上出错，v2 只能抓到 {r_v2:.3f} 的欺诈，测试时是 {val_rec2:.3f}。'
    ),
        b__tr={'stroke': YELLOW},
        b__tr__v={'fill': YELLOW},
        ln__val={'o': 1},
        lbl__val={'o': 1},
        k1__l={'o': 1},
        k1__r={'o': 1, 'fill': YELLOW},
        k1__v={'o': 1, 'fill': YELLOW},
    )

    # Step 2: Roll back weights only -> worse (0.218)
    sc.step(bi(
        f'Rolling back only the weights gives v1 an input it never learned, so it catches even less ({r_w:.3f}), or may be refused.',
        f'只回滚权重，会给 v1 一个它从没学过的输入，抓到的更少（{r_w:.3f}），也可能被系统拒绝。'
    ),
        b__tr={'stroke': RED},
        b__tr__v={'fill': RED},
        k1__r={'fill': RED},
        k1__v={'fill': RED},
        b__wt={'stroke': YELLOW},
        b__wt__v={'text': bi('v1 weights', 'v1 权重'), 'fill': YELLOW},
        k2__l={'o': 1},
        k2__r={'o': 1, 'fill': YELLOW},
        k2__v={'o': 1, 'fill': YELLOW},
    )

    # Step 3: Restore transform + weights, keep v2 threshold 0.574 -> even worse (0.193)
    sc.step(bi(
        f'Restoring the transform but keeping the strict {th2:.3f} threshold flags too little: only {fl_th:.3f} flagged, and {r_th:.3f} of fraud caught.',
        f'恢复特征变换却保留严格的 {th2:.3f} 阈值，标记得太少：只标出 {fl_th:.3f}，抓到 {r_th:.3f} 的欺诈。'
    ),
        k2__r={'fill': RED},
        k2__v={'fill': RED},
        b__wt={'stroke': TEAL},
        b__wt__v={'fill': TEAL},
        b__tr={'stroke': YELLOW},
        b__tr__v={'text': bi('v1: raw amt', 'v1: 原始金额'), 'fill': YELLOW},
        b__th={'stroke': RED},
        b__th__v={'fill': RED},
        k3__l={'o': 1},
        k3__r={'o': 1, 'fill': YELLOW},
        k3__v={'o': 1, 'fill': YELLOW},
    )

    # Step 4: Restore full v1 bundle atomically -> recall recovers to 0.344
    sc.step(bi(
        f'Restoring the transform, weights and {th1:.3f} threshold together as one bundle brings flagging back to normal and catches {r_full:.3f} of fraud.',
        f'把特征变换、权重和 {th1:.3f} 阈值作为一个整体一起恢复，标记恢复正常，抓到 {r_full:.3f} 的欺诈。'
    ),
        k3__r={'fill': RED},
        k3__v={'fill': RED},
        b__tr={'stroke': TEAL},
        b__tr__v={'fill': TEAL},
        b__th={'stroke': YELLOW},
        b__th__v={'text': bi(f'v1: {th1:.3f}', f'v1 阈值 {th1:.3f}'), 'fill': YELLOW},
        k4__l={'o': 1},
        k4__r={'o': 1, 'fill': YELLOW},
        k4__v={'o': 1, 'fill': YELLOW},
    )

    # Step 5: Takeaway
    sc.step(bi(
        f'A full rollback stops new harm within {bad_minutes} minutes, but the {net_missed} fraud cases missed during the outage still need cleanup.',
        f'完整回滚在 {bad_minutes} 分钟内止住了新的损失，但故障期间漏掉的 {net_missed} 起欺诈仍需事后清理。'
    ),
        b__th={'stroke': TEAL},
        b__th__v={'fill': TEAL},
        k4__r={'fill': TEAL},
        k4__v={'fill': TEAL},
    )

    sc.write(out_dir, 'atomic-bundle-rollback')


if __name__ == '__main__':
    build(Path(__file__).resolve().parents[3] / 'public' / 'anim' / TOPIC)
