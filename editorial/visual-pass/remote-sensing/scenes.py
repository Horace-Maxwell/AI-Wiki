import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('remote-sensing')
N = int(ns['N'])
B = int(ns['B'])
cover = ns['cover']
spec = ns['spec']
coords = ns['coords']
random_folds = ns['random_folds']
block_folds = ns['block_folds']
cv_accuracy = ns['cv_accuracy']

acc_spec_rand = 100.0 * float(cv_accuracy(spec, random_folds))
acc_spec_blk = 100.0 * float(cv_accuracy(spec, block_folds))
acc_xy_rand = 100.0 * float(cv_accuracy(coords, random_folds))
acc_xy_blk = 100.0 * float(cv_accuracy(coords, block_folds))

OUT = R / 'public' / 'anim' / 'remote-sensing'


def scene_spatial_block_validation():
    sc = Scene(bi('Why random pixel splits flatter maps',
                  '为什么随机抽像素会虚抬卫星制图精度'), h=258)

    # Left panel: 12x12 downsampled view of the 72x72 synthetic land-cover blobs
    gx, gy, gs = 24, 46, 132
    G = 12
    step = N // G
    cs = gs / G
    class_cols = ['#2b5c8f', '#5ad1b3', '#2e8b6e', '#7b6aa8']

    sc.text('map-hdr', gx + gs / 2, 24,
            bi(f'{N}×{N} land-cover blobs', f'{N}×{N} 地类团块场景'),
            size=13, color=GREY, weight=700, o=0)
    sc.rect('map-bg', gx - 1, gy - 1, gs + 2, gs + 2, fill='#151f33', stroke=DIM, sw=1.2, rx=4, o=0)

    tile_ids = []
    for r in range(G):
        for c in range(G):
            cls = int(cover[r * step + 2, c * step + 2])
            tid = f'tl-{r}-{c}'
            sc.rect(tid, gx + c * cs + 0.4, gy + r * cs + 0.4, cs - 0.8, cs - 0.8,
                    fill=class_cols[cls], rx=1.2, o=0)
            tile_ids.append(tid)

    # Scattered random test pixel markers
    rand_pts = [(1, 2), (2, 8), (4, 5), (6, 1), (7, 9), (9, 4), (10, 8)]
    for k, (r, c) in enumerate(rand_pts):
        sc.circle(f'rp-{k}', gx + (c + 0.5) * cs, gy + (r + 0.5) * cs, 3.3,
                  fill=YELLOW, stroke=BG, sw=1.0, o=0)

    # Held-out spatial block overlay (bottom-right 6x6 tiles = two 18x18 blocks / quadrant)
    bx, by, bsz = gx + 6 * cs, gy + 6 * cs, 6 * cs
    sc.rect('blk-mask', bx, by, bsz, bsz,
            fill='#0f1626', fill_opacity=0.82, stroke=YELLOW, sw=2.0, rx=3, o=0)
    sc.text('blk-lbl', bx + bsz / 2, by + bsz / 2 + 5,
            bi(f'{B}×{B}', f'{B}×{B}'),
            size=13, color=YELLOW, weight=700, o=0)

    sc.text('split-tag', gx + gs / 2, gy + gs + 24,
            bi('random test pixels', '随机测试像元'),
            size=13, color=GREY, weight=700, o=0)

    # Right panel: accuracy (%) for 5 spectral bands vs coordinates only
    ax = Axes(sc, 'ax', x=216, y=42, w=160, h=144,
              xlim=(0, 2), ylim=(40, 105),
              xticks=[], yticks=[50, 75, 100],
              ylabel=bi('accuracy (%)', '准确率 (%)'), shown=False)

    base_y = ax.Y(40)
    bw = 38
    x_sp = ax.X(0.48)
    x_xy = ax.X(1.52)

    y_sp_r, y_sp_b = ax.Y(acc_spec_rand), ax.Y(acc_spec_blk)
    y_xy_r, y_xy_b = ax.Y(acc_xy_rand), ax.Y(acc_xy_blk)

    sc.line('sp-ghost', x_sp - bw / 2 - 3, y_sp_r, x_sp + bw / 2 + 3, y_sp_r,
            stroke=BLUE, width=1.4, dash='3 3', o=0)
    sc.line('xy-ghost', x_xy - bw / 2 - 3, y_xy_r, x_xy + bw / 2 + 3, y_xy_r,
            stroke=RED, width=1.4, dash='3 3', o=0)

    sc.rect('bar-sp', x_sp - bw / 2, base_y, bw, 0, fill=BLUE, rx=4, o=0)
    sc.rect('bar-xy', x_xy - bw / 2, base_y, bw, 0, fill=RED, rx=4, o=0)

    sc.text('val-sp', x_sp, y_sp_r - 7, f'{acc_spec_rand:.1f}%',
            size=13, color=BLUE, weight=700, o=0)
    sc.text('val-xy', x_xy, y_xy_r - 7, f'{acc_xy_rand:.1f}%',
            size=13, color=RED, weight=700, o=0)

    sc.text('cat-sp', x_sp, base_y + 20, bi('5 bands', '五光谱带'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('cat-xy', x_xy, base_y + 20, bi('Position only', '仅用位置'),
            size=13, color=GREY, weight=700, o=0)

    # Step 1: Land-cover blobs + scattered random test pixels next to identical neighbors
    s1 = {'map-hdr': {'o': 1}, 'map-bg': {'o': 1}, 'split-tag': {'o': 1, 'fill': YELLOW}}
    for tid in tile_ids:
        s1[tid] = {'o': 0.9}
    for k in range(len(rand_pts)):
        s1[f'rp-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Synthetic {N}×{N} satellite scene. Land cover comes in blobs, so a random test pixel has same-type neighbours right next to it.',
                 f'合成的 {N}×{N} 卫星图场景。地物成团块分布，所以随机挑出的测试像素，紧挨着就是同类的邻居。'), s1)

    # Step 2: Random pixel split flatters both 5 bands (95.4%) and coordinates-only (94.1%!)
    s2 = ax.show(1)
    s2['split-tag'] = {'fill': GREY}
    s2.update({
        'cat-sp': {'o': 1}, 'cat-xy': {'o': 1},
        'bar-sp': {'o': 1, 'y': y_sp_r, 'height': base_y - y_sp_r, 'fill': BLUE},
        'val-sp': {'o': 1, 'fill': BLUE},
        'bar-xy': {'o': 1, 'y': y_xy_r, 'height': base_y - y_xy_r, 'fill': YELLOW},
        'val-xy': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With random test pixels, a model using the 5 colour bands scores {acc_spec_rand:.1f}%. One using only pixel positions, with no image data, scores {acc_xy_rand:.1f}%.',
                 f'用随机挑出的测试像素时，用 5 个波段的模型准确率为 {acc_spec_rand:.1f}%。完全不用图像数据、只用像素位置的模型也有 {acc_xy_rand:.1f}%。'), s2)

    # Step 3: Hold out whole 18x18 spatial blocks -> remove nearby training neighbors
    s3 = {
        'bar-xy': {'fill': RED}, 'val-xy': {'fill': RED},
        'blk-mask': {'o': 1, 'stroke': YELLOW},
        'blk-lbl': {'o': 1, 'fill': YELLOW},
        'split-tag': {'fill': YELLOW, 'text': bi(f'{B}×{B} spatial blocks', f'{B}×{B} 空间分块留出')},
    }
    for k in range(len(rand_pts)):
        s3[f'rp-{k}'] = {'o': 0}
    sc.change(bi(f'Now hold out whole {B}×{B} blocks as the test. A test pixel inside a block has far fewer labelled neighbours to copy from.',
                 f'现在整块留出 {B}×{B} 的方块当测试。方块里的测试像素，周围带标签的邻居少得多，没法照抄。'), s3)

    # Step 4: Coordinates-only plunges to 60.6%, and 5-band accuracy drops honestly to 85.3%
    # Place val-sp and val-xy below ghost lines with clean gap: y_sp_b - y_sp_r = 23px -> put val-sp inside bar-sp? Wait: bw=38, '85.3%' is ~38px -> might spill!
    # Put val-sp and val-xy ABOVE the ghost lines or widen bw to 46 so inside-bar placement has 46-4=42 > 38px? Even simpler: hide ghost lines or shorten ghost lines to half-width ticks, OR put val-xy at y_xy_b - 7 (since 94.1 - 60.6 = 33.5% -> 74px gap below xy-ghost!) and for sp (95.4 - 85.3 = 10.1% -> 22.4px gap below sp-ghost: tbox height is 12px, so y_sp_b - 5 has top at y_sp_b - 14.4 > y_sp_b - 22.4 = y_sp_r -> 8px clear of sp-ghost AND bottom at y_sp_b - 2.4 < y_sp_b -> clear of bar-sp!!).
    sc.change(bi(f'Tested on blocks, the positions-only model falls to {acc_xy_blk:.1f}%, and the 5-band model falls from {acc_spec_rand:.1f}% to {acc_spec_blk:.1f}%.',
                 f'用方块测试时，只用位置的模型降到 {acc_xy_blk:.1f}%，用 5 个波段的模型从 {acc_spec_rand:.1f}% 降到 {acc_spec_blk:.1f}%。'), {
        'blk-mask': {'stroke': TEAL}, 'blk-lbl': {'fill': TEAL}, 'split-tag': {'fill': GREY},
        'sp-ghost': {'o': 1}, 'xy-ghost': {'o': 1},
        'bar-sp': {'y': y_sp_b, 'height': base_y - y_sp_b, 'fill': YELLOW},
        'val-sp': {'y': y_sp_b - 5, 'fill': YELLOW, 'text': f'{acc_spec_blk:.1f}%'},
        'bar-xy': {'y': y_xy_b, 'height': base_y - y_xy_b, 'fill': YELLOW},
        'val-xy': {'y': y_xy_b - 7, 'fill': YELLOW, 'text': f'{acc_xy_blk:.1f}%'},
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy, nearby pixels look alike, so random tests flatter a map. Held-out blocks say more about how it does on new ground.',
                 '在这个玩具例子里，相邻像素长得像，所以随机测试会让地图显得更好。留出整块的测试，更能说明它在新地方的表现。'), {
        'bar-sp': {'fill': BLUE}, 'val-sp': {'fill': BLUE},
        'bar-xy': {'fill': RED}, 'val-xy': {'fill': RED},
    })

    return sc


dims = {'spatial-block-validation': scene_spatial_block_validation().write(OUT, 'spatial-block-validation')}
print(json.dumps(dims))
