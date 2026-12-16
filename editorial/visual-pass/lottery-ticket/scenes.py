import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('lottery-ticket')
diagnostic_mse = ns['diagnostic_mse']
experiment = ns['experiment']

theta0, dense_th, mask, variants = experiment()

n_weights = 8
kept_n = int(mask[:8].sum())
steps_each = 4000
steps_total = steps_each * 2

err_dense = diagnostic_mse(variants['dense'])
err_reset = diagnostic_mse(variants['reset ticket'])
err_fresh = diagnostic_mse(variants['fresh initialization'])
err_rand = diagnostic_mse(variants['random mask'])
reset_th = variants['reset ticket']

OUT = R / 'public' / 'anim' / 'lottery-ticket'


def scene_mask_and_reset():
    sc = Scene(bi('Keep the winning mask, rewind the weights',
                  '保留连接掩码，把权重倒回起点'), h=252)

    # ---- Left side: 1 -> 4 -> 1 network (8 weight wires) ----
    sc.text('hdr-l', 100, 20, bi(f'{n_weights} weight wires', f'{n_weights} 条权重连接'),
            size=13, fill=BLUE, weight=700, o=0)

    x_in, x_h, x_out = 34.0, 100.0, 166.0
    y_mid = 126.0
    h_ys = [56.0, 102.0, 150.0, 196.0]

    def sw_for(val):
        return max(1.1, min(3.8, 1.0 + 1.3 * abs(float(val))))

    # Wires drawn BEFORE node circles
    for j, hy in enumerate(h_ys):
        # Input weight is theta[4 + j], output weight is theta[j]
        sc.line(f'win-{j}', x_in + 7, y_mid, x_h - 7, hy,
                stroke=BLUE, width=sw_for(dense_th[4 + j]), o=0)
        sc.line(f'wout-{j}', x_h + 7, hy, x_out - 7, y_mid,
                stroke=BLUE, width=sw_for(dense_th[j]), o=0)

    sc.circle('node-in', x_in, y_mid, 7.0, fill=BLUE, o=0)
    sc.text('lbl-in', x_in - 12, y_mid + 4, 'x', size=13, fill=GREY, anchor='end', o=0)
    for j, hy in enumerate(h_ys):
        sc.circle(f'node-h-{j}', x_h, hy, 6.5, fill=PURPLE, o=0)
    sc.circle('node-out', x_out, y_mid, 7.0, fill=TEAL, o=0)
    sc.text('lbl-out', x_out + 12, y_mid + 4, 'y', size=13, fill=GREY, anchor='start', o=0)

    sc.text('net-note', 100, 236,
            bi(f'keep {kept_n}/{n_weights}, rewind to start', f'保留 {kept_n}/{n_weights}，倒回初始权重'),
            size=13, fill=PURPLE, weight=700, o=0)

    # ---- Right side: 4 diagnostic error bars ----
    sc.text('hdr-r', 300, 20, bi(f'error after {steps_each} steps', f'训练 {steps_each} 步后的误差'),
            size=13, fill=TEAL, weight=700, o=0)

    bx0, bw_max = 212.0, 174.0
    rows = [
        ('reset', 58.0, err_reset, TEAL, bi('Reset ticket ✓', '重置掩码 ✓')),
        ('fresh', 102.0, err_fresh, BLUE, bi('Fresh start', '同掩码新初始化')),
        ('dense', 146.0, err_dense, PURPLE, bi(f'Dense (all {n_weights})', f'稠密（全 {n_weights} 条）')),
        ('rand', 190.0, err_rand, RED, bi('Random mask ×', '随机掩码 ×')),
    ]
    for key, yr, ev, col, rtitle in rows:
        bw = max(3.5, ev / err_rand * bw_max)
        sc.text(f'rn-{key}', bx0, yr - 7, rtitle, size=13, fill=col, anchor='start', weight=700, o=0)
        sc.text(f'rv-{key}', bx0 + bw_max, yr - 7, f'{ev:.4f}', size=13, fill=col, anchor='end', weight=700, o=0)
        sc.rect(f'rb-{key}', bx0, yr, bw, 10, fill=col, rx=3, o=0)

    sc.text('cost-note', 300, 236,
            bi(f'discovery + retrain = {steps_total}', f'发现 + 重训 = {steps_total} 步'),
            size=13, fill=GREY, o=0)

    # Step 1: Train all 8 wires densely for 4000 steps (error 0.0032)
    s1 = {
        'hdr-l': {'o': 1}, 'hdr-r': {'o': 1},
        'node-in': {'o': 1}, 'lbl-in': {'o': 1},
        'node-out': {'o': 1}, 'lbl-out': {'o': 1},
        'rn-dense': {'o': 1, 'fill': YELLOW},
        'rv-dense': {'o': 1, 'fill': YELLOW},
        'rb-dense': {'o': 1, 'fill': YELLOW},
    }
    for j in range(4):
        s1[f'node-h-{j}'] = {'o': 1}
        in_kept = bool(mask[4 + j])
        out_kept = bool(mask[j])
        s1[f'win-{j}'] = {'o': 1, 'stroke': YELLOW if in_kept else BLUE}
        s1[f'wout-{j}'] = {'o': 1, 'stroke': YELLOW if out_kept else BLUE}
    sc.change(bi(f'Train all {n_weights} weight wires for {steps_each} steps: four outer wires grow strong while four inner wires stay small (error {err_dense:.4f}).',
                 f'先把全部 {n_weights} 条权重训练 {steps_each} 步：外侧四条变强，内侧四条较小（误差 {err_dense:.4f}）。'), s1)

    # Step 2: Prune the 4 smallest trained weights to 0
    s2 = {
        'rn-dense': {'fill': PURPLE}, 'rv-dense': {'fill': PURPLE}, 'rb-dense': {'fill': PURPLE},
    }
    for j in range(4):
        if mask[4 + j]:
            s2[f'win-{j}'] = {'stroke': YELLOW}
        else:
            s2[f'win-{j}'] = {'stroke': DIM, 'o': 0.22, 'stroke-dasharray': '3 3'}
        if mask[j]:
            s2[f'wout-{j}'] = {'stroke': YELLOW}
        else:
            s2[f'wout-{j}'] = {'stroke': DIM, 'o': 0.22, 'stroke-dasharray': '3 3'}
        if not mask[4 + j] and not mask[j]:
            s2[f'node-h-{j}'] = {'fill': DIM, 'o': 0.35}
    sc.change(bi(f'Prune the {kept_n} smallest trained weights to 0, keeping only the mask of the {kept_n} strongest connections.',
                 f'把训练后最小的 {kept_n} 条权重剪为 0，只保留最强 {kept_n} 条连接组成的掩码。'), s2)

    # Step 3: Rewind surviving 4 wires back to original starting weights theta0
    s3 = {'net-note': {'o': 1, 'fill': YELLOW}}
    for j in range(4):
        if mask[4 + j]:
            s3[f'win-{j}'] = {'stroke': YELLOW, 'stroke-width': sw_for(theta0[4 + j])}
        if mask[j]:
            s3[f'wout-{j}'] = {'stroke': YELLOW, 'stroke-width': sw_for(theta0[j])}
    sc.change(bi(f'Instead of fine-tuning trained values, rewind the {kept_n} surviving wires back to their original starting weights.',
                 f'不是保留训练后的数值做微调，而是把幸存的 {kept_n} 条连接倒回最初的随机权重。'), s3)

    # Step 4: Retrain 4000 steps & compare with fresh start and random mask controls
    s4 = {
        'net-note': {'fill': PURPLE},
        'rn-reset': {'o': 1, 'fill': YELLOW}, 'rv-reset': {'o': 1, 'fill': YELLOW}, 'rb-reset': {'o': 1, 'fill': YELLOW},
        'rn-fresh': {'o': 1}, 'rv-fresh': {'o': 1}, 'rb-fresh': {'o': 1},
        'rn-rand': {'o': 1}, 'rv-rand': {'o': 1}, 'rb-rand': {'o': 1},
        'cost-note': {'o': 1},
    }
    for j in range(4):
        if mask[4 + j]:
            s4[f'win-{j}'] = {'stroke': TEAL, 'stroke-width': sw_for(reset_th[4 + j])}
        if mask[j]:
            s4[f'wout-{j}'] = {'stroke': TEAL, 'stroke-width': sw_for(reset_th[j])}
    sc.change(bi(f'Retraining {steps_each} steps reaches error {err_reset:.4f} (fresh start: {err_fresh:.4f}), while a random four-wire mask fails at {err_rand:.4f}.',
                 f'重训 {steps_each} 步误差达 {err_reset:.4f}（新初始化为 {err_fresh:.4f}），随机四连掩码则高达 {err_rand:.4f}。'), s4)

    # Step 5: Takeaway
    sc.change(bi('In this one small run, a pruned mask reset to its start trained well alone. Count the first search run, and compare with a fresh start.',
                 '这一次小实验里，剪枝掩码倒回初始值后能独立训好。要计入前期搜索成本，并和新初始化对比。'), {
        'rn-reset': {'fill': TEAL},
        'rv-reset': {'fill': TEAL},
        'rb-reset': {'fill': TEAL},
    })

    return sc


dims = {'mask-and-reset': scene_mask_and_reset().write(OUT, 'mask-and-reset')}
print(json.dumps(dims))
