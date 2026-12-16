import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('state-estimation')
N = ns['N']
DOORS = set(ns['DOORS'])
rows = ns['rows']

b_k1 = rows[0][8]   # k = 1, true = 3, z = door -> 0.2581 on {0,3,4}
b_k3 = rows[2][8]   # k = 3, true = 5, z = wall -> 0.5523 on 5
b_k4 = rows[3][8]   # k = 4, true = 6, false z = door -> 0.3485 on 3, 0.2646 on 6
b_k8 = rows[7][8]   # k = 8, true = 0, z = door -> 0.7191 on 0

p_d1 = float(b_k1[0])
p_t3 = float(b_k3[5])
p_f4, p_t4 = float(b_k4[3]), float(b_k4[6])
p_t8 = float(b_k8[0])

OUT = R / 'public' / 'anim' / 'state-estimation'
dims = {}


def scene_ring_corridor_bayes_filter():
    sc = Scene(bi('Tracking hallway belief with noisy sensors',
                  '走廊里的机器人如何用概率追踪位置'), h=300)

    x0, step_x, bw = 28.0, 35.0, 24.0
    base_y, max_h = 192.0, 142.0  # probability 0.80 -> 142 px

    def H(prob):
        return max(2.0, (float(prob) / 0.80) * max_h)

    sc.line('base', 18, base_y, 382, base_y, stroke=GREY, width=1.5, o=0)

    for i in range(N):
        cx = x0 + i * step_x + bw / 2
        h0 = H(1.0 / N)
        sc.rect(f'b-{i}', x0 + i * step_x, base_y - h0, bw, h0,
                fill=BLUE, rx=3, o=0)
        sc.text(f'c-{i}', cx, base_y + 18, f'{i}', size=13,
                color=TEAL if i in DOORS else GREY, weight=700, o=0)
        if i in DOORS:
            sc.rect(f'd-{i}', cx - 7, base_y + 24, 14, 6, fill=TEAL, rx=2, o=0)

    # Robot true-cell marker dot below cell index
    sc.circle('rob', x0 + 3 * step_x + bw / 2, base_y + 38, 4.5, fill=WHITE, o=0)
    sc.text('l-rob', 200, 24, '', size=13, color=YELLOW, weight=700, o=0)

    # Dynamic value label above featured bar(s)
    sc.text('v-a', x0 + 3 * step_x + bw / 2, base_y - H(p_d1) - 8, '',
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('v-b', x0 + 6 * step_x + bw / 2, base_y - H(p_t4) - 8, '',
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 248, 376, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 271,
            bi('Shift belief by motion and reweight by readings',
               '用运动推移分布、用读数重新加权，不轻易抹杀真实位置'),
            size=13, color=YELLOW, weight=700, o=0)

    def bars_for(bel, hi_cells, col_hi=YELLOW, col_other=BLUE):
        u = {}
        for i in range(N):
            bh = H(bel[i])
            u[f'b-{i}'] = {'y': base_y - bh, 'height': bh,
                           'fill': col_hi if i in hi_cells else col_other}
        return u

    # Step 1: First "door" reading boosts doors {0, 3, 4} to 0.2581
    s1 = {'base': {'o': 1}, 'rob': {'o': 1}}
    for i in range(N):
        s1[f'b-{i}'] = {'o': 1}
        s1[f'c-{i}'] = {'o': 1}
        if i in DOORS:
            s1[f'd-{i}'] = {'o': 1}
    for k, v in bars_for(b_k1, DOORS, YELLOW, BLUE).items():
        s1[k] = {**s1.get(k, {}), **v}
    s1['v-a'] = {'o': 1, 'x': x0 + 3 * step_x + bw / 2,
                 'y': base_y - H(p_d1) - 8, 'text': f'{p_d1:.4f}', 'fill': YELLOW}
    s1['l-rob'] = {'o': 1, 'text': bi('doors at 0, 3, 4; truth ● at 3', '门在 0, 3, 4 格；真值 ● 在第 3 格'),
                   'fill': GREY}
    sc.change(bi(f'In this toy hallway with doors at 0, 3 and 4, seeing a door raises each door cell to {p_d1:.4f}.',
                 f'在这个门位于 0、3、4 格的玩具走廊里，看到一扇门会把三个门格的概率都升到 {p_d1:.4f}。'), s1)

    # Step 2: By step 3 (door -> door -> wall), true cell 5 reaches 0.5523
    s2 = bars_for(b_k3, {5}, YELLOW, BLUE)
    s2['rob'] = {'cx': x0 + 5 * step_x + bw / 2}
    s2['v-a'] = {'x': x0 + 5 * step_x + bw / 2, 'y': base_y - H(p_t3) - 8,
                 'text': f'{p_t3:.4f}', 'fill': YELLOW}
    s2['l-rob'] = {'text': bi('step 3: truth ● at cell 5', '第 3 步：真值 ● 在第 5 格'), 'fill': GREY}
    sc.change(bi(f'Moving past a second door and then a wall singles out true cell 5 with probability {p_t3:.4f}.',
                 f'继续走过第二扇门再看到墙，只剩真实第 5 格这一串位置相符，概率升至 {p_t3:.4f}。'), s2)

    # Step 3: Step 4 false door alarm at cell 6 pulls peak to cell 3 (0.3485), but cell 6 keeps 0.2646!
    s3 = bars_for(b_k4, {3}, RED, BLUE)
    s3['b-6'].update({'fill': YELLOW})
    s3['rob'] = {'cx': x0 + 6 * step_x + bw / 2, 'fill': YELLOW}
    s3['v-a'] = {'x': x0 + 3 * step_x + bw / 2, 'y': base_y - H(p_f4) - 8,
                 'text': f'{p_f4:.4f}', 'fill': RED}
    s3['v-b'] = {'o': 1, 'x': x0 + 6 * step_x + bw / 2, 'y': base_y - H(p_t4) - 8,
                 'text': f'{p_t4:.4f} ✓', 'fill': YELLOW}
    s3['l-rob'] = {'text': bi('step 4: false door reading at cell 6!', '第 4 步：第 6 格处发生一次“门”误报！'),
                   'fill': YELLOW}
    sc.change(bi(f'A false door reading at cell 6 pulls the peak to cell 3 ({p_f4:.4f}), yet noise tolerance keeps {p_t4:.4f} on the true cell.',
                 f'第 6 格处的门误报把峰值拉到第 3 格（{p_f4:.4f}），但允许误报的模型仍为真值格保留 {p_t4:.4f}。'), s3)

    # Step 4: Step 8 recovers and locks onto true cell 0 at 0.7191
    s4 = bars_for(b_k8, {0}, YELLOW, BLUE)
    s4['rob'] = {'cx': x0 + 0 * step_x + bw / 2, 'fill': YELLOW}
    s4['v-a'] = {'x': x0 + 0 * step_x + bw / 2 + 12, 'y': base_y - H(p_t8) - 8,
                 'text': f'{p_t8:.4f} ✓', 'fill': YELLOW}
    s4['v-b'] = {'o': 0}
    s4['l-rob'] = {'text': bi('step 8: truth ● recovered at cell 0', '第 8 步：在真值第 0 格重新锁定位置'),
                   'fill': YELLOW}
    sc.change(bi(f'Because the truth was never zeroed out, later honest readings recover and lock onto cell 0 at {p_t8:.4f}.',
                 f'正因为真值概率没被清零，后续正常读数很快纠偏，在第 0 格把概率推高到 {p_t8:.4f}。'), s4)

    # Step 5: Takeaway
    sc.change(bi('State estimation shifts a probability belief forward and reweights it by readings—tracking both guess and doubt.',
                 '状态估计用运动推移概率信念、用读数重新加权，既给出最佳猜测，也诚实量化不确定性。'), {
        'b-0': {'fill': TEAL}, 'rob': {'fill': WHITE},
        'v-a': {'fill': TEAL}, 'l-rob': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['ring-corridor-bayes-filter'] = scene_ring_corridor_bayes_filter().write(
    OUT, 'ring-corridor-bayes-filter'
)
print(json.dumps(dims))
