import json, sys
sys.path.insert(0, '/Users/horacedong/Desktop/Github/AI-Wiki-interactive/scripts')
from animkit import *
import numpy as np

R = Path(__file__).resolve().parents[3]
ns = article_ns('prompt-tuning')
frozen = ns['frozen']
forward = ns['forward']
objective = ns['objective']

w = frozen()
x = np.random.default_rng(9).normal(size=(12, 3))
teacher = np.array([[1., -.5, .7], [-.7, .6, 1.2]])
target, _ = forward(teacher, x, w)
entropy = -float(np.sum(target * np.log(target)) / len(x))

prompt = np.random.default_rng(17).normal(0, .05, (2, 3))
checkpoints = {}
for step in range(1801):
    loss, g = objective(prompt, x, target, w)
    if step in (0, 300, 900, 1800):
        pred, _ = forward(prompt, x, w)
        checkpoints[step] = (float(loss - entropy), float(pred[0, 0]), prompt.copy())
    if step < 1800:
        prompt -= 0.8 * g

tgt_p0 = float(target[0, 0])
kl0 = checkpoints[0][0]

OUT = R / 'public' / 'anim' / 'prompt-tuning'
dims = {}


def scene_prompt_learning():
    sc = Scene(bi('Only six input numbers move toward the goal',
                  '模型不改，只调 6 个输入数字逼近目标'), h=298)

    # Top badge: step & frozen weights counter
    sc.text('st-lbl', 24, 24, bi('Step 0', '第 0 步'), size=14, color=YELLOW, anchor='start', weight=700, o=0)
    sc.text('fz-lbl', 376, 24, bi('Frozen weights: 33 (0 changed)', '冻结权重：33（0 改动）'),
            size=13, color=BLUE, anchor='end', weight=700, o=0)

    # Left: 6 trainable prompt values moving as bars around 0 (range -1.2 to 1.2)
    sc.text('p-hdr', 102, 50, bi('6 prompt values', '6 个可训练提示值'),
            size=13, color=GREY, weight=700, o=0)
    mid_x = 102
    bar_scale = 54.0   # 1.0 -> 54px
    ys = [66, 90, 114, 138, 162, 186]
    sc.line('p-zero', mid_x, 60, mid_x, 206, color=GREY, sw=1.2, o=0)
    for i in range(6):
        sc.rect(f'pb-{i}', mid_x, ys[i], 2, 14, fill=PURPLE, rx=3, o=0)

    # Right: Prediction vs Teacher target + KL error bar
    sc.rect('card', 214, 48, 170, 166, fill='#172136', stroke=DIM, sw=1.2, rx=8, o=0)
    sc.text('c-hdr', 299, 68, bi('chance for example 1', '样本 1 的概率'),
            size=13, color=GREY, weight=700, o=0)

    # Horizontal track for probability [0.75, 0.96]
    tx, ty, tw = 230, 104, 138
    lo_p, hi_p = 0.78, 0.95
    def px(v):
        return tx + (v - lo_p) / (hi_p - lo_p) * tw

    sc.line('track', tx, ty, tx + tw, ty, color=DIM, sw=4.0, o=0)
    sc.line('tgt-tick', px(tgt_p0), ty - 10, px(tgt_p0), ty + 10, color=TEAL, sw=2.2, o=0)
    sc.text('tgt-txt', px(tgt_p0), ty - 14, bi(f'goal {tgt_p0:.3f}', f'目标 {tgt_p0:.3f}'),
            size=13, color=TEAL, anchor='end', o=0)
    sc.circle('pred-dot', px(checkpoints[0][1]), ty, 6.0, fill=YELLOW, o=0)
    sc.text('pred-txt', 299, 132, f'{checkpoints[0][1]:.3f}', size=15, color=YELLOW, weight=700, o=0)

    # KL divergence bar inside card
    sc.text('kl-hdr', 299, 158, bi('average gap (KL)', '平均差距（KL）'), size=13, color=GREY, o=0)
    sc.rect('kl-bg', tx, 168, tw, 14, fill='#0f1626', stroke=DIM, sw=1.0, rx=3, o=0)
    sc.rect('kl-bar', tx, 168, tw, 14, fill=RED, rx=3, o=0)
    sc.text('kl-val', 299, 202, f'{kl0:.5f}', size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 246 + 19 + 5,
            bi('Frozen weights still pass the signal back',
               '冻结的权重照样能把学习信号传回来'),
            size=13, color=YELLOW, weight=700, o=0)

    def frame(step_n, hl=True, final=False):
        kl, p0, mat = checkpoints[step_n]
        flat = mat.ravel()
        ch = {
            'st-lbl': {'o': 1, 'text': bi(f'Step {step_n}', f'第 {step_n} 步'), 'fill': TEAL if final else YELLOW},
            'pred-dot': {'o': 1, 'cx': px(p0), 'fill': TEAL if final else YELLOW},
            'pred-txt': {'o': 1, 'text': f'{p0:.3f}', 'fill': TEAL if final else YELLOW},
            'kl-bar': {'o': 1, 'width': max(3, tw * (kl / kl0)), 'fill': TEAL if final else (YELLOW if hl else RED)},
            'kl-val': {'o': 1, 'text': f'{kl:.5f}', 'fill': TEAL if final else WHITE},
        }
        for i, val in enumerate(flat):
            w_px = max(3, min(74, abs(val) * bar_scale))
            x0 = mid_x if val >= 0 else mid_x - w_px
            ch[f'pb-{i}'] = {'o': 1, 'x': x0, 'width': w_px, 'fill': YELLOW if (hl and not final) else PURPLE}
        return ch

    # Step 1: Step 0
    s1 = {'fz-lbl': {'o': 1}, 'p-hdr': {'o': 1}, 'p-zero': {'o': 1},
          'card': {'o': 1}, 'c-hdr': {'o': 1}, 'track': {'o': 1},
          'tgt-tick': {'o': 1}, 'tgt-txt': {'o': 1}, 'kl-hdr': {'o': 1}, 'kl-bg': {'o': 1}}
    s1.update(frame(0, hl=True))
    sc.change(bi(f'Synthetic task: we tune only 6 input numbers (the prompt) of a tiny frozen model. It now says {checkpoints[0][1]:.3f}; the goal is {tgt_p0:.3f}.',
                 f'合成任务：冻结的小模型，只调 6 个输入数字（即提示）。现在它给出 {checkpoints[0][1]:.3f}，目标是 {tgt_p0:.3f}。'), s1)

    # Step 2: Step 300
    sc.change(bi(f'A gradient (which way to nudge) passes back through the fixed weights to the prompt. At step 300 the gap score is {checkpoints[300][0]:.5f}.',
                 f'梯度（该往哪边微调）穿过固定的权重传回提示。到第 300 步，差距分降到 {checkpoints[300][0]:.5f}。'),
              frame(300, hl=True))

    # Step 3: Step 900
    sc.change(bi(f'By step 900 this example’s answer is {checkpoints[900][1]:.3f} and the average gap {checkpoints[900][0]:.5f}. No weight has changed.',
                 f'到第 900 步，这个样本的答案是 {checkpoints[900][1]:.3f}，平均差距 {checkpoints[900][0]:.5f}。权重一个没改。'),
              frame(900, hl=True))

    # Step 4: Step 1800
    sc.change(bi(f'By step 1800 the answer is {checkpoints[1800][1]:.3f}, close to the goal {tgt_p0:.3f}, and the average gap is {checkpoints[1800][0]:.5f}.',
                 f'到第 1800 步，答案是 {checkpoints[1800][1]:.3f}，接近目标 {tgt_p0:.3f}；平均差距为 {checkpoints[1800][0]:.5f}。'),
              frame(1800, hl=True))

    # Step 5: Takeaway
    s5 = frame(1800, hl=False, final=True)
    s5.update({'tbar': {'o': 1}, 'ttxt': {'o': 1}})
    sc.change(bi('In this small example the model stays frozen, yet it still passes back the signal that teaches its input numbers.',
                 '在这个小例子里，模型保持冻结，却仍能把学习信号传回，让那几个输入数字学会。'), s5)

    return sc


dims['prompt-learning'] = scene_prompt_learning().write(OUT, 'prompt-learning')
print(json.dumps(dims))
