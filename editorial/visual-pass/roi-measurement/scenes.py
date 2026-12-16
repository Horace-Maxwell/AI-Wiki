import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('roi-measurement')
before = float(ns['before'])
after = float(ns['after'])
ba_pct = (after / before - 1.0) * 100.0                 # 21.2
trend_pct = (float(ns['trend'][ns['launch']]) - 1.0) * 100.0  # 15.4
lift_pct = float(ns['lift_hat']) * 100.0                # 4.8
lo_pct = float(ns['lo']) * 100.0                        # 3.8
hi_pct = float(ns['hi']) * 100.0                        # 5.9

gain = float(ns['gain'])                                # 348627
c_vis = float(ns['costs_visible'])                      # 156000
c_hid = float(ns['costs_hidden'])                       # 192000
c_tot = c_vis + c_hid                                   # 348000
tickets = float(ns['tickets'])
scale = float(ns['scale'])

net_vis = gain - c_vis                                  # 192627
lo_vis = float(ns['lo']) * tickets * scale - c_vis      # 116658
hi_vis = float(ns['hi']) * tickets * scale - c_vis      # 269369

net_all = gain - c_tot                                  # 627
lo_all = float(ns['lo']) * tickets * scale - c_tot      # -75342
hi_all = float(ns['hi']) * tickets * scale - c_tot      # 77369

net_vis_k = round(net_vis / 1000)                       # 193
net_all_r = round(net_all)                              # 627
lo_all_k = round(abs(lo_all) / 1000)                    # 75
hi_all_k = round(hi_all / 1000)                         # 77

OUT = R / 'public' / 'anim' / 'roi-measurement'
dims = {}


