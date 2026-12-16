import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ml-ci-cd')
catch_d = ns['CATCH']['data']
s_ct = ns['LEVELS']['level 1 CT']['data']
s_l0 = ns['LEVELS']['level 0 manual']['data']
escape_fn = ns['escape']

p0 = 100
p1 = round(p0 * (1 - catch_d[s_ct[0]]))
p2 = round(p1 * (1 - catch_d[s_ct[1]]))
p3 = round(100 * escape_fn('data', s_ct))
p_l0 = round(100 * escape_fn('data', s_l0))
c1, c2, c3 = [round(100 * catch_d[s]) for s in s_ct]

OUT = R / 'public' / 'anim' / 'ml-ci-cd'
dims = {}


def scene_stacked_gates_escape():
    sc = Scene(bi('How stacked gates block bad updates',
                  '多道自动关卡如何拦住坏更新'), h=254)

    yb = 204
    scale = 1.42
    cxs = [60, 152, 244, 336]
    bw = 44
    vals = [p0, p1, p2, p3]
    names = [
        bi('Broken in', '坏批次'),
        bi('Data gate', '数据校验'),
        bi('Model gate', '模型校验'),
        bi('Canary', '金丝雀'),
    ]

    sc.text('hdr', 200, 28,
            bi('Share of broken data batches still unblocked', '尚未被拦下的坏数据批次比例'),
            size=13, fill=GREY, weight=700, o=0)
    sc.line('base', 24, yb, 376, yb, stroke=GREY, width=1.4, o=0)

    for i, (cx, v, nm) in enumerate(zip(cxs, vals, names)):
        sc.rect(f'bar-{i}', cx - bw / 2, yb, bw, 0, fill=BLUE, rx=3, o=0)
        suffix = ' ✓' if i == 3 else ''
        sc.text(f'val-{i}', cx, yb - v * scale - 9, f'{v}%{suffix}',
                size=13, fill=WHITE, weight=700, o=0)
        sc.text(f'lbl-{i}', cx, yb + 22, nm, size=13, fill=GREY, o=0)

    yl0 = yb - p_l0 * scale
    sc.line('l0-line', 118, yl0, 372, yl0, stroke=RED, width=1.5, dash='4 3', o=0)
    sc.text('l0-lbl', 248, yl0 - 9,
            bi(f'Manual setup: {p_l0}% ✗', f'手工流程：{p_l0}% ✗'),
            size=13, fill=RED, weight=700, o=0)

    # Step 1: 100% of broken data batches enter
    h0 = p0 * scale
    sc.change(bi('With invented numbers, start with every broken batch of data (100%) on its way into the pipeline.',
                 '用虚构的数字来看：所有坏的数据批次（100%）都在进入流水线的路上。'), {
        'hdr': {'o': 1},
        'base': {'o': 1},
        'bar-0': {'o': 1, 'y': yb - h0, 'height': h0, 'fill': YELLOW},
        'val-0': {'o': 1, 'fill': YELLOW},
        'lbl-0': {'o': 1},
    })

    # Step 2: Data validation blocks 80%, leaving 20%
    h1 = p1 * scale
    sc.change(bi('First gate: a data check before training stops 80% of them. 20% are still not stopped.',
                 '第一道关卡：训练前的数据检查拦下 80%，还有 20% 没被拦住。'), {
        'bar-0': {'fill': BLUE},
        'val-0': {'fill': WHITE},
        'bar-1': {'o': 1, 'y': yb - h1, 'height': h1, 'fill': YELLOW},
        'val-1': {'o': 1, 'fill': YELLOW},
        'lbl-1': {'o': 1},
    })

    # Step 3: Model validation blocks 50% of the rest, leaving 10%
    h2 = p2 * scale
    sc.change(bi('Second gate: a check of the trained model stops half of the rest, leaving 10%.',
                 '第二道关卡：检查训练好的模型，拦下剩下的一半，只剩 10%。'), {
        'bar-1': {'fill': BLUE},
        'val-1': {'fill': WHITE},
        'bar-2': {'o': 1, 'y': yb - h2, 'height': h2, 'fill': YELLOW},
        'val-2': {'o': 1, 'fill': YELLOW},
        'lbl-2': {'o': 1},
    })

    # Step 4: Canary blocks 30% of the rest -> 7% escapes, vs 35% manual
    h3 = p3 * scale
    sc.change(bi('Third gate: a canary, a trial on a few users, stops 30% of the rest. 7% get through, against 35% in the manual setup.',
                 '第三道关卡：金丝雀，先让少数用户试用，拦下剩下的 30%。漏过 7%，手工流程是 35%。'), {
        'bar-2': {'fill': BLUE},
        'val-2': {'fill': WHITE},
        'bar-3': {'o': 1, 'y': yb - h3, 'height': h3, 'fill': YELLOW},
        'val-3': {'o': 1, 'fill': YELLOW},
        'lbl-3': {'o': 1},
        'l0-line': {'o': 1, 'stroke': YELLOW},
        'l0-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy simulation, several automatic checks in a row let far fewer broken batches through than the manual setup.',
                 '在这个玩具模拟里，连续几道自动检查漏过的坏批次，比手工流程少得多。'), {
        'bar-3': {'fill': TEAL},
        'val-3': {'fill': TEAL},
        'l0-line': {'stroke': RED},
        'l0-lbl': {'fill': RED},
    })

    return sc


dims['stacked-gates-escape'] = scene_stacked_gates_escape().write(OUT, 'stacked-gates-escape')
print(json.dumps(dims))
