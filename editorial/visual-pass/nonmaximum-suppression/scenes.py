import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('nonmaximum-suppression')
hard_nms = ns['hard_nms']
soft_nms = ns['soft_nms']
iou = ns['iou']

boxes = [(0, 0, 2, 2), (0.1, 0, 2.1, 2), (4, 0, 6, 2)]
scores = [0.9, 0.85, 0.8]
ov_01 = F(iou(boxes[0], boxes[1])).limit_denominator(30)
assert ov_01 == F(19, 21)

kept_hard = hard_nms(boxes, scores, threshold=0.5)
kept_soft = soft_nms(boxes, scores, threshold=0.5, method='linear')
assert kept_hard == [0, 2]
assert [i for i, _ in kept_soft] == [0, 2, 1]
soft_s1 = round(kept_soft[2][1], 2)
assert soft_s1 == 0.08

crowd = [(1, 0, 3, 2), (0, 0, 2, 2), (2, 0, 4, 2)]
crowd_hard = hard_nms(crowd, [0.9, 0.8, 0.8], 0.3)
assert crowd_hard == [0]
side_sum = round(0.8 + 0.8, 1)

OUT = R / 'public' / 'anim' / 'nonmaximum-suppression'
dims = {}


def scene_hard_versus_soft_nms():
    sc = Scene(bi('Hard deletion versus Soft-NMS score decay',
                  '硬删除与 Soft-NMS 分数衰减重排'), h=246)

    # Top spatial view: Box 0 & overlapping Box 1 on left, non-overlapping Box 2 on right
    sc.rect('sp-0', 26, 26, 68, 62, fill='#142c2e', fill_opacity=0.25, stroke=TEAL, sw=2.1, rx=5, o=0)
    sc.rect('sp-1', 34, 30, 68, 62, fill='none', stroke=BLUE, sw=2.0, dash='4 3', rx=5, o=0)
    sc.rect('sp-2', 274, 26, 68, 62, fill='#182b49', fill_opacity=0.25, stroke=BLUE, sw=2.0, rx=5, o=0)

    sc.text('ov-lbl', 184, 58, bi(f'IoU = {ov_01} > 0.5', f'重叠 {ov_01} > 0.5'),
            size=13, color=WHITE, weight=700, o=0)

    # Bottom horizontal score bars for Box 1 (0.9), Box 2 (0.85 -> 0 or 0.08), Box 3 (0.8)
    rows = [
        ('b0', 112, scores[0], bi('box A (0.90)', '框 A (0.90)'), TEAL),
        ('b1', 150, scores[1], bi('box B (0.85)', '框 B (0.85)'), BLUE),
        ('b2', 188, scores[2], bi('box C (0.80)', '框 C (0.80)'), BLUE),
    ]
    bar_x0, max_w = 116, 200
    for rid, y, s, lbl, col in rows:
        sc.text(f'lbl-{rid}', 108, y + 11 + 5, lbl, size=13, color=WHITE, anchor='end', weight=600, o=0)
        sc.rect(f'trk-{rid}', bar_x0, y, max_w, 22, fill='#141d30', stroke=DIM, sw=1.1, rx=4, o=0)
        sc.rect(f'bar-{rid}', bar_x0, y, round(max_w * s, 1), 22, fill=col, rx=4, o=0)

    sc.text('tag-b1', 324, 150 + 11 + 5, bi('kept', '保留'),
            size=13, color=GREY, anchor='start', weight=700, o=0)

    # Step 1: Three candidate boxes ranked 0.90, 0.85, 0.80; top scorer A (0.90) is picked first
    s1 = {'sp-0': {'o': 1, 'stroke': YELLOW}, 'sp-1': {'o': 1}, 'sp-2': {'o': 1}}
    for rid, _, _, _, _ in rows:
        s1[f'lbl-{rid}'] = {'o': 1}
        s1[f'trk-{rid}'] = {'o': 1}
        s1[f'bar-{rid}'] = {'o': 1}
    s1['bar-b0'] = {'o': 1, 'fill': YELLOW}
    s1['lbl-b0'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Start with 3 boxes scored {scores[0]}, {scores[1]}, and {scores[2]}. Highest-scoring box A wins first.',
                 f'3 个候选框得分依次为 {scores[0]}、{scores[1]}、{scores[2]}。最高分的框 A 首先入选。'), s1)

    # Step 2: Hard NMS sees IoU(A, B) = 19/21 > 0.5 and deletes B outright!
    sc.change(bi(f'Box B overlaps A heavily ({ov_01} > 0.5): hard NMS deletes B outright, leaving only A and C.',
                 f'框 B 与框 A 高度重叠（{ov_01} > 0.5）：硬 NMS 直接删除框 B，只留下 A 和远处的 C。'), {
        'sp-0': {'stroke': TEAL}, 'bar-b0': {'fill': TEAL}, 'lbl-b0': {'fill': TEAL},
        'ov-lbl': {'o': 1, 'fill': YELLOW},
        'sp-1': {'stroke': RED, 'o': 0.35},
        'bar-b1': {'width': 0, 'fill': RED},
        'lbl-b1': {'fill': RED},
        'tag-b1': {'o': 1, 'fill': YELLOW, 'text': bi('✗ deleted', '✗ 硬删')},
    })

    # Step 3: Linear Soft-NMS decays B's score to ~0.08 instead of deleting, so C (0.80) jumps ahead!
    w_soft = round(max_w * soft_s1, 1)
    sc.change(bi(f'Linear Soft-NMS shrinks B’s score to {soft_s1} instead, so distant box C ({scores[2]}) is picked second.',
                 f'线性 Soft-NMS 不直接删框，而是把 B 的分数衰减到 {soft_s1}，让远处的框 C（{scores[2]}）升至第 2 顺位。'), {
        'ov-lbl': {'fill': WHITE},
        'sp-1': {'stroke': YELLOW, 'o': 1},
        'bar-b1': {'width': w_soft, 'fill': YELLOW},
        'lbl-b1': {'fill': YELLOW, 'text': bi(f'box B ({soft_s1})', f'框 B ({soft_s1})')},
        'tag-b1': {'fill': YELLOW, 'text': bi('#3', '第 3')},
        'sp-2': {'stroke': YELLOW},
        'bar-b2': {'fill': YELLOW},
        'lbl-b2': {'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Hard NMS drops high-overlap neighbors; Soft-NMS decays their scores and re-selects the new leader.',
                 '硬 NMS 直接剔除高重叠邻居；Soft-NMS 按重叠度衰减分数，并在每轮更新后重新挑出最高分。'), {
        'ov-lbl': {'fill': TEAL,
                   'text': bi('✓ decay & re-rank after each pick', '✓ 每次衰减后按新分数重选榜首')},
    })

    return sc


dims['hard-versus-soft-nms'] = scene_hard_versus_soft_nms().write(OUT, 'hard-versus-soft-nms')
print(json.dumps(dims))
