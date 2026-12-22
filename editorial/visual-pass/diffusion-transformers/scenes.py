import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('diffusion-transformers')
patchify = ns['patchify']
block = ns['block']
weights = ns['weights']

grid = np.arange(16.).reshape(1, 4, 4, 1)
tokens = patchify(grid)  # (1, 4, 4)
c0 = np.array([[.2, .5, 1., 1.]])
c1 = c0 + np.array([[0., 0., 1., 0.]])
p = weights()

out_zero, _ = block(tokens, c0, p, zero_gates=True)
out_open, _ = block(tokens, c0, p, zero_gates=False)
out_cls2, _ = block(tokens, c1, p, zero_gates=False)

diff_zero = float(np.max(np.abs(out_zero - tokens)))       # 0.0
diff_open = float(np.max(np.abs(out_open - tokens)))       # nonzero!
diff_cond = float(np.max(np.abs(out_open - out_cls2)))     # ~0.0273

# Per-token L1 change from input for visualization
tok_in = tokens[0]
tok_zero = out_zero[0]
tok_open = out_open[0]
tok_cls2 = out_cls2[0]

OUT = R / 'public' / 'anim' / 'diffusion-transformers'
dims = {}


def scene_adaln_zero_gate():
    sc = Scene(bi('How gates control a diffusion transformer',
                  '门控如何控制扩散 Transformer'), h=286)

    # Top mode banner
    sc.rect('banner', 18, 12, 364, 30, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('btxt', 200, 32, bi('4×4 noisy grid → 4 patches', '4×4 带噪网格 → 4 个小块'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Left: 4 patch tokens (as 2x2 grid of boxes that slide apart slightly when patchified)
    # Tight 2x2 grid positions -> spread out positions
    p_cols = [BLUE, TEAL, PURPLE, '#7aa2f7']
    tight = [(34, 72), (82, 72), (34, 120), (82, 120)]
    split = [(22, 62), (88, 62), (22, 128), (88, 128)]

    for i in range(4):
        tx, ty = tight[i]
        sc.rect(f'p-{i}', tx, ty, 44, 44, fill='#172136', stroke=p_cols[i], sw=1.8, rx=5, o=0)
        sc.text(f'pt-{i}', tx + 22, ty + 27, f'P{i + 1}', size=13, fill=WHITE, weight=700, o=0)

    # Middle: gate switch + DiT block box (x=156..256)
    sc.arrow('ar-1', 136, 114, 160, 114, stroke=GREY, width=2.0, o=0)
    sc.rect('blk', 162, 68, 94, 92, fill='#172136', stroke=DIM, sw=1.6, rx=8, o=0)
    sc.text('blk-t1', 209, 98, bi('DiT block', 'DiT 块'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('blk-g', 209, 126, bi('gate = 0', '门控 = 0'), size=13, fill=RED, weight=700, o=0)
    sc.text('blk-c', 209, 148, bi('class 1', '类别 1'), size=13, fill=GREY, o=0)
    sc.arrow('ar-2', 258, 114, 282, 114, stroke=GREY, width=2.0, o=0)

    # Right: Output comparison bars for the 4 tokens (mean abs change or token 1st value)
    # Show max change vs input as a live readout box (x=286..384)
    sc.rect('out-box', 286, 62, 98, 108, fill='#172136', stroke=DIM, sw=1.6, rx=8, o=0)
    sc.text('out-h', 335, 86, bi('max change', '最大变化'), size=13, fill=GREY, weight=700, o=0)
    sc.text('out-v', 335, 122, f'{diff_zero:.4f}', size=15, fill=TEAL, weight=700, o=0)
    sc.text('out-s', 335, 150, bi('unchanged', '原样输出'), size=13, fill=TEAL, o=0)

    # Bottom bar showing change magnitude visually
    bx0 = 110.0
    sc.text('mlbl', 100, 214, bi('shift', '改变量'), size=13, fill=GREY, anchor='end', o=0)
    sc.rect('mbg', bx0, 198, 250, 22, fill='#121928', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('mbar', bx0, 198, 2.0, 22, fill=TEAL, rx=4, o=0)

    # Takeaway bar
    sc.rect('tbar', 18, 240, 364, 30, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('ttxt', 200, 260, bi('Zero gate: unchanged. Open gate: class matters',
                                 '门控为 0 时原样输出，打开后类别才起作用'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: 4x4 grid splits into 4 patch tokens
    s1 = {'banner': {'o': 1, 'stroke': YELLOW}, 'btxt': {'o': 1}}
    for i in range(4):
        sx, sy = split[i]
        s1[f'p-{i}'] = {'o': 1, 'x': sx, 'y': sy, 'stroke': YELLOW}
        s1[f'pt-{i}'] = {'o': 1, 'x': sx + 22, 'y': sy + 27, 'fill': YELLOW}
    sc.change(bi('A made-up 4×4 grid stands for a noisy image. It is cut into four small patches, called tokens.',
                 '用虚构的 4×4 网格代表一张带噪声的图。先把它切成四个小块，叫作词元。'), s1)

    # Step 2: Pass through DiT block with zero residual gates -> exact identity (diff = 0.0000)
    s2 = {
        'banner': {'stroke': DIM},
        'btxt': {'text': bi('gate = 0 → output equals input', '门控 = 0 → 输出等于输入'), 'fill': WHITE},
        'ar-1': {'o': 1}, 'blk': {'o': 1, 'stroke': YELLOW},
        'blk-t1': {'o': 1}, 'blk-g': {'o': 1, 'fill': YELLOW}, 'blk-c': {'o': 1},
        'ar-2': {'o': 1}, 'out-box': {'o': 1, 'stroke': YELLOW},
        'out-h': {'o': 1}, 'out-v': {'o': 1, 'fill': YELLOW}, 'out-s': {'o': 1, 'fill': YELLOW},
        'mlbl': {'o': 1}, 'mbg': {'o': 1}, 'mbar': {'o': 1},
    }
    for i in range(4):
        s2[f'p-{i}'] = {'stroke': p_cols[i]}
        s2[f'pt-{i}'] = {'fill': WHITE}
    sc.change(bi(f'A gate sets how much of each update is added. At 0, the tokens come out unchanged: the biggest difference is {diff_zero:.4f}.',
                 f'门控决定每次更新加进去多少。门控为 0 时，词元原样输出：最大差异是 {diff_zero:.4f}。'), s2)

    # Step 3: Open the gates (nonzero) -> attention & FFN actively update tokens!
    # One scale for both bars, so that the longer bar is the larger change.
    unit = 220.0 / diff_open
    bar_w_open = diff_open * unit
    sc.change(bi(f'Open the gates and the block\'s two updates are added: token values now change by up to {diff_open:.2f}.',
                 f'打开门控后，块里的两路更新加了进来：词元数值最多改变 {diff_open:.2f}。'), {
        'btxt': {'text': bi('open gate → block updates tokens', '打开门控 → 块开始改写词元'), 'fill': YELLOW},
        'blk-g': {'text': bi('gate ≠ 0', '门控 ≠ 0'), 'fill': YELLOW},
        'out-v': {'text': f'{diff_open:.2f}', 'fill': YELLOW},
        'out-s': {'text': bi('vs input', '相对输入'), 'fill': YELLOW},
        'mbar': {'width': bar_w_open, 'fill': YELLOW},
    })

    # Step 4: Flip class condition -> output changes by 0.0273 (conditioning path works)
    bar_w_cond = diff_cond * unit
    sc.change(bi(f'Now change only the class label given to the block. The output moves by up to {diff_cond:.4f}, so the label can affect it.',
                 f'现在只改输入给块的类别标签：输出最多变化 {diff_cond:.4f}，说明标签能影响到结果。'), {
        'btxt': {'text': bi('flip class → condition shifts output', '切换类别 → 条件改变输出'), 'fill': YELLOW},
        'blk-g': {'fill': TEAL},
        'blk-c': {'text': bi('class 2', '类别 2'), 'fill': YELLOW},
        'out-v': {'text': f'{diff_cond:.4f}', 'fill': YELLOW},
        'out-s': {'text': bi('vs class 1', '相对类别 1'), 'fill': YELLOW},
        'mbar': {'width': bar_w_cond, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this tiny block, a zero gate passes the input through; an open gate lets conditions such as the class change the result.',
                 '在这个小型块里，门控为 0 时输入原样通过；打开后，类别等条件才能改变结果。'), {
        'btxt': {'fill': WHITE},
        'blk': {'stroke': TEAL}, 'blk-c': {'fill': PURPLE},
        'out-box': {'stroke': TEAL}, 'out-v': {'fill': TEAL}, 'out-s': {'fill': TEAL},
        'mbar': {'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['adaln-zero-gate'] = scene_adaln_zero_gate().write(OUT, 'adaln-zero-gate')
print(json.dumps(dims))
