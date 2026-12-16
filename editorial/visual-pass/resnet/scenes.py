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
    sc = Scene(bi('What a residual shortcut passes—and clips',
                  '残差捷径传递了什么，又截断了什么'), h=242)

    # Left input box
    sc.rect('in-b', 14, 86, 68, 46, fill='#182b49', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('in-t', 48, 86 + 23 + 5, f'({v_in0}, {v_in1})', size=13, color=BLUE, weight=700, o=0)

    # Top path: Residual branch F(x)
    sc.arrow('a-top1', 84, 98, 122, 54, stroke=GREY, width=1.8, o=0)
    sc.rect('f-box', 124, 32, 118, 42, fill='#172136', stroke=PURPLE, sw=1.5, rx=6, o=0)
    sc.text('f-txt', 183, 32 + 21 + 5, bi('residual F(x)', '残差分支 F(x)'),
            size=13, color=WHITE, weight=600, o=0)
    sc.arrow('a-top2', 244, 54, 272, 98, stroke=GREY, width=1.8, o=0)

    # Bottom path: Shortcut S(x)
    sc.arrow('a-bot1', 84, 120, 122, 158, stroke=GREY, width=1.8, o=0)
    sc.rect('s-box', 124, 138, 118, 42, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('s-txt', 183, 138 + 21 + 5, bi('shortcut: x', '恒等捷径：x'),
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
            bi('output = ReLU(F(x) + shortcut)', '块输出 = ReLU(残差 F(x) + 捷径)'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Signed input (-1, 2) splits into residual branch F(x) and identity shortcut x
    sc.change(bi(f'Feed signed values ({v_in0}, {v_in1}) into two paths: a learned residual branch and a direct shortcut.',
                 f'将带正负号的 ({v_in0}, {v_in1}) 分成两路：上方学残差变化，下方走直接捷径。'), {
        'in-b': {'o': 1, 'stroke': YELLOW}, 'in-t': {'o': 1, 'fill': YELLOW},
        'a-top1': {'o': 1}, 'f-box': {'o': 1}, 'f-txt': {'o': 1}, 'a-top2': {'o': 1},
        'a-bot1': {'o': 1, 'stroke': YELLOW},
        's-box': {'o': 1, 'stroke': YELLOW}, 's-txt': {'o': 1, 'fill': YELLOW},
        'a-bot2': {'o': 1, 'stroke': YELLOW},
        'add-b': {'o': 1}, 'add-t': {'o': 1},
    })

    # Step 2: Set residual F(x) = 0 -> post-addition ReLU clips -1 to 0, returning (0, 2)!
    sc.change(bi(f'Set the residual branch to zero: post-addition ReLU keeps {v_in1} but clips {v_in0} to {v_out0}.',
                 f'把残差分支设为零：加法后的 ReLU 保留 {v_in1}，却把负值 {v_in0} 截成 {v_out0}。'), {
        'in-b': {'stroke': BLUE}, 'in-t': {'fill': BLUE},
        'a-bot1': {'stroke': BLUE}, 's-box': {'stroke': BLUE}, 's-txt': {'fill': BLUE}, 'a-bot2': {'stroke': BLUE},
        'f-box': {'stroke': YELLOW}, 'f-txt': {'fill': YELLOW, 'text': bi('F(x) = (0, 0)', 'F(x) = (0, 0)')},
        'add-b': {'stroke': YELLOW}, 'a-out': {'o': 1, 'stroke': YELLOW},
        'out-b': {'o': 1, 'stroke': YELLOW}, 'out-t': {'o': 1, 'fill': YELLOW},
        'ban': {'o': 1, 'stroke': YELLOW}, 'ban-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Change spatial & channel shape (7x7x4 -> 4x4x8) -> raw x cannot add directly!
    sc.change(bi('When stride 2 shrinks side 7 to 4 and doubles channels to 8, the raw input no longer fits the sum.',
                 '当步幅 2 把边长 7 缩为 4、通道翻倍为 8 时，原输入形状不再匹配，无法直接相加。'), {
        'in-t': {'text': '7²×4', 'fill': YELLOW}, 'in-b': {'stroke': YELLOW},
        'f-box': {'stroke': PURPLE},
        'f-txt': {'fill': WHITE, 'text': bi('stride 2 → 4²×8', '步幅 2 → 4²×8')},
        's-box': {'stroke': RED, 'fill': '#2b1922'},
        's-txt': {'fill': YELLOW, 'text': bi('✗ 7²×4 mismatch', '✗ 7²×4 维度不合')},
        'add-b': {'stroke': RED},
        'out-b': {'stroke': DIM}, 'out-t': {'text': '4²×8', 'fill': GREY},
        'ban': {'stroke': DIM}, 'ban-t': {'fill': GREY},
    })

    # Step 4: Insert 1x1 stride-2 projection on the shortcut so both paths match at 4x4x8
    sc.change(bi(f'A stride-2 projection reshapes the shortcut to side 4 and 8 channels so both add ({proj_params} weights).',
                 f'在捷径上加步幅 2 投影同样变为边长 4、8 通道，两路才能合法相加（共 {proj_params} 参数）。'), {
        'in-b': {'stroke': BLUE}, 'in-t': {'fill': BLUE},
        'a-bot1': {'stroke': YELLOW}, 'a-bot2': {'stroke': YELLOW},
        's-box': {'stroke': YELLOW, 'fill': '#2b2818'},
        's-txt': {'fill': YELLOW, 'text': bi('1×1 proj → 4²×8', '1×1 投影 → 4²×8')},
        'add-b': {'stroke': YELLOW},
        'out-b': {'stroke': YELLOW}, 'out-t': {'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Shortcuts measure changes from a reference path, but shape projections and post-sum ReLUs still matter.',
                 '残差块围绕捷径学习增量，但维度变化时的投影方式以及加法后的 ReLU 门控同样决定实际输出。'), {
        'a-bot1': {'stroke': TEAL}, 'a-bot2': {'stroke': TEAL},
        's-box': {'stroke': TEAL, 'fill': '#142c2e'}, 's-txt': {'fill': TEAL},
        'add-b': {'stroke': TEAL}, 'a-out': {'stroke': TEAL},
        'out-b': {'stroke': TEAL, 'fill': '#142c2e'}, 'out-t': {'fill': TEAL},
        'ban': {'stroke': TEAL, 'fill': '#142c2e'}, 'ban-t': {'fill': TEAL},
    })

    return sc


dims['residual-shortcut-and-relu'] = scene_residual_shortcut_and_relu().write(OUT, 'residual-shortcut-and-relu')
print(json.dumps(dims))
