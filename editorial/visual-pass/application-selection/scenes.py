import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('application-selection')
tp = ns['tp']
C_REV = float(ns['C_REV'])
C_MISS = float(ns['C_MISS'])
C_RUN = float(ns['C_RUN'])
K_BUD = int(ns['K'])
N_WEEK = int(ns['N_WEEK'])

OUT = R / 'public' / 'anim' / 'application-selection'


def scene_decision_value_and_labels():
    k_bud = K_BUD
    n_wk = N_WEEK
    c_miss = int(round(C_MISS))
    c_run = int(round(C_RUN))

    tp_rule = float(tp['amount rule'].mean())            # 6.62
    tp_loop = float(tp['model (loop labels)'].mean())    # 7.68
    tp_aud = float(tp['model (audit labels)'].mean())    # 19.84

    val_rule = C_MISS * tp_rule - C_REV * k_bud                  # -28
    val_loop = C_MISS * tp_loop - C_REV * k_bud - C_RUN          # -892
    val_aud = C_MISS * tp_aud - C_REV * k_bud - C_RUN            # +6404
    breakeven = C_RUN / (tp_aud - tp_rule)                       # 113

    sc = Scene(bi('When does a model beat a simple rule?',
                  '什么时候模型才胜过一条简单规则？'), h=252)

    # Horizontal net-value axis from -2000 to +7200, with zero line clearly marked
    vmin, vmax = -2200.0, 7400.0
    bx0, bx1 = 160.0, 338.0

    def Xv(v):
        return bx0 + (float(v) - vmin) / (vmax - vmin) * (bx1 - bx0)

    x_zero = Xv(0.0)

    sc.text('hdr', 224, 26,
            bi(f'weekly net gain ({k_bud} of {n_wk} invoices checked)',
               f'每周净收益（{n_wk} 张发票中核查 {k_bud} 张）'),
            size=13, color=GREY, weight=600, o=0)

    sc.line('z-ln', x_zero, 44, x_zero, 206, color=GREY, sw=1.5, dash='3 3', o=0)
    sc.text('z-lbl', x_zero, 224, '0', size=13, color=GREY, o=0)

    rows = [
        ('rule', bi('amount rule', '大额优先规则'), val_rule, BLUE, f'{val_rule:+.0f}'),
        ('loop', bi('biased-label model', '有偏标签模型'), val_loop, RED, f'✗ {val_loop:+.0f}'),
        ('aud', bi('random-audit model', '随机抽查模型'), val_aud, TEAL, f'✓ +{val_aud:.0f}'),
    ]
    ys = [64.0, 118.0, 172.0]
    bh = 26.0

    for (key, lbl, val, col, vtxt), ry in zip(rows, ys):
        sc.text(f'rl-{key}', bx0 - 10, ry + 17, lbl, size=13, color=WHITE, weight=600, anchor='end', o=0)
        x_end = Xv(val)
        rx = min(x_zero, x_end)
        rw = max(3.0, abs(x_end - x_zero))
        sc.rect(f'rb-{key}', rx, ry, rw, bh, fill=col, rx=4, o=0)
        tx = x_end + 7 if val >= 0 else x_zero + 7
        sc.text(f'rv-{key}', tx, ry + 18, vtxt, size=13, color=col, weight=700, anchor='start', o=0)

    sc.text('note-be', 200, 244,
            bi(f'break-even miss cost: > {breakeven:.0f} (here {c_miss})',
               f'模型回本门槛：单次漏检代价 > {breakeven:.0f}（此处为 {c_miss}）'),
            size=13, color=GREY, weight=600, o=0)

    # Step 1: Simple amount rule baseline
    sc.change(bi(f'In this made-up example, checking the {k_bud} largest of {n_wk} weekly invoices catches {tp_rule:.1f} errors and nets {val_rule:.0f}.',
                 f'在这个虚构例子中，每周核查金额最大的 {k_bud} 张发票能抓到 {tp_rule:.1f} 个错，净收益 {val_rule:.0f}。'), {
        'hdr': {'o': 1}, 'z-ln': {'o': 1}, 'z-lbl': {'o': 1},
        'rl-rule': {'o': 1, 'fill': YELLOW},
        'rb-rule': {'o': 0.9, 'fill': YELLOW},
        'rv-rule': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Model trained on old-rule labels copies blind spot and losesrunning cost
    sc.change(bi(f'Training a model only on invoices the old rule checked catches {tp_loop:.1f} errors; after {c_run} running cost, it nets {val_loop:.0f}.',
                 f'只用旧规则查过的发票训练模型，每周仅抓 {tp_loop:.1f} 个错；扣去 {c_run} 运行费后净亏 {abs(val_loop):.0f}。'), {
        'rl-rule': {'fill': WHITE}, 'rb-rule': {'fill': BLUE}, 'rv-rule': {'fill': BLUE},
        'rl-loop': {'o': 1, 'fill': YELLOW},
        'rb-loop': {'o': 0.9, 'fill': YELLOW},
        'rv-loop': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Model trained on a random audit sample jumps ahead
    sc.change(bi(f'Training on a random audit sample catches {tp_aud:.1f} errors a week, netting +{val_aud:.0f} after all review and model costs.',
                 f'改用随机抽查标签训练后，每周抓到 {tp_aud:.1f} 个错，扣除全部成本后净赚 +{val_aud:.0f}。'), {
        'rl-loop': {'fill': WHITE}, 'rb-loop': {'fill': RED}, 'rv-loop': {'fill': RED},
        'rl-aud': {'o': 1, 'fill': YELLOW},
        'rb-aud': {'o': 0.9, 'fill': YELLOW},
        'rv-aud': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Show break-even cost threshold
    sc.change(bi(f'Even that model pays off only when each missed error costs above {breakeven:.0f} (here {c_miss}); cheaper errors favour no model.',
                 f'即便如此，只有单次漏检损失高于 {breakeven:.0f}（此处为 {c_miss}）模型才回本；损失更低时不值得建。'), {
        'rl-aud': {'fill': WHITE}, 'rb-aud': {'fill': TEAL}, 'rv-aud': {'fill': TEAL},
        'note-be': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Build a model only when unbiased data lets it change enough decisions to beat a simple rule after running costs.',
                 '只有当无偏标签让模型改变足够多决策、扣掉运行成本仍胜过简单规则时，才值得建模。'), {
        'note-be': {'fill': WHITE},
    })

    return sc


dims = {'decision-value-and-labels': scene_decision_value_and_labels().write(OUT, 'decision-value-and-labels')}
print(json.dumps(dims))
