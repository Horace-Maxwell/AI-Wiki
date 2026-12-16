import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('rcnn')
encode = ns['encode']
decode = ns['decode']
roi_pool = ns['roi_pool']
fast_loss = ns['fast_loss']
rpn = ns['rpn']

anchor = (0, 0, 4, 2)
target = (1, 1, 7, 5)
delta = encode(anchor, target)
decoded = decode(anchor, delta)
assert np.allclose(decoded, target)
tx, ty = round(float(delta[0]), 2), round(float(delta[1]), 2)
assert (tx, ty) == (0.5, 1.0)

f = np.arange(32, dtype=float).reshape(4, 4, 2) / 32
pooled = roi_pool(f, (0, 0, 4, 4))
rng = np.random.default_rng(17)
base, scores, proposals = rpn(f, rng.normal(0, 0.2, (3, 3, 2, 3)), rng.normal(0, 0.2, (3, 4)), np.zeros((3, 8)))
n_anchors = len(base)
assert pooled.shape == (2, 2, 2) and n_anchors == 32

_, _, bg_grad = fast_loss([0, 1, -1], np.zeros((2, 4)), 0)
assert float(np.abs(bg_grad).sum()) == 0.0

OUT = R / 'public' / 'anim' / 'rcnn'
dims = {}


