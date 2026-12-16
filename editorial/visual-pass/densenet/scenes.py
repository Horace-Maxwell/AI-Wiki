import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('densenet')
compressed = ns['compressed']
imagenet_plan = ns['imagenet_plan']

# Opening intuition & Exercise 4 example: m0 = 3, growth k = 2 across L = 3 layers -> 3, 5, 7, 9; transition theta = 0.5
m0, k, L = 3, 2, 3
widths = [m0 + i * k for i in range(L + 1)]
assert widths == [3, 5, 7, 9]
after_trans = compressed(widths[-1], 0.5)
assert after_trans == 4

plan121 = imagenet_plan()
assert plan121['depth'] == 121 and plan121['parameters'] == 7978856

OUT = R / 'public' / 'anim' / 'densenet'
dims = {}


def scene_channel_growth_and_transition():
    sc = Scene(bi('Keeping old channels and adding new ones',
                  '保留旧通道、逐层拼接与过渡压缩'), h=244)

    # Four state columns showing growing channel drawers: 3 -> 5 -> 7 -> 9, then transition -> 4 (half spatial height)
    # Each channel = 13px wide compartment? Even cleaner: vertical stacked drawer compartments!
    # Column x centers: 42, 122, 202, 282, and transition output at 358
    xs = [22, 98, 174, 250]
    cw = 44
    unit_h = 14
    y_bot = 176
    slice_fills = ['#182b49', '#1c3b47', '#231b36', '#142c2e']
    slice_strokes = [BLUE, TEAL, PURPLE, TEAL]
    slice_counts = [3, 2, 2, 2]

    for col in range(4):
        cur_y = y_bot
        for s in range(col + 1):
            sh = slice_counts[s] * unit_h - 2
            cur_y -= slice_counts[s] * unit_h
            sc.rect(f'st-{col}-{s}', xs[col], cur_y, cw, sh,
                    fill=slice_fills[s], stroke=slice_strokes[s], sw=1.4, rx=3, o=0)
        sc.text(f'lbl-{col}', xs[col] + cw / 2, y_bot + 18,
                bi(f'{widths[col]} ch', f'{widths[col]} 通道'),
                size=13, color=WHITE, weight=700, o=0)

    # Arrows between growing dense-block states
    for i in range(3):
        sc.arrow(f'arr-{i}', xs[i] + cw + 4, 134, xs[i + 1] - 4, 134, stroke=GREY, width=1.7, o=0)

    # Transition arrow + compressed smaller-grid block (4 channels, half spatial width)
    sc.arrow('arr-tr', xs[3] + cw + 4, 134, 330, 134, stroke=GREY, width=1.7, o=0)
    tr_h = after_trans * unit_h - 2
    sc.rect('tr-box', 334, y_bot - after_trans * unit_h, 48, tr_h,
            fill='#2b2818', stroke=TEAL, sw=1.6, rx=4, o=0)
    sc.text('lbl-tr', 358, y_bot + 18, bi(f'{after_trans} ch', f'压至 {after_trans}'),
            size=13, color=TEAL, weight=700, o=0)

    # Top read-all banner
    sc.rect('top-b', 18, 12, 364, 30, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('top-t', 200, 12 + 15 + 5,
            bi(f'start: {m0} input channels (growth k = {k})',
               f'起始：{m0} 个输入通道（每层新增增长率 k = {k}）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Start with 3 input channels; layer 1 appends 2 new channels -> 5 channels
    sc.change(bi(f'Start with {m0} channels. Layer 1 adds {k} new channels alongside them, making {widths[1]} in total.',
                 f'从 {m0} 个初始通道出发，第 1 层新增 {k} 个通道并排拼接，状态变为 {widths[1]} 通道。'), {
        'top-b': {'o': 1, 'stroke': YELLOW}, 'top-t': {'o': 1, 'fill': YELLOW},
        'st-0-0': {'o': 1}, 'lbl-0': {'o': 1},
        'arr-0': {'o': 1, 'stroke': YELLOW},
        'st-1-0': {'o': 1},
        'st-1-1': {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'},
        'lbl-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Layer 2 reads ALL 5 channels (not just the newest 2) and appends 2 -> 7 channels
    sc.change(bi(f'Layer 2 reads all {widths[1]} available channels—both original and new—and appends {k} more to reach {widths[2]}.',
                 f'第 2 层直接读取现有的全部 {widths[1]} 个通道（含最早输入），再添 {k} 个达到 {widths[2]} 通道。'), {
        'top-b': {'stroke': DIM},
        'top-t': {'fill': YELLOW,
                  'text': bi(f'layer 2 reads all {widths[1]} compartments → {widths[2]} ch',
                             f'第 2 层读取全部 {widths[1]} 个旧分格 → 扩至 {widths[2]} 通道')},
        'arr-0': {'stroke': GREY},
        'st-1-1': {'stroke': TEAL, 'fill': '#1c3b47'}, 'lbl-1': {'fill': WHITE},
        'arr-1': {'o': 1, 'stroke': YELLOW},
        'st-2-0': {'o': 1}, 'st-2-1': {'o': 1},
        'st-2-2': {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'},
        'lbl-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Layer 3 reads all 7 channels and appends 2 -> 9 channels
    sc.change(bi(f'Layer 3 reads all {widths[2]} channels and adds {k} more, growing the block drawer to {widths[3]} channels.',
                 f'第 3 层读取全部 {widths[2]} 个通道再添 {k} 个，把块内状态扩展到 {widths[3]} 通道。'), {
        'arr-1': {'stroke': GREY},
        'st-2-2': {'stroke': PURPLE, 'fill': '#231b36'}, 'lbl-2': {'fill': WHITE},
        'arr-2': {'o': 1, 'stroke': YELLOW},
        'st-3-0': {'o': 1}, 'st-3-1': {'o': 1}, 'st-3-2': {'o': 1},
        'st-3-3': {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'},
        'lbl-3': {'o': 1, 'fill': YELLOW},
        'top-t': {'fill': YELLOW,
                  'text': bi(f'concatenation keeps compartments ({widths[3]} ch)',
                             f'拼接保留各层独立分格（累积至 {widths[3]} 通道）')},
    })

    # Step 4: Transition compresses 9 channels with factor 0.5 -> floor(4.5) = 4 channels and pools 2x2
    sc.change(bi(f'Between blocks, a transition with factor 0.5 compresses {widths[3]} channels to {after_trans} and halves the grid.',
                 f'块间过渡层按 0.5 比例把 {widths[3]} 通道压到 {after_trans} 通道，并将空间网格边长减半。'), {
        'arr-2': {'stroke': GREY},
        'st-3-3': {'stroke': TEAL, 'fill': '#142c2e'}, 'lbl-3': {'fill': WHITE},
        'arr-tr': {'o': 1, 'stroke': YELLOW},
        'tr-box': {'o': 1, 'stroke': YELLOW},
        'lbl-tr': {'o': 1, 'fill': YELLOW},
        'top-b': {'stroke': YELLOW},
        'top-t': {'fill': YELLOW,
                  'text': bi(f'transition (0.5): {widths[3]} → {after_trans} ch + 2×2 pool',
                             f'块间过渡（0.5 压缩）：{widths[3]} → {after_trans} 通道 + 2×2 池化')},
    })

    # Step 5: Takeaway
    sc.change(bi('Dense blocks reuse earlier features by keeping channels separate, while transitions compress between blocks.',
                 '密集块通过通道拼接让后续层直接复用早先特征，再由过渡层在块间压缩尺寸与宽度。'), {
        'arr-tr': {'stroke': TEAL},
        'tr-box': {'stroke': TEAL, 'fill': '#142c2e'},
        'lbl-tr': {'fill': TEAL},
        'top-b': {'stroke': TEAL, 'fill': '#142c2e'},
        'top-t': {'fill': TEAL},
    })

    return sc


dims['channel-growth-and-transition'] = scene_channel_growth_and_transition().write(OUT, 'channel-growth-and-transition')
print(json.dumps(dims))
