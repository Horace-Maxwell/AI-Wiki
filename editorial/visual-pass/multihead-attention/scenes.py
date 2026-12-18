import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('multihead-attention')
x_all = ns['data']()
teacher_theta = ns['teacher']()
demo_out = ns['demo']()

# Find the sample where token 1 has attributes (1, -1) and token 2 has (-1, 1)
idx = next(i for i in range(len(x_all))
           if list(x_all[i, 0, 2:]) == [1.0, -1.0] and list(x_all[i, 1, 2:]) == [-1.0, 1.0])
sample = x_all[idx:idx + 1]
y_out, cache = ns['forward'](teacher_theta, sample)
_, _, _, v_h, p_h, c_out, _ = cache

a1 = [float(v) for v in sample[0, 0, 2:]]
a2 = [float(v) for v in sample[0, 1, 2:]]
avg_v = [float(v) for v in sample[0, :, 2:].mean(axis=0)]

w_pref = float(p_h[0, 0, 0, 0])
z_heads = p_h @ v_h
z1 = [float(v) for v in z_heads[0, 0, 0]]
z2 = [float(v) for v in z_heads[0, 1, 0]]
mse_avg = float(demo_out['mean_pool_readout_mse'])

OUT = R / 'public' / 'anim' / 'multihead-attention'
dims = {}


