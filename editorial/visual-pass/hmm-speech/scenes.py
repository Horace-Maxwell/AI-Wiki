import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('hmm-speech')
res = ns['demo']()

obs = res['observations']
vpath = res['inference']['path']
ll_total = res['inference']['log_likelihood']
ll_vit = res['inference']['viterbi_log_joint']
n_paths = len(res['enumeration']['paths'])
ll_after = res['training_log_likelihood'][-1]

OUT = R / 'public' / 'anim' / 'hmm-speech'
dims = {}


def scene_hmm_alignment():
    sc = Scene(bi('Aligning six sound frames across three states',
                  '语音HMM如何把六帧声音对齐到三状态'), h=308)

    # 3 states (rows) x 6 frames (cols)
    xs = [98, 146, 194, 242, 290, 338]
    ys = [68, 114, 160]
    r = 12

    # Row labels (states)
    st_names = [bi('S0 (μ=0)', '态0 (μ=0)'), bi('S1 (μ=1)', '态1 (μ=1)'), bi('S2 (μ=2)', '态2 (μ=2)')]
    for s, y in enumerate(ys):
        sc.text(f'rl-{s}', 18, y + 4, st_names[s], size=13, color=BLUE, anchor='start', o=0)

    # Frame observation values along bottom of grid
    for t, (x, val) in enumerate(zip(xs, obs)):
        sc.text(f'ob-{t}', x, 192, fmt(val), size=13, color=GREY, o=0)
    sc.text('ob-lbl', 18, 192, bi('Frames', '观测帧'), size=13, color=GREY, anchor='start', o=0)

    # Grid cells (small rounded squares)
    for s, y in enumerate(ys):
        for t, x in enumerate(xs):
            sc.rect(f'g-{s}-{t}', x - r, y - r, 2 * r, 2 * r, fill='#172136', stroke=DIM, sw=1.2, rx=5, o=0)

    # Alternative legal paths (a few dashed background paths to show 10 total)
    alt_paths = [[0, 1, 1, 1, 2, 2], [0, 0, 0, 1, 2, 2], [0, 0, 1, 2, 2, 2]]
    for k, ap in enumerate(alt_paths):
        pts = [(xs[t], ys[ap[t]]) for t in range(6)]
        sc.polyline(f'alt-{k}', pts, color=PURPLE, sw=1.6, dash='3 3', o=0)

    # Viterbi best path [0, 0, 1, 1, 2, 2]
    vpts = [(xs[t], ys[vpath[t]]) for t in range(6)]
    sc.polyline('vpath', vpts, color=YELLOW, sw=3, o=0)

    # Exit arrow from last state (S2, frame 5)
    sc.arrow('exit-a', xs[5] + r + 2, ys[2], 382, ys[2], color=YELLOW, sw=2.4, o=0)

    # Top status bar
    sc.text('stat', 200, 30, bi('6 synthetic frames, 3 left-to-right states', '6 帧合成特征，3 个从左到右状态'),
            size=14, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 238, 364, 42, fill='#172136', stroke=YELLOW, sw=1.4, rx=8, o=0)
    sc.text('bt', 200, 238 + 21 + 5,
            bi('Self-loops stretch sounds; summing all paths beats one',
               '自环伸缩发音时长，前向推断汇总全部合法对齐'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show grid, states, and 6 frames
    s1 = {'stat': {'o': 1}, 'ob-lbl': {'o': 1}}
    for s in range(3):
        s1[f'rl-{s}'] = {'o': 1}
        for t in range(6):
            s1[f'g-{s}-{t}'] = {'o': 1}
    for t in range(6):
        s1[f'ob-{t}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('In this synthetic example, six frames must visit three states in order from left to right and then exit.',
                 '在这个合成例子里，六帧声音必须按从左到右的顺序经过三个状态并最终退出。'), s1)

    # Step 2: Viterbi best path [0, 0, 1, 1, 2, 2]
    s2 = {f'ob-{t}': {'fill': GREY} for t in range(6)}
    s2.update({'vpath': {'o': 1, 'stroke': YELLOW}, 'exit-a': {'o': 1, 'stroke': YELLOW},
               'stat': {'text': bi(f'Best path (Viterbi): log score {ll_vit:.2f}', f'最佳路径（Viterbi）：对数分 {ll_vit:.2f}'), 'fill': YELLOW}})
    for t, s in enumerate(vpath):
        s2[f'g-{s}-{t}'] = {'stroke': YELLOW, 'fill': '#2b2412'}
    sc.change(bi(f'Viterbi finds one best alignment—two frames per state before exiting—with log joint density {ll_vit:.2f}.',
                 f'Viterbi 找到唯一最佳对齐——每个状态停留两帧后退出——对数联合密度为 {ll_vit:.2f}。'), s2)

    # Step 3: All 10 legal segmentations contribute -> total log-likelihood -5.61
    s3 = {'vpath': {'stroke': TEAL}, 'exit-a': {'stroke': TEAL},
          'stat': {'text': bi(f'All {n_paths} legal paths: log likelihood {ll_total:.2f}', f'全部 {n_paths} 条路径：总对数似然 {ll_total:.2f}'), 'fill': YELLOW}}
    for t, s in enumerate(vpath):
        s3[f'g-{s}-{t}'] = {'stroke': TEAL, 'fill': '#172136'}
    for k in range(len(alt_paths)):
        s3[f'alt-{k}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Forward inference sums all {n_paths} valid left-to-right paths, lifting total log likelihood from {ll_vit:.2f} to {ll_total:.2f}.',
                 f'前向算法把全部 {n_paths} 条合法分段相加，总对数似然从 {ll_vit:.2f} 升到 {ll_total:.2f}。'), s3)

    # Step 4: Four EM steps lift log likelihood to 0.33
    s4 = {f'alt-{k}': {'stroke': PURPLE} for k in range(len(alt_paths))}
    s4.update({'stat': {'text': bi(f'After 4 EM steps: log likelihood {ll_after:.2f}', f'4 次 EM 更新后：对数似然 {ll_after:.2f}'), 'fill': YELLOW}})
    for t, s in enumerate(vpath):
        s4[f'g-{s}-{t}'] = {'stroke': YELLOW, 'fill': '#2b2412'}
    sc.change(bi(f'Four EM updates adjust each state toward its matched frames, raising training log likelihood to {ll_after:.2f}.',
                 f'四次 EM 更新把各状态参数调向对应帧，训练对数似然升至 {ll_after:.2f}。'), s4)

    # Step 5: Takeaway
    s5 = {'stat': {'fill': TEAL}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for t, s in enumerate(vpath):
        s5[f'g-{s}-{t}'] = {'stroke': TEAL, 'fill': '#172136'}
    sc.change(bi('In this small example, self-loops let a speech HMM stretch durations, while summing all paths beats any single alignment.',
                 '在这个小例子里，自环让语音 HMM 伸缩时长，而汇总全部合法对齐得到的似然高于任意单条路径。'), s5)

    return sc


name = 'hmm-frame-alignment'
dims[name] = scene_hmm_alignment().write(OUT, name)
print(json.dumps(dims))
