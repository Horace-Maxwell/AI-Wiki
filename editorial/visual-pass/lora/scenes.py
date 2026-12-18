import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('lora')
train = ns['train']
demo_out = ns['demo']()

runs = {r['rank']: r for r in demo_out['runs']}
loss_dead = demo_out['zero_both_loss']
loss1 = runs[1]['final_loss']
loss2 = runs[2]['final_loss']
loss3 = runs[3]['final_loss']
oracle3 = runs[3]['oracle_loss']
assert abs(loss3 - oracle3) < 1e-25

_, delta, _ = ns['fixture']()
targets = [float(v) for v in np.linalg.svd(delta, compute_uv=False)]
t0, t1, t2, t3 = targets

sv1 = [float(v) for v in np.linalg.svd(train(1)['b'] @ train(1)['a'], compute_uv=False)]
sv2 = [float(v) for v in np.linalg.svd(train(2)['b'] @ train(2)['a'], compute_uv=False)]
sv3 = [float(v) for v in np.linalg.svd(train(3)['b'] @ train(3)['a'], compute_uv=False)]

OUT = R / 'public' / 'anim' / 'lora'
dims = {}


def scene_rank_captures_directions():
    sc = Scene(bi('How rank limits the change added to a base',
                  '秩如何限制加在冻结矩阵上的改动'), h=266)

    base_y, max_h = 196, 112
    bxs = [38, 86, 134, 182]
    bw = 32

    def h_sv(v):
        return v / t0 * max_h

    def h_err(v):
        return v / loss_dead * max_h

    # Left panel: 4 singular directions of the target update
    sc.text('hdr-l', 126, 26, bi('change strengths', '改动方向强度'), size=13, color=GREY, weight=700, o=0)
    sc.text('rank-lbl', 126, 48, bi('both 0', '双零起步'), size=13, color=RED, weight=700, o=0)
    sc.line('base-l', 26, base_y, 224, base_y, stroke=GREY, width=1.5, o=0)

    for i, tv in enumerate(targets):
        ht = max(2.0, h_sv(tv))
        sc.rect(f'out{i}', bxs[i], base_y - ht, bw, ht,
                fill='none', stroke=BLUE, sw=1.6, dash='3 3', rx=3, o=0)
        sc.rect(f'bar{i}', bxs[i], base_y, bw, 0,
                fill=TEAL, rx=3, o=0)
        sc.text(f'v{i}', bxs[i] + bw / 2, 213, fmt(tv), size=13, color=GREY, o=0)

    # Right panel: remaining squared error
    sc.text('hdr-r', 313, 26, bi('error left', '剩余误差'), size=13, color=GREY, weight=700, o=0)
    sc.text('stuck-lbl', 313, 72,
            bi(f'both 0: {loss_dead:.5f}', f'双零：{loss_dead:.5f}'),
            size=13, color=RED, weight=700, o=0)
    sc.line('stuck-line', 274, base_y - max_h, 352, base_y - max_h,
            stroke=RED, width=1.5, dash='3 3', o=0)
    sc.line('base-r', 266, base_y, 360, base_y, stroke=GREY, width=1.5, o=0)

    sc.rect('err-bar', 293, base_y - max_h, 40, max_h, fill=RED, rx=3, o=0)
    sc.text('err-val', 313, 213, f'{loss_dead:.5f}', size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 226, 360, 32, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('bt', 200, 247,
            bi('Rank 3 fits the whole change; base stays frozen',
               '秩 3 学完整个改动，原矩阵保持冻结'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Needed change strengths 2, 1, 0.5, 0
    s1 = {'hdr-l': {'o': 1}, 'base-l': {'o': 1}}
    for i in range(4):
        s1[f'out{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'v{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this teaching example, the base stays frozen while the needed change has strengths {fmt(t0)}, {fmt(t1)}, {fmt(t2)} and {fmt(t3)}.',
                 f'在这个教学例子里，原矩阵冻结不变，所需改动的四个方向强度为 {fmt(t0)}、{fmt(t1)}、{fmt(t2)} 和 {fmt(t3)}。'), s1)

    # Step 2: Zeroing both factors gets stuck at 0.65625
    s2 = {f'out{i}': {'stroke': BLUE} for i in range(4)}
    s2.update({f'v{i}': {'fill': GREY} for i in range(4)})
    s2.update({
        'rank-lbl': {'o': 1, 'fill': YELLOW},
        'hdr-r': {'o': 1}, 'base-r': {'o': 1},
        'stuck-lbl': {'o': 1, 'fill': YELLOW},
        'stuck-line': {'o': 1, 'stroke': YELLOW},
        'err-bar': {'o': 1, 'fill': YELLOW},
        'err-val': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'If both small tables start at 0, neither gets a push to change, so the error stays stuck at {loss_dead:.5f}.',
                 f'若两张小表都从 0 开始，谁也得不到更新动力，误差卡在 {loss_dead:.5f}。'), s2)

    # Step 3: Rank 1 learns strength 2, error drops to 0.15625
    h1_b0 = h_sv(sv1[0])
    h1_e = h_err(loss1)
    sc.change(bi(f'Start one table randomly instead: rank 1 learns the strongest direction ({fmt(sv1[0])}) and cuts error to {loss1:.5f}.',
                 f'改让一张小表随机起步：秩 1 学会最强方向（{fmt(sv1[0])}），误差降到 {loss1:.5f}。'), {
        'stuck-lbl': {'fill': RED}, 'stuck-line': {'stroke': RED},
        'rank-lbl': {'text': bi('rank 1', '秩 1'), 'fill': YELLOW},
        'bar0': {'o': 1, 'y': base_y - h1_b0, 'height': h1_b0, 'fill': YELLOW},
        'err-bar': {'y': base_y - h1_e, 'height': h1_e, 'fill': YELLOW},
        'err-val': {'text': f'{loss1:.5f}', 'fill': YELLOW},
    })

    # Step 4: Rank 2 adds strength 1, error drops to 0.03125
    h2_b1 = h_sv(sv2[1])
    h2_e = h_err(loss2)
    sc.change(bi(f'Widening to rank 2 also captures the {fmt(sv2[1])} direction, shrinking the remaining error to {loss2:.5f}.',
                 f'扩到秩 2 后又补上强度 {fmt(sv2[1])} 的方向，剩余误差缩至 {loss2:.5f}。'), {
        'bar0': {'fill': TEAL},
        'rank-lbl': {'text': bi('rank 2', '秩 2'), 'fill': YELLOW},
        'bar1': {'o': 1, 'y': base_y - h2_b1, 'height': h2_b1, 'fill': YELLOW},
        'err-bar': {'y': base_y - h2_e, 'height': h2_e, 'fill': YELLOW},
        'err-val': {'text': f'{loss2:.5f}', 'fill': YELLOW},
    })

    # Step 5: Rank 3 captures strength 0.5, error drops to nearly 0
    h3_b2 = h_sv(sv3[2])
    sc.change(bi(f'Rank 3 captures the final {fmt(sv3[2])} direction too, bringing the remaining error down to nearly 0.',
                 f'秩 3 把最后的 {fmt(sv3[2])} 方向也补齐，剩余误差降到接近 0。'), {
        'bar1': {'fill': TEAL},
        'rank-lbl': {'text': bi('rank 3', '秩 3'), 'fill': YELLOW},
        'bar2': {'o': 1, 'y': base_y - h3_b2, 'height': h3_b2, 'fill': YELLOW},
        'err-bar': {'y': base_y, 'height': 0, 'fill': TEAL},
        'err-val': {'text': bi('≈ 0', '≈ 0'), 'fill': YELLOW},
    })

    # Step 6: Takeaway with scope limit
    sc.change(bi('In this small example, rank 3 fits the whole change while the base stays frozen—not a general rank rule for real models.',
                 '在这个小例子里，秩 3 足以学完整个改动且基座不变，但不代表真实模型所需的秩。'), {
        'rank-lbl': {'fill': PURPLE},
        'bar2': {'fill': TEAL},
        'err-val': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('rank-captures-directions', scene_rank_captures_directions)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
