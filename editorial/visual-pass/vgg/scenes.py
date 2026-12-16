import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('vgg')
plan = ns['plan']

layers_d = plan('D')
weight_layers_d = sum(l['kind'] != 'pool' for l in layers_d)
total_params_d = sum(l['parameters'] for l in layers_d)
fc1_params = next(l['parameters'] for l in layers_d if l['name'] == 'fc1')
fc1_pct = round(100 * fc1_params / total_params_d)

w_stack3 = 3 * (3 * 3)   # 27 C^2
w_single7 = 7 * 7        # 49 C^2
assert weight_layers_d == 16 and total_params_d == 138357544 and fc1_params == 102764544
assert w_stack3 == 27 and w_single7 == 49

OUT = R / 'public' / 'anim' / 'vgg'
dims = {}


def scene_small_filters_and_budget():
    sc = Scene(bi('Stacking 3×3 filters to reach a 7×7 view',
                  '叠放 3×3 小核如何覆盖 7×7 视野'), h=246)

    # Left: 7x7 pixel grid (cell size 18, gap 2 -> 7*18 + 6*2 = 138)
    gx0, gy0, cs, gap = 24, 42, 18, 2
    step_u = cs + gap
    for r in range(7):
        for c in range(7):
            sc.rect(f'px-{r}{c}', gx0 + c * step_u, gy0 + r * step_u, cs, cs,
                    fill='#152034', stroke=DIM, sw=0.9, rx=2, o=0)

    # Expanding receptive-field frame centered on (3, 3): starts 3x3, grows to 5x5, then 7x7
    rf3_x, rf3_y, rf3_w = gx0 + 2 * step_u - 1, gy0 + 2 * step_u - 1, 3 * cs + 2 * gap + 2
    rf5_x, rf5_y, rf5_w = gx0 + 1 * step_u - 1, gy0 + 1 * step_u - 1, 5 * cs + 4 * gap + 2
    rf7_x, rf7_y, rf7_w = gx0 - 1, gy0 - 1, 7 * cs + 6 * gap + 2
    sc.rect('rf-box', rf3_x, rf3_y, rf3_w, rf3_w, fill='none', stroke=YELLOW, sw=2.4, rx=4, o=0)
    sc.text('rf-lbl', gx0 + 69, 26, bi('1 layer: 3×3 view', '1 层：3×3 视野'),
            size=13, color=YELLOW, weight=700, o=0)

    # Right: Weight comparison bars (27 C^2 vs 49 C^2)
    sc.text('r-head', 284, 26, bi('weights (width C)', '权重对比（同宽 C）'),
            size=13, color=WHITE, weight=700, o=0)

    # Bar 1: three 3x3 = 27 C^2
    h27 = round(112 * (w_stack3 / w_single7), 1)
    h49 = 112
    by_base = 166
    sc.rect('bar-27', 220, by_base - h27, 50, h27, fill=TEAL, rx=4, o=0)
    sc.text('lbl-27', 245, by_base + 18, bi(f'3×(3²): {w_stack3}C²', f'三层 3²：{w_stack3}C²'),
            size=13, color=TEAL, weight=700, o=0)

    # Bar 2: one 7x7 = 49 C^2
    sc.rect('bar-49', 310, by_base - h49, 50, h49, fill=RED, rx=4, o=0)
    sc.text('lbl-49', 335, by_base + 18, bi(f'1×(7²): {w_single7}C²', f'单层 7²：{w_single7}C²'),
            size=13, color=RED, weight=700, o=0)

    # Bottom banner: VGG-16 dense head dominates parameter memory
    sc.rect('ban', 18, 200, 364, 34, fill='#172136', stroke=DIM, sw=1.4, rx=6, o=0)
    sc.text('ban-t', 200, 200 + 17 + 5,
            bi(f'VGG-{weight_layers_d}: first dense layer holds {fc1_pct}% of weights',
               f'VGG-{weight_layers_d} 中仅首个全连接层就占约 {fc1_pct}% 参数'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 1st 3x3 layer sees 3x3 neighbourhood
    s1 = {'rf-box': {'o': 1, 'stroke': YELLOW}, 'rf-lbl': {'o': 1, 'fill': YELLOW}}
    for r in range(7):
        for c in range(7):
            inside = (2 <= r <= 4 and 2 <= c <= 4)
            s1[f'px-{r}{c}'] = {'o': 1, 'fill': '#274878' if inside else '#152034'}
    sc.change(bi('One 3×3 filter reads a 3×3 patch around the centre pixel.',
                 '第一层 3×3 滤波器只读取中心像素周围的 3×3 局部区域。'), s1)

    # Step 2: 2nd 3x3 layer expands support to 5x5
    s2 = {
        'rf-box': {'x': rf5_x, 'y': rf5_y, 'width': rf5_w, 'height': rf5_w, 'stroke': YELLOW},
        'rf-lbl': {'fill': YELLOW, 'text': bi('2 layers: 5×5 view', '2 层叠放：5×5 视野')},
    }
    for r in range(7):
        for c in range(7):
            if 1 <= r <= 5 and 1 <= c <= 5:
                s2[f'px-{r}{c}'] = {'fill': '#274878'}
    sc.change(bi('A second 3×3 layer reads neighbours of neighbours, widening the view to 5×5.',
                 '第二层 3×3 读取邻居的邻居，理论感受野扩大到 5×5。'), s2)

    # Step 3: 3rd 3x3 layer reaches full 7x7 + compares 27 C^2 vs 49 C^2 weights
    s3 = {
        'rf-box': {'x': rf7_x, 'y': rf7_y, 'width': rf7_w, 'height': rf7_w, 'stroke': TEAL},
        'rf-lbl': {'fill': TEAL, 'text': bi('3 layers: 7×7 view', '3 层叠放：7×7 视野')},
        'r-head': {'o': 1},
        'bar-27': {'o': 1, 'fill': YELLOW}, 'lbl-27': {'o': 1, 'fill': YELLOW},
        'bar-49': {'o': 1}, 'lbl-49': {'o': 1},
    }
    for r in range(7):
        for c in range(7):
            s3[f'px-{r}{c}'] = {'fill': '#1c3b47'}
    sc.change(bi(f'Three small layers cover the whole square with {w_stack3}C² weights instead of {w_single7}C², plus nonlinear gates.',
                 f'三层小核同样覆盖整个方格，仅需 {w_stack3}C² 而非 {w_single7}C² 权重，中间还多了非线性激活。'), s3)

    # Step 4: Full VGG-16 dense head dominates parameter storage
    sc.change(bi(f'In {weight_layers_d}-layer VGG-D, the first dense layer alone holds about {fc1_pct}% of all weights.',
                 f'在 {weight_layers_d} 层 VGG-D 中，大部分参数其实不在小卷积核，首个全连接层就占了约 {fc1_pct}%。'), {
        'bar-27': {'fill': TEAL}, 'lbl-27': {'fill': TEAL},
        'ban': {'o': 1, 'stroke': YELLOW},
        'ban-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Repeating small filters gives wide views cheaply, while the dense classifier head dominates parameter size.',
                 '重复小卷积核能低成本换取宽视野并增加非线性，而全连接分类头才是参数内存的大头。'), {
        'ban': {'stroke': TEAL, 'fill': '#142c2e'},
        'ban-t': {'fill': TEAL},
    })

    return sc


dims['small-filters-and-budget'] = scene_small_filters_and_budget().write(OUT, 'small-filters-and-budget')
print(json.dumps(dims))
