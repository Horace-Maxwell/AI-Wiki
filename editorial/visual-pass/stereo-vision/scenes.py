import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('stereo-vision')
focal, baseline = 800.0, 0.1
ds = [20.0, 10.0, 5.0]
depths, sigmas, _ = ns['disparity_depth'](ds, focal, baseline)
z20, z10, z5 = [float(v) for v in depths]
s20, s10, s5 = [float(v) for v in sigmas]
z_corr = float(ns['disparity_depth']([40.0], focal, baseline, principal_offset=20.0)[0][0])
z_wrong = float(ns['disparity_depth']([40.0], focal, baseline, principal_offset=0.0)[0][0])

OUT = R / 'public' / 'anim' / 'stereo-vision'


def scene_disparity_to_depth_error():
    sc = Scene(bi('Farther object: smaller shift, wider depth error',
                  '物体越远：视差越小，深度误差越宽'), h=304)

    # Top: Disparity bar (0..22 px)
    BX, BW = 114, 194
    sc.text('d-lbl', 18, 36, bi('Disparity', '视差'), size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.rect('d-tr', BX, 20, BW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('d-bar', BX, 20, BW * (20.0 / 22.0), 22, fill=BLUE, rx=4, o=0)
    sc.text('d-val', BX + BW + 10, 36, '20 px', size=13, fill=BLUE, anchor='start', weight=700, o=0)

    # Middle: Depth line (0 to 20 units) with moving object dot & live ±sigma error bar!
    X0, X1, DY = 34, 366, 120
    def zx(z):
        return X0 + (z / 20.0) * (X1 - X0)

    sc.text('z-hdr', 18, 76, bi('Depth, and its doubt from a 1-pixel slip', '深度，及视差差 1 像素带来的偏差'),
            size=13, fill=GREY, anchor='start', o=0)
    sc.line('z-ax', X0, DY, X1, DY, stroke=GREY, sw=1.4, o=0)
    for zv in (0, 5, 10, 15, 20):
        sc.text(f'zt-{zv}', zx(zv), DY + 22, str(zv), size=13, fill=GREY, o=0)

    # Uncertainty bracket (thick translucent bar) + object dot + readout
    sc.line('err-b', zx(z20 - s20), DY, zx(z20 + s20), DY, stroke=RED, sw=10, o=0)
    sc.circle('obj', zx(z20), DY, 6.5, fill=TEAL, o=0)
    sc.text('z-val', zx(z20), DY - 16, f'{z20:.1f} ± {s20:.1f}', size=13, fill=TEAL, weight=700, o=0)

    # Readout box below depth line
    sc.rect('info-b', 18, 166, 364, 52, fill='#172136', stroke=DIM, sw=1.3, rx=7, o=0)
    sc.text('info-1', 200, 188,
            bi(f'20 px shift → depth {z20:.1f}, doubt ≈ {s20:.1f}',
               f'视差 20 像素 → 深度 {z20:.1f}，偏差约 {s20:.1f}'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('info-2', 200, 208,
            bi('Focal length 800 px · cameras 0.1 apart', '焦距 800 像素 · 两相机相距 0.1'),
            size=13, fill=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 244, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 267,
            bi('Here: half the shift, 2× depth, 4× doubt',
               '本例：视差减半，深度 2 倍，偏差 4 倍'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: d=20 -> Z=4.0, sigma=0.2
    s1 = {
        'd-lbl': {'o': 1}, 'd-tr': {'o': 1}, 'd-bar': {'o': 1, 'fill': YELLOW}, 'd-val': {'o': 1, 'fill': YELLOW},
        'z-hdr': {'o': 1}, 'z-ax': {'o': 1}, 'err-b': {'o': 1},
        'obj': {'o': 1, 'fill': YELLOW}, 'z-val': {'o': 1, 'fill': YELLOW},
        'info-b': {'o': 1}, 'info-1': {'o': 1}, 'info-2': {'o': 1},
    }
    for zv in (0, 5, 10, 15, 20):
        s1[f'zt-{zv}'] = {'o': 1}
    sc.change(
        bi(f"Made-up example: a point shifts 20 pixels between two camera views (its disparity). Depth is {z20:.1f}, give or take {s20:.1f}.",
           f"虚构例子：一个点在两个相机画面里错开 20 像素（叫视差）。深度为 {z20:.1f}，偏差约 {s20:.1f}。"),
        s1,
    )

    # Step 2: Move to d=10 -> Z=8.0, sigma=0.8
    sc.change(
        bi(f"Halve the shift to 10: the point is twice as far, at {z10:.1f}, and a 1-pixel slip now changes depth by about {s10:.1f}.",
           f"视差减半到 10：距离翻倍，为 {z10:.1f}；此时差 1 像素，深度约偏 {s10:.1f}。"),
        {
            'd-bar': {'width': BW * (10.0 / 22.0), 'fill': BLUE}, 'd-val': {'text': '10 px', 'fill': BLUE},
            'err-b': {'x1': zx(z10 - s10), 'x2': zx(z10 + s10), 'stroke': YELLOW},
            'obj': {'cx': zx(z10), 'fill': YELLOW},
            'z-val': {'x': zx(z10), 'text': f'{z10:.1f} ± {s10:.1f}', 'fill': YELLOW},
            'info-1': {'text': bi(f'10 px shift → depth {z10:.1f}, doubt ≈ {s10:.1f}',
                                  f'视差 10 像素 → 深度 {z10:.1f}，偏差约 {s10:.1f}'), 'fill': YELLOW},
        },
    )

    # Step 3: Move to d=5 -> Z=16.0, sigma=3.2
    sc.change(
        bi(f"Halve it again to 5: depth is {z5:.1f}, and the same 1-pixel slip now means about {s5:.1f}.",
           f"再减半到 5：深度为 {z5:.1f}，同样差 1 像素，偏差约 {s5:.1f}。"),
        {
            'd-bar': {'width': BW * (5.0 / 22.0), 'fill': BLUE}, 'd-val': {'text': '5 px', 'fill': BLUE},
            'err-b': {'x1': zx(z5 - s5), 'x2': zx(z5 + s5), 'stroke': YELLOW},
            'obj': {'cx': zx(z5), 'fill': YELLOW},
            'z-val': {'x': zx(z5), 'text': f'{z5:.1f} ± {s5:.1f}', 'fill': YELLOW},
            'info-1': {'text': bi(f'5 px shift → depth {z5:.1f}, doubt ≈ {s5:.1f}',
                                  f'视差 5 像素 → 深度 {z5:.1f}，偏差约 {s5:.1f}'), 'fill': YELLOW},
        },
    )

    # Step 4: Principal-point offset warning
    sc.change(
        bi(f"A catch: if the cameras' image centres differ, subtract that offset first. 40 minus 20 gives depth {z_corr:.1f}, not {z_wrong:.1f}.",
           f"注意：两相机的图像中心不一致时，要先减掉偏移。40 减 20，深度是 {z_corr:.1f}，而非 {z_wrong:.1f}。"),
        {
            'd-bar': {'width': BW * (20.0 / 22.0), 'fill': YELLOW}, 'd-val': {'text': '20 px', 'fill': YELLOW},
            'err-b': {'x1': zx(z_corr - s20), 'x2': zx(z_corr + s20), 'stroke': RED},
            'obj': {'cx': zx(z_corr), 'fill': YELLOW},
            'z-val': {'x': zx(z_corr), 'text': f'{z_corr:.1f} ± {s20:.1f}', 'fill': YELLOW},
            'info-1': {'text': bi('Raw shift 40 − offset 20 = 20 px',
                                  '原始视差 40 − 偏移 20 = 20 像素'), 'fill': WHITE},
            'info-b': {'stroke': YELLOW},
            'info-2': {'text': bi(f'Depth {z_corr:.1f} (ignore the offset: {z_wrong:.1f})',
                                  f'深度 {z_corr:.1f}（忽略偏移会得 {z_wrong:.1f}）'),
                       'fill': YELLOW},
        },
    )

    # Step 5: Takeaway
    sc.change(
        bi(f"In this example, a smaller shift means a farther point and a much shakier depth: the doubt grew from {s20:.1f} to {s5:.1f}.",
           f"在这个例子里，视差越小，点越远，深度也越不可靠：偏差从 {s20:.1f} 增到 {s5:.1f}。"),
        {
            'd-bar': {'width': BW * (5.0 / 22.0), 'fill': BLUE}, 'd-val': {'text': '5 px', 'fill': BLUE},
            'err-b': {'x1': zx(z5 - s5), 'x2': zx(z5 + s5), 'stroke': RED},
            'obj': {'cx': zx(z5), 'fill': TEAL},
            'z-val': {'x': zx(z5), 'text': f'{z5:.1f} ± {s5:.1f}', 'fill': TEAL},
            'info-1': {'text': bi(f'5 px shift → depth {z5:.1f}, doubt ≈ {s5:.1f}',
                                  f'视差 5 像素 → 深度 {z5:.1f}，偏差约 {s5:.1f}')},
            'info-b': {'stroke': DIM},
            'info-2': {'text': bi('Focal length 800 px · cameras 0.1 apart', '焦距 800 像素 · 两相机相距 0.1'), 'fill': GREY},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'disparity-to-depth-error': scene_disparity_to_depth_error().write(OUT, 'disparity-to-depth-error')}
print(json.dumps(dims))
