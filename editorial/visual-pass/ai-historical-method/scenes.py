import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

n_launch_docs = 3
n_plan_origins = 1
test_mins = 15

OUT = R / 'public' / 'anim' / 'ai-historical-method'
dims = {}


def scene_source_tracing():
    sc = Scene(bi('Three citations or one shared source?',
                  '三次独立确认，还是同一源头？'), h=252)

    xs = [20, 108, 196, 300]
    ws = [66, 66, 66, 78]
    cxs = [x + w / 2 for x, w in zip(xs, ws)]
    yc, hc = 48, 36

    sc.text('hdr', 141, 30,
            bi(f'{n_launch_docs} files say "May launch"', f'{n_launch_docs} 份文件写“5月发布”'),
            size=13, fill=WHITE, weight=700, o=0)

    labels = [
        bi('A: Feb', 'A：2月'),
        bi('B: Mar', 'B：3月'),
        bi('C: Apr', 'C：4月'),
        bi('D: Jun', 'D：6月'),
    ]
    for i, (x, w, cx, lbl) in enumerate(zip(xs, ws, cxs, labels)):
        sc.rect(f'doc-{i}', x, yc, w, hc, fill='#16233a', stroke=BLUE, sw=1.5, rx=5, o=0)
        sc.text(f'dlbl-{i}', cx, yc + 23, lbl, size=13, fill=WHITE, weight=700, o=0)

    # Quote chain arrows C -> B -> A
    sc.arrow('arr-cb', xs[2] - 2, yc + hc / 2, xs[1] + ws[1] + 2, yc + hc / 2, stroke=YELLOW, width=1.8, o=0)
    sc.arrow('arr-ba', xs[1] - 2, yc + hc / 2, xs[0] + ws[0] + 2, yc + hc / 2, stroke=YELLOW, width=1.8, o=0)

    # Origin nodes below
    yo = 126
    sc.line('stem-a', cxs[0], yc + hc, cxs[0], yo - 9, stroke=BLUE, width=1.5, o=0)
    sc.line('stem-d', cxs[3], yc + hc, cxs[3], yo - 9, stroke=PURPLE, width=1.5, o=0)

    for i in range(3):
        sc.circle(f'orig-{i}', cxs[i], yo, 8, fill=BLUE, o=0)
    sc.circle('orig-d', cxs[3], yo, 8, fill=PURPLE, o=0)

    sc.text('lbl-plan', 20, 158,
            bi(f'{n_plan_origins} plan origin (Feb)', f'仅 {n_plan_origins} 个计划源头（2月）'),
            size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-test', 378, 158,
            bi(f'{test_mins}-min test log', f'{test_mins} 分钟原型测试'),
            size=13, fill=PURPLE, anchor='end', weight=700, o=0)

    sc.rect('verdict', 20, 186, 360, 42, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)
    sc.text('verdict-txt', 200, 212,
            bi('Supported: plan + test (launch unproven)', '可证实：计划与测试（公开发布未证实）'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Three documents A, B, C all mention a May launch
    s1 = {'hdr': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s1[f'doc-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'dlbl-{i}'] = {'o': 1}
        s1[f'orig-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this made-up example, {n_launch_docs} records (A, B, and C) all say the system will launch in May.',
                 f'在这个虚构例子里，A、B、C 共 {n_launch_docs} 份记录都写着系统将在 5 月发布。'), s1)

    # Step 2: Trace C -> B -> A; three dots collapse into 1 planning origin under A
    s2 = {
        'hdr': {'fill': GREY},
        'doc-0': {'stroke': YELLOW},
        'doc-1': {'stroke': GREY},
        'doc-2': {'stroke': GREY},
        'arr-cb': {'o': 1, 'stroke': YELLOW},
        'arr-ba': {'o': 1, 'stroke': YELLOW},
        'stem-a': {'o': 1, 'stroke': YELLOW},
        'orig-0': {'fill': YELLOW},
        'orig-1': {'cx': cxs[0], 'o': 0},
        'orig-2': {'cx': cxs[0], 'o': 0},
        'lbl-plan': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'C repeats B and B quotes A, so all {n_launch_docs} trace back to {n_plan_origins} February plan, not a launch.',
                 f'C 转述 B、B 引用 A，{n_launch_docs} 份文件其实都回到同 {n_plan_origins} 份 2 月计划。'), s2)

    # Step 3: Record D adds an independent June 15-minute test log
    sc.change(bi(f'Record D is a separate June log. A prototype ran for {test_mins} minutes, which is still not a public launch.',
                 f'记录 D 提供独立的 6 月日志：原型运行了 {test_mins} 分钟，但仍不是公开发布。'), {
        'doc-0': {'stroke': BLUE},
        'arr-cb': {'stroke': GREY},
        'arr-ba': {'stroke': GREY},
        'stem-a': {'stroke': BLUE},
        'orig-0': {'fill': BLUE},
        'lbl-plan': {'fill': BLUE},
        'doc-3': {'o': 1, 'stroke': YELLOW},
        'dlbl-3': {'o': 1},
        'stem-d': {'o': 1, 'stroke': YELLOW},
        'orig-d': {'o': 1, 'fill': YELLOW},
        'lbl-test': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Narrow supported conclusion
    sc.change(bi('The records show only a May launch plan and a June prototype test. Whether it launched publicly is still unknown.',
                 '这组记录只能证实“曾计划 5 月推出”和“6 月做过测试”，公开发布仍未证实。'), {
        'doc-3': {'stroke': PURPLE},
        'stem-d': {'stroke': PURPLE},
        'orig-d': {'fill': PURPLE},
        'lbl-test': {'fill': PURPLE},
        'verdict': {'o': 1, 'stroke': YELLOW},
        'verdict-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, tracing who quotes whom prevents counting one plan as three proofs.',
                 '在这个小例子里，追查引用来源能避免把同一份计划误算成三次独立证明。'), {
        'verdict': {'stroke': TEAL},
        'verdict-txt': {'fill': TEAL},
    })

    return sc


dims['source-tracing'] = scene_source_tracing().write(OUT, 'source-tracing')
print(json.dumps(dims))
