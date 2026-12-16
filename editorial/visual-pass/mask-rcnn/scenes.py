import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('mask-rcnn')
demo = ns['demo']

d = demo(0)
roi_side = d['roiShape'][1]
mask_side = d['logitShape'][1]
n_classes = d['logitShape'][3]
n_params = d['parameters']
n_frac = d['fractionalTargetPixels']
loss0 = round(d['lossBefore'], 4)
loss1 = round(d['lossAfterOneStep'], 4)

assert (roi_side, mask_side, n_classes, n_params, n_frac) == (3, 6, 2, 176, 33)
assert loss1 < loss0

OUT = R / 'public' / 'anim' / 'mask-rcnn'
dims = {}


def scene_roialign_and_decoupled_masks():
    sc = Scene(bi('Sub-pixel alignment and per-class masks',
                  '亚像素特征对齐与按类别解耦掩码'), h=246)

    # Left: Coarse feature grid with fractional RoI box + bilinear sample dots (not snapped to integer lines!)
    gx0, gy0, cs = 20, 48, 26
    for r in range(4):
        for c in range(4):
            sc.rect(f'fg-{r}{c}', gx0 + c * cs, gy0 + r * cs, cs, cs,
                    fill='#142034', stroke=DIM, sw=1.0, rx=1, o=0)
    sc.text('fg-lbl', gx0 + 52, 30, bi('feature grid', '特征网格'),
            size=13, color=WHITE, weight=700, o=0)

    # Rounded box (bad integer snap) vs exact fractional box [1.2, 1.1, ...] with sub-pixel sample dots
    sc.rect('snap-b', gx0 + cs, gy0 + cs, 2 * cs, 2 * cs,
            fill='none', stroke=RED, sw=1.6, dash='3 3', rx=2, o=0)
    sc.rect('frac-b', gx0 + 16, gy0 + 14, 72, 72,
            fill='none', stroke=TEAL, sw=2.1, rx=3, o=0)
    for sy in (34, 62):
        for sx in (36, 64):
            sc.circle(f'sp-{sy}-{sx}', gx0 + sx, gy0 + sy, 3.0, fill=YELLOW, o=0)

    # Arrow 1 -> Upsampled 6x6 mask grid (from 3x3 aligned features via 2x2 transpose conv)
    sc.arrow('a-1', 128, 100, 148, 100, stroke=GREY, width=1.8, o=0)

    mx0, my0, ms = 154, 52, 16
    sc.text('mk-lbl', mx0 + 48, 30, bi(f'{roi_side}×{roi_side} → {mask_side}×{mask_side}',
                                       f'{roi_side}×{roi_side} 升至 {mask_side}×{mask_side}'),
            size=13, color=WHITE, weight=700, o=0)
    for r in range(6):
        for c in range(6):
            inside_shape = (1 <= r <= 4 and 1 <= c <= 3) or (r == 2 and c == 4)
            sc.rect(f'mk-{r}{c}', mx0 + c * ms, my0 + r * ms, ms - 1, ms - 1,
                    fill='#1d5c55' if inside_shape else '#131c2e',
                    stroke=TEAL if inside_shape else DIM, sw=0.8, rx=1, o=0)

    # Arrow 2 -> Decoupled per-class mask channels (selected class gets BCE gradient; other class gets 0!)
    sc.arrow('a-2', 254, 100, 274, 100, stroke=GREY, width=1.8, o=0)

    sc.rect('ch-0', 278, 46, 106, 44, fill='#142c2e', stroke=TEAL, sw=1.6, rx=6, o=0)
    sc.text('ct-0', 331, 46 + 22 + 5, bi('✓ class 1 BCE', '✓ 选中类算损失'),
            size=13, color=TEAL, weight=700, o=0)

    sc.rect('ch-1', 278, 108, 106, 44, fill='#161e2e', stroke=DIM, sw=1.4, rx=6, o=0)
    sc.text('ct-1', 331, 108 + 22 + 5, bi('other: 0 grad', '其余类：0 梯度'),
            size=13, color=GREY, weight=600, o=0)

    # Bottom banner
    sc.rect('ban', 16, 196, 368, 34, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('ban-t', 200, 196 + 17 + 5,
            bi('bilinear RoIAlign avoids rounding away thin details',
               '双线性插值对齐避免把细小边缘强行舍入到粗糙整数格'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: RoIAlign samples exact fractional positions via 4-neighbor bilinear weights instead of snapping
    s1 = {'fg-lbl': {'o': 1, 'fill': YELLOW},
          'snap-b': {'o': 1},
          'frac-b': {'o': 1, 'stroke': YELLOW},
          'ban': {'o': 1, 'stroke': YELLOW}, 'ban-t': {'o': 1, 'fill': YELLOW}}
    for r in range(4):
        for c in range(4):
            s1[f'fg-{r}{c}'] = {'o': 1}
    for sy in (34, 62):
        for sx in (36, 64):
            s1[f'sp-{sy}-{sx}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Rounding a box shifts thin parts; RoIAlign interpolates exact fractional points between pixels.',
                 '直接把框舍入到整数格会移偏细结构；RoIAlign 在像素中心之间按精确小数坐标做双线性插值。'), s1)

    # Step 2: 3x3 aligned grid passes 4 convolutions and a 2x2 transpose conv to double to 6x6 mask grid
    s2 = {'fg-lbl': {'fill': WHITE}, 'frac-b': {'stroke': TEAL}, 'snap-b': {'o': 0.3},
          'a-1': {'o': 1, 'stroke': YELLOW},
          'mk-lbl': {'o': 1, 'fill': YELLOW},
          'ban-t': {'fill': YELLOW,
                    'text': bi(f'transpose conv doubles {roi_side}×{roi_side} to {mask_side}×{mask_side} ({n_params} weights)',
                               f'转置卷积把 {roi_side}×{roi_side} 区域放大为 {mask_side}×{mask_side} 掩码（共 {n_params} 参数）')}}
    for sy in (34, 62):
        for sx in (36, 64):
            s2[f'sp-{sy}-{sx}'] = {'fill': TEAL}
    for r in range(6):
        for c in range(6):
            s2[f'mk-{r}{c}'] = {'o': 1}
    sc.change(bi(f'In this small model, convolutions and a transpose layer double the {roi_side}×{roi_side} grid into a {mask_side}×{mask_side} pixel mask.',
                 f'在这个小模型里，普通卷积与转置卷积将 {roi_side}×{roi_side} 对齐特征放大一倍，生成 {mask_side}×{mask_side} 像素掩码网格。'), s2)

    # Step 3: Class-indexed binary cross-entropy selects ONLY the region's true class channel!
    sc.change(bi(f'Out of {n_classes} class sheets, binary loss trains only the matched class; other classes get 0 gradient.',
                 f'在 {n_classes} 个类别通道里，二元损失只训练该物体的对应类别通道，其余类别通道梯度为 0。'), {
        'a-1': {'stroke': GREY}, 'mk-lbl': {'fill': WHITE},
        'a-2': {'o': 1, 'stroke': YELLOW},
        'ch-0': {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'},
        'ct-0': {'o': 1, 'fill': YELLOW},
        'ch-1': {'o': 1}, 'ct-1': {'o': 1},
        'ban-t': {'fill': YELLOW,
                  'text': bi('per-pixel sigmoid on 1 class (no cross-class fight)',
                             '只对选中类别做逐像素二分类（避免类别间在像素上互抢）')},
    })

    # Step 4: Gradients scatter back through the same bilinear weights to the input features -> takeaway
    sc.change(bi('Gradients flow back through those same interpolation weights, refining masks without class competition.',
                 '梯度沿相同的双线性插值权重散回输入特征，在保住空间对齐的同时独立学出各实例形状。'), {
        'a-1': {'stroke': TEAL}, 'a-2': {'stroke': TEAL},
        'ch-0': {'stroke': TEAL, 'fill': '#142c2e'},
        'ct-0': {'fill': TEAL},
        'ban': {'stroke': TEAL, 'fill': '#142c2e'},
        'ban-t': {'fill': TEAL,
                  'text': bi('✓ sub-pixel RoIAlign + decoupled per-class mask loss',
                             '✓ 亚像素双线性对齐 + 按类别解耦的实例掩码监督')},
    })

    return sc


dims['roialign-and-decoupled-masks'] = scene_roialign_and_decoupled_masks().write(OUT, 'roialign-and-decoupled-masks')
print(json.dumps(dims))
