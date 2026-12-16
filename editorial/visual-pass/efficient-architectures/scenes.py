import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('efficient-architectures')
separable_and_dense = ns['separable_and_dense']
example = ns['example']

x_arr, d_arr, p_arr = example()
cin = x_arr.shape[2]
cout = p_arr.shape[1]
n_pos = x_arr.shape[0] * x_arr.shape[1]
k_sq = d_arr.shape[0] * d_arr.shape[1]
mid_vals = x_arr.size

_, _, _, (sep_macs, dense_macs), (sep_w, dense_w) = separable_and_dense(x_arr, d_arr, p_arr)
dw_macs = n_pos * cin * k_sq                 # 450
pw3_macs = sep_macs - dw_macs                # 150

_, _, _, (single_sep, single_dense), _ = separable_and_dense(x_arr, d_arr, p_arr[:, :1])
pw1_macs = single_sep - dw_macs              # 50

OUT = R / 'public' / 'anim' / 'efficient-architectures'


def scene_separable_work_comparison():
    sc = Scene(bi('When splitting a filter saves arithmetic',
                  '拆分卷积何时省算术、何时反而更费'), h=252)

    bx0 = 114.0
    bw_max = 194.0

    def W_ops(ops):
        return ops / float(dense_macs) * bw_max

    # Section 1: 2 inputs -> 3 outputs (5x5 image)
    sc.text('sec1-hdr', 14, 22,
            bi(f'{cin} inputs → {cout} outputs (5×5 image)', f'{cin} 输入通道 → {cout} 输出通道（5×5 图像）'),
            size=13, fill=WHITE, anchor='start', weight=700, o=0)

    y1, y2 = 38.0, 72.0
    sc.text('r1-lbl', 14, y1 + 13, bi('Dense 3×3', '普通 3×3'),
            size=13, fill=PURPLE, anchor='start', weight=700, o=0)
    sc.rect('r1-bar', bx0, y1, 0, 16, fill=PURPLE, rx=3, o=0)
    sc.text('r1-val', bx0 + W_ops(dense_macs) + 8, y1 + 13, f'{dense_macs}',
            size=13, fill=PURPLE, anchor='start', weight=700, o=0)

    sc.text('r2-lbl', 14, y2 + 13, bi('Split 2-step', '分步可分离'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.rect('r2-dw', bx0, y2, 0, 16, fill=BLUE, rx=2, o=0)
    sc.rect('r2-pw', bx0 + W_ops(dw_macs), y2, 0, 16, fill=TEAL, rx=2, o=0)
    sc.text('r2-val', bx0 + W_ops(sep_macs) + 8, y2 + 13,
            f'{sep_macs} ({dw_macs}+{pw3_macs}) ✓',
            size=13, fill=TEAL, anchor='start', weight=700, o=0)

    sc.text('mid-note', bx0, 110,
            bi(f'weights: {dense_w} → {sep_w} | +{mid_vals} middle values',
               f'权重：{dense_w} → {sep_w}｜暂存 {mid_vals} 个中间值'),
            size=13, fill=GREY, anchor='start', weight=700, o=0)

    # Section 2: 2 inputs -> 1 output (when splitting costs more)
    sc.text('sec2-hdr', 14, 144,
            bi(f'{cin} inputs → 1 output (splitting costs more)', f'{cin} 输入通道 → 1 输出通道（分步反而更多）'),
            size=13, fill=WHITE, anchor='start', weight=700, o=0)

    y3, y4 = 160.0, 194.0
    sc.text('r3-lbl', 14, y3 + 13, bi('Dense 3×3', '普通 3×3'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.rect('r3-bar', bx0, y3, 0, 16, fill=TEAL, rx=3, o=0)
    sc.text('r3-val', bx0 + W_ops(single_dense) + 8, y3 + 13, f'{single_dense} ✓',
            size=13, fill=TEAL, anchor='start', weight=700, o=0)

    sc.text('r4-lbl', 14, y4 + 13, bi('Split 2-step', '分步可分离'),
            size=13, fill=RED, anchor='start', weight=700, o=0)
    sc.rect('r4-dw', bx0, y4, 0, 16, fill=BLUE, rx=2, o=0)
    sc.rect('r4-pw', bx0 + W_ops(dw_macs), y4, 0, 16, fill=RED, rx=2, o=0)
    sc.text('r4-val', bx0 + W_ops(single_sep) + 8, y4 + 13,
            f'{single_sep} ({dw_macs}+{pw1_macs}) ×',
            size=13, fill=RED, anchor='start', weight=700, o=0)

    sc.text('foot', 200, 238,
            bi('multiply-add count (still measure real device latency)',
               '乘加运算次数（实际延迟仍需在目标设备上实测）'),
            size=13, fill=GREY, o=0)

    # Step 1: Dense 3x3 filter on 2 -> 3 channels costs 54 weights and 1350 multiply-adds
    sc.change(bi(f'Mixing {cin} input channels into {cout} outputs with one dense filter takes {dense_w} weights and {dense_macs} multiply-adds.',
                 f'用普通滤波把 {cin} 个输入通道混成 {cout} 个输出通道，需要 {dense_w} 个权重、{dense_macs} 次乘加。'), {
        'sec1-hdr': {'o': 1}, 'foot': {'o': 1},
        'r1-lbl': {'o': 1, 'fill': YELLOW},
        'r1-bar': {'o': 1, 'width': W_ops(dense_macs), 'fill': YELLOW},
        'r1-val': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Separable two-step block cuts work to 450 + 150 = 600 ops and 24 weights
    sc.change(bi(f'Splitting into per-channel filtering ({dw_macs}) plus channel mixing ({pw3_macs}) cuts work to {sep_macs} operations and {sep_w} weights.',
                 f'拆成逐通道滤波（{dw_macs}）加通道混合（{pw3_macs}），工作量降为 {sep_macs} 次乘加、{sep_w} 个权重。'), {
        'r1-lbl': {'fill': PURPLE}, 'r1-bar': {'fill': PURPLE}, 'r1-val': {'fill': PURPLE},
        'r2-lbl': {'o': 1, 'fill': YELLOW},
        'r2-dw': {'o': 1, 'width': W_ops(dw_macs), 'fill': YELLOW},
        'r2-pw': {'o': 1, 'width': W_ops(pw3_macs), 'fill': YELLOW},
        'r2-val': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Note the rank-1 pattern reuse and 50 extra intermediate values stored in memory
    sc.change(bi(f'That split reuses one spatial pattern per input channel and stores {mid_vals} extra middle values in memory.',
                 f'这种拆分让每个输入通道共用单一空间模式，中途还要额外暂存 {mid_vals} 个中间激活值。'), {
        'r2-lbl': {'fill': TEAL}, 'r2-dw': {'fill': BLUE}, 'r2-pw': {'fill': TEAL}, 'r2-val': {'fill': TEAL},
        'mid-note': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: With only 1 output channel, splitting costs 500 ops vs 450 for dense!
    sc.change(bi(f'With only 1 output channel, splitting backfires: the two-step block spends {single_sep} operations versus {single_dense} for dense.',
                 f'若只有 1 个输出通道，拆分反而更费算术：分步需 {single_sep} 次乘加，普通滤波只需 {single_dense} 次。'), {
        'mid-note': {'fill': GREY},
        'sec2-hdr': {'o': 1},
        'r3-lbl': {'o': 1}, 'r3-bar': {'o': 1, 'width': W_ops(single_dense)}, 'r3-val': {'o': 1},
        'r4-lbl': {'o': 1, 'fill': YELLOW},
        'r4-dw': {'o': 1, 'width': W_ops(dw_macs), 'fill': YELLOW},
        'r4-pw': {'o': 1, 'width': W_ops(pw1_macs), 'fill': YELLOW},
        'r4-val': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Count operations and middle memory traffic first, then time the real device—fewer weights alone do not prove speed.',
                 '先算清运算量与中间数据搬运，再去目标设备上实测——仅凭参数减少不能保证更快。'), {
        'r4-lbl': {'fill': RED},
        'r4-dw': {'fill': BLUE},
        'r4-pw': {'fill': RED},
        'r4-val': {'fill': RED},
    })

    return sc


dims = {'separable-work-comparison': scene_separable_work_comparison().write(OUT, 'separable-work-comparison')}
print(json.dumps(dims))
