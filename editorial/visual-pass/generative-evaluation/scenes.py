import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('generative-evaluation')
res = ns['demo']()
models = res['models']

p_vals = [0.5, 0.5, 0.0, 0.0]
q_drop = [1.0, 0.0, 0.0, 0.0]
q_noise = [0.25, 0.25, 0.25, 0.25]
q_rew = [0.9, 0.1, 0.0, 0.0]

drop_mp = models['drop']['max_precision']
drop_mr = models['drop']['max_recall']
noise_mp = models['noise']['max_precision']
noise_mr = models['noise']['max_recall']
rew_mp = models['reweight']['max_precision']
rew_mr = models['reweight']['max_recall']
rew_ov = models['reweight']['precision'][2]   # slope = 1.0

OUT = R / 'public' / 'anim' / 'generative-evaluation'
dims = {}


def scene_quality_and_coverage():
    sc = Scene(bi('How quality and coverage fail differently',
                  '质量与覆盖为何会各自出错'), h=308)

    # Bar chart area: 4 states, paired bars (Target P and Model Q)
    base_y = 186
    max_h = 112
    xs = [64, 152, 240, 328]
    bw = 26

    # Baseline
    sc.line('base', 34, base_y, 370, base_y, color=GREY, sw=1.5, o=0)

    # Legend at top
    sc.rect('leg-p', 42, 22, 12, 12, fill=BLUE, rx=2, o=0)
    sc.text('leg-pt', 60, 33, bi('Target P', '目标 P'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('leg-q', 152, 22, 12, 12, fill=TEAL, rx=2, o=0)
    sc.text('leg-qt', 170, 33, bi('Model Q', '模型 Q'), size=13, color=TEAL, anchor='start', o=0)
    sc.text('stat', 376, 33, bi('', ''), size=13, color=YELLOW, anchor='end', weight=700, o=0)

    for i, x in enumerate(xs):
        hp = p_vals[i] * max_h
        sc.rect(f'p-{i}', x - bw - 2, base_y - hp, bw, max(hp, 2), fill=BLUE, rx=3, o=0)
        sc.rect(f'q-{i}', x + 2, base_y - 2, bw, 2, fill=TEAL, rx=3, o=0)
        sc.rect(f'ov-{i}', x + 2, base_y - 2, bw, 2, fill=YELLOW, rx=3, o=0)
        sc.text(f'st-{i}', x, base_y + 18, bi(f'S{i+1}', f'状态{i+1}'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 242, 364, 42, fill='#172136', stroke=YELLOW, sw=1.4, rx=8, o=0)
    sc.text('bt', 200, 242 + 21 + 5,
            bi('Precision, recall, and overlap catch different errors',
               '精确率、召回率与重叠量各自揭示不同失误'),
            size=13, color=YELLOW, weight=700, o=0)

    def q_set(vals, col=TEAL, ov_on=False):
        d = {}
        for i, v in enumerate(vals):
            h = max(v * max_h, 2)
            d[f'q-{i}'] = {'y': base_y - h, 'height': h, 'fill': col, 'o': 1}
            if ov_on:
                oh = min(p_vals[i], v) * max_h
                d[f'ov-{i}'] = {'y': base_y - max(oh, 0), 'height': max(oh, 0), 'o': 1 if oh > 0 else 0, 'fill': YELLOW}
            else:
                d[f'ov-{i}'] = {'o': 0}
        return d

    # Step 1: Target P
    s1 = {'base': {'o': 1}, 'leg-p': {'o': 1}, 'leg-pt': {'o': 1}}
    for i in range(4):
        s1[f'st-{i}'] = {'o': 1}
        s1[f'p-{i}'] = {'o': 1, 'fill': YELLOW if p_vals[i] > 0 else DIM}
    sc.change(bi('In this synthetic four-state example, the target puts half its mass on each of the first two states and none on the rest.',
                 '在这个四状态合成例子里，目标分布在前两个状态上各放一半质量，其余为零。'), s1)

    # Step 2: Drop mode Q = [1, 0, 0, 0]
    s2 = {f'p-{i}': {'fill': BLUE if p_vals[i] > 0 else DIM} for i in range(4)}
    s2.update({'leg-q': {'o': 1}, 'leg-qt': {'o': 1},
               'stat': {'o': 1, 'fill': YELLOW, 'text': bi(f'prec {fmt(drop_mp)}  rec {fmt(drop_mr)}', f'精确 {fmt(drop_mp)}  召回 {fmt(drop_mr)}')}})
    s2.update(q_set(q_drop, col=YELLOW))
    sc.change(bi(f'Copying only state 1 keeps top precision at {fmt(drop_mp)}, but drops state 2 so top recall falls to {fmt(drop_mr)}.',
                 f'只生成状态1能保住最高精确率 {fmt(drop_mp)}，但漏掉状态2，最高召回率降到 {fmt(drop_mr)}。'), s2)

    # Step 3: Noise Q = [0.25, 0.25, 0.25, 0.25]
    s3 = q_set(q_noise, col=YELLOW)
    s3['stat'] = {'fill': YELLOW, 'text': bi(f'prec {fmt(noise_mp)}  rec {fmt(noise_mr)}', f'精确 {fmt(noise_mp)}  召回 {fmt(noise_mr)}')}
    sc.change(bi(f'Spreading mass evenly covers both target states (top recall {fmt(noise_mr)}), but wastes half on invalid states (precision {fmt(noise_mp)}).',
                 f'把质量均摊到四个状态可覆盖目标（召回 {fmt(noise_mr)}），但一半落在无效状态（精确 {fmt(noise_mp)}）。'), s3)

    # Step 4: Reweight Q = [0.9, 0.1, 0, 0]
    s4 = q_set(q_rew, col=TEAL, ov_on=True)
    s4['stat'] = {'fill': YELLOW, 'text': bi(f'overlap {fmt(rew_ov)}', f'重叠量 {fmt(rew_ov)}')}
    sc.change(bi(f'Skewing weights to 0.9 and 0.1 keeps both top scores at {fmt(rew_mp)}, yet the shared overlap is only {fmt(rew_ov)}.',
                 f'把权重偏置成 0.9 和 0.1 时，两项最大值仍是 {fmt(rew_mp)}，但真实重叠量只有 {fmt(rew_ov)}。'), s4)

    # Step 5: Takeaway
    s5 = {'stat': {'fill': TEAL}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in range(4):
        if min(p_vals[i], q_rew[i]) > 0:
            s5[f'ov-{i}'] = {'fill': PURPLE}
    sc.change(bi('In this small example, precision, recall, and overlap separate missing modes, extra noise, and skewed weights.',
                 '在这个小例子里，精确率、召回率与重叠量分别暴露漏模式、加噪声与权重偏斜。'), s5)

    return sc


name = 'quality-and-coverage-failures'
dims[name] = scene_quality_and_coverage().write(OUT, name)
print(json.dumps(dims))
