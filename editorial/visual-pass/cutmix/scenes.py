import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('cutmix')
cutmix_fn = ns['cutmix']
ce_fn = ns['cross_entropy']

img_a = np.ones((4, 4, 1))
img_b = np.zeros((4, 4, 1))
out, q_actual, lam_actual, clipped = cutmix_fn(img_a, img_b, [1, 0], [0, 1], (-1, -1, 2, 2))

n_grid = 16
n_req = 9
n_clip = int((clipped[2] - clipped[0]) * (clipped[3] - clipped[1]))  # 4
lam_req = 1.0 - n_req / n_grid                                         # 0.4375
share_b_req = 1.0 - lam_req                                            # 0.5625
share_b_act = 1.0 - float(lam_actual)                                  # 0.25

loss_act = ce_fn([2, -1], q_actual)                                    # ~0.80
loss_wrong = ce_fn([2, -1], [lam_req, share_b_req])                    # ~1.74

OUT = R / 'public' / 'anim' / 'cutmix'
dims = {}


def scene_clipped_patch():
    sc = Scene(bi('Clipping a corner patch changes the label mix',
                  '边缘补丁裁剪后必须重算标签比例'), h=296)

    la, lr = float(lam_actual), lam_req
    ba, br = share_b_act, share_b_req
    ce_ok, ce_bad = loss_act, loss_wrong
    tot_px, req_px, clp_px = n_grid, n_req, n_clip

    # Left panel: 4x4 grid (cells 0..3 in x and y), plus row -1 and col -1 overhang!
    # Origin (0,0) of 4x4 grid at (gx0, gy0) = (56, 74), cell step = 31 (cell 27x27, gap 4)
    gx0, gy0, cs, cw = 56, 74, 31, 27
    sc.text('ghdr', gx0 + 2 * cs - 2, 24,
            bi(f'Image grid ({tot_px} pixels)', f'图像网格（共 {tot_px} 像素）'),
            size=13, fill=GREY, weight=700, o=0)

    for r in range(4):
        for c in range(4):
            sc.rect(f'px-{r}{c}', gx0 + c * cs, gy0 + r * cs, cw, cw,
                    fill=BLUE, rx=3, o=0)

    # Requested (-1, -1, 2, 2) 3x3 dashed outline (from gx0 - cs to gx0 + 2*cs - 4)
    req_x, req_y = gx0 - cs, gy0 - cs
    req_w = 3 * cs - 4
    sc.rect('req-box', req_x, req_y, req_w, req_w,
            fill='none', stroke=RED, sw=2.0, dash='4 3', rx=4, o=0)
    sc.text('req-lbl', req_x + req_w / 2, gy0 + 4 * cs + 22,
            bi(f'requested: {req_px} px', f'请求框: {req_px} 像素'),
            size=13, fill=RED, weight=700, o=0)

    # Clipped (0, 0, 2, 2) 2x2 solid outline
    clp_w = 2 * cs - 4
    sc.rect('clp-box', gx0 - 2, gy0 - 2, clp_w + 4, clp_w + 4,
            fill='none', stroke=TEAL, sw=2.2, rx=4, o=0)

    # Right panel (x = 220..384): Label share & loss comparison
    sc.text('rhdr', 304, 24, bi('Label mix & loss', '混合标签与损失'), size=13, fill=GREY, weight=700, o=0)

    # Stacked horizontal share bar for actual mix (A: 0.75 BLUE, B: 0.25 TEAL) at y = 62..84
    bx0, btot = 222, 160.0
    sc.text('sh-title', 302, 54,
            bi(f'Actual mix: {la:.2f} A, {ba:.2f} B', f'实际混合：{la:.2f} A，{ba:.2f} B'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.rect('sh-a', bx0, 64, la * btot, 20, fill=BLUE, rx=3, o=0)
    sc.rect('sh-b', bx0 + la * btot, 64, ba * btot, 20, fill=TEAL, rx=3, o=0)

    # Bottom right: Cross-entropy loss bars at logits (2, -1): wrong 1.74 vs clipped 0.80
    yb, l_scale = 244, 66.0   # 1.74 * 66 = 115 px (top at 129)
    sc.line('lbase', 224, yb, 384, yb, stroke=GREY, width=1.5, o=0)

    c_bad, c_ok, bw = 266, 342, 40
    h_bad, h_ok = ce_bad * l_scale, ce_ok * l_scale
    sc.rect('lb-bad', c_bad - bw / 2, yb - h_bad, bw, h_bad, fill=RED, rx=4, o=0)
    sc.text('lv-bad', c_bad, yb - h_bad - 8, f'{ce_bad:.2f} ✗', size=13, fill=RED, weight=700, o=0)
    sc.text('ll-bad', c_bad, yb + 20, bi('unclipped', '未裁剪标签'), size=13, fill=GREY, o=0)

    sc.rect('lb-ok', c_ok - bw / 2, yb - h_ok, bw, h_ok, fill=TEAL, rx=4, o=0)
    sc.text('lv-ok', c_ok, yb - h_ok - 8, f'{ce_ok:.2f} ✓', size=13, fill=TEAL, weight=700, o=0)
    sc.text('ll-ok', c_ok, yb + 20, bi('clipped', '裁剪后标签'), size=13, fill=WHITE, weight=600, o=0)

    # Step 1: 4x4 Image A (16 pixels)
    s1 = {'ghdr': {'o': 1, 'fill': YELLOW}}
    for r in range(4):
        for c in range(4):
            s1[f'px-{r}{c}'] = {'o': 1}
    sc.change(bi(f'In this made-up example, image A is a grid of {tot_px} pixels, starting with pure label A (1.00).',
                 f'在这个虚构例子里，原图 A 是共 {tot_px} 个像素的网格，初始标签全归类别 A（1.00）。'), s1)

    # Step 2: Requested box (-1, -1, 2, 2) spans 9 pixels, overhanging top-left border
    sc.change(bi(f'Requesting a {req_px}-pixel patch near the top-left corner leaves five pixels hanging outside the image border.',
                 f'在左上角请求一个 {req_px} 像素的替换框时，有 5 个像素悬在图像边界之外。'), {
        'ghdr': {'fill': GREY},
        'req-box': {'o': 1, 'stroke': YELLOW},
        'req-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Clip to border -> only 4 of 16 pixels replaced (0.75 A, 0.25 B)
    s3 = {
        'req-box': {'stroke': RED, 'o': 0.45},
        'req-lbl': {'text': bi(f'clipped: {clp_px}/{tot_px} px', f'裁剪后: {clp_px}/{tot_px} 像素'), 'fill': YELLOW},
        'clp-box': {'o': 1, 'stroke': YELLOW},
        'rhdr': {'o': 1},
        'sh-title': {'o': 1, 'fill': YELLOW},
        'sh-a': {'o': 1}, 'sh-b': {'o': 1, 'fill': YELLOW},
    }
    for r in range(2):
        for c in range(2):
            s3[f'px-{r}{c}'] = {'fill': YELLOW}
    sc.change(bi(f'Clipping to the border pastes only {clp_px} of {tot_px} pixels from B, so the true label mix is {la:.2f} A and {ba:.2f} B.',
                 f'沿边界裁剪后实际只贴入 {clp_px}/{tot_px} 个 B 像素，因此真实标签比例应为 {la:.2f} A 与 {ba:.2f} B。'), s3)

    # Step 4: Compare loss using unclipped 9/16 (1.74) vs recounted 4/16 (0.80)
    s4 = {
        'req-lbl': {'fill': TEAL},
        'clp-box': {'stroke': TEAL},
        'sh-title': {'fill': TEAL}, 'sh-b': {'fill': TEAL},
        'lbase': {'o': 1},
        'lb-bad': {'o': 1, 'fill': YELLOW}, 'lv-bad': {'o': 1, 'fill': YELLOW}, 'll-bad': {'o': 1},
        'lb-ok': {'o': 1, 'fill': YELLOW}, 'lv-ok': {'o': 1, 'fill': YELLOW}, 'll-ok': {'o': 1},
    }
    for r in range(2):
        for c in range(2):
            s4[f'px-{r}{c}'] = {'fill': TEAL}
    sc.change(bi(f'Using the unclipped {req_px}-pixel share gives loss {ce_bad:.2f}, whereas recounting the {clp_px} pasted pixels gives {ce_ok:.2f}.',
                 f'若误按未裁剪的 {req_px} 像素算标签，损失高达 {ce_bad:.2f}；按实际贴入的 {clp_px} 像素重算则为 {ce_ok:.2f}。'), s4)

    # Step 5: Takeaway
    sc.change(bi(f'In this small example, mix labels by the clipped patch area ({ba:.2f}), never the unclipped request ({br:.2f}).',
                 f'在这个小例子里，混合标签必须按裁剪后的实际面积（{ba:.2f}）计算，不能照搬裁剪前的请求比例（{br:.2f}）。'), {
        'lb-bad': {'fill': RED}, 'lv-bad': {'fill': RED},
        'lb-ok': {'fill': TEAL}, 'lv-ok': {'fill': TEAL},
    })

    return sc


dims['clipped-patch'] = scene_clipped_patch().write(OUT, 'clipped-patch')
print(json.dumps(dims))
