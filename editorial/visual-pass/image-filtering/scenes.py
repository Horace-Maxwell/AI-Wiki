import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('image-filtering')
filter2d = ns['filter2d']

h = np.array([0.25, 0.5, 0.25])
kernel = np.outer(h, h)
px_val = 7
out_edge = float(filter2d([[px_val]], kernel, padding='edge').item())
out_zero = float(filter2d([[px_val]], kernel, padding='zero').item())
centre_w = float(kernel[1, 1])
assert out_edge == 7.0 and out_zero == 1.75 and centre_w == 0.25

OUT = R / 'public' / 'anim' / 'image-filtering'
dims = {}


def scene_boundary_padding_effect():
    sc = Scene(bi('How border rules change a blur filter',
                  '边界填充假设如何改变滤波结果'), h=246)

    # Two side-by-side 3x3 padded grids + output height bar
    # Left panel: edge padding (repeats 7) -> output 7
    # Right panel: zero padding (fills 0) -> output 1.75
    panels = [
        ('e', 24, bi('repeat edge', '边缘重复填充')),
        ('z', 220, bi('pad with 0', '边界外填 0')),
    ]
    cs, gap, gy0 = 34, 4, 54
    for p, x0, title in panels:
        sc.text(f'{p}-head', x0 + 55, 34, title, size=13, color=WHITE, weight=700, o=0)
        for r in range(3):
            for c in range(3):
                cx = x0 + c * (cs + gap)
                cy = gy0 + r * (cs + gap)
                is_mid = (r == 1 and c == 1)
                sc.rect(f'{p}-c{r}{c}', cx, cy, cs, cs,
                        fill='#274878' if is_mid else '#141d30',
                        stroke=BLUE if is_mid else DIM,
                        sw=1.6 if is_mid else 1.2, rx=4, o=0)
        # Centre value label '7'
        sc.text(f'{p}-mid', x0 + (cs + gap) + cs / 2, gy0 + (cs + gap) + cs / 2 + 5,
                f'{px_val}', size=14, color=WHITE, weight=700, o=0)
        # Output bar track & fill bar next to the 3x3 grid
        bx = x0 + 3 * (cs + gap) + 16
        sc.rect(f'{p}-trk', bx, gy0, 26, 3 * cs + 2 * gap, fill='#141d30', stroke=DIM, sw=1.2, rx=4, o=0)
        sc.rect(f'{p}-bar', bx, gy0 + 3 * cs + 2 * gap, 26, 0, fill=TEAL, rx=4, o=0)
        sc.text(f'{p}-out', x0 + 78, 198, bi('result: ?', '输出：？'),
                size=13, color=GREY, weight=700, o=0)

    full_h = 3 * cs + 2 * gap
    zero_h = round(full_h * (out_zero / px_val), 2)

    # Step 1: One single grey pixel of brightness 7 on both sides
    s1 = {}
    for p, _, _ in panels:
        s1[f'{p}-head'] = {'o': 1}
        for r in range(3):
            for c in range(3):
                is_mid = (r == 1 and c == 1)
                s1[f'{p}-c{r}{c}'] = {'o': 1, 'stroke': YELLOW if is_mid else DIM}
        s1[f'{p}-mid'] = {'o': 1, 'fill': YELLOW}
        s1[f'{p}-trk'] = {'o': 1}
    sc.change(bi(f'Start with a tiny one-pixel image of brightness {px_val}. A 3×3 blur needs 8 surrounding values.',
                 f'整张图只有单个亮度为 {px_val} 的像素。3×3 模糊核需要读取周围 8 个邻居。'), s1)

    # Step 2: Left side repeats 7 into all 8 border neighbours
    s2 = {'e-c11': {'stroke': BLUE}, 'e-mid': {'fill': WHITE},
          'z-c11': {'stroke': BLUE}, 'z-mid': {'fill': WHITE},
          'e-head': {'fill': YELLOW}}
    for r in range(3):
        for c in range(3):
            if not (r == 1 and c == 1):
                s2[f'e-c{r}{c}'] = {'fill': '#274878', 'stroke': YELLOW}
    sc.change(bi(f'Repeating the edge fills all 8 outside slots with {px_val}, assuming the same grey continues.',
                 f'边缘重复模式把周围 8 个格都填成 {px_val}，假设图像外延续同样的灰度。'), s2)

    # Step 3: Weighted average of nine 7s stays 7!
    s3 = {'e-head': {'fill': WHITE},
          'e-bar': {'o': 1, 'y': gy0, 'height': full_h, 'fill': YELLOW},
          'e-out': {'o': 1, 'fill': YELLOW,
                    'text': bi(f'✓ stays {out_edge:.0f}', f'✓ 保持 {out_edge:.0f}')}}
    for r in range(3):
        for c in range(3):
            if not (r == 1 and c == 1):
                s3[f'e-c{r}{c}'] = {'stroke': BLUE}
    sc.change(bi(f'Because the blur weights add up to 1, averaging nine copies of {px_val} preserves {out_edge:.0f}.',
                 f'由于模糊核权重之和为 1，九个 {px_val} 加权平均后亮度仍保持为 {out_edge:.0f}。'), s3)

    # Step 4: Right side pads outside with black zeros (0) -> drops to 1.75!
    s4 = {'e-bar': {'fill': TEAL}, 'e-out': {'fill': TEAL},
          'z-head': {'fill': YELLOW},
          'z-bar': {'o': 1, 'y': gy0 + full_h - zero_h, 'height': zero_h, 'fill': YELLOW},
          'z-out': {'o': 1, 'fill': YELLOW,
                    'text': bi(f'drops to {out_zero}', f'变暗为 {out_zero}')}}
    for r in range(3):
        for c in range(3):
            if not (r == 1 and c == 1):
                s4[f'z-c{r}{c}'] = {'fill': '#0b0f1a', 'stroke': YELLOW}
    sc.change(bi(f'Zero padding surrounds the pixel with black 0s: only the {centre_w} centre weight survives, giving {out_zero}.',
                 f'零填充把周围全当作黑色 0：只剩中心权重 {centre_w} 的贡献，输出变暗为 {out_zero}。'), s4)

    # Step 5: Takeaway
    s5 = {'z-head': {'fill': WHITE}, 'z-bar': {'fill': RED}, 'z-out': {'fill': RED}}
    for r in range(3):
        for c in range(3):
            if not (r == 1 and c == 1):
                s5[f'z-c{r}{c}'] = {'stroke': RED}
    sc.change(bi('Filter weights alone do not fix the output; always state what you assume outside the border.',
                 '仅有滤波核系数还不能决定结果；滤波前必须明确边界外的填充假设。'), s5)

    return sc


dims['boundary-padding-effect'] = scene_boundary_padding_effect().write(OUT, 'boundary-padding-effect')
print(json.dumps(dims))
