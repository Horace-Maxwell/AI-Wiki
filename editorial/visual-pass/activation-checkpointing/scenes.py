import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('activation-checkpointing')
evaluate = ns['evaluate']
res_full = evaluate(np.full(16, 0.9), np.full(16, 0.02), block=None)
res_ckpt = evaluate(np.full(16, 0.9), np.full(16, 0.02), block=4)

full_calls, full_peak = res_full[4], res_full[5]   # 16, 17
ckpt_calls, ckpt_peak = res_ckpt[4], res_ckpt[5]   # 32, 10
n_layers = 16
b_size = 4
n_bounds = n_layers // b_size + 1                  # 5
calls_after_b4 = full_calls + b_size               # 20
calls_after_b3 = full_calls + 2 * b_size           # 24

OUT = R / 'public' / 'anim' / 'activation-checkpointing'
dims = {}


def scene_keep_boundaries_recompute_blocks():
    sc = Scene(bi('Keep boundaries, rebuild one block at a time',
                  '留住边界，反向时逐块重算'), h=304)

    # 17 activation nodes (0..16) along y = 78
    x0, x1, cy = 24, 376, 82
    xs = [x0 + i * (x1 - x0) / n_layers for i in range(n_layers + 1)]
    bounds = {0, 4, 8, 12, 16}

    # Chain backbone line
    sc.line('chain', x0, cy, x1, cy, color=DIM, sw=2.0, o=0)

    # Block brackets below the chain
    for b in range(4):
        bx0 = xs[b * 4]
        bx1 = xs[(b + 1) * 4]
        sc.rect(f'blk-{b}', bx0 + 2, cy - 18, bx1 - bx0 - 4, 36,
                fill='none', stroke=DIM, sw=1.2, dash='3 2', rx=5, o=0)

    # 17 nodes
    for i in range(n_layers + 1):
        r = 6.5 if i in bounds else 4.5
        sc.circle(f'n-{i}', xs[i], cy, r, fill=DIM, stroke=GREY, sw=1.2, o=0)

    # Boundary index labels above boundary nodes
    for b_idx in sorted(bounds):
        sc.text(f'bl-{b_idx}', xs[b_idx], cy - 26, f'h_{b_idx}', size=13, color=GREY, o=0)

    # Status cards below (Peak slots & Forward calls)
    sc.rect('c-mem', 24, 134, 166, 86, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('cm-h', 107, 158, bi('Logical slots', '逻辑激活槽位'), size=13, color=GREY, weight=700, o=0)
    sc.text('cm-v', 107, 188, bi(f'{n_bounds} saved (vs {full_peak})', f'存 {n_bounds}（全存 {full_peak}）'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('cm-s', 107, 208, bi('peak so far: 5', '当前峰值：5'), size=13, color=GREY, o=0)

    sc.rect('c-fwd', 210, 134, 166, 86, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('cf-h', 293, 158, bi('Forward calls', '前向调用次数'), size=13, color=GREY, weight=700, o=0)
    sc.text('cf-v', 293, 188, f'{full_calls}', size=14, color=BLUE, weight=700, o=0)
    sc.text('cf-s', 293, 208, bi(f'full pass: {full_calls}', f'完整保存：{full_calls}'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 244, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 19 + 5,
            bi(f'Peak slots {full_peak} → {ckpt_peak}, forward calls {full_calls} → {ckpt_calls}',
               f'峰值槽位 {full_peak} → {ckpt_peak}，前向调用 {full_calls} → {ckpt_calls}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Forward pass keeps only the 5 boundaries (0, 4, 8, 12, 16)
    s1 = {
        'chain': {'o': 1},
        'c-mem': {'o': 1}, 'cm-h': {'o': 1}, 'cm-v': {'o': 1, 'fill': YELLOW}, 'cm-s': {'o': 1},
        'c-fwd': {'o': 1}, 'cf-h': {'o': 1}, 'cf-v': {'o': 1, 'fill': YELLOW}, 'cf-s': {'o': 1},
    }
    for b in range(4):
        s1[f'blk-{b}'] = {'o': 1}
    for b_idx in sorted(bounds):
        s1[f'bl-{b_idx}'] = {'o': 1, 'fill': YELLOW}
    for i in range(n_layers + 1):
        if i in bounds:
            s1[f'n-{i}'] = {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}
        else:
            s1[f'n-{i}'] = {'o': 0.35, 'fill': BG, 'stroke': GREY}
    sc.change(bi(f'In this {n_layers}-layer chain, the first forward pass ({full_calls} calls) keeps only {n_bounds} boundary values and drops the rest.',
                 f'在这条 {n_layers} 层链中，首次前向（{full_calls} 次调用）只保留 {n_bounds} 个边界值，丢弃中间激活。'), s1)

    # Step 2: Recompute last block (12..16) during backward
    s2 = {
        'blk-3': {'stroke': YELLOW, 'sw': 2.0},
        'cm-v': {'text': bi(f'{n_bounds} + 5 = {ckpt_peak} slots', f'{n_bounds} + 5 = {ckpt_peak} 槽位'), 'fill': YELLOW},
        'cm-s': {'text': bi(f'peak: {ckpt_peak} (vs {full_peak})', f'峰值：{ckpt_peak}（全存 {full_peak}）'), 'fill': YELLOW},
        'cf-v': {'text': f'{calls_after_b4}', 'fill': YELLOW},
    }
    for b_idx in sorted(bounds):
        s2[f'bl-{b_idx}'] = {'fill': BLUE}
        s2[f'n-{b_idx}'] = {'fill': BLUE, 'stroke': BLUE}
    for i in range(13, 16):
        s2[f'n-{i}'] = {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'Going backward on block 4, we rebuild its {b_size} layers from h_12 ({calls_after_b4} calls total), using {ckpt_peak} slots at peak.',
                 f'反向处理第 4 块时，从 h_12 重算 {b_size} 层（前向累计 {calls_after_b4} 次），峰值占 {ckpt_peak} 个槽位。'), s2)

    # Step 3: Release block 4 local activations, recompute block 3 (8..12)
    s3 = {
        'blk-3': {'stroke': TEAL, 'sw': 1.4},
        'blk-2': {'stroke': YELLOW, 'sw': 2.0},
        'cf-v': {'text': f'{calls_after_b3}', 'fill': YELLOW},
        'cm-v': {'fill': BLUE}, 'cm-s': {'fill': TEAL},
    }
    for i in range(13, 16):
        s3[f'n-{i}'] = {'o': 0.35, 'fill': BG, 'stroke': TEAL}
    for i in range(9, 12):
        s3[f'n-{i}'] = {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'Once block 4 finishes its gradients, we free its local values and rebuild block 3 ({calls_after_b3} calls); peak stays {ckpt_peak}.',
                 f'第 4 块算完梯度就释放局部激活，再重算第 3 块（累计 {calls_after_b3} 次），峰值仍为 {ckpt_peak}。'), s3)

    # Step 4: Finish blocks 2 and 1 -> 32 calls total, peak 10, exact same gradients
    s4 = {
        'blk-2': {'stroke': TEAL, 'sw': 1.4},
        'blk-1': {'stroke': TEAL, 'sw': 1.4},
        'blk-0': {'stroke': YELLOW, 'sw': 2.0},
        'cf-v': {'text': f'{ckpt_calls}', 'fill': YELLOW},
    }
    for i in range(9, 12):
        s4[f'n-{i}'] = {'o': 0.35, 'fill': BG, 'stroke': TEAL}
    for i in range(5, 8):
        s4[f'n-{i}'] = {'o': 0.35, 'fill': BG, 'stroke': TEAL}
    for i in range(1, 4):
        s4[f'n-{i}'] = {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'Finishing the first two blocks brings forward calls to {ckpt_calls}, matching full-storage gradients with {ckpt_peak} peak slots.',
                 f'完成前两块后，前向总调用达 {ckpt_calls} 次，在 {ckpt_peak} 槽位峰值下得到与完整保存相同的梯度。'), s4)

    # Step 5: Takeaway
    s5 = {
        'blk-0': {'stroke': TEAL, 'sw': 1.4},
        'cf-v': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    }
    for i in range(1, 4):
        s5[f'n-{i}'] = {'o': 0.35, 'fill': BG, 'stroke': TEAL}
    sc.change(bi(f'In this small chain, checkpointing trades extra forward work ({ckpt_calls} vs {full_calls}) for fewer activation slots ({ckpt_peak} vs {full_peak}).',
                 f'在这个小例子里，检查点用翻倍的前向计算（{ckpt_calls} 对 {full_calls}）换来更低的激活槽位（{ckpt_peak} 对 {full_peak}）。'), s5)

    return sc


for name, fn in [('keep-boundaries-recompute-blocks', scene_keep_boundaries_recompute_blocks)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
