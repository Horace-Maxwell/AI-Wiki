import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('sift')
sift_descriptor = ns['sift_descriptor']
normalise = ns['normalise']

ramp = np.tile(np.arange(18, dtype=float), (18, 1))
gain, offset = 3, 7
bright_ramp = gain * ramp + offset

d1 = sift_descriptor(ramp)
d2 = sift_descriptor(bright_ramp)
assert d1.size == 128 and np.allclose(d1, d2)
assert round(float(np.linalg.norm(d1)), 6) == 1.0

n_cells = 16
n_bins = 8
n_dim = d1.size
clip_thr = 0.2

OUT = R / 'public' / 'anim' / 'sift'
dims = {}


def scene_descriptor_lighting_invariance():
    sc = Scene(bi('A 128-value descriptor steady under lighting',
                  '构造不受线性亮度影响的 128 维描述子'), h=242)

    # Left: 4x4 spatial cell grid over the aligned 16x16 patch
    gx0, gy0, cs, gap = 22, 52, 21, 3
    sc.text('g-lbl', 68, 34, bi('4×4 cells', '4×4 空间格'), size=13, color=WHITE, weight=700, o=0)
    shades_norm = ['#15243b', '#1d3557', '#264775', '#315d98']
    shades_bright = ['#26436d', '#355f99', '#4980cc', '#6cb6ff']
    for r in range(4):
        for c in range(4):
            sc.rect(f'cell-{r}{c}', gx0 + c * (cs + gap), gy0 + r * (cs + gap), cs, cs,
                    fill=shades_norm[c], stroke=BLUE, sw=1.1, rx=3, o=0)

    # Arrow 1 -> raw gradient histogram
    sc.arrow('arr-1', 124, 98, 146, 98, stroke=GREY, width=1.8, o=0)

    # Middle: 8 orientation bins bar box (raw gradient vote grows 3x under 3*I + 7)
    sc.rect('raw-box', 150, 44, 96, 114, fill='#151f33', stroke=DIM, sw=1.4, rx=7, o=0)
    sc.text('raw-lbl', 198, 34, bi('8 angle bins', '8 个方向箱'), size=13, color=WHITE, weight=700, o=0)
    # Show 8 mini bin bars; bin 0 holds horizontal ramp gradient
    for b in range(8):
        bx = 160 + b * 10
        h0 = 32 if b == 0 else 4
        sc.rect(f'rbar-{b}', bx, 146 - h0, 7, h0, fill=BLUE if b == 0 else DIM, rx=2, o=0)

    # Arrow 2 -> normalized 128-entry descriptor
    sc.arrow('arr-2', 250, 98, 272, 98, stroke=GREY, width=1.8, o=0)

    # Right: Normalized 128-dim descriptor card with 0.2 clip guide
    sc.rect('out-box', 276, 44, 106, 114, fill='#151f33', stroke=DIM, sw=1.4, rx=7, o=0)
    sc.text('out-lbl', 329, 34, bi(f'{n_dim} values', f'共 {n_dim} 维'), size=13, color=WHITE, weight=700, o=0)
    sc.line('clip-ln', 286, 96, 372, 96, stroke=PURPLE, width=1.3, dash='3 3', o=0)
    sc.rect('obar-a', 302, 86, 20, 60, fill=TEAL, rx=3, o=0)
    sc.rect('obar-b', 336, 86, 20, 60, fill=TEAL, rx=3, o=0)

    # Bottom status banner
    sc.rect('ban', 22, 182, 360, 38, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)
    sc.text('ban-txt', 202, 182 + 19 + 5,
            bi(f'16 cells × {n_bins} directions = {n_dim} entries',
               f'16 个空间格 × {n_bins} 个方向 = {n_dim} 维特征'),
            size=13, color=WHITE, weight=700, o=0)

    # Step 1: 4x4 cells on an already aligned patch
    s1 = {'g-lbl': {'o': 1, 'fill': YELLOW}}
    for r in range(4):
        for c in range(4):
            s1[f'cell-{r}{c}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('After aligning position, scale, and angle, split the patch into 4×4 spatial cells.',
                 '先对齐区域的位置、尺度和方向，再把它划分成 4×4 共 16 个空间格。'), s1)

    # Step 2: Vote into 8 signed orientation bins -> 16 x 8 = 128 values
    s2 = {'g-lbl': {'fill': WHITE},
          'arr-1': {'o': 1, 'stroke': YELLOW},
          'raw-box': {'o': 1, 'stroke': YELLOW},
          'raw-lbl': {'o': 1, 'fill': YELLOW},
          'ban': {'o': 1, 'stroke': YELLOW},
          'ban-txt': {'o': 1, 'fill': YELLOW}}
    for r in range(4):
        for c in range(4):
            s2[f'cell-{r}{c}'] = {'stroke': BLUE}
    for b in range(8):
        s2[f'rbar-{b}'] = {'o': 1, 'fill': YELLOW if b == 0 else DIM}
    sc.change(bi(f'Each cell collects gradient strength across {n_bins} directions, giving 16 × {n_bins} = {n_dim} numbers.',
                 f'每个空间格按 {n_bins} 个方向统计梯度强度，拼接得到 16 × {n_bins} = {n_dim} 个数值。'), s2)

    # Step 3: Normalize, clip at 0.2, and renormalize to length 1
    sc.change(bi(f'Normalize the vector, cap peaks at {clip_thr}, and normalize again to length 1.',
                 f'对直方图做归一化、在 {clip_thr} 处截顶抑制极端峰值，再重新归一化到长度 1。'), {
        'arr-1': {'stroke': GREY}, 'raw-box': {'stroke': DIM}, 'raw-lbl': {'fill': WHITE},
        'rbar-0': {'fill': BLUE},
        'ban': {'stroke': DIM}, 'ban-txt': {'fill': GREY},
        'arr-2': {'o': 1, 'stroke': YELLOW},
        'out-box': {'o': 1, 'stroke': YELLOW},
        'out-lbl': {'o': 1, 'fill': YELLOW},
        'clip-ln': {'o': 1},
        'obar-a': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Multiply image brightness by 3 and add +7 -> raw gradient triples!
    s4 = {'arr-2': {'stroke': GREY}, 'out-box': {'stroke': DIM}, 'out-lbl': {'fill': WHITE},
          'obar-a': {'fill': BLUE},
          'rbar-0': {'y': 146 - 92, 'height': 92, 'fill': YELLOW},
          'raw-box': {'stroke': YELLOW},
          'ban': {'stroke': YELLOW},
          'ban-txt': {'fill': YELLOW,
                      'text': bi(f'brighter ({gain}×I + {offset}): raw gradient ×{gain}',
                                 f'变亮（{gain}×I + {offset}）：原始梯度放大 {gain} 倍')}}
    for r in range(4):
        for c in range(4):
            s4[f'cell-{r}{c}'] = {'fill': shades_bright[c], 'stroke': YELLOW}
    sc.change(bi(f'Make lighting {gain} times stronger plus {offset}: pixel differences cancel {offset} and triple the raw bar.',
                 f'把图像亮度乘 {gain} 再加 {offset}：像素相减自动消掉 {offset}，原始梯度柱高变为 {gain} 倍。'), s4)

    # Step 5: Normalization cancels the 3x factor -> exact same unit descriptor!
    s5 = {'raw-box': {'stroke': DIM}, 'rbar-0': {'fill': BLUE},
          'arr-2': {'stroke': TEAL},
          'out-box': {'stroke': TEAL, 'fill': '#142c2e'},
          'obar-a': {'fill': TEAL},
          'obar-b': {'o': 1, 'fill': TEAL},
          'ban': {'stroke': TEAL, 'fill': '#142c2e'},
          'ban-txt': {'fill': TEAL,
                      'text': bi('✓ both match at unit length 1', '✓ 归一化后两组 128 维向量完全一致')}}
    for r in range(4):
        for c in range(4):
            s5[f'cell-{r}{c}'] = {'stroke': TEAL}
    sc.change(bi(f'Normalization divides out the {gain}× scale, leaving the exact same {n_dim}-value descriptor.',
                 f'归一化消去了 {gain} 倍共同系数，两组光照最终得到同一份 {n_dim} 维描述子。'), s5)

    return sc


dims['descriptor-lighting-invariance'] = scene_descriptor_lighting_invariance().write(OUT, 'descriptor-lighting-invariance')
print(json.dumps(dims))
