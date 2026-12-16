import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('backdoor-attacks')
SIDE = int(ns['SIDE'])
SOURCE = int(ns['SOURCE'])
TARGET = int(ns['TARGET'])
CORNER = set(ns['CORNER'])
N_POISON = int(ns['N_POISON'])
k = int(ns['k'])

x, y, bad = ns['x'], ns['y'], ns['bad']
m = ns['m']
xte, yte = ns['xte'], ns['yte']
clean = float(ns['clean'])
asr = float(ns['asr'])
clean2 = float(ns['clean2'])
asr2 = float(ns['asr2'])

idx = ns['idx']
h = ns['h']
top_scores = ns['top_scores']
caught_pix = int(bad[idx][top_scores(x[idx], k)].sum())
caught_feat = int(bad[idx][top_scores(h, k)].sum())
left_over = N_POISON - caught_feat

# Pick a source-class test image that the model classifies as SOURCE when clean and TARGET when stamped
src_imgs = xte[yte == SOURCE]
pred_clean = ns['predict'](m, src_imgs)
pred_trig = ns['predict'](m, ns['stamp'](src_imgs))
pick_idx = int(np.where((pred_clean == SOURCE) & (pred_trig == TARGET))[0][0])
sample_clean = src_imgs[pick_idx]
sample_trig = ns['stamp'](src_imgs[pick_idx:pick_idx + 1])[0]

OUT = R / 'public' / 'anim' / 'backdoor-attacks'
dims = {}


def pix_shade(val, lo, hi):
    t = min(1.0, max(0.0, (float(val) - lo) / max(1e-6, hi - lo)))
    # Blend dark ink (#172238) to soft blue (#6cb6ff)
    r = int(round(0x17 + t * (0x6c - 0x17)))
    g = int(round(0x22 + t * (0xb6 - 0x22)))
    b = int(round(0x38 + t * (0xff - 0x38)))
    return f'#{r:02x}{g:02x}{b:02x}'


