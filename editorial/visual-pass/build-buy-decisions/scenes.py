import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('build-buy-decisions')
OPTIONS = ns['OPTIONS']
monthly = ns['monthly']
break_even = ns['break_even']

be_ft_run = break_even('fine-tuned', False) / 1000.0    # 8.251 (M/month)
be_ft_err = break_even('fine-tuned', True) / 1000.0     # 4.143 (M/month)

v_mid = 5000                                            # 5M requests/month
c_api_5m = monthly('api', v_mid, True) / 1000.0         # 31.5k
c_ft_5m = monthly('fine-tuned', v_mid, True) / 1000.0   # 28.5k
save_5m = monthly('api', v_mid, True) - monthly('fine-tuned', v_mid, True)  # 3000
extra_setup = OPTIONS['fine-tuned']['setup'] - OPTIONS['api']['setup']      # 80000
payback_mo = extra_setup / save_5m                      # 26.7

# Sample 51 points from 0 to 10M requests/month (use V>=1k so server count starts at 1)
vs_m = [0.2 * i for i in range(51)]
vs_k = [max(1, int(round(v * 1000))) for v in vs_m]

run_api = [monthly('api', vk, False) / 1000.0 for vk in vs_k]
run_sh = [monthly('self-host', vk, False) / 1000.0 for vk in vs_k]
run_ft = [monthly('fine-tuned', vk, False) / 1000.0 for vk in vs_k]

tot_api = [monthly('api', vk, True) / 1000.0 for vk in vs_k]
tot_sh = [monthly('self-host', vk, True) / 1000.0 for vk in vs_k]
tot_ft = [monthly('fine-tuned', vk, True) / 1000.0 for vk in vs_k]

y_be_run = monthly('api', int(round(be_ft_run * 1000)), False) / 1000.0
y_be_err = monthly('api', int(round(be_ft_err * 1000)), True) / 1000.0

drop_pct = float(ns['drop']) * 100.0                    # 28.0

OUT = R / 'public' / 'anim' / 'build-buy-decisions'
dims = {}


