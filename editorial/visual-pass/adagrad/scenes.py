import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('adagrad')
adagrad_step = ns['step']

batches = ([1, 0], [1, 0], [1, 0], [1, 1])
p_cur = np.zeros(2)
s_cur = np.zeros(2)
s_hist = []
d_hist = []
for g in batches:
    g_arr = np.asarray(g, dtype=np.float64)
    p_next, s_cur, eff = adagrad_step(p_cur, s_cur, g_arr)
    s_hist.append(s_cur.copy())
    d_hist.append(np.abs(p_next - p_cur))
    p_cur = p_next

s1_f = int(round(s_hist[0][0]))
s3_f = int(round(s_hist[2][0]))
s4_f = int(round(s_hist[3][0]))
s4_r = int(round(s_hist[3][1]))

d1_f = float(d_hist[0][0])
d3_f = float(d_hist[2][0])
d4_f = float(d_hist[3][0])
d4_r = float(d_hist[3][1])
g_shared = int(batches[-1][0])

OUT = R / 'public' / 'anim' / 'adagrad'


def scene_coordinate_history_scaling():
    sc = Scene(bi('Why each weight keeps its own step history',
                  '为什么每个权重各记各的历史账'), h=250)

    base_y = 188.0
    h_scale = 24.0     # 4 -> 96 px
    d_scale = 200.0    # 0.455 -> 91 px

    # Left card: frequent weight
    sc.rect('c-freq', 20, 18, 170, 214, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('t-freq', 105, 42, bi('frequent weight', '常出现权重'),
            size=14, fill=WHITE, weight=700, o=0)
    sc.line('b-freq', 36, base_y, 174, base_y, stroke=GREY, width=1.4, o=0)

    sc.rect('hf-bar', 46, base_y - 2, 40, 2, fill=PURPLE, rx=4, o=0)
    sc.text('hf-val', 66, base_y - 10, '0', size=14, fill=PURPLE, weight=700, o=0)
    sc.text('hf-lbl', 66, 212, bi('history', '历史'), size=13, fill=GREY, o=0)

    sc.rect('df-bar', 118, base_y - 2, 40, 2, fill=BLUE, rx=4, o=0)
    sc.text('df-val', 138, base_y - 10, '0', size=14, fill=BLUE, weight=700, o=0)
    sc.text('df-lbl', 138, 212, bi('step', '步幅'), size=13, fill=GREY, o=0)

    # Right card: rare weight
    sc.rect('c-rare', 210, 18, 170, 214, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('t-rare', 295, 42, bi('rare weight', '刚出现权重'),
            size=14, fill=WHITE, weight=700, o=0)
    sc.line('b-rare', 226, base_y, 364, base_y, stroke=GREY, width=1.4, o=0)

    sc.rect('hr-bar', 236, base_y - 2, 40, 2, fill=PURPLE, rx=4, o=0)
    sc.text('hr-val', 256, base_y - 10, '0', size=14, fill=GREY, weight=700, o=0)
    sc.text('hr-lbl', 256, 212, bi('history', '历史'), size=13, fill=GREY, o=0)

    sc.rect('dr-bar', 308, base_y - 2, 40, 2, fill=TEAL, rx=4, o=0)
    sc.text('dr-val', 328, base_y - 10, '0', size=14, fill=GREY, weight=700, o=0)
    sc.text('dr-lbl', 328, 212, bi('step', '步幅'), size=13, fill=GREY, o=0)

    # Step 1: Batch 1 hits left weight (history 1, step 0.45); right stays 0
    hf1 = h_scale * s1_f
    df1 = d_scale * d1_f
    sc.change(bi(f'Two weights start with empty histories. Batch 1 gives the left weight slope {g_shared}, so it steps {d1_f:.2f}.',
                 f'两个权重起初历史都为空。第 1 批只给左侧斜率 {g_shared}，它迈出 {d1_f:.2f}。'), {
        'c-freq': {'o': 1, 'stroke': YELLOW}, 't-freq': {'o': 1}, 'b-freq': {'o': 1},
        'hf-lbl': {'o': 1}, 'df-lbl': {'o': 1},
        'hf-bar': {'o': 1, 'y': base_y - hf1, 'height': hf1, 'fill': YELLOW},
        'hf-val': {'o': 1, 'y': base_y - hf1 - 8, 'text': f'{s1_f}', 'fill': YELLOW},
        'df-bar': {'o': 1, 'y': base_y - df1, 'height': df1, 'fill': YELLOW},
        'df-val': {'o': 1, 'y': base_y - df1 - 8, 'text': f'{d1_f:.2f}', 'fill': YELLOW},
        'c-rare': {'o': 1}, 't-rare': {'o': 1}, 'b-rare': {'o': 1},
        'hr-lbl': {'o': 1}, 'dr-lbl': {'o': 1},
        'hr-bar': {'o': 1}, 'hr-val': {'o': 1},
        'dr-bar': {'o': 1}, 'dr-val': {'o': 1},
    })

    # Step 2: Batches 2 and 3 grow left history to 3, shrinking its step to 0.27
    hf3 = h_scale * s3_f
    df3 = d_scale * d3_f
    sc.change(bi(f'Batches 2 and 3 hit that left weight again: its squared-slope sum grows to {s3_f}, shrinking its step to {d3_f:.2f}.',
                 f'第 2、3 批继续触发左侧权重：斜率平方和涨到 {s3_f}，步幅缩到 {d3_f:.2f}。'), {
        'hf-bar': {'y': base_y - hf3, 'height': hf3, 'fill': YELLOW},
        'hf-val': {'y': base_y - hf3 - 8, 'text': f'{s3_f}', 'fill': YELLOW},
        'df-bar': {'y': base_y - df3, 'height': df3, 'fill': YELLOW},
        'df-val': {'y': base_y - df3 - 8, 'text': f'{d3_f:.2f}', 'fill': YELLOW},
    })

    # Step 3: Batch 4 gives both weights slope 1; busy weight reaches history 4 and steps only 0.24
    hf4 = h_scale * s4_f
    df4 = d_scale * d4_f
    sc.change(bi(f'In batch 4 both weights get the same slope, {g_shared}. With history {s4_f}, the busy weight steps only {d4_f:.2f}.',
                 f'第 4 批给两边完全相同的斜率 {g_shared}。常出现权重的历史升至 {s4_f}，只迈出 {d4_f:.2f}。'), {
        'hf-bar': {'y': base_y - hf4, 'height': hf4, 'fill': YELLOW},
        'hf-val': {'y': base_y - hf4 - 8, 'text': f'{s4_f}', 'fill': YELLOW},
        'df-bar': {'y': base_y - df4, 'height': df4, 'fill': YELLOW},
        'df-val': {'y': base_y - df4 - 8, 'text': f'{d4_f:.2f}', 'fill': YELLOW},
    })

    # Step 4: Rare weight appears for the first time -> history 1, step 0.45!
    hr4 = h_scale * s4_r
    dr4 = d_scale * d4_r
    sc.change(bi(f'The rare weight was quiet until now: its history is just {s4_r}, so the same slope gives a {d4_r:.2f} step.',
                 f'右侧权重此前一直安静，历史只有 {s4_r}，同样的斜率能迈出 {d4_r:.2f}。'), {
        'c-freq': {'stroke': DIM},
        'hf-bar': {'fill': PURPLE}, 'hf-val': {'fill': PURPLE},
        'df-bar': {'fill': BLUE}, 'df-val': {'fill': BLUE},
        'c-rare': {'stroke': YELLOW},
        'hr-bar': {'y': base_y - hr4, 'height': hr4, 'fill': YELLOW},
        'hr-val': {'y': base_y - hr4 - 8, 'text': f'{s4_r}', 'fill': YELLOW},
        'dr-bar': {'y': base_y - dr4, 'height': dr4, 'fill': YELLOW},
        'dr-val': {'y': base_y - dr4 - 8, 'text': f'{d4_r:.2f}', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Adagrad tracks squared slopes per weight, giving a newly active weight a larger multiplier than a busy one.',
                 'Adagrad 按权重累积斜率平方，让刚出现的特征比常活跃特征保有更大步幅比例。'), {
        'c-rare': {'stroke': TEAL},
        'hr-bar': {'fill': PURPLE}, 'hr-val': {'fill': PURPLE},
        'dr-bar': {'fill': TEAL}, 'dr-val': {'fill': TEAL},
    })

    return sc


dims = {'coordinate-history-scaling': scene_coordinate_history_scaling().write(OUT, 'coordinate-history-scaling')}
print(json.dumps(dims))