def scene_two_heads_keep_clues_apart():
    sc = Scene(bi('How two heads keep opposite clues apart',
                  '两个注意力头如何分开保留相反线索'), h=260)

    # Top: two input tokens
    sc.rect('tok1', 42, 18, 138, 34, fill='#182338', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('t1-txt', 111, 40,
            bi(f'token 1: ({fmt(a1[0])}, {fmt(a1[1])})', f'词 1：({fmt(a1[0])}, {fmt(a1[1])})'),
            size=13, color=BLUE, weight=700, o=0)

    sc.rect('tok2', 220, 18, 138, 34, fill='#182338', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('t2-txt', 289, 40,
            bi(f'token 2: ({fmt(a2[0])}, {fmt(a2[1])})', f'词 2：({fmt(a2[0])}, {fmt(a2[1])})'),
            size=13, color=BLUE, weight=700, o=0)

    # Left branch: restricted single average cancels opposite values
    sc.arrow('avg-l', 94, 54, 78, 96, color=RED, width=1.8, o=0)
    sc.arrow('avg-r', 238, 54, 96, 96, color=RED, width=1.8, o=0)
    sc.rect('avg-box', 22, 100, 126, 64, fill='#1f1a28', stroke=RED, sw=1.6, rx=6, o=0)
    sc.text('avg-h', 85, 123, bi('1 average ✗', '单次平均 ✗'), size=13, color=RED, weight=700, o=0)
    sc.text('avg-v', 85, 149, f'({fmt(avg_v[0])}, {fmt(avg_v[1])})', size=14, color=RED, weight=700, o=0)
    sc.text('err-avg', 85, 188,
            bi(f'error: {mse_avg:.2f}', f'误差：{mse_avg:.2f}'),
            size=13, color=RED, weight=700, o=0)

    # Right branch: two heads read separately and concatenate side by side
    sc.arrow('h1-arr', 124, 54, 214, 96, color=TEAL, width=2.2, o=0)
    sc.arrow('h2-arr', 302, 54, 326, 96, color=PURPLE, width=2.2, o=0)

    sc.rect('h1-box', 164, 100, 106, 64, fill='#162536', stroke=TEAL, sw=1.6, rx=6, o=0)
    sc.text('h1-h', 217, 123, bi('head 1 ✓', '第 1 头 ✓'), size=13, color=TEAL, weight=700, o=0)
    sc.text('h1-v', 217, 149, f'({z1[0]:.2f}, {z1[1]:.2f})', size=13, color=TEAL, weight=700, o=0)

    sc.rect('h2-box', 274, 100, 106, 64, fill='#162536', stroke=PURPLE, sw=1.6, rx=6, o=0)
    sc.text('h2-h', 327, 123, bi('head 2 ✓', '第 2 头 ✓'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('h2-v', 327, 149, f'({z2[0]:.2f}, {z2[1]:.2f})', size=13, color=PURPLE, weight=700, o=0)

    sc.text('join-lbl', 272, 188,
            bi('joined side by side → error ≈ 0', '并排拼接 → 拟合误差 ≈ 0'),
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 212, 364, 34, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('bt', 200, 234,
            bi('Separate heads read distinct places before mixing',
               '多头先分别读取不同位置，再把结果混合输出'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Two opposite tokens
    sc.change(bi(f'In this synthetic two-token input, the first token holds ({fmt(a1[0])}, {fmt(a1[1])}) and the second holds ({fmt(a2[0])}, {fmt(a2[1])}).',
                 f'在这个双词合成例子里，前一个词携带 ({fmt(a1[0])}, {fmt(a1[1])})，后一个词携带相反的 ({fmt(a2[0])}, {fmt(a2[1])})。'), {
        'tok1': {'o': 1, 'stroke': YELLOW}, 't1-txt': {'o': 1, 'fill': YELLOW},
        'tok2': {'o': 1, 'stroke': YELLOW}, 't2-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Single average cancels both tokens to (0, 0)
    sc.change(bi(f'Averaging both tokens straight away cancels them to ({fmt(avg_v[0])}, {fmt(avg_v[1])}), leaving a baseline error of {mse_avg:.2f}.',
                 f'直接把两词求平均会相互抵消成 ({fmt(avg_v[0])}, {fmt(avg_v[1])})，受限基线误差达 {mse_avg:.2f}。'), {
        'tok1': {'stroke': BLUE}, 't1-txt': {'fill': BLUE},
        'tok2': {'stroke': BLUE}, 't2-txt': {'fill': BLUE},
        'avg-l': {'o': 1, 'stroke': YELLOW}, 'avg-r': {'o': 1, 'stroke': YELLOW},
        'avg-box': {'o': 1, 'stroke': YELLOW},
        'avg-h': {'o': 1, 'fill': YELLOW}, 'avg-v': {'o': 1, 'fill': YELLOW},
        'err-avg': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Head 1 focuses 0.997 on token 1 -> (0.99, -0.99)
    sc.change(bi(f'With two heads, the first puts {w_pref:.3f} weight on the first token and reads ({z1[0]:.2f}, {z1[1]:.2f}).',
                 f'改用两头时，第一头把 {w_pref:.3f} 的权重放在前一个词上，读出 ({z1[0]:.2f}, {z1[1]:.2f})。'), {
        'avg-l': {'stroke': RED}, 'avg-r': {'stroke': RED},
        'avg-box': {'stroke': RED}, 'avg-h': {'fill': RED},
        'avg-v': {'fill': RED}, 'err-avg': {'fill': RED},
        'h1-arr': {'o': 1, 'stroke': YELLOW},
        'h1-box': {'o': 1, 'stroke': YELLOW},
        'h1-h': {'o': 1, 'fill': YELLOW}, 'h1-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Head 2 focuses 0.997 on token 2 -> (-0.99, 0.99) concatenated alongside
    sc.change(bi(f'The second head puts {w_pref:.3f} weight on the second token and places ({z2[0]:.2f}, {z2[1]:.2f}) alongside the first.',
                 f'第二头把 {w_pref:.3f} 的权重放在后一个词上，将 ({z2[0]:.2f}, {z2[1]:.2f}) 并排拼在旁边。'), {
        'h1-arr': {'stroke': TEAL}, 'h1-box': {'stroke': TEAL},
        'h1-h': {'fill': TEAL}, 'h1-v': {'fill': TEAL},
        'h2-arr': {'o': 1, 'stroke': YELLOW},
        'h2-box': {'o': 1, 'stroke': YELLOW},
        'h2-h': {'o': 1, 'fill': YELLOW}, 'h2-v': {'o': 1, 'fill': YELLOW},
        'join-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway with scope limit
    sc.change(bi('In this small synthetic task (not a universal rule against one head), separate heads preserve clues that one average blurs.',
                 '在这个合成小任务里（非单头必败的普遍结论），多头保留了单次平均抹掉的差异。'), {
        'h2-arr': {'stroke': PURPLE}, 'h2-box': {'stroke': PURPLE},
        'h2-h': {'fill': PURPLE}, 'h2-v': {'fill': PURPLE},
        'join-lbl': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('two-heads-keep-clues-apart', scene_two_heads_keep_clues_apart)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
