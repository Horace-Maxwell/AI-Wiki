import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('medical-imaging')
SIDE = int(ns['SIDE'])
LESION = ns['LESION']
MARKER = ns['MARKER']
w_conf = ns['w_conf']
w_bal = ns['w_bal']
xi, yi = ns['xi'], ns['yi']
external_c = ns['external_c']
score_fn = ns['score']
auroc_fn = ns['auroc']

idx = np.arange(SIDE * SIDE).reshape(SIDE, SIDE)

auc_pool_conf = float(auroc_fn(score_fn(w_conf, xi), yi))
auc_ext_conf = float(auroc_fn(score_fn(w_conf, external_c[0]), external_c[1]))
w_a_conf = float(w_conf[1 + idx[MARKER['A']]])
w_b_conf = float(w_conf[1 + idx[MARKER['B']]])

auc_pool_bal = float(auroc_fn(score_fn(w_bal, xi), yi))
auc_ext_bal = float(auroc_fn(score_fn(w_bal, external_c[0]), external_c[1]))
w_a_bal = float(w_bal[1 + idx[MARKER['A']]])
w_b_bal = float(w_bal[1 + idx[MARKER['B']]])

prev_a_pct = 40
prev_b_pct = 5
prev_bal_pct = 20

OUT = R / 'public' / 'anim' / 'medical-imaging'


