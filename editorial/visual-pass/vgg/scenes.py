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
    sc = Scene(bi('Three small filters see as wide as one big one',
                  '三个小滤波器，视野等于一个大的'), h=246)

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
    sc.text('rf-lbl', gx0 + 69, 26, bi('1 layer sees 3×3', '1 层看到 3×3'),
            size=13, color=YELLOW, weight=700, o=0)

    # Right: Weight comparison bars (27 C^2 vs 49 C^2)
    sc.text('r-head', 284, 26, bi('weights (C channels)', '权重数（C 个通道）'),
            size=13, color=WHITE, weight=700, o=0)

    # Bar 1: three 3x3 = 27 C^2
    h27 = round(112 * (w_stack3 / w_single7), 1)
    h49 = 112
    by_base = 166
    sc.rect('bar-27', 220, by_base - h27, 50, h27, fill=TEAL, rx=4, o=0)
    sc.text('lbl-27', 245, by_base + 18, bi(f'3 small: {w_stack3}C²', f'小×3：{w_stack3}C²'),
            size=13, color=TEAL, weight=700, o=0)

    # Bar 2: one 7x7 = 49 C^2
    sc.rect('bar-49', 310, by_base - h49, 50, h49, fill=RED, rx=4, o=0)
    sc.text('lbl-49', 335, by_base + 18, bi(f'1 big: {w_single7}C²', f'大×1：{w_single7}C²'),
            size=13, color=RED, weight=700, o=0)

    # Bottom banner: VGG-16 dense head dominates parameter memory
    sc.rect('ban', 18, 200, 364, 34, fill='#172136', stroke=DIM, sw=1.4, rx=6, o=0)
    sc.text('ban-t', 200, 200 + 17 + 5,
            bi(f'VGG-{weight_layers_d}: first dense layer = {fc1_pct}% of weights',
               f'VGG-{weight_layers_d} 的首个全连接层就占约 {fc1_pct}% 权重'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 1st 3x3 layer sees 3x3 neighbourhood
    s1 = {'rf-box': {'o': 1, 'stroke': YELLOW}, 'rf-lbl': {'o': 1, 'fill': YELLOW}}
    for r in range(7):
        for c in range(7):
            inside = (2 <= r <= 4 and 2 <= c <= 4)
            s1[f'px-{r}{c}'] = {'o': 1, 'fill': '#274878' if inside else '#152034'}
    sc.change(bi('A 3×3 filter is a small window: it reads a 3×3 patch around the centre pixel.',
                 '3×3 滤波器就是一个小窗口：它读取中心像素周围 3×3 的一小块。'), s1)

    # Step 2: 2nd 3x3 layer expands support to 5x5
    s2 = {
        'rf-box': {'x': rf5_x, 'y': rf5_y, 'width': rf5_w, 'height': rf5_w, 'stroke': YELLOW},
        'rf-lbl': {'fill': YELLOW, 'text': bi('2 layers see 5×5', '2 层看到 5×5')},
    }
    for r in range(7):
        for c in range(7):
            if 1 <= r <= 5 and 1 <= c <= 5:
                s2[f'px-{r}{c}'] = {'fill': '#274878'}
    sc.change(bi('A second 3×3 layer reads the first layer\'s results, so the view widens to 5×5.',
                 '第二个 3×3 层读取第一层的结果，视野扩大到 5×5。'), s2)

    # Step 3: 3rd 3x3 layer reaches full 7x7 + compares 27 C^2 vs 49 C^2 weights
    s3 = {
        'rf-box': {'x': rf7_x, 'y': rf7_y, 'width': rf7_w, 'height': rf7_w, 'stroke': TEAL},
        'rf-lbl': {'fill': TEAL, 'text': bi('3 layers see 7×7', '3 层看到 7×7')},
        'r-head': {'o': 1},
        'bar-27': {'o': 1, 'fill': YELLOW}, 'lbl-27': {'o': 1, 'fill': YELLOW},
        'bar-49': {'o': 1}, 'lbl-49': {'o': 1},
    }
    for r in range(7):
        for c in range(7):
            s3[f'px-{r}{c}'] = {'fill': '#1c3b47'}
    sc.change(bi(f'Three small layers cover the whole square with {w_stack3}C² weights; one big 7×7 filter would need {w_single7}C² (C channels).',
                 f'三个小层覆盖整个方格只需 {w_stack3}C² 个权重；一个 7×7 的大滤波器要 {w_single7}C²（C 为通道数）。'), s3)

    # Step 4: Full VGG-16 dense head dominates parameter storage
    sc.change(bi(f'In the {weight_layers_d}-layer VGG, one fully connected (dense) layer, the first after the filters, holds about {fc1_pct}% of all weights.',
                 f'在 {weight_layers_d} 层的 VGG 里，卷积之后的第一个全连接层就占了全部权重的约 {fc1_pct}%。'), {
        'bar-27': {'fill': TEAL}, 'lbl-27': {'fill': TEAL},
        'ban': {'o': 1, 'stroke': YELLOW},
        'ban-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Small filters give a wide view cheaply, yet in VGG-16 the weights mostly sit in one fully connected layer.',
                 '小滤波器叠起来，便宜地得到宽视野；但 VGG-16 的权重大多集中在一个全连接层里。'), {
        'ban': {'stroke': TEAL, 'fill': '#142c2e'},
        'ban-t': {'fill': TEAL},
    })

    return sc


dims['small-filters-and-budget'] = scene_small_filters_and_budget().write(OUT, 'small-filters-and-budget')
print(json.dumps(dims))
