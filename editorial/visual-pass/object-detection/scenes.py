import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('object-detection')
result = ns['result']
ap_from_flags = ns['ap_from_flags']

flags = result['flags']
assert flags == [1, 0, 1]
ap_all = F(result['AP']).limit_denominator(12)
ap_all_dec = round(result['AP'], 3)
ap_11 = round(ap_from_flags(flags, 2, 11), 3)
assert ap_all == F(5, 6) and ap_all_dec == 0.833 and ap_11 == 0.848

OUT = R / 'public' / 'anim' / 'object-detection'
dims = {}


def scene_duplicate_box_and_ap():
    sc = Scene(bi('Why repeating one object lowers precision',
                  '重复框住同一物体如何拉低精确率'), h=248)

    # Left: 12x8 dark scene with 2 bright objects and 3 scored prediction boxes
    sc.rect('canvas', 16, 36, 150, 144, fill='#121a2b', stroke=DIM, sw=1.4, rx=7, o=0)
    # Two bright ground-truth objects
    sc.rect('obj-1', 30, 52, 36, 36, fill='#2b4c7e', rx=3, o=0)
    sc.rect('obj-2', 110, 114, 36, 36, fill='#2b4c7e', rx=3, o=0)

    # Three ranked detections: rank 1 (0.9 on obj 1), rank 2 (0.8 duplicate on obj 1), rank 3 (0.7 on obj 2)
    sc.rect('det-1', 28, 50, 40, 40, fill='none', stroke=TEAL, sw=2.0, rx=4, o=0)
    sc.rect('det-2', 33, 55, 40, 40, fill='none', stroke=RED, sw=2.0, dash='4 3', rx=4, o=0)
    sc.rect('det-3', 108, 112, 40, 40, fill='none', stroke=TEAL, sw=2.0, rx=4, o=0)
    sc.text('sc-lbl', 91, 24, bi('2 true objects', '2 个真实物体'),
            size=13, color=WHITE, weight=700, o=0)

    # Right: Precision-Recall curve Axes (0..1 on both axes)
    ax = Axes(sc, 'ax', x=214, y=36, w=162, h=140,
              xlim=(0, 1.05), ylim=(0, 1.08),
              xticks=[0.0, 0.5, 1.0], yticks=[0.0, 0.5, 1.0],
              xlabel=bi('recall', '召回率'), ylabel=bi('precision', '精确率'), shown=False)

    # Interpolated AP envelope shaded area: [0, 0.5] at height 1, [0.5, 1.0] at height 2/3
    x0, xh, x1 = ax.X(0), ax.X(0.5), ax.X(1.0)
    y0, y23, y1 = ax.Y(0), ax.Y(2 / 3), ax.Y(1.0)
    sc.rect('env-1', x0, y1, xh - x0, y0 - y1, fill=TEAL, fill_opacity=0.18, rx=0, o=0)
    sc.rect('env-2', xh, y23, x1 - xh, y0 - y23, fill=TEAL, fill_opacity=0.18, rx=0, o=0)

    # Measured PR curve polyline & 3 rank dots
    pr_pts = [(0.5, 1.0), (0.5, 0.5), (1.0, 2 / 3)]
    sc.polyline('pr-ln', ax.pts([0.5, 0.5], [1.0, 0.5]), color=BLUE, sw=2.2, o=0)
    sc.polyline('pr-ln2', ax.pts([0.5, 1.0], [0.5, 2 / 3]), color=BLUE, sw=2.2, o=0)
    sc.circle('p-r1', ax.X(0.5), ax.Y(1.0), 5.0, fill=TEAL, o=0)
    sc.circle('p-r2', ax.X(0.5), ax.Y(0.5), 5.0, fill=RED, o=0)
    sc.circle('p-r3', ax.X(1.0), ax.Y(2 / 3), 5.0, fill=TEAL, o=0)

    sc.text('ap-lbl', 382, 26, f'AP = {ap_all}',
            size=13, color=TEAL, anchor='end', weight=700, o=0)

    # Step 1: Rank 1 box (score 0.9) claims Object 1 -> Precision 1, Recall 0.5
    s1 = ax.show(1)
    s1.update({
        'canvas': {'o': 1}, 'obj-1': {'o': 1}, 'obj-2': {'o': 1},
        'sc-lbl': {'o': 1},
        'det-1': {'o': 1, 'stroke': YELLOW},
        'p-r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('In this teaching example, the top-ranked box (score 0.9) hits the first object: precision is 1 and recall is 0.5.',
                 '在这个教学例子里，排第 1 的框（0.9 分）命中左上方物体：精确率为 1，召回率为 0.5。'), s1)

    # Step 2: Rank 2 box (score 0.8) repeats Object 1 -> counted as False Positive! Precision drops to 0.5!
    sc.change(bi('Rank 2 (score 0.8) boxes that same object again: already claimed, so precision drops to 0.5!',
                 '第 2 个框（0.8 分）重复框住同一物体：因功劳已记过，判为误检，精确率跌至 0.5！'), {
        'det-1': {'stroke': TEAL}, 'p-r1': {'fill': TEAL},
        'det-2': {'o': 1, 'stroke': YELLOW},
        'pr-ln': {'o': 1, 'stroke': YELLOW},
        'p-r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Rank 3 box (score 0.7) finds Object 2 -> Recall 1.0, Precision 2/3
    sc.change(bi('Rank 3 (score 0.7) finds the second object, lifting recall to 1 with precision at 2/3.',
                 '第 3 个框（0.7 分）找到右下角第二个物体，召回率升至 1，精确率回到 2/3。'), {
        'det-2': {'stroke': RED}, 'pr-ln': {'stroke': RED}, 'p-r2': {'fill': RED},
        'det-3': {'o': 1, 'stroke': YELLOW},
        'pr-ln2': {'o': 1, 'stroke': YELLOW},
        'p-r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Shaded upper envelope area = all-point AP = 5/6 (~0.833)
    sc.change(bi(f'Average precision measures area under the upper envelope: {ap_all} (about {ap_all_dec}) here.',
                 f'平均精确率（AP）计算曲线上包络的面积：在此例中为 {ap_all}（约 {ap_all_dec}）。'), {
        'det-3': {'stroke': TEAL}, 'pr-ln2': {'stroke': BLUE}, 'p-r3': {'fill': TEAL},
        'env-1': {'o': 1}, 'env-2': {'o': 1},
        'ap-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Each real object gives credit once; extra boxes on the same object count as false alarms.',
                 '每个真实物体只记一次功劳；围绕同一物体的多余预测框都会作为误报拉低精确率。'), {
        'ap-lbl': {'fill': TEAL},
    })

    return sc


dims['duplicate-box-and-ap'] = scene_duplicate_box_and_ap().write(OUT, 'duplicate-box-and-ap')
print(json.dumps(dims))