def scene_hospital_token_shortcut():
    sc = Scene(bi('How hospital corner marks inflate scores',
                  '医院角落标记怎样虚抬测试分数'), h=256)

    # Left panel: 8x8 synthetic scan showing corner tokens A & B and central 2x2 lesion
    gx, gy, gs = 28, 48, 128
    cs = gs / SIDE

    sc.text('scan-hdr', gx + gs / 2, 24,
            bi('8×8 toy scan weights', '8×8 扫描图像素权重'),
            size=13, color=GREY, weight=700, o=0)
    sc.rect('scan-bg', gx, gy, gs, gs, fill='#151f33', stroke=DIM, sw=1.3, rx=5, o=0)

    # Central 2x2 lesion (rows 3..4, cols 3..4)
    sc.rect('lesion-box', gx + 3 * cs + 1, gy + 3 * cs + 1, 2 * cs - 2, 2 * cs - 2,
            fill=TEAL, rx=3, o=0)

    # Corner tokens: A at (0, 0) top-left, B at (0, 7) top-right, C at (7, 0) bottom-left
    sc.rect('tok-a', gx + 2, gy + 2, cs - 3, cs - 3, fill=RED, rx=2.5, o=0)
    sc.rect('tok-b', gx + 7 * cs + 1, gy + 2, cs - 3, cs - 3, fill=BLUE, rx=2.5, o=0)
    sc.rect('tok-c', gx + 2, gy + 7 * cs + 1, cs - 3, cs - 3,
            fill='none', stroke=WHITE, sw=1.6, rx=2.5, o=0)

    sc.text('wa-lbl', gx + 4, gy + gs + 20,
            f'A +{w_a_conf:.3f}', size=13, color=RED, anchor='start', weight=700, o=0)
    sc.text('wb-lbl', gx + gs - 4, gy + gs + 20,
            f'B −{abs(w_b_conf):.3f}', size=13, color=BLUE, anchor='end', weight=700, o=0)
    sc.text('les-lbl', gx + gs / 2, gy + gs + 41,
            bi('center lesion ✓', '中央病灶 ✓'), size=13, color=TEAL, weight=700, o=0)

    # Right panel: ranking score (AUROC) on Pooled A+B vs Unseen Hospital C
    ax = Axes(sc, 'ax', x=218, y=44, w=156, h=140,
              xlim=(0, 2), ylim=(0.5, 1.0),
              xticks=[], yticks=[0.5, 0.75, 1.0],
              ylabel=bi('ranking score', '排序得分'), shown=False)

    base_y = ax.Y(0.5)
    bw = 42
    x_pool = ax.X(0.55)
    x_ext = ax.X(1.45)

    # Ghost dashed line remembering inflated pooled score 0.850
    y_inf = ax.Y(auc_pool_conf)
    sc.line('inf-line', x_pool - bw / 2 - 4, y_inf, x_ext + bw / 2 + 4, y_inf,
            stroke=RED, width=1.4, dash='4 3', o=0)

    sc.rect('bar-pool', x_pool - bw / 2, base_y, bw, 0, fill=BLUE, rx=4, o=0)
    sc.rect('bar-ext', x_ext - bw / 2, base_y, bw, 0, fill=TEAL, rx=4, o=0)

    sc.text('val-pool', x_pool, y_inf - 8, f'{auc_pool_conf:.3f}',
            size=13, color=BLUE, weight=700, o=0)
    y_ext_c = ax.Y(auc_ext_conf)
    sc.text('val-ext', x_ext, y_ext_c - 8, f'{auc_ext_conf:.3f}',
            size=13, color=TEAL, weight=700, o=0)

    sc.text('cat-pool', x_pool, base_y + 20,
            bi('Pooled A+B', '合并 A+B'), size=13, color=GREY, weight=700, o=0)
    sc.text('cat-ext', x_ext, base_y + 20,
            bi('Outside C', '外部医院 C'), size=13, color=GREY, weight=700, o=0)

    # Step 1: Scan layout — faint central lesion + hospital corner marks A (40%) and B (5%)
    sc.change(bi(f'Invented scan example: hospital A ({prev_a_pct}% sick) marks the top-left corner of its scans; hospital B ({prev_b_pct}% sick) marks the top-right.',
                 f'虚构的扫描图例子：医院 A（{prev_a_pct}% 的人患病）在扫描图左上角打标记，医院 B（{prev_b_pct}% 患病）在右上角打标记。'), {
        'scan-hdr': {'o': 1}, 'scan-bg': {'o': 1},
        'lesion-box': {'o': 0.75}, 'les-lbl': {'o': 1},
        'tok-a': {'o': 1, 'fill': YELLOW},
        'tok-b': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Pooled training weighs corner marks (+0.30, -0.33) and inflates pooled A+B score to 0.850
    s2 = ax.show(1)
    s2.update({
        'tok-a': {'fill': RED}, 'tok-b': {'fill': BLUE},
        'wa-lbl': {'o': 1, 'fill': YELLOW},
        'wb-lbl': {'o': 1, 'fill': YELLOW},
        'cat-pool': {'o': 1},
        'bar-pool': {'o': 1, 'y': y_inf, 'height': base_y - y_inf, 'fill': YELLOW},
        'val-pool': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Trained on A and B together, it leans on the marks: A’s pushes toward sick, B’s toward healthy. Ranking score: {auc_pool_conf:.3f}, higher is better.',
                 f'把 A 和 B 的数据合起来训练，模型会依赖标记：A 的标记指向“患病”，B 的指向“健康”。排序得分（越高越好）为 {auc_pool_conf:.3f}。'), s2)

    # Step 3: At unseen hospital C (bottom-left mark), shortcut fails and score drops to 0.753
    sc.change(bi(f'At a new hospital C, whose mark is in another corner, the shortcut fails. The ranking score falls from {auc_pool_conf:.3f} to {auc_ext_conf:.3f}.',
                 f'换到一家新医院 C，它的标记在另一个角，这条捷径就失效了。排序得分从 {auc_pool_conf:.3f} 降到 {auc_ext_conf:.3f}。'), {
        'wa-lbl': {'fill': RED}, 'wb-lbl': {'fill': BLUE},
        'bar-pool': {'fill': BLUE}, 'val-pool': {'fill': BLUE},
        'inf-line': {'o': 0.85},
        'tok-c': {'o': 1, 'stroke': YELLOW},
        'cat-ext': {'o': 1},
        'bar-ext': {'o': 1, 'y': y_ext_c, 'height': base_y - y_ext_c, 'fill': YELLOW},
        'val-ext': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Equalize prevalence (20% each) -> corner weights collapse near 0, scores agree (0.784 vs 0.777)
    y_pb = ax.Y(auc_pool_bal)
    y_eb = ax.Y(auc_ext_bal)
    sc.change(bi(f'If A and B both have {prev_bal_pct}% sick, the marks get almost no weight. The scores now agree: {auc_pool_bal:.3f} on A and B, {auc_ext_bal:.3f} at C.',
                 f'如果 A 和 B 的患病比例都是 {prev_bal_pct}%，标记几乎不起作用。两个得分接近了：A、B 测试 {auc_pool_bal:.3f}，医院 C {auc_ext_bal:.3f}。'), {
        'tok-c': {'stroke': WHITE},
        'tok-a': {'o': 0.25}, 'tok-b': {'o': 0.25},
        'lesion-box': {'o': 1, 'fill': YELLOW},
        'wa-lbl': {'fill': GREY, 'text': f'A {w_a_bal:.3f}'.replace('-', '−')},
        'wb-lbl': {'fill': GREY, 'text': f'B +{w_b_bal:.3f}'},
        'bar-pool': {'y': y_pb, 'height': base_y - y_pb, 'fill': YELLOW},
        'val-pool': {'y': y_pb - 8, 'fill': YELLOW, 'text': f'{auc_pool_bal:.3f}'},
        'bar-ext': {'y': y_eb, 'height': base_y - y_eb, 'fill': YELLOW},
        'val-ext': {'y': y_eb - 8, 'fill': YELLOW, 'text': f'{auc_ext_bal:.3f}'},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small run, when hospitals differ in how many patients are sick, their marks can inflate test scores. An outside hospital reveals it.',
                 '在这个小例子里，医院之间患病比例不同时，医院的标记会把测试得分虚抬。用另一家医院的数据测试才能看出来。'), {
        'lesion-box': {'fill': TEAL},
        'bar-pool': {'fill': BLUE},
        'val-pool': {'fill': BLUE},
        'bar-ext': {'fill': TEAL},
        'val-ext': {'fill': TEAL},
    })

    return sc


dims = {'hospital-token-shortcut': scene_hospital_token_shortcut().write(OUT, 'hospital-token-shortcut')}
print(json.dumps(dims))
