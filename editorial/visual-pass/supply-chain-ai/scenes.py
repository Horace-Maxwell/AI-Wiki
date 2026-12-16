import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('supply-chain-ai')
d_const = float(ns['d'])
rho_val = float(ns['rho'])
z = ns['z']
wh = ns['wh']
fa = ns['fa']
wh_s = ns['wh_s']
fa_s = ns['fa_s']
base = float(ns['base'])

OUT = R / 'public' / 'anim' / 'supply-chain-ai'


def scene_bullwhip_and_shared_demand():
    mean_dem = int(round(d_const / (1.0 - rho_val)))   # 100
    r_cust = 1.00
    r_ret = float(z.var() / base)                      # 1.76
    r_wh = float(wh.var() / base)                      # 4.58
    r_fa = float(fa.var() / base)                      # 12.39
    r_wh_s = float(wh_s.var() / base)                  # 2.12
    r_fa_s = float(fa_s.var() / base)                  # 3.23

    sc = Scene(bi('Why small sales ripples become big orders',
                  '为什么平稳销量会在上游变成剧烈订单'), h=256)

    cxs = [68.0, 156.0, 244.0, 332.0]
    bw = 46.0
    y_base = 196.0
    max_r = 13.5
    max_h = 136.0

    def H(r):
        return max(3.0, float(r) / max_r * max_h)

    # Subtle reference baseline + ghost bars (drawn before live bars and before all texts)
    sc.rect('gh-wh', cxs[2] - bw / 2, y_base - H(r_wh), bw, H(r_wh),
            fill='none', stroke=RED, rx=3, o=0)
    sc.rect('gh-fa', cxs[3] - bw / 2, y_base - H(r_fa), bw, H(r_fa),
            fill='none', stroke=RED, rx=3, o=0)

    init_rs = [r_cust, r_ret, r_wh, r_fa]
    init_cols = [BLUE, PURPLE, RED, RED]
    for i, (cx, r0, col) in enumerate(zip(cxs, init_rs, init_cols)):
        bh = H(r0)
        sc.rect(f'bar-{i}', cx - bw / 2, y_base - bh, bw, bh, fill=col, rx=3, o=0)

    sc.line('base-ln', 32, y_base, 368, y_base, color=GREY, sw=1.4, o=0)

    # All text elements declared after all rect elements
    sc.text('badge', 200, 24,
            bi('how much orders swing, compared with sales',
               '订单的波动幅度（和顾客销量相比）'),
            size=13, color=WHITE, weight=700, o=0)

    stage_names = [
        bi('customer', '顾客'),
        bi('retailer', '零售商'),
        bi('wholesaler', '批发商'),
        bi('factory', '工厂'),
    ]
    for i, (cx, nm, r0) in enumerate(zip(cxs, stage_names, init_rs)):
        sc.text(f'st-{i}', cx, 215, nm, size=13, color=GREY, weight=600, o=0)
        sc.text(f'vl-{i}', cx, y_base - H(r0) - 8, f'{r0:.2f}×',
                size=13, color=WHITE, weight=700, o=0)

    sc.text('flow-lbl', 200, 242,
            bi('orders travel upstream →', '订单逐级向上游传递 →'),
            size=13, color=GREY, o=0)

    # Step 1: Steady customer demand (variance baseline 1.00x)
    s1 = {
        'base-ln': {'o': 1}, 'flow-lbl': {'o': 1},
        'badge': {'o': 1, 'fill': YELLOW},
        'bar-0': {'o': 1, 'fill': YELLOW},
        'vl-0': {'o': 1, 'fill': YELLOW},
    }
    for i in range(4):
        s1[f'st-{i}'] = {'o': 1}
    sc.change(bi(f'In this synthetic chain, customers buy about {mean_dem} units each period, steadily. Call how much that swings {r_cust:.2f}.',
                 f'在这条合成供应链里，顾客每期稳定买约 {mean_dem} 件。把这个波动幅度记作 {r_cust:.2f}。'), s1)

    # Step 2: Retailer tops up target stock as well as replacing sales -> 1.76x
    sc.change(bi(f'After a busy period the retailer orders extra to rebuild stock, so its orders swing {r_ret:.2f} times as much as sales.',
                 f'忙过一阵后，零售商会多订货补库存，所以它的订单波动是销量的 {r_ret:.2f} 倍。'), {
        'badge': {'fill': WHITE},
        'bar-0': {'fill': BLUE}, 'vl-0': {'fill': BLUE},
        'bar-1': {'o': 1, 'fill': YELLOW},
        'vl-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Double forecasting upstream compounds variance -> 4.58x and 12.39x
    sc.change(bi(f'Each stage upstream guesses from the orders it receives, so swings grow: {r_wh:.2f} times at the wholesaler, {r_fa:.2f} at the factory.',
                 f'上游每一级根据收到的订单来猜需求，波动就越滚越大：批发商 {r_wh:.2f} 倍，工厂 {r_fa:.2f} 倍。'), {
        'bar-1': {'fill': PURPLE}, 'vl-1': {'fill': PURPLE},
        'bar-2': {'o': 1, 'fill': YELLOW}, 'vl-2': {'o': 1, 'fill': YELLOW},
        'bar-3': {'o': 1, 'fill': YELLOW}, 'vl-3': {'o': 1, 'fill': YELLOW},
        'badge': {'fill': YELLOW,
                  'text': bi(f'✗ forecasting orders: factory swing hits {r_fa:.2f}×',
                             f'✗ 只看下游订单预测：工厂波动高达 {r_fa:.2f}×')},
    })

    # Step 4: Share customer demand data -> wholesaler drops to 2.12x, factory drops to 3.23x
    sc.change(bi(f'If every stage uses the shared customer sales instead, the swings shrink to {r_wh_s:.2f} and {r_fa_s:.2f}.',
                 f'如果每一级改用共享的顾客销量来猜，波动就缩小到 {r_wh_s:.2f} 和 {r_fa_s:.2f}。'), {
        'gh-wh': {'o': 0.55}, 'gh-fa': {'o': 0.55},
        'bar-2': {'y': y_base - H(r_wh_s), 'height': H(r_wh_s), 'fill': YELLOW},
        'vl-2': {'y': y_base - H(r_wh_s) - 8, 'fill': YELLOW, 'text': f'{r_wh_s:.2f}×'},
        'bar-3': {'y': y_base - H(r_fa_s), 'height': H(r_fa_s), 'fill': YELLOW},
        'vl-3': {'y': y_base - H(r_fa_s) - 8, 'fill': YELLOW, 'text': f'{r_fa_s:.2f}×'},
        'badge': {'fill': YELLOW,
                  'text': bi(f'✓ shared customer sales: factory {r_fa:.2f}× → {r_fa_s:.2f}×',
                             f'✓ 共享终端顾客销量：工厂 {r_fa:.2f}× → {r_fa_s:.2f}×')},
    })

    # Step 5: Settle takeaway
    sc.change(bi('In this synthetic chain, sensible restocking stretches small sales ripples into big upstream swings; sharing sales data calms them.',
                 '在这条合成供应链里，合理的补货会把销量的小起伏拉成上游的大波动；共享销量数据能让它平静下来。'), {
        'bar-2': {'fill': TEAL}, 'vl-2': {'fill': TEAL},
        'bar-3': {'fill': TEAL}, 'vl-3': {'fill': TEAL},
        'badge': {'fill': TEAL},
    })

    return sc


dims = {'bullwhip-and-shared-demand': scene_bullwhip_and_shared_demand().write(OUT, 'bullwhip-and-shared-demand')}
print(json.dumps(dims))
