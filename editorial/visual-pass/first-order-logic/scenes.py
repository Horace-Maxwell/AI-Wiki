import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('first-order-logic')
model = ns['model']
dom = model.domain
helps_set = model.predicates['Helps'][1]

r_each = model.check(ns['each_has_someone'])
r_one = model.check(ns['one_helps_everyone'])
assert r_each['value'] is True and r_one['value'] is False
assert len(dom) == 3

n_dom = len(dom)

OUT = R / 'public' / 'anim' / 'first-order-logic'


def scene_quantifier_order_matrix():
    sc = Scene(bi('Why swapping ∀ and ∃ changes the claim',
                  '为什么交换 ∀ 与 ∃ 会改变命题真假'), h=268)

    col_x = [112, 178, 244]
    row_y = [52, 96, 140]

    # Grid cell boxes (all rects before texts)
    for r, px in enumerate(dom):
        for c, py in enumerate(dom):
            ok = (px, py) in helps_set
            sc.rect(f'c-{r}-{c}', col_x[c], row_y[r], 54, 34,
                    fill='#17263a' if ok else '#141c2c',
                    stroke=BLUE if ok else DIM, sw=1.6, rx=6, o=0)

    # Row highlight frames (for forall x exists y) and sliding column frame (for exists y forall x)
    for r in range(n_dom):
        sc.rect(f'rf-{r}', col_x[0] - 4, row_y[r] - 3, 194, 40,
                fill='none', stroke=YELLOW, sw=2.2, rx=8, o=0)

    sc.rect('cf', col_x[1] - 4, row_y[0] - 4, 62, 130,
            fill='none', stroke=YELLOW, sw=2.4, rx=8, o=0)

    # Bottom verdict bars
    sc.rect('v-each', 20, 190, 360, 28, fill='#172136', stroke=TEAL, sw=1.6, rx=6, o=0)
    sc.rect('v-one', 20, 226, 360, 28, fill='#2a1a22', stroke=RED, sw=1.6, rx=6, o=0)

    # Headers and cell markers
    for c, py in enumerate(dom):
        sc.text(f'ch-{c}', col_x[c] + 27, 36, f'y={py}', size=13, fill=GREY, weight=700, o=0)
    for r, px in enumerate(dom):
        sc.text(f'rh-{r}', col_x[0] - 12, row_y[r] + 22, f'x={px}',
                size=13, fill=GREY, anchor='end', weight=700, o=0)
        for c, py in enumerate(dom):
            ok = (px, py) in helps_set
            sc.text(f'ct-{r}-{c}', col_x[c] + 27, row_y[r] + 22,
                    '✓' if ok else '✗',
                    size=14, fill=TEAL if ok else DIM, weight=700, o=0)

    sc.text('vt-each', 200, 209,
            bi('∀x ∃y Helps(x, y): every row has a ✓ → True',
               '∀x ∃y Helps(x, y)：每一行都有 ✓ → 真'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('vt-one', 200, 245,
            bi('∃y ∀x Helps(x, y): no full column → False',
               '∃y ∀x Helps(x, y)：没有一整列全满 → 假'),
            size=13, fill=RED, weight=700, o=0)

    # Step 1: 3x3 Helps(x, y) matrix with the 3 cycle entries highlighted
    s1 = {}
    for i in range(n_dom):
        s1[f'ch-{i}'] = {'o': 1}
        s1[f'rh-{i}'] = {'o': 1}
    for r, px in enumerate(dom):
        for c, py in enumerate(dom):
            ok = (px, py) in helps_set
            s1[f'c-{r}-{c}'] = {'o': 1, 'stroke': YELLOW if ok else DIM}
            s1[f'ct-{r}-{c}'] = {'o': 1, 'fill': YELLOW if ok else DIM}
    sc.change(bi(f'In this {n_dom}-person model, Ada can ask Bert, Bert can ask Chen, and Chen can ask Ada—forming a help cycle.',
                 f'在这个 {n_dom} 人模型中，Ada 可找 Bert、Bert 可找 Chen、Chen 可找 Ada，构成互助环。'), s1)

    # Step 2: forall x exists y checks row by row -> every row has a ✓ -> True
    s2 = {
        'v-each': {'o': 1, 'stroke': YELLOW},
        'vt-each': {'o': 1, 'fill': YELLOW},
    }
    for r, px in enumerate(dom):
        s2[f'rf-{r}'] = {'o': 1}
        for c, py in enumerate(dom):
            if (px, py) in helps_set:
                s2[f'c-{r}-{c}'] = {'stroke': TEAL}
                s2[f'ct-{r}-{c}'] = {'fill': TEAL}
    sc.change(bi('Sentence ∀x ∃y checks row by row: every person x has at least one helper y in their row, so it is true.',
                 '语句 ∀x ∃y 逐行检查：每个人 x 所在那一行都至少有一个帮助者 y，因此为真。'), s2)

    # Step 3: exists y forall x checks one column: try y = Bert (col 1), fails on row Bert (1, 1)
    s3 = {f'rf-{r}': {'o': 0} for r in range(n_dom)}
    s3.update({
        'v-each': {'stroke': TEAL}, 'vt-each': {'fill': TEAL},
        'cf': {'o': 1, 'x': col_x[1] - 4, 'stroke': YELLOW},
        'c-1-1': {'fill': '#2a1a22', 'stroke': YELLOW},
        'ct-1-1': {'fill': YELLOW},
        'c-2-1': {'fill': '#2a1a22', 'stroke': RED},
        'ct-2-1': {'fill': RED},
    })
    sc.change(bi('Swapping to ∃y ∀x asks for one full column: trying Bert as helper works for Ada, but fails on Bert.',
                 '交换量词为 ∃y ∀x 则要求某一整列全满：试选 Bert 虽能帮 Ada，却帮不了 Bert。'), s3)

    # Step 4: Slide column frame to y = Chen (col 2) -> also misses rows -> False!
    sc.change(bi(f'Sliding across the other columns fails too—no single person helps all {n_dom} people, so ∃y ∀x is false.',
                 f'滑向其余各列检查也同样有缺口——没有任何一人能帮遍全部 {n_dom} 人，因此 ∃y ∀x 为假。'), {
        'c-1-1': {'stroke': RED}, 'ct-1-1': {'fill': RED},
        'cf': {'x': col_x[2] - 4, 'stroke': YELLOW},
        'c-0-2': {'fill': '#2a1a22', 'stroke': YELLOW},
        'ct-0-2': {'fill': YELLOW},
        'c-2-2': {'fill': '#2a1a22', 'stroke': RED},
        'ct-2-2': {'fill': RED},
        'v-one': {'o': 1, 'stroke': YELLOW},
        'vt-one': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Quantifier order changes meaning: ∀x ∃y lets the helper depend on who asks, while ∃y ∀x demands one for all.',
                 '量词顺序决定依赖关系：∀x ∃y 允许因人选帮手，而 ∃y ∀x 要求同一个帮手适用于所有人。'), {
        'cf': {'stroke': RED},
        'c-0-2': {'stroke': RED}, 'ct-0-2': {'fill': RED},
        'v-one': {'stroke': RED}, 'vt-one': {'fill': RED},
    })

    return sc


dims = {'quantifier-order-matrix': scene_quantifier_order_matrix().write(OUT, 'quantifier-order-matrix')}
print(json.dumps(dims))
