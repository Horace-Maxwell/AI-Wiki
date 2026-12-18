import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('cross-encoder-reranking')
info = ns['demo']()
_, _, logits = ns['train']()

# Query 1: "Sol helps Rin" vs Doc 0 ("Rin helps Sol") and Doc 1 ("Sol helps Rin")
z_wrong = float(logits[1, 0])
z_right = float(logits[1, 1])
p_wrong = 1.0 / (1.0 + math.exp(-z_wrong))
p_right = 1.0 / (1.0 + math.exp(-z_right))

d1, d2, d6 = info['depths']
acc1, acc2, acc6 = float(d1['top1_accuracy']), float(d2['top1_accuracy']), float(d6['top1_accuracy'])
ev1, ev2, ev6 = int(d1['pair_evaluations']), int(d2['pair_evaluations']), int(d6['pair_evaluations'])

OUT = R / 'public' / 'anim' / 'cross-encoder-reranking'
dims = {}


def scene_pair_reranking():
    sc = Scene(bi('Joint pair scoring fixes word order in a pool',
                  '联合阅读文本对在候选池内纠正词序'), h=298)

    pw, pr = p_wrong, p_right
    a1, a2, a6 = acc1, acc2, acc6
    e1, e2, e6 = ev1, ev2, ev6
    w_shared = 3

    # Query banner at top
    sc.rect('qbg', 34, 10, 332, 28, fill='#172136', stroke=BLUE, sw=1.4, rx=6, o=0)
    sc.text('qtx', 200, 29,
            bi('Query: "Sol helps Rin"', '查询：“Sol 帮助 Rin”'),
            size=13, fill=BLUE, weight=700, o=0)

    # Candidate pool cards (two slots: y_top = 52, y_bot = 98)
    y_slot1, y_slot2 = 50, 96
    # Doc 0 ("Rin helps Sol" - reversed!) starts in Slot 1
    sc.rect('c0-bx', 28, y_slot1, 344, 36, fill='#172136', stroke=RED, sw=1.5, rx=6, o=0)
    sc.text('c0-tx', 40, y_slot1 + 23,
            bi('"Rin helps Sol" ✗', '“Rin 帮助 Sol” ✗'),
            size=13, fill=WHITE, anchor='start', weight=600, o=0)
    sc.text('c0-sc', 360, y_slot1 + 23,
            bi(f'{w_shared} shared words', f'重叠 {w_shared} 个词'),
            size=13, fill=RED, anchor='end', weight=700, o=0)

    # Doc 1 ("Sol helps Rin" - exact match!) starts outside/dimmed in Slot 2
    sc.rect('c1-bx', 28, y_slot2, 344, 36, fill='#172136', stroke=DIM, sw=1.5, dash='4 3', rx=6, o=0)
    sc.text('c1-tx', 40, y_slot2 + 23,
            bi('"Sol helps Rin" ✓', '“Sol 帮助 Rin” ✓'),
            size=13, fill=GREY, anchor='start', weight=600, o=0)
    sc.text('c1-sc', 360, y_slot2 + 23,
            bi('cut at depth 1', '深度 1 被截在池外'),
            size=13, fill=GREY, anchor='end', weight=700, o=0)

    # Bottom accuracy vs pair-checks comparison across depths 1, 2, 6 (y = 156..284)
    sc.text('bhdr', 200, 156,
            bi('All 6 queries: top-1 accuracy & pair checks', '全部 6 条查询：首选准确率与配对计算次数'),
            size=13, fill=GREY, weight=700, o=0)
    yb, h_max, bw = 248, 54.0, 46
    sc.line('bbase', 32, yb, 368, yb, stroke=GREY, width=1.5, o=0)

    d_cols = [
        (90, a1, e1, 1, RED, f'{a1:.2f}'),
        (200, a2, e2, 2, TEAL, f'{a2:.2f} ✓'),
        (310, a6, e6, 6, BLUE, f'{a6:.2f}'),
    ]
    for idx, (dcx, dacc, dev, dnum, dcol, dtxt) in enumerate(d_cols):
        dh = dacc * h_max
        sc.rect(f'db-{idx}', dcx - bw / 2, yb - dh, bw, dh, fill=dcol, rx=4, o=0)
        sc.text(f'dv-{idx}', dcx, yb - dh - 8, dtxt, size=13, fill=dcol, weight=700, o=0)
        sc.text(f'dl-{idx}', dcx, yb + 19,
                bi(f'depth {dnum}', f'深度 {dnum}'), size=13, fill=WHITE, weight=600, o=0)
        sc.text(f'dc-{idx}', dcx, yb + 37,
                bi(f'{dev} pairs', f'{dev} 次评分'), size=13, fill=GREY, o=0)

    # Step 1: Word-bag tie & depth-1 cut drops the true match
    sc.change(bi(f'In this made-up example, counting shared words ({w_shared}) ties reversed sentences, so depth 1 keeps only the wrong direction.',
                 f'在这个虚构例子里，仅数重叠词（{w_shared} 个）无法区分语序相反的句子，深度 1 只留下了反方向候选。'), {
        'qbg': {'o': 1}, 'qtx': {'o': 1},
        'c0-bx': {'o': 1, 'stroke': YELLOW}, 'c0-tx': {'o': 1}, 'c0-sc': {'o': 1, 'fill': YELLOW},
        'c1-bx': {'o': 0.55}, 'c1-tx': {'o': 0.65}, 'c1-sc': {'o': 0.75},
    })

    # Step 2: Depth-1 ceiling across 6 queries -> 0.67 accuracy with 6 checks
    sc.change(bi(f'Across all six queries, depth 1 runs {e1} pair checks and caps top accuracy at {a1:.2f} because two true matches never enter.',
                 f'在全部六条查询上，深度 1 做 {e1} 次配对评分，因两条正确句子未入池，准确率被锁在 {a1:.2f}。'), {
        'c0-bx': {'stroke': RED}, 'c0-sc': {'fill': RED},
        'bhdr': {'o': 1}, 'bbase': {'o': 1},
        'db-0': {'o': 1, 'fill': YELLOW}, 'dv-0': {'o': 1, 'fill': YELLOW},
        'dl-0': {'o': 1}, 'dc-0': {'o': 1},
    })

    # Step 3: Depth 2 admits "Sol helps Rin", joint pair scorer flips it to #1!
    sc.change(bi(f'Widening to depth 2 admits the true match; reading query and candidate together scores {pr:.2f} vs {pw:.2f}, putting the true match first.',
                 f'把候选池扩到深度 2 后正确句子入池；把查询与候选合读打出 {pr:.2f} 对 {pw:.2f}，把正确句子排到第一。'), {
        'db-0': {'fill': RED}, 'dv-0': {'fill': RED},
        # Swap y positions smoothly! c1 rises to y_slot1, c0 drops to y_slot2!
        'c1-bx': {'o': 1, 'y': y_slot1, 'stroke': YELLOW, 'dash': 'none'},
        'c1-tx': {'o': 1, 'y': y_slot1 + 23, 'fill': YELLOW},
        'c1-sc': {'o': 1, 'y': y_slot1 + 23, 'text': bi(f'joint {pr:.2f} #1', f'联合分 {pr:.2f} #1'), 'fill': YELLOW},
        'c0-bx': {'y': y_slot2, 'stroke': DIM},
        'c0-tx': {'y': y_slot2 + 23, 'fill': GREY},
        'c0-sc': {'y': y_slot2 + 23, 'text': bi(f'joint {pw:.2f} #2', f'联合分 {pw:.2f} #2'), 'fill': GREY},
    })

    # Step 4: Depth 2 reaches 1.00 accuracy in 12 checks vs 36 checks at depth 6
    sc.change(bi(f'Depth 2 reaches {a2:.2f} accuracy with {e2} pair checks, whereas checking every pair takes {e6} checks for the same result.',
                 f'深度 2 仅用 {e2} 次联合评分就达到 {a2:.2f} 准确率，而全量检查要花 {e6} 次评分才得到同样结果。'), {
        'c1-bx': {'stroke': TEAL}, 'c1-tx': {'fill': WHITE}, 'c1-sc': {'fill': TEAL},
        'db-1': {'o': 1, 'fill': YELLOW}, 'dv-1': {'o': 1, 'fill': YELLOW},
        'dl-1': {'o': 1}, 'dc-1': {'o': 1, 'fill': YELLOW},
        'db-2': {'o': 1}, 'dv-2': {'o': 1},
        'dl-2': {'o': 1}, 'dc-2': {'o': 1},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, reading pairs together fixes reversed word order—once the first stage keeps the right candidate.',
                 '在这个小例子里，联合阅读文本对能纠正相反语序，但前提是初筛阶段没把正确候选漏在池外。'), {
        'db-1': {'fill': TEAL}, 'dv-1': {'fill': TEAL}, 'dc-1': {'fill': GREY},
    })

    return sc


dims['pair-reranking'] = scene_pair_reranking().write(OUT, 'pair-reranking')
print(json.dumps(dims))
