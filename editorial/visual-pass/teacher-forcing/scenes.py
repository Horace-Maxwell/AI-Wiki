import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('teacher-forcing')

p0 = ns['initialize']()
x, y, m = ns['pack']([[0, 1, 0], [1, 0, 1]])
loss_full, g_full, _ = ns['loss_grad'](p0, x, y, m, detach_history=False)
loss_det, g_det, _ = ns['loss_grad'](p0, x, y, m, detach_history=True)
diff_e = float(np.linalg.norm(g_full['E'] - g_det['E']))

# Embedding gradient L2 norms for BOS (3), token 0, token 1
toks = [ns['BOS'], 0, 1]
gn_full = [float(np.linalg.norm(g_full['E'][t])) for t in toks]
gn_det = [float(np.linalg.norm(g_det['E'][t])) for t in toks]
max_gn = max(gn_full + gn_det) * 1.15

OUT = R / 'public' / 'anim' / 'teacher-forcing'


def scene_shift_and_bptt_gradient():
    sc = Scene(bi('Same true inputs, two different gradients',
                  '同样的真实输入，两种梯度'), h=304)

    # Top: Shifted alignment boxes for sequence 0 1 0
    sc.text('al-hdr', 18, 22, bi('True previous symbol in → next symbol out',
                                 '输入真实的上一个符号 → 预测下一个'),
            size=13, fill=GREY, anchor='start', weight=700, o=0)

    in_toks = [bi('start', '起始'), '0', '1', '0']
    tg_toks = ['0', '1', '0', bi('end', '结束')]
    for i in range(4):
        cx = 62 + i * 92
        sc.rect(f'in-{i}', cx - 28, 30, 56, 26, fill='#172136', stroke=BLUE, sw=1.3, rx=5, o=0)
        sc.text(f'it-{i}', cx, 48, in_toks[i], size=13, fill=BLUE, weight=700, o=0)
        sc.arrow(f'ar-{i}', cx, 57, cx, 71, color=GREY, sw=1.5, o=0)
        sc.rect(f'tg-{i}', cx - 28, 73, 56, 26, fill='#172136', stroke=TEAL, sw=1.3, rx=5, o=0)
        sc.text(f'tt-{i}', cx, 91, tg_toks[i], size=13, fill=TEAL, weight=700, o=0)

    # Middle: Loss banner + 3 live embedding gradient norm bars (BOS, 0, 1)
    sc.text('ls-txt', 200, 122,
            bi(f'Loss before training: {loss_full:.3f} (both ways)',
               f'训练前的损失：{loss_full:.3f}（两种做法相同）'),
            size=13, fill=WHITE, weight=700, o=0)

    BX, BW = 114, 186
    labels = [bi('for start', '起始符'), bi('for 0', '符号 0'), bi('for 1', '符号 1')]
    ys = [136, 168, 200]
    for i, (lbl, ry) in enumerate(zip(labels, ys)):
        sc.text(f'gl-{i}', 18, ry + 16, lbl, size=13, fill=PURPLE, anchor='start', weight=700, o=0)
        sc.rect(f'gt-{i}', BX, ry, BW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
        sc.rect(f'gb-{i}', BX, ry, BW * (gn_full[i] / max_gn), 22, fill=PURPLE, rx=4, o=0)
        sc.text(f'gv-{i}', BX + BW + 10, ry + 16, f'{gn_full[i]:.3f}',
                size=13, fill=PURPLE, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 246, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 269,
            bi('True inputs do not decide how far blame travels',
               '给真实输入，不决定误差往回传多远'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Show shifted inputs -> targets (4 pairs including EOS)
    s1 = {'al-hdr': {'o': 1}}
    for i in range(4):
        s1[f'in-{i}'] = {'o': 1, 'stroke': YELLOW if i == 0 else BLUE}
        s1[f'it-{i}'] = {'o': 1, 'fill': YELLOW if i == 0 else BLUE}
        s1[f'ar-{i}'] = {'o': 1}
        s1[f'tg-{i}'] = {'o': 1, 'stroke': YELLOW if i == 3 else TEAL}
        s1[f'tt-{i}'] = {'o': 1, 'fill': YELLOW if i == 3 else TEAL}
    sc.change(
        bi('Made-up sequence 0 1 0: the model is given the true previous symbol each time and must predict the next one.',
           '虚构序列 0 1 0：每一步都给模型真实的上一个符号，让它预测下一个。'),
        s1,
    )

    # Step 2: Reveal full BPTT embedding gradient bars at initial loss 1.091
    s2 = {
        'in-0': {'stroke': BLUE}, 'it-0': {'fill': BLUE},
        'tg-3': {'stroke': TEAL}, 'tt-3': {'fill': TEAL},
        'ls-txt': {'o': 1, 'fill': YELLOW},
    }
    for i in range(3):
        s2[f'gl-{i}'] = {'o': 1}
        s2[f'gt-{i}'] = {'o': 1}
        s2[f'gb-{i}'] = {'o': 1, 'width': BW * (gn_full[i] / max_gn), 'fill': YELLOW}
        s2[f'gv-{i}'] = {'o': 1, 'text': f'{gn_full[i]:.3f}', 'fill': YELLOW}
    sc.change(
        bi('Each bar is the size of the correction for one input symbol, including blame from later mistakes passed back.',
           '每根长条是对一个输入符号的修正量，其中包含从后面的错误传回来的部分。'),
        s2,
    )

    # Step 3: Turn on detach_history -> forward loss stays IDENTICAL (1.091), yet gradient bars change in place!
    s3 = {
        'ls-txt': {'text': bi(f'Path back cut: loss still {loss_det:.3f}, bars differ',
                              f'切断回传：损失仍是 {loss_det:.3f}，长条变了'),
                   'fill': YELLOW},
    }
    for i in range(3):
        s3[f'gb-{i}'] = {'width': BW * (gn_det[i] / max_gn), 'fill': RED if i == 0 else YELLOW}
        s3[f'gv-{i}'] = {'text': f'{gn_det[i]:.3f}', 'fill': YELLOW}
    sc.change(
        bi(f'Now stop blame from passing back through the memory. The loss stays {loss_det:.3f}, but the corrections change.',
           f'现在不让误差沿记忆往回传。损失仍是 {loss_det:.3f}，修正量却变了。'),
        s3,
    )

    # Step 4: Restore full BPTT bars -> true gradient of the displayed loss
    s4 = {
        'ls-txt': {'text': bi('Path back restored: the exact gradient',
                              '恢复回传：得到精确梯度'),
                   'fill': TEAL},
    }
    for i in range(3):
        s4[f'gb-{i}'] = {'width': BW * (gn_full[i] / max_gn), 'fill': YELLOW}
        s4[f'gv-{i}'] = {'text': f'{gn_full[i]:.3f}', 'fill': YELLOW}
    sc.change(
        bi('Let blame pass back again and the exact corrections return. The inputs were the same true symbols all along.',
           '让误差重新往回传，准确的修正量就回来了。输入自始至终都是同样的真实符号。'),
        s4,
    )

    # Step 5: Takeaway
    s5 = {'take-box': {'o': 1}, 'take-txt': {'o': 1}}
    for i in range(3):
        s5[f'gb-{i}'] = {'fill': PURPLE}
        s5[f'gv-{i}'] = {'fill': PURPLE}
    sc.change(
        bi('In this small network, feeding true inputs (teacher forcing) and passing blame back are two separate choices.',
           '在这个小网络里，喂真实输入（教师强制）和让误差往回传，是两个独立的选择。'),
        s5,
    )

    return sc


dims = {'shift-and-bptt-gradient': scene_shift_and_bptt_gradient().write(OUT, 'shift-and-bptt-gradient')}
print(json.dumps(dims))