def scene_counterfactual_and_net_roi():
    sc = Scene(bi('From before/after lift to true net AI value',
                  '从前后对比涨幅到真实的 AI 净价值'), h=300)

    bx, bw = 152, 162

    # Top panel: Measured output lift (%): Before/After (+21.2%) vs Randomized rollout (+4.8%)
    sc.text('h1', 18, 22, bi('Measured output gain', '测得的产出涨幅'),
            size=13, color=GREY, anchor='start', weight=700, o=0)

    w_ba = bw * (ba_pct / 25.0)
    sc.text('ba-lbl', 18, 49, bi('Before / after', '简单前后对比'),
            size=13, color=WHITE, anchor='start', o=0)
    sc.rect('ba-bar', bx, 36, w_ba, 16, fill=RED, rx=3, o=0)
    sc.text('ba-val', bx + w_ba + 7, 49, f'+{ba_pct:.1f}%',
            size=13, color=RED, anchor='start', weight=700, o=0)

    w_rnd = bw * (lift_pct / 25.0)
    sc.text('rn-lbl', 18, 79, bi('Vs control group', '同期对照实验'),
            size=13, color=WHITE, anchor='start', o=0)
    sc.rect('rn-bar', bx, 66, w_rnd, 16, fill=TEAL, rx=3, o=0)
    sc.text('rn-val', bx + w_rnd + 7, 79, f'✓ +{lift_pct:.1f}%',
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Bottom panel: Net yearly value with 95% interval (USD -100k to +300k)
    sc.text('h2', 18, 122, bi('Yearly net value (95% range, USD)', '年度净价值及 95% 区间 (USD)'),
            size=13, color=GREY, anchor='start', weight=700, o=0)

    gx, gw, vmin, vmax = 152, 214, -100000.0, 300000.0

    def X(v):
        return gx + (v - vmin) / (vmax - vmin) * gw

    sc.line('z-ln', X(0.0), 134, X(0.0), 210, color=GREY, width=1.5, dash='3 2', o=0)
    sc.text('z-lbl', X(0.0), 227, '0', size=13, color=GREY, weight=700, o=0)

    sc.text('v1-lbl', 18, 158, bi('Visible costs', '只算显性成本'),
            size=13, color=WHITE, anchor='start', o=0)
    sc.rect('v1-bar', X(lo_vis), 147, X(hi_vis) - X(lo_vis), 13, fill=TEAL, rx=3, o=0)
    sc.circle('v1-dot', X(net_vis), 153.5, 4.5, fill=WHITE, o=0)

    sc.text('v2-lbl', 18, 194, bi('+ Review time', '加上人工核查'),
            size=13, color=WHITE, anchor='start', o=0)
    sc.rect('v2-bar', X(lo_all), 183, X(hi_all) - X(lo_all), 13, fill=RED, rx=3, o=0)
    sc.circle('v2-dot', X(net_all), 189.5, 4.5, fill=WHITE, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 246, 368, 34, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 17 + 5,
            bi('Compare with a control and count review time',
               '用同期对照剥离趋势，并把人工核查时间计入成本'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Naive before/after reports +21.2% (inflated by +15.4% background trend)
    sc.step(bi(f'In a made-up support team, tickets handled rose {ba_pct:.1f}% after launch. But workload alone was already rising {trend_pct:.1f}%.',
               f'在一个虚构的客服团队里，上线后处理的工单涨了 {ba_pct:.1f}%。但光是工作量本身就已经在涨 {trend_pct:.1f}%。'),
            h1={'o': 1}, ba__lbl={'o': 1, 'fill': YELLOW},
            ba__bar={'o': 1, 'fill': YELLOW}, ba__val={'o': 1, 'fill': YELLOW})

    # Step 2: Randomized control rollout isolates +4.8% lift
    sc.step(bi(f'Give the tool to a random half first and compare each person with their own start: the lift is {lift_pct:.1f}%.',
               f'先让随机的一半人用上工具，再拿每个人和自己之前比：提升是 {lift_pct:.1f}%。'),
            ba__lbl={'fill': WHITE}, ba__bar={'fill': RED}, ba__val={'fill': RED},
            rn__lbl={'o': 1, 'fill': YELLOW}, rn__bar={'o': 1, 'fill': YELLOW},
            rn__val={'o': 1, 'fill': YELLOW})

    # Step 3: Visible costs (licences + setup) give +192,627 USD net value
    sc.step(bi(f'With invented prices, taking off licences and setup leaves {net_vis:,.0f} USD a year, and the whole likely range is above 0.',
               f'用虚构的价格，扣掉许可费和配置费后，每年剩 {net_vis:,.0f} 美元，整个可能范围都在 0 以上。'),
            rn__lbl={'fill': WHITE}, rn__bar={'fill': TEAL}, rn__val={'fill': TEAL},
            h2={'o': 1}, z__ln={'o': 1}, z__lbl={'o': 1},
            v1__lbl={'o': 1, 'fill': YELLOW}, v1__bar={'o': 1, 'fill': YELLOW},
            v1__dot={'o': 1})

    # Step 4: Adding 15 min/week review time shifts interval across 0 (-75,342 to +77,369 USD)
    sc.step(bi(f'Now count 15 minutes a week of staff checking AI suggestions: only {net_all_r} USD is left, and the range runs from -{lo_all_k}k to +{hi_all_k}k.',
               f'再算上每人每周 15 分钟核查 AI 的工作：只剩 {net_all_r} 美元，可能范围从 -{lo_all_k}k 到 +{hi_all_k}k。'),
            v1__lbl={'fill': WHITE}, v1__bar={'fill': TEAL},
            v2__lbl={'o': 1, 'fill': YELLOW}, v2__bar={'o': 1, 'fill': YELLOW},
            v2__dot={'o': 1})

    # Step 5: Takeaway
    sc.step(bi('In this made-up team, the before/after jump overstated the lift, and counting review time turned a clear gain into near break-even.',
               '在这个虚构的团队里，前后对比夸大了提升，算上核查时间后，明显的盈利变成了接近不赚不亏。'),
            v2__lbl={'fill': WHITE}, v2__bar={'fill': RED},
            bar={'o': 1}, bt={'o': 1})

    return sc


dims['counterfactual-and-net-roi'] = scene_counterfactual_and_net_roi().write(OUT, 'counterfactual-and-net-roi')
print(json.dumps(dims))
