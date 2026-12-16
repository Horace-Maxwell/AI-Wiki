import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'lecun'
dims = {}


def scene_pipeline_vs_component():
    yr_gtn = 1998
    a1, a2, a3 = 99, 80, 99
    b1, b2, b3 = 95, 95, 95
    a_tot = round(100 * (a1 / 100) * (a2 / 100) * (a3 / 100), 1)   # 78.4
    b_tot = round(100 * (b1 / 100) * (b2 / 100) * (b3 / 100), 1)   # 85.7
    W_FULL = 200

    sc = Scene(bi('Why the best module can lose as a system',
                  '为什么最强单部件未必赢下整套系统'), h=242)

    sc.text('t-pipe', 200, 32,
            bi('Stage 1: Extract field', '第 1 步：提取字段'),
            size=13, color=YELLOW, weight=700, o=0)

    # System A row
    sc.text('l-a', 82, 87, bi('System A', '系统 A'),
            size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('bg-a', 92, 70, W_FULL, 24, fill='#172136', stroke=DIM, sw=1.2, rx=5, o=0)
    sc.rect('bar-a', 92, 70, W_FULL, 24, fill=YELLOW, rx=5, o=0)
    sc.text('v-a', 302, 87, f'{a1}%',
            size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # System B row
    sc.text('l-b', 82, 149, bi('System B', '系统 B'),
            size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('bg-b', 92, 132, W_FULL, 24, fill='#172136', stroke=DIM, sw=1.2, rx=5, o=0)
    sc.rect('bar-b', 92, 132, W_FULL, 24, fill=BLUE, rx=5, o=0)
    sc.text('v-b', 302, 149, f'{b1}%',
            size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Sub-note & takeaway
    sc.text('t-sub', 200, 188,
            bi(f'A has a {a3}% recognizer, yet B wins end to end',
               f'A 的单步识别器达 {a3}%，整体表现却是 B 胜出'),
            size=13, color=YELLOW, anchor='middle', weight=600, o=0)

    sc.text('t-end', 200, 224,
            bi('Train and judge modules by whole-pipeline results',
               '不能只看孤立模块：应按完整流程来训练与评测'),
            size=13, color=WHITE, anchor='middle', weight=700, o=0)

    # Step 1: Stage 1 field extraction (A 99% vs B 95%)
    sc.step(bi(f'In an invented document pipeline, Stage 1 extracts the field: System A keeps {a1}%, ahead of B’s {b1}%.',
               f'在一个虚构的文档识别流程里，第 1 步提取字段：系统 A 保留 {a1}%，领先于 B 的 {b1}%。'),
            t__pipe={'o': 1, 'fill': YELLOW},
            l__a={'o': 1}, bg__a={'o': 1},
            bar__a={'o': 1, 'width': W_FULL * (a1 / 100), 'fill': YELLOW},
            v__a={'o': 1, 'fill': YELLOW},
            l__b={'o': 1}, bg__b={'o': 1},
            bar__b={'o': 1, 'width': W_FULL * (b1 / 100), 'fill': BLUE},
            v__b={'o': 1, 'fill': BLUE})

    # Step 2: Stage 2 segmentation given Stage 1 (A x 80% drops behind B x 95%)
    sc.step(bi(f'At segmentation, A keeps only {a2}% of clean fields while B keeps {b2}%—pulling B ahead.',
               f'到了分割阶段，A 只保住上游正确结果的 {a2}%，B 保住 {b2}%——B 整体反超。'),
            t__pipe={'fill': YELLOW, 'text': bi('Stage 2: Segment marks', '第 2 步：分割字符')},
            bar__a={'width': W_FULL * (a1 / 100) * (a2 / 100), 'fill': YELLOW},
            v__a={'fill': YELLOW, 'text': f'× {a2}%'},
            bar__b={'width': W_FULL * (b1 / 100) * (b2 / 100), 'fill': TEAL},
            v__b={'fill': TEAL, 'text': f'× {b2}%'})

    # Step 3: Stage 3 recognition given Stages 1 & 2 (A 78.4% vs B 85.7%)
    sc.step(bi(f'Even with a {a3}% recognizer versus B’s {b3}%, A finishes at about {a_tot}% all-correct while B reaches {b_tot}%.',
               f'尽管 A 的识别器达 {a3}% 高于 B 的 {b3}%，三步全对率 A 仅约 {a_tot}%，B 却达 {b_tot}%。'),
            t__pipe={'fill': GREY, 'text': bi('Stage 3: Recognize symbols', '第 3 步：识别符号')},
            bar__a={'width': W_FULL * (a1 / 100) * (a2 / 100) * (a3 / 100), 'fill': RED},
            v__a={'fill': RED, 'text': bi(f'✕ {a_tot}%', f'✕ 约 {a_tot}%')},
            bar__b={'width': W_FULL * (b1 / 100) * (b2 / 100) * (b3 / 100), 'fill': YELLOW},
            v__b={'fill': YELLOW, 'text': bi(f'✓ {b_tot}%', f'✓ 约 {b_tot}%')})

    # Step 4: Whole-pipeline objective (1998 paper context)
    sc.step(bi(f'Tuning a module only on clean inputs can miss real conditions. LeCun’s {yr_gtn} paper trains modules against one overall measure.',
               f'只用干净输入调试模块，可能漏掉真实情况。勒昆等人在 {yr_gtn} 年的论文按一个整体指标来训练各模块。'),
            bar__b={'fill': TEAL}, v__b={'fill': TEAL},
            t__pipe={'fill': YELLOW, 'text': bi('Extract → Segment → Recognize', '提取 → 分割 → 识别（联合流程）')},
            t__sub={'o': 1, 'fill': YELLOW})

    # Step 5: Takeaway
    sc.step(bi('A strong isolated recognizer does not guarantee the best pipeline; design and evaluate the system as a whole.',
               '孤立准确率最高的识别器未必组成最佳流程；应从完整系统的目标来设计与评测。'),
            t__pipe={'fill': WHITE},
            t__sub={'fill': GREY},
            t__end={'o': 1})

    return sc


dims['pipeline-vs-component'] = scene_pipeline_vs_component().write(OUT, 'pipeline-vs-component')
print(json.dumps(dims))