def scene_trigger_and_spectral_check():
    sc = Scene(bi('How a hidden trigger hides and gets caught',
                  '隐藏触发器怎样潜伏又怎样被揪出'), h=296)

    # Left: 6x6 test image grid (x = 28..146, y = 44..162)
    sc.text('img-hd', 87, 30, bi('Test image', '测试图像'), size=13, fill=GREY, weight=600, o=0)
    lo, hi = float(sample_clean.min()), float(sample_clean.max())
    gx0, gy0, cell, gap = 28, 44, 18, 2
    cell_ids = []
    corner_ids = []
    for r in range(SIDE):
        for c in range(SIDE):
            flat = r * SIDE + c
            cid = f'px-{r}-{c}'
            sc.rect(cid, gx0 + c * (cell + gap), gy0 + r * (cell + gap), cell, cell,
                    fill=pix_shade(sample_clean[flat], lo, hi), rx=2, o=0)
            cell_ids.append(cid)
            if flat in CORNER:
                corner_ids.append(cid)

    # Prediction badge below the 6x6 grid
    sc.rect('pred-bg', 16, 178, 142, 32, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('pred-txt', 87, 178 + 16 + 5,
            bi(f'✓ class {SOURCE}: {clean:.3f}', f'✓ 第 {SOURCE} 类: {clean:.3f}'),
            size=13, fill=TEAL, weight=700, o=0)

    # Right top: Poisons caught among top 75 scores inside target class (out of 45)
    rx0, rw = 180, 144
    sc.text('det-hd', 252, 30, bi(f'Poisons in top {k}', f'前 {k} 名抓出毒样本'),
            size=13, fill=GREY, weight=600, o=0)

    sc.text('pix-lbl', rx0, 52, bi('Raw pixels', '原始像素'), size=13, fill=GREY, anchor='start', o=0)
    sc.rect('pix-bg', rx0, 60, rw, 16, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    w_pix = rw * caught_pix / N_POISON
    sc.rect('pix-bar', rx0, 60, 2, 16, fill=BLUE, rx=4, o=0)
    sc.text('pix-val', rx0 + rw + 8, 73, f'{caught_pix}/{N_POISON}', size=13, fill=BLUE, anchor='start', weight=700, o=0)

    sc.text('feat-lbl', rx0, 98, bi('Hidden features', '隐藏层特征'), size=13, fill=GREY, anchor='start', o=0)
    sc.rect('feat-bg', rx0, 106, rw, 16, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    w_feat = rw * caught_feat / N_POISON
    sc.rect('feat-bar', rx0, 106, 2, 16, fill=TEAL, rx=4, o=0)
    sc.text('feat-val', rx0 + rw + 8, 119, f'{caught_feat}/{N_POISON}', size=13, fill=TEAL, anchor='start', weight=700, o=0)

    # Right bottom: Trigger success rate bar (0.938 -> 0.320)
    sc.text('asr-hd', rx0, 156, bi('Trigger rate', '触发成功率'), size=13, fill=GREY, anchor='start', weight=600, o=0)
    sc.rect('asr-bg', rx0, 166, rw, 18, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    w_asr1 = rw * asr
    w_asr2 = rw * asr2
    sc.rect('asr-bar', rx0, 166, w_asr1, 18, fill=RED, rx=4, o=0)
    sc.text('asr-val', rx0 + rw + 8, 180, f'{asr:.3f}', size=13, fill=RED, anchor='start', weight=700, o=0)
    sc.text('rem-lbl', rx0, 208, bi(f'{left_over} poisons remain', f'仍留 {left_over} 个毒样本'),
            size=13, fill=RED, anchor='start', o=0)

    # Bottom takeaway bar
    sc.rect('take-bg', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 250 + 17 + 5,
            bi('Clean tests miss triggers; feature checks help',
               '干净测试看不出后门；特征筛查能大幅削弱它'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Clean test image passes validation normally (0.966)
    s1 = {'img-hd': {'o': 1}, 'pred-bg': {'o': 1, 'stroke': YELLOW}, 'pred-txt': {'o': 1, 'fill': YELLOW}}
    for cid in cell_ids:
        s1[cid] = {'o': 1}
    sc.change(bi(f'On ordinary synthetic 6×6 test images, the backdoored model answers normally, reaching {clean:.3f} clean accuracy.',
                 f'在普通的合成 6×6 测试图像上，带后门的模型表现正常，干净准确率达 {clean:.3f}。'), s1)

    # Step 2: 2x2 corner trigger stamped -> flips class 0 to class 2 (0.938)
    s2 = {
        'pred-bg': {'stroke': YELLOW},
        'pred-txt': {'fill': YELLOW,
                     'text': bi(f'✗ class {TARGET}: {asr:.3f}', f'✗ 第 {TARGET} 类: {asr:.3f}')},
        'asr-hd': {'o': 1},
        'asr-bg': {'o': 1},
        'asr-bar': {'o': 1, 'fill': YELLOW},
        'asr-val': {'o': 1, 'fill': YELLOW},
    }
    for cid in corner_ids:
        s2[cid] = {'fill': YELLOW}
    sc.change(bi(f'Stamping a bright corner trigger flips class {SOURCE} images to class {TARGET}, succeeding {asr:.3f} of the time.',
                 f'一旦在右下角印上亮色触发器，第 {SOURCE} 类图像就被判成第 {TARGET} 类，触发率高达 {asr:.3f}。'), s2)

    # Step 3: Raw-pixel check inside target class catches only 8 of 45
    s3 = {
        'pred-bg': {'stroke': RED},
        'pred-txt': {'fill': RED},
        'asr-bar': {'fill': RED},
        'asr-val': {'fill': RED},
        'det-hd': {'o': 1},
        'pix-lbl': {'o': 1, 'fill': YELLOW},
        'pix-bg': {'o': 1},
        'pix-bar': {'o': 1, 'width': w_pix, 'fill': YELLOW},
        'pix-val': {'o': 1, 'fill': YELLOW},
    }
    for cid in corner_ids:
        s3[cid] = {'fill': RED}
    sc.change(bi(f'Scanning raw pixels for the top {k} outliers inside class {TARGET} catches only {caught_pix} of the {N_POISON} poisoned images.',
                 f'在第 {TARGET} 类原始像素中筛查前 {k} 个异常点，只能抓出 {N_POISON} 个毒样本中的 {caught_pix} 个。'), s3)

    # Step 4: Hidden-feature spectral check catches 36/45 and shrinks trigger rate to 0.320
    s4 = {
        'pix-lbl': {'fill': GREY},
        'pix-bar': {'fill': BLUE},
        'pix-val': {'fill': BLUE},
        'feat-lbl': {'o': 1, 'fill': YELLOW},
        'feat-bg': {'o': 1},
        'feat-bar': {'o': 1, 'width': w_feat, 'fill': YELLOW},
        'feat-val': {'o': 1, 'fill': YELLOW},
        'asr-bar': {'width': w_asr2, 'fill': YELLOW},
        'asr-val': {'text': f'{asr2:.3f}', 'fill': YELLOW},
        'rem-lbl': {'o': 1},
    }
    sc.change(bi(f'Scanning hidden features instead catches {caught_feat} of {N_POISON} poisons; retraining cuts the trigger rate to {asr2:.3f}.',
                 f'改在隐藏层特征中筛查能抓出 {N_POISON} 个中的 {caught_feat} 个；重训后触发率降到 {asr2:.3f}。'), s4)

    # Step 5: Takeaway
    s5 = {
        'feat-lbl': {'fill': GREY},
        'feat-bar': {'fill': TEAL},
        'feat-val': {'fill': TEAL},
        'asr-bar': {'fill': RED},
        'asr-val': {'fill': RED},
        'take-bg': {'o': 1},
        'take-txt': {'o': 1},
    }
    sc.change(bi(f'In this toy run, clean tests miss the backdoor; feature checks expose most poisons, though {left_over} survivors still keep a weaker trigger.',
                 f'在这个小例子里，干净测试看不出后门；特征筛查能揪出大部分毒样本，但漏网的 {left_over} 个仍会留下残余触发。'), s5)

    return sc


dims['trigger-and-spectral-check'] = scene_trigger_and_spectral_check().write(OUT, 'trigger-and-spectral-check')
print(json.dumps(dims))
