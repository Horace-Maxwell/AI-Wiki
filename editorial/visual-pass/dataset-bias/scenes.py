import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('dataset-bias')
dev = ns['dev']
results = ns['results']

n_rare = int((dev['cell'] == 3).sum())

model_keys = [
    'A baseline (proxy labels)',
    'B reweighted to population',
    'C +5000 group-1 rows, proxy',
    'D original rows, true labels',
    'E +5000 rows, true labels',
]

# Representative test-set rare-cell accuracy (%) and minority missed-positive rate / FNR (%)
rare_acc = [100.0 * float(results[k]['g1,s1'][0]) for k in model_keys]
fnr_g1 = [100.0 * float(results[k]['g=1'][1]) for k in model_keys]

OUT = R / 'public' / 'anim' / 'dataset-bias'


def scene_representation_vs_label_bias():
    sc = Scene(bi('More rows will not fix biased labels',
                  '光靠加数据修不好有偏的代理标签'), h=258)

    rare_i = [int(round(v)) for v in rare_acc]
    fnr_i = [int(round(v)) for v in fnr_g1]

    # Left panel: rare intersectional cell accuracy (%) across models A..E (higher is better)
    ax_l = Axes(sc, 'axl', x=46, y=50, w=148, h=126,
                xlim=(0, 5), ylim=(0, 100),
                xticks=[], yticks=[0, 50, 100],
                ylabel=bi('rare cell right %', '稀有组答对率'), shown=False)

    # Right panel: minority missed positives / FNR (%) across models A..E (lower is better)
    ax_r = Axes(sc, 'axr', x=238, y=50, w=148, h=126,
                xlim=(0, 5), ylim=(0, 80),
                xticks=[], yticks=[0, 40, 80],
                ylabel=bi('missed cases %', '漏掉的真病例%'), shown=False)

    base_l = ax_l.Y(0)
    base_r = ax_r.Y(0)
    codes = ['A', 'B', 'C', 'D', 'E']
    cols_l = [GREY, RED, RED, BLUE, TEAL]
    cols_r = [GREY, RED, RED, BLUE, TEAL]
    bw = 18

    for k in range(5):
        px_l = ax_l.X(k + 0.5)
        yl = ax_l.Y(rare_acc[k])
        sc.text(f'cl-{k}', px_l, base_l + 18, codes[k],
                size=13, color=GREY, weight=700, o=0)
        sc.rect(f'bl-{k}', px_l - bw / 2, yl, bw, base_l - yl,
                fill=cols_l[k], rx=3, o=0)
        sc.text(f'vl-{k}', px_l, yl - 7, f'{rare_i[k]}',
                size=13, color=cols_l[k], weight=700, o=0)

        px_r = ax_r.X(k + 0.5)
        yr = ax_r.Y(fnr_g1[k])
        sc.text(f'cr-{k}', px_r, base_r + 18, codes[k],
                size=13, color=GREY, weight=700, o=0)
        sc.rect(f'br-{k}', px_r - bw / 2, yr, bw, base_r - yr,
                fill=cols_r[k], rx=3, o=0)
        sc.text(f'vr-{k}', px_r, yr - 7, f'{fnr_i[k]}',
                size=13, color=cols_r[k], weight=700, o=0)

    sc.text('key-row', 200, 224,
            bi('A original · B weights · C more rows · D true · E both',
               'A 原始 · B 加权 · C 加样本 · D 真标签 · E 两者都做'),
            size=13, color=GREY, weight=700, o=0)

    # Step 1: Baseline A under-samples the rare cell (41 rows -> 62.9% acc) and misses 45.4% of positives
    s1 = ax_l.show(1)
    s1.update(ax_r.show(1))
    s1.update({
        'key-row': {'o': 1},
        'cl-0': {'o': 1}, 'cr-0': {'o': 1},
        'bl-0': {'o': 1, 'fill': YELLOW}, 'vl-0': {'o': 1, 'fill': YELLOW},
        'br-0': {'o': 1, 'fill': YELLOW}, 'vr-0': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Made-up example: only {n_rare} training people are in the rare group. Model A gets {rare_acc[0]:.1f}% of them right and misses {fnr_g1[0]:.1f}% of group 1\'s real cases.',
                 f'在这个虚构例子里，训练数据中稀有组只有 {n_rare} 人。模型 A 对他们答对 {rare_acc[0]:.1f}%，并漏掉第 1 组 {fnr_g1[0]:.1f}% 的真实病例。'), s1)

    # Step 2: Reweighting (B) or +5000 proxy rows (C) worsens missed positives to 53.6% and 64.9%
    sc.change(bi(f'Counting rare people more (B), or adding rows with the same flawed labels (C), lifts them to 68%. Missed cases rise to {fnr_g1[1]:.1f}% and {fnr_g1[2]:.1f}%.',
                 f'多算稀有的人（B），或补充标签同样有缺陷的数据（C），稀有组升到约 68%，但漏掉的病例升到 {fnr_g1[1]:.1f}% 和 {fnr_g1[2]:.1f}%。'), {
        'bl-0': {'fill': GREY}, 'vl-0': {'fill': GREY},
        'br-0': {'fill': GREY}, 'vr-0': {'fill': GREY},
        'cl-1': {'o': 1}, 'cl-2': {'o': 1},
        'cr-1': {'o': 1}, 'cr-2': {'o': 1},
        'bl-1': {'o': 1}, 'vl-1': {'o': 1},
        'bl-2': {'o': 1}, 'vl-2': {'o': 1},
        'br-1': {'o': 1, 'fill': YELLOW}, 'vr-1': {'o': 1, 'fill': YELLOW},
        'br-2': {'o': 1, 'fill': YELLOW}, 'vr-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: True labels on original sample (D) fix missed positives (30.5%), but 41 rows leave rare cell at 63.7%
    sc.change(bi(f'Correct labels on the original rows (D) cut missed cases to {fnr_g1[3]:.1f}%, but {n_rare} people still leave the rare group at {rare_acc[3]:.1f}%.',
                 f'原数据改用正确标签（D），漏掉的病例降到 {fnr_g1[3]:.1f}%，但只有 {n_rare} 人，稀有组仍停在 {rare_acc[3]:.1f}%。'), {
        'br-1': {'fill': RED}, 'vr-1': {'fill': RED},
        'br-2': {'fill': RED}, 'vr-2': {'fill': RED},
        'cl-3': {'o': 1}, 'cr-3': {'o': 1},
        'bl-3': {'o': 1, 'fill': YELLOW}, 'vl-3': {'o': 1, 'fill': YELLOW},
        'br-3': {'o': 1, 'fill': YELLOW}, 'vr-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Both +5000 rows and true labels (E) fix both (rare cell 79.0%, missed positives 25.3%)
    sc.change(bi(f'More rows and correct labels together (E): the rare group reaches {rare_acc[4]:.1f}% and missed cases fall to {fnr_g1[4]:.1f}%.',
                 f'补充数据并用正确标签（E）两件事一起做：稀有组答对 {rare_acc[4]:.1f}%，漏掉的病例降到 {fnr_g1[4]:.1f}%。'), {
        'bl-3': {'fill': BLUE}, 'vl-3': {'fill': BLUE},
        'br-3': {'fill': BLUE}, 'vr-3': {'fill': BLUE},
        'cl-4': {'o': 1}, 'cr-4': {'o': 1},
        'bl-4': {'o': 1, 'fill': YELLOW}, 'vl-4': {'o': 1, 'fill': YELLOW},
        'br-4': {'o': 1, 'fill': YELLOW}, 'vr-4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway (all role colors restored)
    sc.change(bi('In this one small example, more rows helped with too few people but not with wrong labels. The labels themselves had to be fixed.',
                 '在这个小例子里，加数据能补人数不足，却补不了错误的标签；标签本身得改正。'), {
        'bl-4': {'fill': TEAL}, 'vl-4': {'fill': TEAL},
        'br-4': {'fill': TEAL}, 'vr-4': {'fill': TEAL},
    })

    return sc


dims = {'representation-vs-label-bias': scene_representation_vs_label_bias().write(OUT, 'representation-vs-label-bias')}
print(json.dumps(dims))
