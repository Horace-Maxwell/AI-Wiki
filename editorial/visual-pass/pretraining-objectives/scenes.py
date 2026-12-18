import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('pretraining-objectives')
demo_out = ns['demo']()

ar = [float(v) for v in demo_out['autoregressive_terms']]
ar_avg = float(demo_out['autoregressive_per_token'])
mlm = [float(v) for v in demo_out['single_mask_terms']]
mlm_avg = float(np.mean(mlm))
ind_tot = float(demo_out['two_missing_independent_total'])
ind_avg = ind_tot / 2.0
jnt_avg = float(demo_out['two_missing_joint_per_token'])

OUT = R / 'public' / 'anim' / 'pretraining-objectives'
dims = {}


def scene_clues_change_optimal_loss():
    sc = Scene(bi('Why more clues give a lower optimal loss',
                  '为什么线索越多最优损失越低'), h=260)

    txs = [22, 92, 168]
    bw = 44
    cxs = [x + bw / 2 for x in txs]
    names = ['A', 'B', 'C']

    # Three switch tiles at top-left
    for i in range(3):
        sc.rect(f'tile{i}', txs[i], 20, bw, 30, fill='#182338', stroke=BLUE, sw=1.6, rx=5, o=0)
        sc.text(f'st{i}', cxs[i], 40, names[i], size=14, color=WHITE, weight=700, o=0)

    sc.arrow('span-arr', 139, 35, 165, 35, color=PURPLE, width=2, o=0)

    # Three live vertical loss bars beneath A, B, C
    sc.text('l-hdr', 117, 70, bi('loss per switch', '各开关最低损失'),
            size=13, color=GREY, weight=700, o=0)
    base_y, max_h = 194, 104

    def H(val):
        return val / 0.75 * max_h

    sc.line('base', 18, base_y, 216, base_y, stroke=GREY, width=1.5, o=0)
    for i in range(3):
        sc.rect(f'b{i}', cxs[i] - 15, base_y, 30, 0, fill=BLUE, rx=3, o=0)

    # Right summary card
    sc.rect('card', 228, 20, 156, 178, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 44, bi('mean per target', '每个目标均值'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 76,
            bi(f'left→right: {ar_avg:.2f}', f'从左到右：{ar_avg:.2f}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 306, 108,
            bi(f'hide 1: {mlm_avg:.2f}', f'单遮其一：{mlm_avg:.2f}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 306, 140,
            bi(f'2 separate: {ind_avg:.2f}', f'双遮独立：{ind_avg:.2f}'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r4', 306, 172,
            bi(f'2 linked: {jnt_avg:.2f}', f'双遮串联：{jnt_avg:.2f}'),
            size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 214, 366, 34, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('bt', 201, 236,
            bi('Compare visible clues before comparing two losses',
               '比较不同目标的损失前，先看各自给了多少可见线索'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Left-to-right causal prediction -> [0.69, 0.69, 0.33], mean 0.57
    s1 = {'l-hdr': {'o': 1}, 'base': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        hi = H(ar[i])
        s1[f'tile{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'st{i}'] = {'o': 1, 'fill': YELLOW}
        s1[f'b{i}'] = {'o': 1, 'y': base_y - hi, 'height': hi, 'fill': YELLOW}
    sc.change(bi(f'In this artificial three-switch puzzle, predicting left to right has losses {ar[0]:.2f}, {ar[1]:.2f} and {ar[2]:.2f} (mean {ar_avg:.2f}).',
                 f'在这个三开关人工例子里，从左到右预测的最低损失为 {ar[0]:.2f}、{ar[1]:.2f}、{ar[2]:.2f}（均值 {ar_avg:.2f}）。'), s1)

    # Step 2: Single-mask [?] [B] [C] -> all 3 drop to 0.33
    s2 = {
        'r1': {'fill': BLUE},
        'tile0': {'fill': '#262038', 'stroke': YELLOW},
        'st0': {'text': '?', 'fill': YELLOW},
        'tile1': {'stroke': BLUE}, 'st1': {'fill': WHITE},
        'tile2': {'stroke': BLUE}, 'st2': {'fill': WHITE},
        'r2': {'o': 1, 'fill': YELLOW},
    }
    for i in range(3):
        hi = H(mlm[i])
        s2[f'b{i}'] = {'y': base_y - hi, 'height': hi, 'fill': YELLOW}
    sc.change(bi(f'Hide just one switch at a time while showing both partners: every guess drops to {mlm_avg:.2f}, beating {ar_avg:.2f} via extra clues.',
                 f'每次只遮一个开关并露出另两个搭档：每次预测都降到 {mlm_avg:.2f}，低于 {ar_avg:.2f} 只是因为线索更多。'), s2)

    # Step 3: Show A, hide B & C independently -> [0, 0.69, 0.69], mean 0.69
    h_ind = H(ind_avg)
    sc.change(bi(f'Show only the first switch and guess the other two separately: neither sees its partner, so both jump back to {ind_avg:.2f}.',
                 f'只露出第一个开关并独立猜后两个：彼此看不到搭档，两项损失都弹回 {ind_avg:.2f}。'), {
        'r2': {'fill': TEAL},
        'tile0': {'fill': '#182338', 'stroke': BLUE}, 'st0': {'text': 'A', 'fill': WHITE},
        'tile1': {'fill': '#262038', 'stroke': YELLOW}, 'st1': {'text': '?', 'fill': YELLOW},
        'tile2': {'fill': '#262038', 'stroke': YELLOW}, 'st2': {'text': '?', 'fill': YELLOW},
        'b0': {'y': base_y, 'height': 0, 'fill': BLUE},
        'b1': {'y': base_y - h_ind, 'height': h_ind, 'fill': YELLOW},
        'b2': {'y': base_y - h_ind, 'height': h_ind, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Link targets B -> C in order -> C shrinks to 0.33, mean 0.51
    h_c = H(ar[2])
    sc.change(bi(f'Predict those two hidden switches in order instead: once the second is filled ({ar[1]:.2f}), the third drops to {ar[2]:.2f} (mean {jnt_avg:.2f}).',
                 f'改按顺序串联预测这两个缺失开关：先猜第二个（{ar[1]:.2f}），第三个便降到 {ar[2]:.2f}（均值 {jnt_avg:.2f}）。'), {
        'r3': {'fill': RED},
        'tile1': {'stroke': PURPLE}, 'st1': {'fill': PURPLE},
        'b1': {'fill': PURPLE},
        'span-arr': {'o': 1, 'stroke': YELLOW},
        'tile2': {'stroke': YELLOW}, 'st2': {'fill': YELLOW},
        'b2': {'y': base_y - h_c, 'height': h_c, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this exact probability table (not a ranking of trained models), lower loss came from easier questions with more clues.',
                 '在这个精确概率表小例子里（非训练模型排名），损失更低只是因为题目保留了更多线索。'), {
        'span-arr': {'stroke': PURPLE},
        'tile2': {'stroke': PURPLE}, 'st2': {'fill': PURPLE},
        'b2': {'fill': PURPLE},
        'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('clues-change-optimal-loss', scene_clues_change_optimal_loss)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
