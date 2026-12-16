import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('resnet')
init_block = ns['init_block']
forward = ns['forward']
parameter_count = ns['parameter_count']

# Test 1: Zero residual branch on signed input (-1, 2) -> ReLU(x) = (0, 2)
id_blk = init_block(2, 2)
for w, stats, stride in id_blk['layers']:
    w.fill(0)
x_pair = np.array([[[-1.0, 2.0]]])
y_pair = forward(x_pair, id_blk)
v_in0, v_in1 = int(x_pair[0, 0, 0]), int(x_pair[0, 0, 1])
v_out0, v_out1 = int(y_pair[0, 0, 0]), int(y_pair[0, 0, 1])
assert (v_in0, v_in1) == (-1, 2) and (v_out0, v_out1) == (0, 2)

# Test 2: Stride-2 projection block (7x7x4 -> 4x4x8)
x7 = np.random.default_rng(6).normal(size=(7, 7, 4))
proj_blk = init_block(4, 8, stride=2)
y4 = forward(x7, proj_blk)
proj_params = parameter_count(proj_blk)
assert y4.shape == (4, 4, 8) and proj_params == 944

OUT = R / 'public' / 'anim' / 'resnet'
dims = {}


def scene_residual_shortcut_and_relu():
    sc = Scene(bi('A shortcut copies, but ReLU can cut',
                  '捷径原样复制，但 ReLU 会截掉负数'), h=242)

    # Left input box
    sc.rect('in-b', 14, 86, 68, 46, fill='#182b49', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('in-t', 48, 86 + 23 + 5, f'({v_in0}, {v_in1})', size=13, color=BLUE, weight=700, o=0)

    # Top path: Residual branch F(x)
    sc.arrow('a-top1', 84, 98, 122, 54, stroke=GREY, width=1.8, o=0)
    sc.rect('f-box', 124, 32, 118, 42, fill='#172136', stroke=PURPLE, sw=1.5, rx=6, o=0)
    sc.text('f-txt', 183, 32 + 21 + 5, bi('learned branch', '学习分支'),
            size=13, color=WHITE, weight=600, o=0)
    sc.arrow('a-top2', 244, 54, 272, 98, stroke=GREY, width=1.8, o=0)

    # Bottom path: Shortcut S(x)
    sc.arrow('a-bot1', 84, 120, 122, 158, stroke=GREY, width=1.8, o=0)
    sc.rect('s-box', 124, 138, 118, 42, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('s-txt', 183, 138 + 21 + 5, bi('shortcut: copy', '捷径：原样复制'),
            size=13, color=BLUE, weight=600, o=0)
    sc.arrow('a-bot2', 244, 158, 272, 120, stroke=GREY, width=1.8, o=0)

    # Addition + ReLU gate -> Output box
    sc.rect('add-b', 274, 88, 36, 42, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
    sc.text('add-t', 292, 88 + 21 + 5, '+', size=16, color=WHITE, weight=700, o=0)

    sc.arrow('a-out', 312, 109, 326, 109, stroke=GREY, width=1.8, o=0)
    sc.rect('out-b', 328, 82, 60, 54, fill='#142c2e', stroke=TEAL, sw=1.5, rx=6, o=0)
    sc.text('out-t', 358, 82 + 27 + 5, f'({v_out0}, {v_out1})', size=13, color=TEAL, weight=700, o=0)

    # Bottom status bar
    sc.rect('ban', 16, 196, 372, 34, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('ban-t', 202, 196 + 17 + 5,
            bi('output = ReLU(branch + shortcut)', '输出 = ReLU(分支 + 捷径)'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Signed input (-1, 2) splits into residual branch F(x) and identity shortcut x
    sc.change(bi(f'Feed the made-up pair ({v_in0}, {v_in1}) into two paths: a learned branch and a shortcut that copies it.',
                 f'把虚构的数对 ({v_in0}, {v_in1}) 同时送入两条路：一条是学习出来的分支，一条是原样复制的捷径。'), {
        'in-b': {'o': 1, 'stroke': YELLOW}, 'in-t': {'o': 1, 'fill': YELLOW},
        'a-top1': {'o': 1}, 'f-box': {'o': 1}, 'f-txt': {'o': 1}, 'a-top2': {'o': 1},
        'a-bot1': {'o': 1, 'stroke': YELLOW},
        's-box': {'o': 1, 'stroke': YELLOW}, 's-txt': {'o': 1, 'fill': YELLOW},
        'a-bot2': {'o': 1, 'stroke': YELLOW},
        'add-b': {'o': 1}, 'add-t': {'o': 1},
    })

    # Step 2: Set residual F(x) = 0 -> post-addition ReLU clips -1 to 0, returning (0, 2)!
    sc.change(bi(f'Set the branch to zero. After adding, ReLU (negatives become 0) keeps {v_in1} but clips {v_in0} to {v_out0}.',
                 f'把分支设为 0。相加后，ReLU 把负数变成 0：{v_in1} 保留，{v_in0} 被截掉。'), {
        'in-b': {'stroke': BLUE}, 'in-t': {'fill': BLUE},
        'a-bot1': {'stroke': BLUE}, 's-box': {'stroke': BLUE}, 's-txt': {'fill': BLUE}, 'a-bot2': {'stroke': BLUE},
        'f-box': {'stroke': YELLOW}, 'f-txt': {'fill': YELLOW, 'text': bi('branch = (0, 0)', '分支 = (0, 0)')},
        'add-b': {'stroke': YELLOW}, 'a-out': {'o': 1, 'stroke': YELLOW},
        'out-b': {'o': 1, 'stroke': YELLOW}, 'out-t': {'o': 1, 'fill': YELLOW},
        'ban': {'o': 1, 'stroke': YELLOW}, 'ban-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Change spatial & channel shape (7x7x4 -> 4x4x8) -> raw x cannot add directly!
    sc.change(bi('The branch output changes shape to 4×4×8, but the shortcut keeps its old shape. They cannot be added.',
                 '分支输出的形状变成了 4×4×8，捷径还是原来的形状，没法相加。'), {
        'in-t': {'text': '7×7×4', 'fill': YELLOW}, 'in-b': {'stroke': YELLOW},
        'f-box': {'stroke': PURPLE},
        'f-txt': {'fill': WHITE, 'text': bi('branch → 4×4×8', '分支 → 4×4×8')},
        's-box': {'stroke': RED, 'fill': '#2b1922'},
        's-txt': {'fill': YELLOW, 'text': bi('✗ 7×7×4: no fit', '✗ 7×7×4 对不上')},
        'add-b': {'stroke': RED},
        'out-b': {'stroke': DIM}, 'out-t': {'text': '4×4×8', 'fill': GREY},
        'ban': {'stroke': DIM}, 'ban-t': {'fill': GREY},
    })

    # Step 4: Insert 1x1 stride-2 projection on the shortcut so both paths match at 4x4x8
    sc.change(bi(f'A small extra filter on the shortcut reshapes it to 4×4×8 too, so the two can be added ({proj_params} weights in the block).',
                 f'在捷径上加一个小滤波器，把它也变成 4×4×8，两路就能相加（整个块共 {proj_params} 个参数）。'), {
        'in-b': {'stroke': BLUE}, 'in-t': {'fill': BLUE},
        'a-bot1': {'stroke': YELLOW}, 'a-bot2': {'stroke': YELLOW},
        's-box': {'stroke': YELLOW, 'fill': '#2b2818'},
        's-txt': {'fill': YELLOW, 'text': bi('filter → 4×4×8', '滤波器 → 4×4×8')},
        'add-b': {'stroke': YELLOW},
        'out-b': {'stroke': YELLOW}, 'out-t': {'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('A zero branch is not a perfect copy: ReLU still cuts negatives, and shapes must match before adding.',
                 '分支为零也不等于原样复制：ReLU 仍会截掉负数，相加前形状还必须对上。'), {
        'a-bot1': {'stroke': TEAL}, 'a-bot2': {'stroke': TEAL},
        's-box': {'stroke': TEAL, 'fill': '#142c2e'}, 's-txt': {'fill': TEAL},
        'add-b': {'stroke': TEAL}, 'a-out': {'stroke': TEAL},
        'out-b': {'stroke': TEAL, 'fill': '#142c2e'}, 'out-t': {'fill': TEAL},
        'ban': {'stroke': TEAL, 'fill': '#142c2e'}, 'ban-t': {'fill': TEAL},
    })

    return sc


dims['residual-shortcut-and-relu'] = scene_residual_shortcut_and_relu().write(OUT, 'residual-shortcut-and-relu')
print(json.dumps(dims))
