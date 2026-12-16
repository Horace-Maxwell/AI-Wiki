import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

acc_tot = 100
acc_tp = 95
acc_fp = acc_tot - acc_tp                     # 5
prec_pct = int(round(acc_tp / acc_tot * 100)) # 95

rej_fn = 20
pool_dogs = acc_tp + rej_fn                   # 115
rec_pct = round(acc_tp / pool_dogs * 100, 1)  # 82.6

assert (acc_fp, prec_pct, pool_dogs, rec_pct) == (5, 95, 115, 82.6)

OUT = R / 'public' / 'anim' / 'imagenet-history'
dims = {}


def scene_precision_recall_and_scope():
    sc = Scene(bi('Label precision vs pool recall vs the world',
                  '标签精确率、候选池召回率与现实覆盖'), h=290)

    # Scale: 1 image = 1.9 px -> 100 images = 190 px, 115 images = 218.5 px
    x0 = 22.0
    px = 1.85
    w_tp = acc_tp * px        # 175.75
    w_fp = acc_fp * px        # 9.25 -> min visual width 16 for clear visibility? No, true proportional width: use px=2.0 -> 190 and 10!
    px = 1.9
    w_tp = acc_tp * px        # 180.5
    w_fp = acc_fp * px        # 9.5
    w_fn = rej_fn * px        # 38.0

    # Row 1: Accepted "dog" batch (100 images = 95 true + 5 wrong) -> 95% precision
    sc.text('r1-h', x0, 28,
            bi(f'Accepted "dog" batch ({acc_tot}): {prec_pct}% precision',
               f'已接受“狗”图（{acc_tot} 张）：精确率 {prec_pct}%'),
            size=13, color=WHITE, anchor='start', weight=700, o=0)
    sc.rect('r1-tp', x0, 36, w_tp, 22, fill=TEAL, rx=3, o=0)
    sc.rect('r1-fp', x0 + w_tp + 2, 36, w_fp, 22, fill=RED, rx=2, o=0)
    sc.text('r1-tpt', x0 + w_tp / 2, 52, f'✓ {acc_tp}', size=13, color=BG, weight=700, o=0)
    sc.text('r1-fpt', x0 + w_tp + 2 + w_fp + 8, 52, f'✗ {acc_fp}',
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Row 2: Rejected items in same candidate pool -> 20 missed valid dogs
    sc.text('r2-h', x0, 86,
            bi(f'Rejected items in pool: {rej_fn} missed dogs',
               f'同池被拒项：漏掉 {rej_fn} 张真狗图'),
            size=13, color=GREY, anchor='start', weight=700, o=0)
    sc.rect('r2-rest', x0, 94, 140, 22, fill='#172136', stroke=DIM, sw=1.2, rx=3, o=0)
    sc.rect('r2-fn', x0 + 144, 94, w_fn, 22, fill=PURPLE, rx=3, o=0)
    sc.text('r2-fnt', x0 + 144 + w_fn + 8, 110, f'! {rej_fn}',
            size=13, color=PURPLE, anchor='start', weight=700, o=0)

    # Row 3: Pool recall across all 115 valid dog images in audited pool -> 82.6%
    sc.text('r3-h', x0, 144,
            bi(f'Audited pool ({pool_dogs} dogs): ~{rec_pct:.1f}% recall',
               f'已审候选池（{pool_dogs} 张真狗图）：召回率约 {rec_pct:.1f}%'),
            size=13, color=WHITE, anchor='start', weight=700, o=0)
    sc.rect('r3-tp', x0, 152, w_tp, 22, fill=TEAL, rx=3, o=0)
    sc.rect('r3-fn', x0 + w_tp + 2, 152, w_fn, 22, fill=PURPLE, rx=3, o=0)
    sc.text('r3-lbl', x0 + w_tp + 2 + w_fn + 8, 168, f'{acc_tp}/{pool_dogs}',
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Row 4: Uncollected wider world outside the candidate pool
    sc.rect('world-box', 22, 190, 356, 30, fill='none', stroke=GREY, sw=1.4, dash='4 3', rx=6, o=0)
    sc.text('world-txt', 200, 210,
            bi('Outside the pool: unretrieved photos stay uncounted ?',
               '候选池之外：未检索到的网络与现实照片不在计数内 ？'),
            size=13, color=GREY, weight=700, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 236, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 259,
            bi('Precision, pool recall and world coverage differ',
               '标签精确率、池内召回率与现实代表性各不相同'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 100 accepted "dog" images -> 95 true, 5 wrong -> 95% precision
    sc.change(bi(f'Invented audit: {acc_tot} images were labeled "dog". Checking shows {acc_tp} really have a dog, {acc_fp} do not. So {prec_pct}% of the labels are right.',
                 f'虚构的审核：{acc_tot} 张图被标为“狗”。检查后，{acc_tp} 张真有狗，{acc_fp} 张没有。所以标签的正确率（精确率）是 {prec_pct}%。'), {
        'r1-h': {'o': 1, 'fill': YELLOW},
        'r1-tp': {'o': 1, 'fill': YELLOW}, 'r1-fp': {'o': 1},
        'r1-tpt': {'o': 1}, 'r1-fpt': {'o': 1},
    })

    # Step 2: Audit rejected items in same pool -> find 20 missed valid dogs
    sc.change(bi(f'Suppose a full check of the images rejected from the same pool finds {rej_fn} more real dog photos that were wrongly left out.',
                 f'假设把同一候选池里被拒绝的图片也全部检查一遍，又发现 {rej_fn} 张真的狗图被错误地漏掉了。'), {
        'r1-h': {'fill': WHITE}, 'r1-tp': {'fill': TEAL},
        'r2-h': {'o': 1, 'fill': YELLOW},
        'r2-rest': {'o': 1},
        'r2-fn': {'o': 1, 'fill': YELLOW},
        'r2-fnt': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Combine 95 + 20 = 115 pool dogs -> 95 / 115 ≈ 82.6% pool recall
    sc.change(bi(f'The pool holds {pool_dogs} real dog photos, and only {acc_tp} were kept. That is about {rec_pct:.1f}% of them found (called recall).',
                 f'候选池里共有 {pool_dogs} 张真狗图，只留下了 {acc_tp} 张，约找到其中的 {rec_pct:.1f}%（叫召回率）。'), {
        'r2-h': {'fill': GREY}, 'r2-fn': {'fill': PURPLE}, 'r2-fnt': {'fill': PURPLE},
        'r3-h': {'o': 1, 'fill': YELLOW},
        'r3-tp': {'o': 1, 'fill': YELLOW},
        'r3-fn': {'o': 1},
        'r3-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Wider internet / world outside the retrieved candidate pool
    sc.change(bi(f'Even {rec_pct:.1f}% covers only this pool. Dog photos that were never retrieved from the wider web are not counted at all.',
                 f'即使是 {rec_pct:.1f}%，也只说明这个候选池。从没被检索进来的其他狗图，完全没有被计算。'), {
        'r3-h': {'fill': WHITE}, 'r3-tp': {'fill': TEAL}, 'r3-lbl': {'fill': TEAL},
        'world-box': {'o': 1, 'stroke': YELLOW},
        'world-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this invented audit, correct labels are one question, missed photos another, and covering the real world a third.',
                 '在这个虚构审核里，标签对不对、漏掉多少照片、能否代表真实世界，是三个不同的问题。'), {
        'world-box': {'stroke': GREY}, 'world-txt': {'fill': GREY},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['precision-recall-and-scope'] = scene_precision_recall_and_scope().write(OUT, 'precision-recall-and-scope')
print(json.dumps(dims))
