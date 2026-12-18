import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('decoder-only-models')
res = ns['demo']()
x_all, y_all, bits_all = ns['dataset']()
theta, _ = ns['train']()
z_full, _ = ns['forward'](theta, x_all)
p_full = ns['probabilities'](z_full)

# Inspect row idx = 6 -> target bits [0, 1, 1, 0], shifted input bits [BOS(0), -1, +1, +1]
idx = 6
b_seq = [int(v) for v in bits_all[idx]]              # [0, 1, 1, 0]
p_row = [float(v) for v in p_full[idx]]              # [~0.50, ~0.20, ~0.80, ~0.80]
# Probability assigned to the actual bit at each step (1 - p if bit==0 else p)
step_chances = [p_row[t] if b_seq[t] == 1 else 1.0 - p_row[t] for t in range(4)]
seq_prob = float(res['joint_probabilities'][idx])    # ~0.0160
total_mass = float(res['joint_mass'])                # 1.0
cache_err = float(res['cached_error'])               # 0.0
max_fit_err = float(res['maximum_conditional_probability_error'])  # ~0.0027

OUT = R / 'public' / 'anim' / 'decoder-only-models'
dims = {}


def scene_step_by_step_cached_decoder():
    sc = Scene(bi('One probability at a time with a key cache',
                  '逐步计算条件概率并复用键值缓存'), h=306)

    cx = [82, 160, 238, 316]
    in_labels = [bi('BOS', '起始'), '0', '1', '1']
    tgt_labels = ['0', '1', '1', '0']

    # Row 1: Shifted inputs (y = 46..72)
    sc.text('rl-in', 14, 64, bi('in', '入'), size=13, fill=GREY, anchor='start', weight=700, o=0)
    for t in range(4):
        sc.rect(f'in-{t}', cx[t] - 26, 46, 52, 26, fill='#172136', stroke=BLUE, sw=1.4, rx=5, o=0)
        sc.text(f'tin-{t}', cx[t], 64, in_labels[t], size=13, fill=WHITE, weight=700, o=0)

    # Row 2: Stored K/V cache slots growing 1 -> 3 -> 4 (y = 92..116)
    sc.text('rl-kv', 14, 109, 'KV', size=13, fill=PURPLE, anchor='start', weight=700, o=0)
    for t in range(4):
        sc.rect(f'kv-{t}', cx[t] - 26, 92, 52, 24, fill='#172136', stroke=PURPLE, sw=1.4, rx=4, o=0)
        sc.text(f'tkv-{t}', cx[t], 109, f'k_{t},v_{t}', size=13, fill=PURPLE, weight=700, o=0)

    # Row 3: Predicted probability of target bit at each step (y = 138..178)
    sc.text('rl-p', 14, 156, bi('out', '出'), size=13, fill=TEAL, anchor='start', weight=700, o=0)
    for t in range(4):
        sc.rect(f'pr-{t}', cx[t] - 30, 136, 60, 42, fill='#172136', stroke=TEAL, sw=1.4, rx=5, o=0)
        sc.text(f'tb-{t}', cx[t], 153, f'x_{t+1}={tgt_labels[t]}', size=13, fill=GREY, weight=700, o=0)
        sc.text(f'tp-{t}', cx[t], 171, f'{step_chances[t]:.2f}', size=13, fill=TEAL, weight=700, o=0)

    # Summary strip for product and cache check (y = 196..232)
    sc.rect('sbox', 20, 196, 360, 36, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('stxt', 200, 196 + 18 + 5,
            bi(f'product = {seq_prob:.4f} | 16-sum = {total_mass:.2f} | cache diff = {cache_err:.0f}',
               f'乘积 = {seq_prob:.4f} | 16 串和 = {total_mass:.2f} | 缓存差 = {cache_err:.0f}'),
            size=13, fill=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 18 + 5,
            bi('Cached steps match full pass and sum to 1',
               '分块复用缓存与整句计算一致，且总概率恒归一'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Chunk 1 (pos 0, BOS) caches k0,v0 and predicts first bit 0 with chance ~0.50
    sc.change(bi(f'In this 19-weight toy decoder, the start token enters first, caches its key and value, and gives {step_chances[0]:.2f} for bit one.',
                 f'在这个 19 参数玩具解码器里，起始符先进入并缓存键值，给出首位取零的概率 {step_chances[0]:.2f}。'), {
        'rl-in': {'o': 1}, 'rl-kv': {'o': 1}, 'rl-p': {'o': 1},
        'in-0': {'o': 1, 'stroke': YELLOW}, 'tin-0': {'o': 1},
        'kv-0': {'o': 1, 'stroke': YELLOW}, 'tkv-0': {'o': 1, 'fill': YELLOW},
        'pr-0': {'o': 1, 'stroke': YELLOW}, 'tb-0': {'o': 1}, 'tp-0': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Chunk 2 (pos 1..2) appends 2 keys to cache (total 3) and outputs ~0.20 and ~0.80
    sc.change(bi(f'A two-token chunk appends k₁,v₁ and k₂,v₂ to the cache and predicts x₂ = 1 ({step_chances[1]:.2f}) and x₃ = 1 ({step_chances[2]:.2f}).',
                 f'双位置分块把 k₁,v₁ 与 k₂,v₂ 追加进缓存，预测出 x₂ = 1（{step_chances[1]:.2f}）与 x₃ = 1（{step_chances[2]:.2f}）。'), {
        'in-0': {'stroke': BLUE}, 'kv-0': {'stroke': PURPLE}, 'tkv-0': {'fill': PURPLE},
        'pr-0': {'stroke': TEAL}, 'tp-0': {'fill': TEAL},
        'in-1': {'o': 1, 'stroke': YELLOW}, 'tin-1': {'o': 1},
        'in-2': {'o': 1, 'stroke': YELLOW}, 'tin-2': {'o': 1},
        'kv-1': {'o': 1, 'stroke': YELLOW}, 'tkv-1': {'o': 1, 'fill': YELLOW},
        'kv-2': {'o': 1, 'stroke': YELLOW}, 'tkv-2': {'o': 1, 'fill': YELLOW},
        'pr-1': {'o': 1, 'stroke': YELLOW}, 'tb-1': {'o': 1}, 'tp-1': {'o': 1, 'fill': YELLOW},
        'pr-2': {'o': 1, 'stroke': YELLOW}, 'tb-2': {'o': 1}, 'tp-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Chunk 3 (pos 3) reads all 4 cached keys -> ~0.20 for x4=0, cache diff = 0
    sc.change(bi(f'The final step reuses earlier cached keys to score x₄ = 0 ({step_chances[3]:.2f}), matching a full pass with {cache_err:.0f} error.',
                 f'最后一步直接复用已缓存键值算出 x₄ = 0（{step_chances[3]:.2f}），与整句一次前向的差值为 {cache_err:.0f}。'), {
        'in-1': {'stroke': BLUE}, 'in-2': {'stroke': BLUE},
        'kv-1': {'stroke': PURPLE}, 'tkv-1': {'fill': PURPLE},
        'kv-2': {'stroke': PURPLE}, 'tkv-2': {'fill': PURPLE},
        'pr-1': {'stroke': TEAL}, 'tp-1': {'fill': TEAL},
        'pr-2': {'stroke': TEAL}, 'tp-2': {'fill': TEAL},
        'in-3': {'o': 1, 'stroke': YELLOW}, 'tin-3': {'o': 1},
        'kv-3': {'o': 1, 'stroke': YELLOW}, 'tkv-3': {'o': 1, 'fill': YELLOW},
        'pr-3': {'o': 1, 'stroke': YELLOW}, 'tb-3': {'o': 1}, 'tp-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Multiply the four step chances -> 0.0160; all 16 strings sum to 1.00 (fit error 0.0027)
    sc.change(bi(f'Multiplying the four step chances gives {seq_prob:.4f}; all 16 strings sum to {total_mass:.2f} despite a {max_fit_err:.4f} fit gap.',
                 f'四步条件概率相乘得 {seq_prob:.4f}；尽管仍有 {max_fit_err:.4f} 拟合误差，16 串总和仍精确为 {total_mass:.2f}。'), {
        'in-3': {'stroke': BLUE}, 'kv-3': {'stroke': PURPLE}, 'tkv-3': {'fill': PURPLE},
        'pr-3': {'stroke': TEAL}, 'tp-3': {'fill': TEAL},
        'sbox': {'o': 1, 'stroke': YELLOW}, 'stxt': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, a causal decoder reuses past keys safely and always normalizes—even when fit is imperfect.',
                 '在这个小例子里，因果解码器能安全复用历史键值缓存，且无论拟合是否完美，联合分布始终归一。'), {
        'sbox': {'stroke': DIM}, 'stxt': {'fill': WHITE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['step-by-step-cached-decoder'] = scene_step_by_step_cached_decoder().write(OUT, 'step-by-step-cached-decoder')
print(json.dumps(dims))