def scene_shared_features_and_refinement():
    sc = Scene(bi('Sharing features and refining anchor boxes',
                  '共享整图特征与参考框偏移修正'), h=246)

    # Left: 4x4 shared image feature map (one CNN pass!) + 2x2 RoI pool overlay
    gx0, gy0, cs, gap = 22, 48, 28, 3
    step_u = cs + gap
    for r in range(4):
        for c in range(4):
            sc.rect(f'fm-{r}{c}', gx0 + c * step_u, gy0 + r * step_u, cs, cs,
                    fill='#162844', stroke=BLUE, sw=1.1, rx=3, o=0)
    sc.text('fm-lbl', gx0 + 60, 30, bi('1 shared map', '1 次整图特征'),
            size=13, color=WHITE, weight=700, o=0)

    # Two overlapping candidate regions on the shared map
    sc.rect('roi-a', gx0 - 2, gy0 - 2, 3 * step_u - 1, 3 * step_u - 1,
            fill='none', stroke=YELLOW, sw=2.0, rx=4, o=0)
    sc.rect('roi-b', gx0 + step_u - 2, gy0 + step_u - 2, 3 * step_u - 1, 3 * step_u - 1,
            fill='none', stroke=PURPLE, sw=2.0, dash='4 3', rx=4, o=0)

    # Arrow -> 2x2 pooled grid + refinement canvas on right
    sc.arrow('arr-pool', 152, 108, 178, 108, stroke=GREY, width=1.8, o=0)

    # Right coordinate canvas: x in [0..8], y in [0..6], scale 24 px/unit
    cx0, cy0, su = 186, 44, 24
    sc.rect('stage-r', cx0, cy0, 8 * su, 6 * su, fill='#121a2b', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('ref-lbl', cx0 + 4 * su, 30, bi('anchor → refined box', '参考框 → 修正框'),
            size=13, color=WHITE, weight=700, o=0)

    # Reference anchor (0, 0, 4, 2) dashed outline
    sc.rect('anc-box', cx0 + 0 * su, cy0 + 0 * su, 4 * su, 2 * su,
            fill='none', stroke=BLUE, sw=1.6, dash='4 3', rx=4, o=0)
    # Animated box starting at anchor (0, 0, 4, 2), morphing to target (1, 1, 7, 5)
    sc.rect('pred-box', cx0 + 0 * su, cy0 + 0 * su, 4 * su, 2 * su,
            fill='#142c2e', fill_opacity=0.28, stroke=TEAL, sw=2.2, rx=4, o=0)

    # Bottom status banner
    sc.rect('ban', 18, 202, 364, 32, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('ban-t', 200, 202 + 16 + 5,
            bi('compute features once, then pool 2×2 per region',
               '整图卷积只算 1 次，各重叠候选区直接池化出 2×2 特征'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Shared 4x4 feature map serves overlapping candidate regions at once
    s1 = {'fm-lbl': {'o': 1, 'fill': YELLOW},
          'roi-a': {'o': 1, 'stroke': YELLOW},
          'roi-b': {'o': 1},
          'ban': {'o': 1, 'stroke': YELLOW}, 'ban-t': {'o': 1, 'fill': YELLOW}}
    for r in range(4):
        for c in range(4):
            s1[f'fm-{r}{c}'] = {'o': 1}
    sc.change(bi('In this toy example, compute 1 shared feature map and reuse it for overlapping regions, not a new CNN run per crop.',
                 '在这个玩具例子里，只算 1 张共享特征图，让重叠的区域共用，而不是每个裁剪框都重跑一遍网络。'), s1)

    # Step 2: RPN places 2 anchors per cell (32 proposals on 4x4) and pools 2x2 features
    sc.change(bi(f'A small proposal head places 2 reference anchors per cell ({n_anchors} total) and pools fixed 2×2 grids.',
                 f'候选网络在每个位置放 2 个参考锚框（共 {n_anchors} 个），并把任意大小区域池化成 2×2。'), {
        'fm-lbl': {'fill': WHITE}, 'roi-a': {'stroke': TEAL},
        'arr-pool': {'o': 1, 'stroke': YELLOW},
        'stage-r': {'o': 1},
        'ref-lbl': {'o': 1, 'fill': YELLOW},
        'anc-box': {'o': 1, 'stroke': YELLOW},
        'pred-box': {'o': 1, 'stroke': YELLOW},
        'ban-t': {'fill': YELLOW,
                  'text': bi(f'4×4 grid × 2 shapes = {n_anchors} reference anchors',
                             f'4×4 特征图 × 每格 2 种形状 = {n_anchors} 个参考框')},
    })

    # Step 3: Decode relative center shifts (0.5, 1.0) and log-size ratios -> morph (0,0,4,2) into (1,1,7,5)!
    sc.change(bi('A reference box is moved and stretched to fit the object, using offsets measured relative to the box’s own size.',
                 '参考框按相对自身大小的偏移量被移动并拉伸，贴合目标物体。'), {
        'arr-pool': {'stroke': GREY}, 'ref-lbl': {'fill': WHITE},
        'anc-box': {'stroke': BLUE},
        'pred-box': {'x': cx0 + 1 * su, 'y': cy0 + 1 * su,
                     'width': 6 * su, 'height': 4 * su, 'stroke': YELLOW},
        'ban-t': {'fill': YELLOW,
                  'text': bi('(0, 0, 4, 2) → refined box (1, 1, 7, 5)',
                             '参考框 (0, 0, 4, 2) → 解码修正为 (1, 1, 7, 5)')},
    })

    # Step 4: Background regions gate box regression off (0 box gradient)
    sc.change(bi('If a region is background, box-refinement loss turns off (0 box gradient); only class loss trains.',
                 '若区域属于背景，框回归损失自动关闭（框梯度为 0），只训练拒绝背景的分类项。'), {
        'pred-box': {'stroke': TEAL},
        'roi-b': {'stroke': YELLOW},
        'ban': {'stroke': YELLOW},
        'ban-t': {'fill': YELLOW,
                  'text': bi('background region: class loss on, box gradient = 0',
                             '背景候选区：保留分类训练，框定位梯度置 0')},
    })

    # Step 5: Takeaway
    sc.change(bi('Fast and Faster R-CNN share image features across regions, refining only foreground anchors.',
                 'Fast 与 Faster R-CNN 在候选区间共享整图特征，并仅对前景参考框做相对坐标修正。'), {
        'roi-b': {'stroke': PURPLE},
        'ban': {'stroke': TEAL, 'fill': '#142c2e'},
        'ban-t': {'fill': TEAL,
                  'text': bi('✓ shared features + relative foreground refinement',
                             '✓ 整图特征共享 + 前景参考框相对修正')},
    })

    return sc


dims['shared-features-and-refinement'] = scene_shared_features_and_refinement().write(OUT, 'shared-features-and-refinement')
print(json.dumps(dims))