def scene_tco_and_error_costs():
    sc = Scene(bi('Why error costs reshape build versus buy',
                  '错误成本如何改写自建与采购的账单'), h=302)

    ax = Axes(sc, 'ax', x=52, y=20, w=318, h=120,
              xlim=(0, 10), ylim=(0, 82),
              xticks=[0, 5, 10], yticks=[0, 40, 80],
              xlabel=bi('monthly requests (millions)', '每月请求量（百万次）'),
              ylabel=bi('monthly cost (thousands)', '月成本（千）'),
              shown=False)

    sc.polyline('c-api', ax.pts(vs_m, run_api), color=BLUE, sw=2.3, o=0)
    sc.polyline('c-sh', ax.pts(vs_m, run_sh), color=RED, sw=2.1, o=0)
    sc.polyline('c-ft', ax.pts(vs_m, run_ft), color=TEAL, sw=2.4, o=0)

    sc.circle('be-dot', ax.X(be_ft_run), ax.Y(y_be_run), 5.2, fill=YELLOW, o=0)
    sc.line('v5-gap', ax.X(5.0), ax.Y(c_ft_5m), ax.X(5.0), ax.Y(c_api_5m),
            color=YELLOW, width=2.8, o=0)

    # Clean legend row below x-axis label (y = 200, zero line intersection)
    sc.text('lg-api', 24, 200, bi('— Buy API', '— 采购 API'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('lg-sh', 142, 200, bi('— Self-host', '— 自托管'),
            size=13, color=RED, anchor='start', weight=700, o=0)
    sc.text('lg-ft', 262, 200, bi('— Fine-tuned', '— 微调托管'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    sc.text('note', 200, 228,
            bi(f'Break-even: {be_ft_run:.2f}M requests/month',
               f'盈亏平衡点：每月 {be_ft_run:.2f} 百万次请求'),
            size=13, color=YELLOW, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 248, 368, 34, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 17 + 5,
            bi('Price errors, payback, own data and drift',
               '算清错误成本与回本期，用自有数据评测并持续监控'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Running costs alone (API cheapest up to 8.25M requests/month)
    s1 = ax.show(1)
    s1.update({
        'c-api': {'o': 1, 'stroke': YELLOW},
        'c-sh': {'o': 1}, 'c-ft': {'o': 1},
        'be-dot': {'o': 1, 'fill': YELLOW},
        'lg-api': {'o': 1, 'fill': YELLOW},
        'lg-sh': {'o': 1}, 'lg-ft': {'o': 1},
        'note': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With invented running costs alone, the pay-per-use API is cheapest below {be_ft_run:.2f} million requests a month.',
                 f'在虚构价格下若只算运行费，按次计费的 API 在每月 {be_ft_run:.2f} 百万次请求以内最便宜。'), s1)

    # Step 2: Morph curves upward to include downstream error costs -> fine-tuned wins above 4.14M, self-host never wins
    sc.change(bi(f'Adding error costs lifts every curve: self-hosting (11% errors) never beats the API, while fine-tuning (5%) wins above {be_ft_err:.2f}M.',
                 f'计入下游错误代价后曲线整体上移：自托管（11% 错误）始终贵于 API，微调模型（5%）从 {be_ft_err:.2f} 百万次起胜出。'), {
        'c-api': {'points': pts_str(ax.pts(vs_m, tot_api)), 'stroke': BLUE},
        'c-sh': {'points': pts_str(ax.pts(vs_m, tot_sh)), 'stroke': RED},
        'c-ft': {'points': pts_str(ax.pts(vs_m, tot_ft)), 'stroke': YELLOW},
        'be-dot': {'cx': ax.X(be_ft_err), 'cy': ax.Y(y_be_err), 'fill': YELLOW},
        'lg-api': {'fill': BLUE}, 'lg-ft': {'fill': YELLOW},
        'note': {'text': bi(f'With errors, break-even drops to {be_ft_err:.2f}M/month',
                            f'计入错误后，平衡点提前到 {be_ft_err:.2f} 百万次/月'),
                 'fill': YELLOW},
    })

    # Step 3: At 5M requests/month, monthly saving is 3,000, taking 26.7 months to recover 80,000 extra setup
    sc.change(bi(f'At 5M monthly requests, fine-tuning saves {save_5m:,.0f} a month, taking {payback_mo:.1f} months to pay back {extra_setup:,.0f} extra setup.',
                 f'在每月 5 百万次请求下，微调每月省 {save_5m:,.0f}，需 {payback_mo:.1f} 个月收回多花的 {extra_setup:,.0f} 前期投入。'), {
        'c-ft': {'stroke': TEAL}, 'lg-ft': {'fill': TEAL},
        'be-dot': {'fill': TEAL},
        'v5-gap': {'o': 1, 'stroke': YELLOW},
        'note': {'text': bi(f'At 5M/mo: payback takes {payback_mo:.1f} months',
                            f'每月 5 百万次时：回本期 {payback_mo:.1f} 个月'),
                 'fill': YELLOW},
    })

    # Step 4: Own-data ranking & silent API drift warning
    sc.change(bi(f'Quality and stability shift the bill too: the public winner ranked last in-house, and a format update cut parser accuracy {drop_pct:.0f} points.',
                 f'质量与稳定性同样关键：公开榜首在内部数据上垫底，一次静默格式更新还让严格解析器的准确率掉了 {drop_pct:.0f} 个百分点。'), {
        'v5-gap': {'stroke': TEAL},
        'note': {'text': bi(f'Own-data test + drift check (−{drop_pct:.0f} points parser drop)',
                            f'须用自有数据评测并监控接口漂移（解析准确率 −{drop_pct:.0f} 个百分点）'),
                 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Weigh build, fine-tune and buy over full lifetime cost—including errors and payback—tested on your own traffic and monitored over time.',
                 '权衡自建、微调与采购要看含错误与回本期的全周期成本，并在自有业务流量上测试和持续监控。'), {
        'note': {'o': 0},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['tco-and-error-costs'] = scene_tco_and_error_costs().write(OUT, 'tco-and-error-costs')
print(json.dumps(dims))
