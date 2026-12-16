import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('model-evaluation')
truth = ns['truth']
baseline = ns['baseline']
model = ns['model']

n_total = len(truth)
n_fail = sum(truth)
n_norm = n_total - n_fail
c_fn = 100
c_fp = 2
cost_base = c_fn * baseline['fn'] + c_fp * baseline['fp']
cost_mod = c_fn * model['fn'] + c_fp * model['fp']
acc_base_pct = int(round(baseline['accuracy'] * 100))
acc_mod_pct = int(round(model['accuracy'] * 100))

OUT = R / 'public' / 'anim' / 'model-evaluation'
dims = {}


def tick_d(cx, cy):
    return f'M {cx - 3.5:.1f} {cy + 0.3:.1f} L {cx - 0.8:.1f} {cy + 3.0:.1f} L {cx + 3.8:.1f} {cy - 2.8:.1f}'


def cross_d(cx, cy):
    return (f'M {cx - 3.0:.1f} {cy - 3.0:.1f} L {cx + 3.0:.1f} {cy + 3.0:.1f} '
            f'M {cx + 3.0:.1f} {cy - 3.0:.1f} L {cx - 3.0:.1f} {cy + 3.0:.1f}')


def scene_accuracy_vs_error_cost():
    sc = Scene(bi('Why 95% accuracy can cost more than 89%',
                  '为什么 95% 准确率反而代价更高'), h=286)

    # Left and right comparison cards
    lx, rx_card, cw = 18, 208, 174
    lcx, rcx = lx + cw / 2, rx_card + cw / 2

    sc.rect('card-l', lx, 14, cw, 212, fill='#151f33', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.rect('card-r', rx_card, 14, cw, 212, fill='#151f33', stroke=DIM, sw=1.3, rx=8, o=0)

    sc.text('hdr-l', lcx, 36, bi('Never alert', '从不报警'), size=14, color=WHITE, weight=700, o=0)
    sc.text('hdr-r', rcx, 36, bi('Warning model', '预警模型'), size=14, color=WHITE, weight=700, o=0)

    # 5 real failure circles per side
    for side, cx0 in [('l', lcx), ('r', rcx)]:
        for i in range(n_fail):
            dx = (i - 2) * 28
            cx, cy = cx0 + dx, 68
            sc.circle(f'f-{side}-{i}', cx, cy, 8.5, fill=YELLOW, o=0)
            is_caught = (side == 'r' and i < model['tp'])
            d = tick_d(cx, cy) if is_caught else cross_d(cx, cy)
            sc.path(f'm-{side}-{i}', d, color=BG, sw=2.0, o=0)

    # Accuracy bars
    bw = 142
    bx_l, bx_r = lx + 16, rx_card + 16
    sc.text('acc-lbl-l', lcx, 108,
            bi(f'Accuracy: {acc_base_pct}%', f'准确率：{acc_base_pct}%'),
            size=13, color=GREY, weight=600, o=0)
    sc.rect('acc-bg-l', bx_l, 116, bw, 15, fill='#22304a', rx=4, o=0)
    sc.rect('acc-fg-l', bx_l, 116, 1, 15, fill=BLUE, rx=4, o=0)

    sc.text('acc-lbl-r', rcx, 108,
            bi(f'Accuracy: {acc_mod_pct}%', f'准确率：{acc_mod_pct}%'),
            size=13, color=GREY, weight=600, o=0)
    sc.rect('acc-bg-r', bx_r, 116, bw, 15, fill='#22304a', rx=4, o=0)
    sc.rect('acc-fg-r', bx_r, 116, 1, 15, fill=BLUE, rx=4, o=0)

    # Error cost bars (max = cost_base = 500)
    sc.text('cost-lbl-l', lcx, 164,
            bi(f'Error cost: {cost_base} ✗', f'错误成本：{cost_base} ✗'),
            size=13, color=RED, weight=700, o=0)
    sc.rect('cost-bg-l', bx_l, 172, bw, 16, fill='#22304a', rx=4, o=0)
    sc.rect('cost-fg-l', bx_l, 172, 1, 16, fill=RED, rx=4, o=0)
    sc.text('sub-l', lcx, 208,
            bi(f'{baseline["fn"]} missed × {c_fn}', f'漏报 {baseline["fn"]} × {c_fn}'),
            size=13, color=GREY, o=0)

    sc.text('cost-lbl-r', rcx, 164,
            bi(f'Error cost: {cost_mod} ✓', f'错误成本：{cost_mod} ✓'),
            size=13, color=TEAL, weight=700, o=0)
    sc.rect('cost-bg-r', bx_r, 172, bw, 16, fill='#22304a', rx=4, o=0)
    sc.rect('cost-fg-r', bx_r, 172, 1, 16, fill=TEAL, rx=4, o=0)
    sc.text('sub-r', rcx, 208,
            bi(f'{model["fn"]} missed + {model["fp"]} false', f'漏报 {model["fn"]} + 误报 {model["fp"]}'),
            size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 240, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 240 + 17 + 5,
            bi('Judge by real error cost, not accuracy alone',
               '按真实错误代价评判，别只看准确率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 100 checks with 5 real failures on both sides
    s1 = {'card-l': {'o': 1}, 'card-r': {'o': 1}, 'hdr-l': {'o': 1}, 'hdr-r': {'o': 1}}
    for side in ('l', 'r'):
        for i in range(n_fail):
            s1[f'f-{side}-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Made-up example: {n_total} equipment checks, {n_fail} real failures (yellow dots). Compare two rules on the same checks.',
                 f'虚构例子：{n_total} 次设备检查，{n_fail} 次真实故障（黄点）。比较两种做法。'), s1)

    # Step 2: Never alert misses all 5 failures, yet gets 95% accuracy
    s2 = {
        'acc-lbl-l': {'o': 1, 'fill': YELLOW},
        'acc-bg-l': {'o': 1},
        'acc-fg-l': {'o': 1, 'width': bw * baseline['accuracy'], 'fill': YELLOW},
    }
    for i in range(n_fail):
        s2[f'f-l-{i}'] = {'fill': RED}
        s2[f'm-l-{i}'] = {'o': 1}
        s2[f'f-r-{i}'] = {'fill': DIM}
    sc.change(bi(f'Never alerting misses all {baseline["fn"]} failures, yet still scores {acc_base_pct}% accuracy because {n_norm} checks are normal.',
                 f'从不报警漏掉全部 {baseline["fn"]} 次故障，只因 {n_norm} 次本来正常，准确率仍有 {acc_base_pct}%。'), s2)

    # Step 3: Warning model catches 4 failures with 10 false alerts -> 89% accuracy
    s3 = {
        'acc-lbl-l': {'fill': GREY},
        'acc-fg-l': {'fill': BLUE},
        'acc-lbl-r': {'o': 1, 'fill': YELLOW},
        'acc-bg-r': {'o': 1},
        'acc-fg-r': {'o': 1, 'width': bw * model['accuracy'], 'fill': YELLOW},
    }
    for i in range(n_fail):
        s3[f'f-r-{i}'] = {'fill': TEAL if i < model['tp'] else RED}
        s3[f'm-r-{i}'] = {'o': 1}
    sc.change(bi(f'A warning model catches {model["tp"]} failures with {model["fp"]} false alerts, dropping accuracy to {acc_mod_pct}%.',
                 f'预警模型抓住 {model["tp"]} 次故障，另有 {model["fp"]} 次误报，准确率降到 {acc_mod_pct}%。'), s3)

    # Step 4: Compare real error costs (500 vs 120)
    s4 = {
        'acc-lbl-r': {'fill': GREY},
        'acc-fg-r': {'fill': BLUE},
        'cost-lbl-l': {'o': 1, 'fill': YELLOW},
        'cost-bg-l': {'o': 1},
        'cost-fg-l': {'o': 1, 'width': bw, 'fill': YELLOW},
        'sub-l': {'o': 1},
        'cost-lbl-r': {'o': 1, 'fill': YELLOW},
        'cost-bg-r': {'o': 1},
        'cost-fg-r': {'o': 1, 'width': bw * (cost_mod / cost_base), 'fill': YELLOW},
        'sub-r': {'o': 1},
    }
    sc.change(bi(f'At cost {c_fn} per missed failure and {c_fp} per false alert, never alerting costs {cost_base} while the model costs {cost_mod}.',
                 f'若漏报损失 {c_fn}、误报损失 {c_fp}，从不报警成本为 {cost_base}，预警模型仅为 {cost_mod}。'), s4)

    # Step 5: Takeaway
    sc.change(bi('A flattering accuracy score can hide a useless model. Start from real error costs and compare against a baseline.',
                 '漂亮的准确率可能掩盖无用的模型。评测应从真实错误代价出发并与基线对比。'), {
        'cost-lbl-l': {'fill': RED},
        'cost-fg-l': {'fill': RED},
        'cost-lbl-r': {'fill': TEAL},
        'cost-fg-r': {'fill': TEAL},
        'bar': {'o': 1},
        'bt': {'o': 1},
    })
    return sc


for name, fn in [('accuracy-vs-error-cost', scene_accuracy_vs_error_cost)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
