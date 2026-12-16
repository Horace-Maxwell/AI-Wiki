import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'hinton'
dims = {}


def scene_testing_representations():
    sc = Scene(bi('Testing what a representation really uses',
                  '检验分类器真正依赖的表示特征'), h=240)

    # Left: input shapes + labels
    sc.text('h-in', 90, 42, bi('Training pairs', '训练配对'),
            size=13, color=YELLOW, weight=700, o=0)

    sc.circle('c-top', 36, 78, 12, fill=RED, o=0)
    sc.text('t-top', 56, 83, bi('Red circle (A)', '红圆（标签 A）'),
            size=13, color=WHITE, anchor='start', weight=600, o=0)

    sc.rect('r-bot', 24, 132, 24, 24, fill=BLUE, rx=3, o=0)
    sc.text('t-bot', 56, 149, bi('Blue square (B)', '蓝方（标签 B）'),
            size=13, color=WHITE, anchor='start', weight=600, o=0)

    # Right column 1: Color-only classifier
    sc.text('h-col', 224, 42, bi('Color rule', '只看颜色'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.rect('bc-1', 176, 62, 96, 32, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('tc-1', 224, 83, bi('✓ A', '✓ 判 A'), size=13, color=YELLOW, weight=700, o=0)
    sc.rect('bc-2', 176, 128, 96, 32, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('tc-2', 224, 149, bi('✓ B', '✓ 判 B'), size=13, color=YELLOW, weight=700, o=0)

    # Right column 2: Shape-only classifier
    sc.text('h-shp', 334, 42, bi('Shape rule', '只看形状'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.rect('bs-1', 286, 62, 96, 32, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('ts-1', 334, 83, bi('✓ A', '✓ 判 A'), size=13, color=YELLOW, weight=700, o=0)
    sc.rect('bs-2', 286, 128, 96, 32, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('ts-2', 334, 149, bi('✓ B', '✓ 判 B'), size=13, color=YELLOW, weight=700, o=0)

    # Takeaway
    sc.text('t-end', 200, 220,
            bi('Training hits do not prove what was represented',
               '训练集全对不证明学到了什么：须用新组合检验'),
            size=13, color=WHITE, anchor='middle', weight=700, o=0)

    # Step 1: Coupled training examples
    sc.step(bi('In a made-up task, training shows only red circles labeled A and blue squares labeled B.',
               '在一个虚构分类练习里，训练样本只有标为 A 的红圆与标为 B 的蓝方。'),
            h__in={'o': 1, 'fill': YELLOW},
            c__top={'o': 1}, t__top={'o': 1, 'fill': YELLOW},
            r__bot={'o': 1}, t__bot={'o': 1, 'fill': YELLOW})

    # Step 2: Both color-only and shape-only classifiers fit training perfectly
    sc.step(bi('A color-only rule and a shape-only rule both score perfectly on training, hiding which feature is used.',
               '只看颜色的规则与只看形状的规则在训练集上全都答对，看不出依赖了哪种特征。'),
            h__in={'fill': GREY}, t__top={'fill': WHITE}, t__bot={'fill': WHITE},
            h__col={'o': 1, 'fill': YELLOW},
            bc__1={'o': 1, 'stroke': YELLOW}, tc__1={'o': 1, 'fill': YELLOW},
            bc__2={'o': 1, 'stroke': YELLOW}, tc__2={'o': 1, 'fill': YELLOW},
            h__shp={'o': 1, 'fill': YELLOW},
            bs__1={'o': 1, 'stroke': YELLOW}, ts__1={'o': 1, 'fill': YELLOW},
            bs__2={'o': 1, 'stroke': YELLOW}, ts__2={'o': 1, 'fill': YELLOW})

    # Step 3: Held-out Blue circle (intended label A by shape) -> Color rule fails
    sc.step(bi('Swap to an unseen blue circle (intended label A by shape): color predicts B, while shape predicts A.',
               '换用未见过的蓝圆测试（按形状应为 A）：颜色规则错判 B，形状规则判为 A。'),
            h__col={'fill': GREY}, h__shp={'fill': GREY},
            bc__2={'stroke': GREY}, tc__2={'fill': GREY},
            bs__2={'stroke': GREY}, ts__2={'fill': GREY},
            h__in={'fill': YELLOW, 'text': bi('Held-out swap', '留出新组合')},
            c__top={'fill': BLUE},
            t__top={'fill': YELLOW, 'text': bi('Blue circle (A)', '蓝圆（应为 A）')},
            bc__1={'stroke': YELLOW},
            tc__1={'fill': YELLOW, 'text': bi('✕ B', '✕ 错判 B')},
            bs__1={'stroke': TEAL}, ts__1={'fill': TEAL})

    # Step 4: Held-out Red square (intended label B by shape) -> Color rule fails again
    sc.step(bi('Test an unseen red square (intended label B): the color rule flips wrong to A while shape gives B.',
               '再测未见过的红方（按形状应为 B）：颜色规则又错判为 A，形状规则判为 B。'),
            h__in={'fill': WHITE}, t__top={'fill': WHITE},
            bc__1={'stroke': RED}, tc__1={'fill': RED},
            r__bot={'fill': RED},
            t__bot={'fill': YELLOW, 'text': bi('Red square (B)', '红方（应为 B）')},
            bc__2={'stroke': YELLOW},
            tc__2={'fill': YELLOW, 'text': bi('✕ A', '✕ 错判 A')},
            bs__2={'stroke': YELLOW}, ts__2={'fill': YELLOW})

    # Step 5: Takeaway
    sc.step(bi('What an internal representation captures is an evidence question: test new combinations, not just training accuracy.',
               '内部表示究竟抓住了什么必须靠证据回答：要测试重组的留出样本，而不只看训练准确率。'),
            t__bot={'fill': WHITE},
            h__col={'fill': RED}, bc__2={'stroke': RED}, tc__2={'fill': RED},
            h__shp={'fill': TEAL}, bs__2={'stroke': TEAL}, ts__2={'fill': TEAL},
            t__end={'o': 1})

    return sc


dims['testing-representations'] = scene_testing_representations().write(OUT, 'testing-representations')
print(json.dumps(dims))
