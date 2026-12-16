import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('expert-routing')
x_tok = np.arange(1, 7)
logits = ns['example_logits']()
out, fractions, aux_loss, state = ns['dispatch'](x_tok, logits)
choices, accepted, occupied, cap, calls = state
n_experts = logits.shape[1]
total_slots = int(cap * n_experts)
x0, x1, x2, x3, x4, x5 = [int(v) for v in x_tok]
out_list = out.tolist()

OUT = R / 'public' / 'anim' / 'expert-routing'
dims = {}


def scene_capacity_and_overflow():
    sc = Scene(bi('Why a top-scoring expert can still overflow',
                  '为什么高分专家也会因满员而跳过'), h=256)

    slot_ys = {0: 27, 'byp': 89, 1: 153, 2: 217}
    slot_xs = [138, 264]
    slot_w = 120
    init_ys = [27 + i * 38 for i in range(6)]

    # Routing arrows from the 6 input origins on the left to their chosen destinations
    target_ys = [slot_ys[0] + 14, slot_ys[0] + 14, slot_ys['byp'] + 14,
                 slot_ys['byp'] + 14, slot_ys[1] + 14, slot_ys[2] + 14]
    for i in range(6):
        sc.arrow(f'ar-{i}', 74, init_ys[i] + 13, 132, target_ys[i], stroke=GREY, width=1.5, o=0)

    # All rects drawn before any text
    for i in range(6):
        sc.rect(f'orig-{i}', 14, init_ys[i], 58, 26, fill='#141d30', stroke=DIM, sw=1.2, rx=6, o=0)

    for e in (0, 1, 2):
        for s in (0, 1):
            sc.rect(f'slot-{e}-{s}', slot_xs[s], slot_ys[e], slot_w, 28,
                    fill='#141d30', stroke=PURPLE, sw=1.4, dash='4 3', rx=6, o=0)

    for s in (0, 1):
        sc.rect(f'byp-{s}', slot_xs[s], slot_ys['byp'], slot_w, 28,
                fill='#141d30', stroke=RED, sw=1.3, dash='3 3', rx=6, o=0)

    for i in range(6):
        sc.rect(f'tb-{i}', 14, init_ys[i], 58, 26, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)

    # All text elements drawn after rects
    sc.text('q-hdr', 43, 18, bi('inputs', '输入'), size=13, color=GREY, weight=600, o=0)
    for i in range(6):
        sc.text(f'ot-{i}', 43, init_ys[i] + 18, f'x={int(x_tok[i])}', size=13, color=GREY, o=0)

    for e in (0, 1, 2):
        sc.text(f'hdr-{e}', slot_xs[0], slot_ys[e] - 6,
                bi(f'expert {e} ({cap} slots)', f'专家 {e}（{cap} 个槽位）'),
                size=13, color=PURPLE, anchor='start', weight=600, o=0)

    sc.text('hdr-byp', slot_xs[0], slot_ys['byp'] - 6,
            bi('overflow → keep input ×', '满员溢出 → 保留原值 ×'),
            size=13, color=RED, anchor='start', weight=600, o=0)

    sc.text('emp-1', slot_xs[1] + slot_w / 2, slot_ys[1] + 19, bi('empty', '空置'), size=13, color=GREY, o=0)
    sc.text('emp-2', slot_xs[1] + slot_w / 2, slot_ys[2] + 19, bi('empty', '空置'), size=13, color=GREY, o=0)

    for i in range(6):
        sc.text(f'tt-{i}', 43, init_ys[i] + 18, f'x={int(x_tok[i])}', size=13, color=BLUE, weight=700, o=0)

    # Step 1: Six inputs wait on the left; three experts each offer 2 slots
    s1 = {'q-hdr': {'o': 1}}
    for i in range(6):
        s1[f'orig-{i}'] = {'o': 1}
        s1[f'tb-{i}'] = {'o': 1}
        s1[f'tt-{i}'] = {'o': 1}
    for e in (0, 1, 2):
        s1[f'hdr-{e}'] = {'o': 1, 'fill': YELLOW}
        for s in (0, 1):
            s1[f'slot-{e}-{s}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'In this toy example, six inputs arrive for three experts. Each expert has {cap} slots, giving {total_slots} slots in total.',
                 f'在这个小例子里，六个输入等待分配给三个专家。每个专家有 {cap} 个槽位，一共 {total_slots} 个槽位。'), s1)

    # Step 2: First two inputs both choose Expert 0 and fill its 2 slots
    s2 = {}
    for e in (0, 1, 2):
        s2[f'hdr-{e}'] = {'fill': PURPLE}
        for s in (0, 1):
            s2[f'slot-{e}-{s}'] = {'stroke': PURPLE}
    for s, i in enumerate((0, 1)):
        s2[f'ot-{i}'] = {'o': 0.55}
        s2[f'ar-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'tb-{i}'] = {'x': slot_xs[s] + 3, 'y': slot_ys[0] + 1, 'width': slot_w - 6, 'stroke': YELLOW}
        s2[f'tt-{i}'] = {'x': slot_xs[s] + slot_w / 2, 'y': slot_ys[0] + 19, 'fill': YELLOW,
                         'text': f'{int(x_tok[i])} → {out_list[i]:.1f} ✓'}
    sc.change(bi(f'The first two inputs pick expert 0 and fill both of its slots, updating to {out_list[0]:.1f} and {out_list[1]:.1f}.',
                 f'前两个输入选中专家 0 并占满它的两个槽位，输出变为 {out_list[0]:.1f} 和 {out_list[1]:.1f}。'), s2)

    # Step 3: Inputs 3 and 4 also choose Expert 0, overflow, and pass through unchanged
    s3 = {
        'ar-0': {'stroke': TEAL}, 'ar-1': {'stroke': TEAL},
        'tb-0': {'stroke': TEAL}, 'tt-0': {'fill': TEAL},
        'tb-1': {'stroke': TEAL}, 'tt-1': {'fill': TEAL},
        'hdr-byp': {'o': 1, 'fill': YELLOW},
        'byp-0': {'o': 1}, 'byp-1': {'o': 1},
    }
    for s, i in enumerate((2, 3)):
        s3[f'ot-{i}'] = {'o': 0.55}
        s3[f'ar-{i}'] = {'o': 1, 'stroke': YELLOW}
        s3[f'tb-{i}'] = {'x': slot_xs[s] + 3, 'y': slot_ys['byp'] + 1, 'width': slot_w - 6, 'stroke': YELLOW}
        s3[f'tt-{i}'] = {'x': slot_xs[s] + slot_w / 2, 'y': slot_ys['byp'] + 19, 'fill': YELLOW,
                         'text': f'{int(x_tok[i])} → {out_list[i]:.0f} ×'}
    sc.change(bi(f'Inputs {x2} and {x3} also pick expert 0, find it full, and pass through unchanged without expert work.',
                 f'输入 {x2} 和 {x3} 也选中专家 0，因满员被拒，不经专家计算而原样通过。'), s3)

    # Step 4: Inputs 5 and 6 enter Experts 1 and 2; remaining slots stay empty
    s4 = {
        'hdr-byp': {'fill': RED},
        'ar-2': {'stroke': RED}, 'ar-3': {'stroke': RED},
        'tb-2': {'stroke': RED}, 'tt-2': {'fill': RED},
        'tb-3': {'stroke': RED}, 'tt-3': {'fill': RED},
        'ot-4': {'o': 0.55}, 'ot-5': {'o': 0.55},
        'ar-4': {'o': 1, 'stroke': YELLOW}, 'ar-5': {'o': 1, 'stroke': YELLOW},
        'tb-4': {'x': slot_xs[0] + 3, 'y': slot_ys[1] + 1, 'width': slot_w - 6, 'stroke': YELLOW},
        'tt-4': {'x': slot_xs[0] + slot_w / 2, 'y': slot_ys[1] + 19, 'fill': YELLOW,
                 'text': f'{x4} → {out_list[4]:.1f} ✓'},
        'tb-5': {'x': slot_xs[0] + 3, 'y': slot_ys[2] + 1, 'width': slot_w - 6, 'stroke': YELLOW},
        'tt-5': {'x': slot_xs[0] + slot_w / 2, 'y': slot_ys[2] + 19, 'fill': YELLOW,
                 'text': f'{x5} → {out_list[5]:.1f} ✓'},
        'emp-1': {'o': 1, 'fill': YELLOW},
        'emp-2': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Inputs {x4} and {x5} enter experts 1 and 2, while one slot in each stays empty instead of taking overflow.',
                 f'输入 {x4} 和 {x5} 进入专家 1 和 2；它们各剩一个空槽，不会自动接手溢出。'), s4)

    # Step 5: Final takeaway frame
    sc.change(bi('A top score is not enough: popular experts can overflow while others sit half-empty, and skipped inputs keep their old value.',
                 '光有最高分还不够：热门专家会满员溢出，冷门专家却留有空槽，被跳过的输入只保留原值。'), {
        'ar-4': {'stroke': TEAL}, 'ar-5': {'stroke': TEAL},
        'tb-4': {'stroke': TEAL}, 'tt-4': {'fill': TEAL},
        'tb-5': {'stroke': TEAL}, 'tt-5': {'fill': TEAL},
        'emp-1': {'fill': GREY}, 'emp-2': {'fill': GREY},
    })

    return sc


dims['capacity-and-overflow'] = scene_capacity_and_overflow().write(OUT, 'capacity-and-overflow')
print(json.dumps(dims))
