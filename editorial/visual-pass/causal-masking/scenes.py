import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('causal-masking')
res = ns['demo']()

c_delta = float(res['causal_prefix_change'])        # 0.0
u_delta = float(res['unmasked_prefix_change'])      # ~1.56109
u_copy = float(res['unshifted_copy_accuracy'])      # 1.0
s_copy = float(res['shifted_copy_accuracy'])        # 0.0

OUT = R / 'public' / 'anim' / 'causal-masking'
dims = {}


def scene_future_leak_and_shift():
    sc = Scene(bi('Blocking future leaks and residual shortcuts',
                  '挡住未来泄漏与同位置残差捷径'), h=304)

    cx = [46, 108, 170, 246, 308]
    cy = 76

    # Section label above 5 token nodes
    sc.text('hdr1', 24, 34, bi('5 positions (future +4 on 3, 4)', '5 个位置（未来位置 3、4 加 4）'),
            size=13, fill=GREY, anchor='start', weight=700, o=0)

    # Curved leak arcs from future (3, 4) back to prefix (1, 2)
    sc.path('lk-1', f'M {cx[3]} {cy - 18} Q {(cx[1] + cx[3]) / 2} 26 {cx[1]} {cy - 18}',
            stroke=RED, width=2.0, o=0)
    sc.path('lk-2', f'M {cx[4]} {cy - 18} Q {(cx[2] + cx[4]) / 2} 22 {cx[2]} {cy - 18}',
            stroke=RED, width=2.0, o=0)

    # Vertical barrier wall between prefix (0..2) and future (3..4)
    wall_x = (cx[2] + cx[3]) / 2
    sc.line('wall', wall_x, 46, wall_x, 106, stroke=TEAL, width=2.6, dash='4 3', o=0)

    # 5 position rounded badges: 0, 1, 2 (prefix) and 3, 4 (future)
    for i in range(5):
        col = BLUE if i < 3 else PURPLE
        sc.rect(f'nd-{i}', cx[i] - 17, cy - 17, 34, 34, fill='#172136', stroke=col, sw=2.0, rx=17, o=0)
        sc.text(f'nt-{i}', cx[i], cy + 5, str(i), size=14, fill=WHITE, weight=700, o=0)

    # Prefix change meter bar (y = 122..140)
    bar_x, bar_max = 144, 176
    w_unm = round(bar_max * (u_delta / 2.0), 2)
    sc.text('mlbl', 24, 136, bi('prefix shift:', '前缀变化:'), size=13, fill=GREY, anchor='start', weight=700, o=0)
    sc.rect('mtr-bg', bar_x, 122, bar_max, 18, fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.rect('mtr-fg', bar_x, 122, w_unm, 18, fill=RED, rx=4, o=0)
    sc.text('mval', bar_x + bar_max + 10, 136, f'{u_delta:.2f}', size=13, fill=RED, anchor='start', weight=700, o=0)

    # Residual shortcut comparison cards (y = 162..226)
    sc.rect('c-bad', 20, 164, 174, 62, fill='#172136', stroke=RED, sw=1.4, rx=7, o=0)
    sc.text('cb-1', 107, 186, bi('Unshifted input', '未移位输入'), size=13, fill=RED, weight=700, o=0)
    sc.text('cb-2', 107, 212, bi(f'copy acc: {u_copy:.2f} ✗', f'复制准确率: {u_copy:.2f} ✗'),
            size=13, fill=WHITE, weight=700, o=0)

    sc.rect('c-ok', 206, 164, 174, 62, fill='#172136', stroke=TEAL, sw=1.4, rx=7, o=0)
    sc.text('co-1', 293, 186, bi('BOS + shifted input', 'BOS + 移位输入'), size=13, fill=TEAL, weight=700, o=0)
    sc.text('co-2', 293, 212, bi(f'copy acc: {s_copy:.2f} ✓', f'复制准确率: {s_copy:.2f} ✓'),
            size=13, fill=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 248, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 18 + 5,
            bi('Mask future keys and shift inputs to stop leaks',
               '既要遮住未来键，也要移位输入以堵住残差捷径'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Perturb future positions 3 and 4 by +4
    s1 = {'hdr1': {'o': 1}}
    for i in range(5):
        s1[f'nd-{i}'] = {'o': 1, 'stroke': YELLOW if i >= 3 else BLUE}
        s1[f'nt-{i}'] = {'o': 1, 'fill': YELLOW if i >= 3 else WHITE}
    sc.change(bi('In this 5-position test with random inputs, we add 4 to future inputs 3 and 4 to check whether earlier outputs change.',
                 '在这个 5 位置随机输入测试里，我们给未来输入 3 和 4 各加 4，检查前面的输出是否会变。'), s1)

    # Step 2: Without causal mask, future leaks back into prefix (1.56)
    sc.change(bi(f'Without a causal mask, attention reads later keys and shifts the two-layer prefix outputs by up to {u_delta:.2f}.',
                 f'不加因果掩码时，注意力会读取后面的键，使两层前缀输出发生最大 {u_delta:.2f} 的偏移。'), {
        'nd-3': {'stroke': PURPLE}, 'nd-4': {'stroke': PURPLE},
        'nt-3': {'fill': WHITE}, 'nt-4': {'fill': WHITE},
        'lk-1': {'o': 1, 'stroke': YELLOW}, 'lk-2': {'o': 1, 'stroke': YELLOW},
        'nd-0': {'stroke': YELLOW}, 'nd-1': {'stroke': YELLOW}, 'nd-2': {'stroke': YELLOW},
        'mlbl': {'o': 1}, 'mtr-bg': {'o': 1},
        'mtr-fg': {'o': 1, 'fill': YELLOW}, 'mval': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Causal mask blocks k > q -> prefix shift shrinks to 0
    sc.change(bi(f'Applying the causal mask blocks keys after each query, dropping the prefix change from {u_delta:.2f} to exact {c_delta:.0f}.',
                 f'加上因果掩码挡住各查询之后的键后，前缀变化从 {u_delta:.2f} 降为精确的 {c_delta:.0f}。'), {
        'lk-1': {'o': 0.15, 'stroke': RED}, 'lk-2': {'o': 0.15, 'stroke': RED},
        'nd-0': {'stroke': BLUE}, 'nd-1': {'stroke': BLUE}, 'nd-2': {'stroke': BLUE},
        'wall': {'o': 1, 'stroke': YELLOW},
        'mtr-fg': {'width': 2.0, 'fill': TEAL},
        'mval': {'text': f'{c_delta:.2f}', 'fill': YELLOW},
    })

    # Step 4: Residual shortcut check (unshifted copy = 1.00 vs BOS + shifted copy = 0.00)
    sc.change(bi(f'A mask alone cannot block an unshifted residual copy (fake accuracy {u_copy:.2f}); shifting with BOS drops raw copying to {s_copy:.2f}.',
                 f'仅靠掩码挡不住未移位残差直接复制答案（虚假准确率 {u_copy:.2f}）；插入 BOS 并移位后纯复制降为 {s_copy:.2f}。'), {
        'wall': {'stroke': TEAL}, 'mval': {'fill': TEAL},
        'c-bad': {'o': 1, 'stroke': YELLOW}, 'cb-1': {'o': 1}, 'cb-2': {'o': 1, 'fill': YELLOW},
        'c-ok': {'o': 1, 'stroke': YELLOW}, 'co-1': {'o': 1}, 'co-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, fair next-token prediction needs both a causal mask on keys and a shifted target sequence.',
                 '在这个小例子里，公平的下一词预测既需要对键加因果掩码，也需要把目标相对输入移位。'), {
        'c-bad': {'stroke': RED}, 'cb-2': {'fill': WHITE},
        'c-ok': {'stroke': TEAL}, 'co-2': {'fill': WHITE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['future-leak-and-shift'] = scene_future_leak_and_shift().write(OUT, 'future-leak-and-shift')
print(json.dumps(dims))
