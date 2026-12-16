import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('drug-discovery')
N_SCAFFOLDS = int(ns['N_SCAFFOLDS'])
test_cores = ns['test_cores']
n_held_cores = len(test_cores)
fitted = ns['fitted']

fp_rand = float(fitted['random'][0][0])
fp_scaf = float(fitted['scaffold'][0][0])
gf_rand = float(fitted['random'][1][0])
gf_scaf = float(fitted['scaffold'][1][0])

library = ns['library']
n_lib = len(library)
lib_y = ns['lib_y']
hit_rate = float(ns['hit_rate'])
hit_pct = 100.0 * hit_rate
k_cut = int(ns['k'])
top = ns['top']
motif_top = ns['motif_top']

hits_rand = k_cut * hit_rate
hits_rule = int(lib_y[motif_top].sum())
hits_model = int(lib_y[top].sum())
ef_rule = float(lib_y[motif_top].mean() / hit_rate)
ef_model = float(lib_y[top].mean() / hit_rate)

OUT = R / 'public' / 'anim' / 'drug-discovery'


def scene_scaffold_split_and_enrichment():
    sc = Scene(bi('Unseen molecule families and screening',
                  '在未见分子家族上测试与虚拟筛选'), h=258)

    # Left panel: test ranking score (ROC-AUC) under Random vs Scaffold split
    ax_l = Axes(sc, 'axl', x=46, y=42, w=138, h=144,
                xlim=(0, 2), ylim=(0.75, 1.0),
                xticks=[], yticks=[0.75, 0.875, 1.0],
                ylabel=bi('test score', '测试排序分'), shown=False)

    base_l = ax_l.Y(0.75)
    bw_l = 34
    x_fp = ax_l.X(0.45)
    x_gf = ax_l.X(1.55)

    y_fpr = ax_l.Y(fp_rand)
    y_fps = ax_l.Y(fp_scaf)
    y_gfs = ax_l.Y(gf_scaf)

    sc.line('fp-ghost', x_fp - bw_l / 2 - 3, y_fpr, x_fp + bw_l / 2 + 3, y_fpr,
            stroke=RED, width=1.5, dash='3 3', o=0)
    sc.rect('bar-fp', x_fp - bw_l / 2, base_l, bw_l, 0, fill=BLUE, rx=4, o=0)
    sc.rect('bar-gf', x_gf - bw_l / 2, base_l, bw_l, 0, fill=TEAL, rx=4, o=0)

    sc.text('val-fp', x_fp, y_fps - 6, f'{fp_scaf:.3f}',
            size=13, color=BLUE, weight=700, o=0)
    sc.text('val-gf', x_gf, y_gfs - 7, f'{gf_scaf:.3f}',
            size=13, color=TEAL, weight=700, o=0)

    sc.text('cat-fp', x_fp, base_l + 20, bi('Fingerprint', '指纹'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('cat-gf', x_gf, base_l + 20, bi('Bond pairs', '成键对'),
            size=13, color=GREY, weight=700, o=0)

    # Right panel: actives found in top 200 (1%) of 20,000-molecule library
    ax_r = Axes(sc, 'axr', x=228, y=42, w=150, h=144,
                xlim=(0, 3), ylim=(0, 200),
                xticks=[], yticks=[0, 100, 200],
                ylabel=bi('actives found', '找到的活性数'), shown=False)

    base_r = ax_r.Y(0)
    bw_r = 30
    xs_r = [ax_r.X(0.5), ax_r.X(1.5), ax_r.X(2.5)]
    ys_r = [ax_r.Y(hits_rand), ax_r.Y(hits_rule), ax_r.Y(hits_model)]
    cols_r = [GREY, PURPLE, TEAL]
    cats_r = [
        bi('Random', '随机抽'),
        bi('Rule', '规则'),
        bi('Model', '模型'),
    ]
    txts_r = [f'{hits_rand:.1f}', f'{hits_rule}', f'{hits_model}']

    for i in range(3):
        sc.rect(f'sr-bar-{i}', xs_r[i] - bw_r / 2, base_r, bw_r, 0, fill=cols_r[i], rx=3, o=0)
        sc.text(f'sr-val-{i}', xs_r[i], ys_r[i] - 7, txts_r[i],
                size=13, color=cols_r[i], weight=700, o=0)
        sc.text(f'sr-cat-{i}', xs_r[i], base_r + 20, cats_r[i],
                size=13, color=GREY, weight=700, o=0)

    # Step 1: Random split flatters fingerprint (0.920) -> holding out 6 cores drops it to 0.874
    s1 = ax_l.show(1)
    s1.update({
        'cat-fp': {'o': 1},
        'fp-ghost': {'o': 1},
        'bar-fp': {'o': 1, 'y': y_fps, 'height': base_l - y_fps, 'fill': YELLOW},
        'val-fp': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Made-up example, {N_SCAFFOLDS} molecule families. Hiding {n_held_cores} whole families from training drops the fingerprint score from {fp_rand:.3f} to {fp_scaf:.3f}.',
                 f'虚构例子，共 {N_SCAFFOLDS} 个分子家族。训练时整整藏起 {n_held_cores} 个家族，指纹方法的得分从 {fp_rand:.3f} 降到 {fp_scaf:.3f}。'), s1)

    # Step 2: Bonded atom-pair graph features score 0.917 on unseen families
    sc.change(bi(f'A second model counts bonded atom pairs. It still scores {gf_scaf:.3f} on the hidden families, since one nitrogen-oxygen bond drives activity here.',
                 f'第二个模型数相连的原子对。它在藏起的家族上仍得 {gf_scaf:.3f}，因为这个例子里活性由氮氧键决定。'), {
        'bar-fp': {'fill': BLUE}, 'val-fp': {'fill': BLUE},
        'cat-gf': {'o': 1},
        'bar-gf': {'o': 1, 'y': y_gfs, 'height': base_l - y_gfs, 'fill': YELLOW},
        'val-gf': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Screen 20,000-molecule library (3.19% active) with budget 200 -> random finds ~6.4
    s3 = ax_r.show(1)
    s3.update({
        'bar-gf': {'fill': TEAL}, 'val-gf': {'fill': TEAL},
        'sr-cat-0': {'o': 1},
        'sr-bar-0': {'o': 1, 'y': ys_r[0], 'height': base_r - ys_r[0], 'fill': YELLOW},
        'sr-val-0': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Now a made-up library of {n_lib:,} molecules, {hit_pct:.2f}% active. With only {k_cut} tests, picking at random finds about {hits_rand:.1f} active ones.',
                 f'再看一个虚构的 {n_lib} 个分子的库，活性占 {hit_pct:.2f}%。只能测 {k_cut} 个，随机挑平均只能找到约 {hits_rand:.1f} 个活性分子。'), s3)

    # Step 4: Model top 200 finds 171 actives (26.8x), while 1-rule motif count finds 158 (24.7x)
    sc.change(bi(f'Ranking by the model puts {hits_model} active ones in its top {k_cut}, {ef_model:.1f} times better than random. A rule that counts N–O bonds finds {hits_rule}.',
                 f'按模型排序，前 {k_cut} 个里有 {hits_model} 个活性分子，是随机的 {ef_model:.1f} 倍。只数氮氧键的规则也能找到 {hits_rule} 个。'), {
        'sr-bar-0': {'fill': GREY}, 'sr-val-0': {'fill': GREY},
        'sr-cat-1': {'o': 1}, 'sr-cat-2': {'o': 1},
        'sr-bar-1': {'o': 1, 'y': ys_r[1], 'height': base_r - ys_r[1], 'fill': YELLOW},
        'sr-val-1': {'o': 1, 'fill': YELLOW},
        'sr-bar-2': {'o': 1, 'y': ys_r[2], 'height': base_r - ys_r[2], 'fill': YELLOW},
        'sr-val-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy run a simple rule nearly matched the model. Test on hidden families and compare with a simple rule before trusting a score.',
                 '在这个玩具例子里，简单规则几乎和模型一样好。相信高分前，先用藏起的家族测试，再和简单规则比一比。'), {
        'sr-bar-1': {'fill': PURPLE}, 'sr-val-1': {'fill': PURPLE},
        'sr-bar-2': {'fill': TEAL}, 'sr-val-2': {'fill': TEAL},
    })

    return sc


dims = {'scaffold-split-and-enrichment': scene_scaffold_split_and_enrichment().write(OUT, 'scaffold-split-and-enrichment')}
print(json.dumps(dims))
