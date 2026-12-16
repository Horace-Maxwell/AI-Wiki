import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('agriculture-ai')
y_all = ns['y_all']
n_obs = len(y_all)
models = ns['models']
splits = ns['splits']
cv_rmse = ns['cv_rmse']

split_keys = ['random 5-fold', 'leave-one-year-out', 'leave-one-region-out']
err_weather = [float(cv_rmse(*models['weather only (linear)'], splits[k])) for k in split_keys]
err_ndvi = [float(cv_rmse(*models['weather + NDVI (linear)'], splits[k])) for k in split_keys]
err_knn = [float(cv_rmse(*models['kNN on weather, NDVI, x, y'], splits[k])) for k in split_keys]

OUT = R / 'public' / 'anim' / 'agriculture-ai'


def scene_yield_validation_splits():
    sc = Scene(bi('Test a farm model the way you deploy',
                  '按真实部署场景来测试农业产量模型'), h=258)

    # Yield RMSE across the 3 validation schemes (lower is better)
    ax = Axes(sc, 'ax', x=52, y=50, w=324, h=138,
              xlim=(0, 3), ylim=(0, 17),
              xticks=[], yticks=[0, 8, 16],
              ylabel=bi('yield error', '产量误差'), shown=False)

    # Legend top
    sc.text('leg-ndvi', 120, 16, bi('● Weather + NDVI ✓', '● 天气+绿度 ✓'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('leg-knn', 256, 16, bi('▲ Neighbor copy ✗', '▲ 邻近照抄 ✗'),
            size=13, color=RED, weight=700, o=0)
    sc.text('leg-w', 360, 16, bi('Weather', '仅天气'),
            size=13, color=GREY, weight=700, o=0)

    xs = [0.5, 1.5, 2.5]
    cats = [
        bi('Random', '随机混排'),
        bi('New year', '留出整年'),
        bi('New region', '留出整区'),
    ]
    base_y = ax.Y(0)
    for i in range(3):
        sc.text(f'cat-{i}', ax.X(xs[i]), base_y + 20, cats[i],
                size=13, color=GREY, weight=700, o=0)

    # Lines and dots
    sc.polyline('ln-knn-1', ax.pts(xs[:2], err_knn[:2]), stroke=RED, width=2.3, o=0)
    sc.polyline('ln-knn-2', ax.pts(xs[1:], err_knn[1:]), stroke=RED, width=2.3, o=0)
    sc.polyline('ln-ndvi-1', ax.pts(xs[:2], err_ndvi[:2]), stroke=TEAL, width=2.4, o=0)
    sc.polyline('ln-ndvi-2', ax.pts(xs[1:], err_ndvi[1:]), stroke=TEAL, width=2.4, o=0)
    sc.polyline('ln-w', ax.pts(xs, err_weather), stroke=GREY, width=2.0, dash='4 3', o=0)

    for i in range(3):
        sc.circle(f'pk-{i}', ax.X(xs[i]), ax.Y(err_knn[i]), 4.5, fill=RED, o=0)
        sc.circle(f'pn-{i}', ax.X(xs[i]), ax.Y(err_ndvi[i]), 4.5, fill=TEAL, o=0)
        sc.circle(f'pw-{i}', ax.X(xs[i]), ax.Y(err_weather[i]), 4.0, fill=GREY, o=0)

    # Value labels positioned clear of dots and segments
    sc.text('vk-0', ax.X(xs[0]), ax.Y(err_knn[0]) + 17, f'{err_knn[0]:.2f}',
            size=13, color=RED, weight=700, o=0)
    sc.text('vn-0', ax.X(xs[0]), ax.Y(err_ndvi[0]) - 10, f'{err_ndvi[0]:.2f}',
            size=13, color=TEAL, weight=700, o=0)

    sc.text('vk-1', ax.X(xs[1]), ax.Y(err_knn[1]) - 10, f'{err_knn[1]:.2f}',
            size=13, color=RED, weight=700, o=0)
    sc.text('vn-1', ax.X(xs[1]), ax.Y(err_ndvi[1]) + 17, f'{err_ndvi[1]:.2f}',
            size=13, color=TEAL, weight=700, o=0)

    sc.text('vk-2', ax.X(xs[2]), ax.Y(err_knn[2]) - 10, f'{err_knn[2]:.2f}',
            size=13, color=RED, weight=700, o=0)
    sc.text('vn-2', ax.X(xs[2]), ax.Y(err_ndvi[2]) + 17, f'{err_ndvi[2]:.2f}',
            size=13, color=TEAL, weight=700, o=0)
    sc.text('vw-2', ax.X(xs[2]) - 10, ax.Y(err_weather[2]) - 8, f'{err_weather[2]:.2f}',
            size=13, color=GREY, anchor='end', weight=700, o=0)

    # Step 1: Random 5-fold split makes neighbor lookup look best (4.11 vs 4.68)
    s1 = ax.show(1)
    s1.update({
        'leg-ndvi': {'o': 1}, 'leg-knn': {'o': 1},
        'cat-0': {'o': 1},
        'pk-0': {'o': 1, 'fill': YELLOW}, 'vk-0': {'o': 1, 'fill': YELLOW},
        'pn-0': {'o': 1}, 'vn-0': {'o': 1},
    })
    sc.change(bi(f'Invented farm data. With rows mixed at random, near-copies sit in training, so copying neighbours scores best ({err_knn[0]:.2f} vs {err_ndvi[0]:.2f}).',
                 f'虚构的农场数据。随机混排时训练集里有近似的副本，照抄邻近记录得分最好（误差 {err_knn[0]:.2f} 对 {err_ndvi[0]:.2f}）。'), s1)

    # Step 2: Leave-one-year-out flips the winner (neighbor 5.75 vs Weather + NDVI 4.76)
    sc.change(bi(f'Hold out a whole year, like forecasting next season: neighbour copy slips to {err_knn[1]:.2f}; weather plus greenness holds at {err_ndvi[1]:.2f}.',
                 f'整年留出来测试，就像预测下一季：邻近照抄的误差升到 {err_knn[1]:.2f}，天气加绿度的模型稳在 {err_ndvi[1]:.2f}。'), {
        'pk-0': {'fill': RED}, 'vk-0': {'fill': RED},
        'cat-1': {'o': 1},
        'ln-knn-1': {'o': 1, 'stroke': YELLOW},
        'ln-ndvi-1': {'o': 1, 'stroke': YELLOW},
        'pk-1': {'o': 1, 'fill': YELLOW}, 'vk-1': {'o': 1, 'fill': YELLOW},
        'pn-1': {'o': 1, 'fill': YELLOW}, 'vn-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Leave-one-region-out doubles neighbor error to 9.42 while Weather + NDVI holds 5.18
    sc.change(bi(f'Hold out a whole region and no neighbours are left to copy: that error more than doubles to {err_knn[2]:.2f}; weather plus greenness: {err_ndvi[2]:.2f}.',
                 f'整个区域留出来测试，就没有邻县可抄：照抄的误差翻了一倍多，到 {err_knn[2]:.2f}；天气加绿度的模型只有 {err_ndvi[2]:.2f}。'), {
        'ln-knn-1': {'stroke': RED}, 'ln-ndvi-1': {'stroke': TEAL},
        'pk-1': {'fill': RED}, 'vk-1': {'fill': RED},
        'pn-1': {'fill': TEAL}, 'vn-1': {'fill': TEAL},
        'cat-2': {'o': 1},
        'ln-knn-2': {'o': 1, 'stroke': YELLOW},
        'ln-ndvi-2': {'o': 1, 'stroke': YELLOW},
        'pk-2': {'o': 1, 'fill': YELLOW}, 'vk-2': {'o': 1, 'fill': YELLOW},
        'pn-2': {'o': 1, 'fill': YELLOW}, 'vn-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Weather alone misses soil (15.43 in unseen regions)
    sc.change(bi(f'In this toy, weather alone misses soil differences between regions (error {err_weather[2]:.2f}). Satellite greenness (NDVI) reads the crop itself.',
                 f'在这个例子里，只看天气看不出各区域的土壤差异（误差 {err_weather[2]:.2f}）。卫星绿度指数（NDVI）直接反映作物本身。'), {
        'ln-knn-2': {'stroke': RED}, 'ln-ndvi-2': {'stroke': TEAL},
        'pk-2': {'fill': RED}, 'vk-2': {'fill': RED},
        'pn-2': {'fill': TEAL}, 'vn-2': {'fill': TEAL},
        'leg-w': {'o': 1, 'fill': YELLOW},
        'ln-w': {'o': 1, 'stroke': YELLOW},
        'pw-0': {'o': 1, 'fill': YELLOW},
        'pw-1': {'o': 1, 'fill': YELLOW},
        'pw-2': {'o': 1, 'fill': YELLOW},
        'vw-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small invented farm test, random splits reward copying nearby counties; holding out years or regions tests what transfers.',
                 '在这个虚构的小农场测试里，随机划分奖励照抄邻县；整年或整区留出，才能检验什么真正能迁移。'), {
        'leg-w': {'fill': GREY},
        'ln-w': {'stroke': GREY},
        'pw-0': {'fill': GREY}, 'pw-1': {'fill': GREY}, 'pw-2': {'fill': GREY},
        'vw-2': {'fill': GREY},
    })

    return sc


dims = {'yield-validation-splits': scene_yield_validation_splits().write(OUT, 'yield-validation-splits')}
print(json.dumps(dims))
