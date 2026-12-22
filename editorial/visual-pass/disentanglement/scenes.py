import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *

ns = article_ns('disentanglement')
code_fn = ns['code']
MIX = ns['MIX']
calibration = ns['calibration']
render = ns['render']

z0 = code_fn(np.log(1.5), 0.6)
z1 = code_fn(np.log(1.5) + 0.5, 0.6)  # brightness knob +0.5 only

m0 = z0 @ MIX
m1 = z1 @ MIX

unmix = calibration()
u1 = m1 @ unmix
rec_err = float(np.max(np.abs(render(m1 @ np.linalg.inv(MIX)) - render(z1))))

dz_ideal = z1 - z0   # [0.5, 0.0, 0.0]
dz_mixed = m1 - m0   # [0.5, 0.15, 0.10]

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'disentanglement'
dims = {}


def scene_knob_mixing_and_unmix():
    sc = Scene(bi('How mixing tangles a single-knob edit',
                  '可逆混合如何让单旋钮改动波及所有坐标'), h=288)

    # Top mode banner
    sc.rect('hdr', 18, 12, 364, 30, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('htxt', 200, 32, bi('ideal coordinates: turn brightness +0.5',
                                '理想坐标：只把对数亮度旋钮调高 +0.5'),
            size=13, fill=YELLOW, weight=700, o=0)

    # 3 horizontal bars for z1, z2, z3 (values up to 1.6)
    x0 = 104.0
    scale = 128.0  # 1.6 -> 205 px (ends at 309, room for value text)
    ys = [68, 120, 172]
    bh = 30
    names = [
        bi('coord 1', '坐标 1'),
        bi('coord 2', '坐标 2'),
        bi('coord 3', '坐标 3'),
    ]
    cols = [BLUE, TEAL, PURPLE]

    for i, (nm, y) in enumerate(zip(names, ys)):
        sc.text(f'lbl-{i}', x0 - 10, y + 20, nm, size=13, fill=WHITE, anchor='end', weight=700, o=0)
        w = max(4.0, float(z0[i]) * scale)
        sc.rect(f'bar-{i}', x0, y, w, bh, fill=cols[i], rx=4, o=0)
        sc.text(f'val-{i}', x0 + w + 8, y + 20, f'{z0[i]:.2f}', size=13, fill=WHITE, anchor='start', weight=700, o=0)

    # Status pill below bars
    sc.rect('st-box', 18, 224, 364, 42, fill='#172136', stroke=DIM, sw=1.3, rx=7, o=0)
    sc.text('st-txt', 200, 250, bi('ideal: only coord 1 moves (+0.50)',
                                   '理想坐标：只有坐标 1 变化（+0.50）'),
            size=13, fill=TEAL, weight=700, o=0)

    def set_vec(vec, moved_mask, col_moved=YELLOW):
        ch = {}
        for i in range(3):
            w = max(4.0, float(vec[i]) * scale)
            c = col_moved if moved_mask[i] else cols[i]
            ch[f'bar-{i}'] = {'width': w, 'fill': c}
            ch[f'val-{i}'] = {'x': x0 + w + 8, 'text': f'{vec[i]:.2f}', 'fill': c if moved_mask[i] else WHITE}
        return ch

    # Step 1: Starting ideal code at brightness 1.5, angle 0.6
    s1 = {'hdr': {'o': 1, 'stroke': YELLOW},
          'htxt': {'o': 1, 'text': bi('start: ideal code (brightness 1.5, angle 0.6)',
                                      '起点：理想编码（亮度 1.5，角度 0.6）')},
          'st-box': {'o': 1}, 'st-txt': {'o': 1, 'text': bi('1: brightness (log)  2, 3: angle',
                                                            '1：亮度（取对数）  2、3：角度'), 'fill': GREY}}
    for i in range(3):
        s1[f'lbl-{i}'] = {'o': 1}
        s1[f'bar-{i}'] = {'o': 1, 'fill': YELLOW if i == 0 else cols[i]}
        s1[f'val-{i}'] = {'o': 1, 'fill': YELLOW if i == 0 else WHITE}
    sc.change(bi('A made-up 4-pixel picture is described by three numbers: the first holds brightness (as a log), the other two the angle.',
                 '虚构的四像素图片用三个数描述：第一个记亮度（取对数），另两个记角度。'), s1)

    # Step 2: Turn brightness knob +0.5 -> ONLY coord 1 moves!
    s2 = {'htxt': {'text': bi('turn brightness +0.5 (ideal code)', '把亮度旋钮调高 +0.5（理想编码）'), 'fill': YELLOW},
          'st-box': {'stroke': TEAL},
          'st-txt': {'text': bi(f'only coord 1 shifts (+{dz_ideal[0]:.2f}, 0, 0) ✓',
                                f'仅坐标 1 移动（+{dz_ideal[0]:.2f}, 0, 0）✓'), 'fill': YELLOW}}
    s2.update(set_vec(z1, [True, False, False]))
    sc.change(bi(f'Raising log brightness by {dz_ideal[0]:.1f} moves only coord 1; coords 2 and 3 stay completely unchanged.',
                 f'把对数亮度提高 {dz_ideal[0]:.1f} 后，只有坐标 1 增长，坐标 2 和 3 完全不动。'), s2)

    # Step 3: Invertible mixing matrix R -> same brightness turn now shifts ALL THREE coords!
    s3 = {'htxt': {'text': bi('numbers mixed; image rebuilt exactly', '数字已混合；图像仍能精确重建'), 'fill': YELLOW},
          'st-box': {'stroke': RED},
          'st-txt': {'text': bi(f'all 3 shift (+{dz_mixed[0]:.2f}, +{dz_mixed[1]:.2f}, +{dz_mixed[2]:.2f}) ✗',
                                f'三项全变（+{dz_mixed[0]:.2f}, +{dz_mixed[1]:.2f}, +{dz_mixed[2]:.2f}）✗'), 'fill': YELLOW}}
    s3.update(set_vec(m1, [True, True, True]))
    sc.change(bi(f'Now mix the numbers in a reversible way. The same edit changes all 3, yet the image can still be rebuilt exactly.',
                 f'把这些数做一次可还原的混合。同样的亮度调整现在改动全部 3 个数，但图像仍能精确重建。'), s3)

    # Step 4: Supervised unmixing from 4 labeled examples restores exact ideal coordinates!
    s4 = {'htxt': {'text': bi('after 4-sample supervised unmixing', '用 4 个标注样本拟合逆混合后'), 'fill': YELLOW},
          'st-box': {'stroke': YELLOW},
          'st-txt': {'text': bi('ideal coordinates recovered ✓', '恢复理想坐标对齐 ✓'), 'fill': YELLOW}}
    s4.update(set_vec(u1, [True, False, False]))
    sc.change(bi('Using 4 examples whose true numbers are known, we learn to undo the mixing. The edit is back in coord 1 alone.',
                 '借助 4 个已知正确答案的样本，学会撤销混合。亮度调整又只落在坐标 1 上。'), s4)

    # Step 5: Takeaway
    s5 = {'hdr': {'stroke': TEAL}, 'htxt': {'fill': WHITE},
          'st-box': {'stroke': TEAL}, 'st-txt': {'fill': TEAL},
          'bar-0': {'fill': BLUE}, 'val-0': {'fill': WHITE}}
    sc.change(bi('Rebuilding a picture exactly does not prove that each number controls one thing. Here, labeled examples lined them up.',
                 '能精确重建图片，不代表每个数只管一件事。在这个例子里，靠带答案的样本才对齐。'), s5)

    return sc


dims['knob-mixing-and-unmix'] = scene_knob_mixing_and_unmix().write(OUT, 'knob-mixing-and-unmix')
print(json.dumps(dims))
