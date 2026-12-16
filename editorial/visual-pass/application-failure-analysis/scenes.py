import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('application-failure-analysis')
results = ns['results']
N_ITEMS = ns['N_ITEMS']                                 # 40
ROUNDS = ns['ROUNDS']                                   # 20

sh_naive, seen_naive = results['naive']
sh_corr, seen_corr = results['corrected']
sh_exp, seen_exp = results['explore']

xs = list(range(ROUNDS + 1))
y_naive = [float(v) * 100.0 for v in sh_naive]
y_corr = [float(v) * 100.0 for v in sh_corr]
y_exp = [float(v) * 100.0 for v in sh_exp]

n0, n20 = y_naive[0], y_naive[-1]                       # 96.7, 72.8
c0, c20 = y_corr[0], y_corr[-1]                         # 96.6, 87.0
e0, e20 = y_exp[0], y_exp[-1]                           # 92.4, 92.4

sn = float(seen_naive)                                  # 8.0
sc_n = float(seen_corr)                                 # 15.2
se_n = float(seen_exp)                                  # 19.6

OUT = R / 'public' / 'anim' / 'application-failure-analysis'
dims = {}


def scene_recommender_feedback_loop():
    sc = Scene(bi('How feedback loops degrade a live model',
                  '反馈回路如何让已部署模型悄悄退化'), h=302)

    ax = Axes(sc, 'ax', x=50, y=20, w=274, h=122,
              xlim=(0, 20), ylim=(70, 100),
              xticks=[0, 10, 20], yticks=[70, 85, 100],
              xlabel=bi('retraining round', '重新训练轮次'),
              ylabel=bi('share of best clicks (%)', '可得点击占比 (%)'),
              shown=False)

    sc.polyline('c-naive', ax.pts(xs, y_naive), color=RED, sw=2.4, o=0)
    sc.polyline('c-corr', ax.pts(xs, y_corr), color=BLUE, sw=2.3, o=0)
    sc.polyline('c-exp', ax.pts(xs, y_exp), color=TEAL, sw=2.4, o=0)

    sc.circle('d-start', ax.X(0), ax.Y(n0), 4.8, fill=YELLOW, o=0)

    # Right-margin end labels (x = 330 > 324 plot right edge, well separated vertically)
    sc.text('end-exp', 330, ax.Y(e20) + 4, f'✓ {e20:.1f}%',
            size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('end-corr', 330, ax.Y(c20) + 4, f'{c20:.1f}%',
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('end-naive', 330, ax.Y(n20) + 4, f'✗ {n20:.1f}%',
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Bottom meter: how many of the 40 items ever enter the top 8
    bx, bw = 178, 146
    sc.text('it-lbl', 18, 214, bi('Items ever in top 8', '曾进入前 8 的商品'),
            size=13, color=GREY, anchor='start', o=0)
    sc.rect('it-tr', bx, 201, bw, 16, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    sc.rect('it-bar', bx, 201, bw * sn / N_ITEMS, 16, fill=RED, rx=4, o=0)
    sc.text('it-val', bx + bw + 8, 214, f'{sn:.1f}/{N_ITEMS}',
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 248, 368, 34, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 17 + 5,
            bi('Models fail silently when they taint own data',
               '当模型污染自身未来的训练数据时，退化会悄无声息'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Round 0 starts at 96.7% after a fair pilot
    s1 = ax.show(1)
    s1.update({'d-start': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'After an even pilot across all {N_ITEMS} items, the recommender starts at {n0:.1f}% of achievable clicks.',
                 f'对全部 {N_ITEMS} 件商品做完均衡试点后，推荐系统起步拿到 {n0:.1f}% 的可得点击。'), s1)

    # Step 2: Naive retraining locks onto 8.0 items and decays to 72.8%
    sc.change(bi(f'Scoring unshown items as zero freezes the first {sn:.1f} items; as tastes drift, clicks decay to {n20:.1f}%.',
                 f'把未展示商品计为零分会锁死最初那 {sn:.1f} 件商品；随用户兴趣漂移，点击占比跌至 {n20:.1f}%。'), {
        'd-start': {'fill': GREY},
        'c-naive': {'o': 1, 'stroke': YELLOW},
        'end-naive': {'o': 1, 'fill': YELLOW},
        'it-lbl': {'o': 1}, 'it-tr': {'o': 1},
        'it-bar': {'o': 1, 'fill': YELLOW},
        'it-val': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Exposure-corrected rule visits 15.2 items, still decays to 87.0%
    sc.change(bi(f'Dividing clicks by actual views visits {sc_n:.1f} items, yet unshown items stay stale and performance slides to {c20:.1f}%.',
                 f'改按实际曝光算点击率能轮换 {sc_n:.1f} 件商品，但掉出前排的商品不再更新，得分仍滑落至 {c20:.1f}%。'), {
        'c-naive': {'stroke': RED}, 'end-naive': {'fill': RED},
        'c-corr': {'o': 1, 'stroke': YELLOW},
        'end-corr': {'o': 1, 'fill': YELLOW},
        'it-bar': {'width': bw * sc_n / N_ITEMS, 'fill': YELLOW},
        'it-val': {'text': f'{sc_n:.1f}/{N_ITEMS}', 'fill': YELLOW},
    })

    # Step 4: 10% random exploration starts at 92.4% and holds 92.4% at round 20 (19.6 items)
    sc.change(bi(f'Showing random items in 10% of visits starts a little lower, but keeps the data fresh and stays at {e20:.1f}%.',
                 f'拿出 10% 的访问随机展示商品，起步略低，但数据保持新鲜，一直稳在 {e20:.1f}%。'), {
        'c-corr': {'stroke': BLUE}, 'end-corr': {'fill': BLUE},
        'c-exp': {'o': 1, 'stroke': YELLOW},
        'end-exp': {'o': 1, 'fill': YELLOW},
        'it-bar': {'width': bw * se_n / N_ITEMS, 'fill': YELLOW},
        'it-val': {'text': f'{se_n:.1f}/{N_ITEMS}', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Nothing crashed in code, yet retraining made the system worse; failure analysis checks data loops, drift and multiple symptoms.',
                 '代码一行未崩，重训却让系统越学越差；失败分析必须追查数据回路、漂移和多重症状。'), {
        'c-exp': {'stroke': TEAL}, 'end-exp': {'fill': TEAL},
        'it-bar': {'fill': TEAL}, 'it-val': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['recommender-feedback-loop'] = scene_recommender_feedback_loop().write(OUT, 'recommender-feedback-loop')
print(json.dumps(dims))
