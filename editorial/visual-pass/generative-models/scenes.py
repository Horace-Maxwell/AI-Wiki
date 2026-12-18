import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('generative-models')
res = ns['demo']()
models = res['models']
mets = res['metrics']

labels = ['000', '001', '010', '011', '100', '101', '110', '111']
p_true = models['truth']
q_ind = models['independent']
q_mem = models['memorizer']
q_mix = models['latent_mixture']

v_ind = mets['independent']['valid_mass'] * 100
v_mem = mets['memorizer']['valid_mass'] * 100
v_mix = mets['latent_mixture']['valid_mass'] * 100
nll_ind = mets['independent']['nll']
nll_mix = mets['latent_mixture']['nll']

OUT = R / 'public' / 'anim' / 'generative-models'
dims = {}


def scene_three_bit_models():
    sc = Scene(bi('Why independent bits miss joint patterns',
                  '独立比特为何会错过联合模式'), h=308)

    base_y = 186
    max_h = 114
    x0 = 34
    step_x = 46
    bw = 28

    sc.line('base', 20, base_y, 382, base_y, color=GREY, sw=1.5, o=0)
    sc.text('tag', 24, 34, bi('True data', '真实分布'), size=14, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('stat', 376, 34, bi('valid: 100%', '有效率：100%'), size=13, color=YELLOW, anchor='end', weight=700, o=0)

    # Dashed markers for true 0.5 height at 000 and 111
    y50 = base_y - 0.5 * max_h
    sc.line('ref-l', x0 - 4, y50, x0 + bw + 4, y50, color=BLUE, sw=1.5, dash='3 2', o=0)
    sc.line('ref-r', x0 + 7 * step_x - 4, y50, x0 + 7 * step_x + bw + 4, y50, color=BLUE, sw=1.5, dash='3 2', o=0)

    for i, lbl in enumerate(labels):
        x = x0 + i * step_x
        is_valid = i in (0, 7)
        h = max(p_true[i] * max_h, 2)
        sc.rect(f'b-{i}', x, base_y - h, bw, h, fill=BLUE if is_valid else DIM, rx=3, o=0)
        sc.text(f't-{i}', x + bw / 2, base_y + 18, lbl, size=13,
                color=TEAL if is_valid else GREY, weight=700 if is_valid else None, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 240, 364, 42, fill='#172136', stroke=YELLOW, sw=1.4, rx=8, o=0)
    sc.text('bt', 200, 240 + 21 + 5,
            bi('A hidden choice links all three bits together',
               '引入隐藏成分，才能把三位比特关联起来'),
            size=13, color=YELLOW, weight=700, o=0)

    def bars(vals, hi_idx=None, col=TEAL):
        d = {}
        for i, v in enumerate(vals):
            h = max(v * max_h, 2)
            c = YELLOW if (hi_idx is not None and i in hi_idx) else (col if v > 0 else DIM)
            d[f'b-{i}'] = {'y': base_y - h, 'height': h, 'fill': c, 'o': 1}
        return d

    # Step 1: True distribution (000 and 111 each 0.5)
    s1 = {'base': {'o': 1}, 'tag': {'o': 1, 'fill': YELLOW}, 'stat': {'o': 1, 'fill': YELLOW},
          'ref-l': {'o': 1}, 'ref-r': {'o': 1}}
    for i in range(8):
        s1[f't-{i}'] = {'o': 1}
    s1.update(bars(p_true, hi_idx={0, 7}, col=BLUE))
    sc.change(bi('In this invented three-bit example, the device emits only 000 or 111, each half the time.',
                 '在这个三比特虚构例子里，设备只输出 000 或 111，各占一半。'), s1)

    # Step 2: Independent bits (1/8 each -> 25% valid)
    s2 = bars(q_ind, hi_idx={1, 2, 3, 4, 5, 6}, col=BLUE)
    s2.update({'tag': {'text': bi('Independent bits', '独立比特模型'), 'fill': RED},
               'stat': {'text': bi(f'valid: {v_ind:.0f}%', f'有效率：{v_ind:.0f}%'), 'fill': YELLOW}})
    sc.change(bi(f'Flipping three independent fair bits spreads mass evenly across all eight patterns, so only {v_ind:.0f}% are valid.',
                 f'独立抛三次公平硬币会把概率均分到八种串上，只有 {v_ind:.0f}% 合法。'), s2)

    # Step 3: Memorizer (1.0 on 000, 0 on 111)
    s3 = bars(q_mem, hi_idx={0}, col=RED)
    s3['b-7'] = {'y': base_y - 2, 'height': 2, 'fill': RED, 'o': 1}
    s3.update({'tag': {'text': bi('Memorizer (000 only)', '只记 000 的记忆器'), 'fill': RED},
               'stat': {'text': bi(f'valid: {v_mem:.0f}%, misses 111', f'有效：{v_mem:.0f}%，漏掉 111'), 'fill': YELLOW}})
    sc.change(bi(f'Always outputting 000 gets {v_mem:.0f}% validity, but assigns zero chance to 111, making its log loss infinite.',
                 f'总是输出 000 能拿 {v_mem:.0f}% 有效率，却给 111 赋零概率，对数损失变成无穷大。'), s3)

    # Step 4: Two-component latent mixture (0.429 on 000 and 111 -> 85.8% valid)
    s4 = bars(q_mix, hi_idx={0, 7}, col=PURPLE)
    s4.update({'tag': {'text': bi('Latent mixture', '两成分隐变量混合'), 'fill': TEAL},
               'stat': {'text': bi(f'valid: {v_mix:.1f}%', f'有效率：{v_mix:.1f}%'), 'fill': YELLOW}})
    sc.change(bi(f'A two-component mixture puts {v_mix:.1f}% of its mass on the two valid patterns, cutting loss from {nll_ind:.2f} to {nll_mix:.2f}.',
                 f'两成分混合模型把 {v_mix:.1f}% 的概率集中到两种合法串，损失从 {nll_ind:.2f} 降到 {nll_mix:.2f}。'), s4)

    # Step 5: Takeaway
    s5 = bars(q_mix, hi_idx=set(), col=TEAL)
    s5['stat'] = {'fill': TEAL}
    s5['bar'] = {'o': 1}
    s5['bt'] = {'o': 1}
    sc.change(bi('In this small example, a hidden variable links the bits together, covering both valid patterns without collapsing to one.',
                 '在这个小例子里，隐变量把各位关联起来，既覆盖两种合法模式，又不塌缩到单一输出。'), s5)

    return sc


name = 'three-bit-joint-patterns'
dims[name] = scene_three_bit_models().write(OUT, name)
print(json.dumps(dims))
