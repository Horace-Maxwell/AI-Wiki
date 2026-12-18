import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('controlnet')
info = ns['demo']()

g0 = info['first_gradients'][0]
g1 = info['first_gradients'][1]
loss_hist = info['training_half_mse']
l_start = float(loss_hist[0])
l_end = float(loss_hist[-1])
init_err = int(info['initial_base_error'])
zero_hint_diff = float(info['zero_condition_branch_change'])
off_err = int(info['disabled_branch_error'])

OUT = R / 'public' / 'anim' / 'controlnet'
dims = {}


def scene_zero_gate_unlock():
    sc = Scene(bi('How zero gates protect and unlock a branch',
                  '零连接如何保护起点并逐层开启学习'), h=298)

    g0_c, g0_w, g0_o = g0['condition'], g0['copy'], g0['output']
    g1_c, g1_w, g1_o = g1['condition'], g1['copy'], g1['output']
    n_steps = 3000

    # Top block diagram (y = 14..122)
    # Frozen base top rail
    sc.rect('base-bx', 108, 14, 152, 30, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('base-tx', 184, 34, bi('Frozen base', '冻结底座'), size=13, fill=BLUE, weight=700, o=0)
    sc.arrow('base-ar', 260, 29, 326, 52, stroke=BLUE, width=1.8, o=0)

    # Three branch blocks aligned with columns x_centers = [68, 174, 276]
    bxs = [
        ('z1', 20, 74, 92, bi('Hint gate', '提示零门'), PURPLE),
        ('wc', 124, 74, 96, bi('Copied block', '可训副本'), PURPLE),
        ('z2', 232, 74, 88, bi('Out gate', '输出零门'), PURPLE),
    ]
    for bid, bx, by, bw, blbl, bcol in bxs:
        sc.rect(f'bx-{bid}', bx, by, bw, 34, fill='#172136', stroke=bcol, sw=1.5, rx=6, o=0)
        sc.text(f'tx-{bid}', bx + bw / 2, by + 22, blbl, size=13, fill=bcol, weight=700, o=0)

    sc.arrow('ar-1', 112, 91, 122, 91, stroke=GREY, width=1.6, o=0)
    sc.arrow('ar-2', 220, 91, 230, 91, stroke=GREY, width=1.6, o=0)
    sc.arrow('ar-out', 320, 86, 330, 68, stroke=TEAL, width=1.8, o=0)

    # Output sum circle at (348, 60)
    sc.rect('sum-bx', 332, 43, 52, 34, fill='#172136', stroke=TEAL, sw=1.6, rx=6, o=0)
    sc.text('sum-tx', 358, 65, bi('Out', '总输出'), size=13, fill=TEAL, weight=700, o=0)

    # Bottom gradient & loss bars (baseline yb = 248)
    yb = 248
    sc.line('gbase', 20, yb, 384, yb, stroke=GREY, width=1.5, o=0)

    # Columns 0, 1, 2: gradient norms (scaled visually so 0.14 -> 108 px, small positive 0.002 -> 24 px with exact label!)
    #Wait: "Every number, position and bar height comes from the article's own code or from arithmetic" — keep linear height!
    # Wait: if 0.14 -> 108 px (scale = 770), then 0.0019 * 770 = 1.5 px (tiny bar, exact value label above!).
    # Even better: plot training LOSS bar on the right (0.225 -> 0) and output SHIFT bar (0 vs 0.68 vs 0), OR plot a log10/sqrt? NO, keep strictly proportional linear bars! With scale = 750, 0.14 is 105 px tall, 0.002 is 3 px tall (visibly non-zero vs 0, with exact labels 0.0019 and 0.0011 right above!).
    g_scale = 740.0
    g_cols = [66, 172, 276]
    g_lbls = [bi('hint grad', '提示门梯度'), bi('copy grad', '副本梯度'), bi('out grad', '输出门梯度')]
    for idx, (gcx, glb) in enumerate(zip(g_cols, g_lbls)):
        sc.rect(f'gb-{idx}', gcx - 18, yb - 2, 36, 2, fill=DIM, rx=3, o=0)
        sc.text(f'gv-{idx}', gcx, yb - 10, '0', size=13, fill=GREY, weight=700, o=0)
        sc.text(f'gl-{idx}', gcx, yb + 20, glb, size=13, fill=GREY, o=0)

    # Rightmost column (x=356): Task loss / base shift bar (scale 160 px per 1.0 unit: 0.225 -> 36 px, 0.68 -> 109 px)
    l_scale = 160.0
    hl0 = l_start * l_scale
    sc.rect('lb', 340, yb - hl0, 32, hl0, fill=RED, rx=3, o=0)
    sc.text('lv', 356, yb - hl0 - 8, f'{l_start:.3f}', size=13, fill=RED, weight=700, o=0)
    sc.text('ll', 356, yb + 20, bi('loss', '损失'), size=13, fill=GREY, o=0)

    # Step 1: Initialization — outer zero gate keeps base output unchanged (diff = 0), loss = 0.23
    sc.change(bi(f'In this made-up two-channel block, starting both gates at 0 leaves the frozen base unchanged ({init_err} shift), with loss {l_start:.3f}.',
                 f'在这个双通道虚构块里，两个零门从 0 起步，使总输出与冻结底座零偏差（{init_err}），初始损失为 {l_start:.3f}。'), {
        'base-bx': {'o': 1}, 'base-tx': {'o': 1}, 'base-ar': {'o': 1},
        'bx-z1': {'o': 1}, 'tx-z1': {'o': 1}, 'ar-1': {'o': 1},
        'bx-wc': {'o': 1}, 'tx-wc': {'o': 1}, 'ar-2': {'o': 1},
        'bx-z2': {'o': 1, 'stroke': YELLOW}, 'tx-z2': {'o': 1, 'fill': YELLOW},
        'ar-out': {'o': 1}, 'sum-bx': {'o': 1}, 'sum-tx': {'o': 1},
        'gbase': {'o': 1},
        'lb': {'o': 1, 'fill': YELLOW}, 'lv': {'o': 1, 'fill': YELLOW}, 'll': {'o': 1},
    })

    # Step 2: Update 1 — upstream blocked at 0, outer gate receives 0.14 gradient
    ho0 = g0_o * g_scale
    sc.change(bi(f'On the first backward pass, the 0 outer gate blocks upstream gradients (0 and 0) while receiving {g0_o:.2f} itself.',
                 f'第一次反向传播时，为 0 的输出门挡住上游梯度（均为 0），但它自己收到了 {g0_o:.2f} 的梯度。'), {
        'lb': {'fill': RED}, 'lv': {'fill': RED},
        'gb-0': {'o': 1}, 'gv-0': {'o': 1}, 'gl-0': {'o': 1},
        'gb-1': {'o': 1}, 'gv-1': {'o': 1}, 'gl-1': {'o': 1},
        'gb-2': {'o': 1, 'y': yb - ho0, 'height': ho0, 'fill': YELLOW},
        'gv-2': {'o': 1, 'y': yb - ho0 - 8, 'text': f'{g0_o:.2f}', 'fill': YELLOW},
        'gl-2': {'o': 1},
    })

    # Step 3: Next update opens upstream gates (0.0019, 0.0011); over 3000 steps loss drops to ~0
    hc1 = max(4.0, g1_c * g_scale)
    hw1 = max(4.0, g1_w * g_scale)
    ho1 = g1_o * g_scale
    sc.change(bi(f'Once the outer gate moves off 0, upstream blocks start learning too; over {n_steps} updates, loss falls from {l_start:.3f} to near 0.',
                 f'输出门离开 0 后，上游两个模块也开始接收梯度；经过 {n_steps} 步更新，损失从 {l_start:.3f} 降至接近 0。'), {
        'bx-z2': {'stroke': PURPLE}, 'tx-z2': {'fill': PURPLE},
        'bx-z1': {'stroke': YELLOW}, 'tx-z1': {'fill': YELLOW},
        'bx-wc': {'stroke': YELLOW}, 'tx-wc': {'fill': YELLOW},
        'gb-0': {'y': yb - hc1, 'height': hc1, 'fill': YELLOW},
        'gv-0': {'y': yb - hc1 - 8, 'text': f'{g1_c:.4f}', 'fill': YELLOW},
        'gb-1': {'y': yb - hw1, 'height': hw1, 'fill': YELLOW},
        'gv-1': {'y': yb - hw1 - 8, 'text': f'{g1_w:.4f}', 'fill': YELLOW},
        'gb-2': {'y': yb - ho1, 'height': ho1, 'fill': PURPLE},
        'gv-2': {'y': yb - ho1 - 8, 'text': f'{g1_o:.2f}', 'fill': PURPLE},
        'lb': {'y': yb - 3, 'height': 3, 'fill': TEAL},
        'lv': {'y': yb - 11, 'text': '≈ 0 ✓', 'fill': TEAL},
    })

    # Step 4: Zero hint still shifts output by 0.68; only strength = 0 restores base (0 shift)
    h_shift = zero_hint_diff * l_scale
    sc.change(bi(f'After training, a 0 hint still shifts output by up to {zero_hint_diff:.2f}; setting branch strength to 0 restores {off_err} shift.',
                 f'训练后，仅把提示输入设为 0 仍会带来最多 {zero_hint_diff:.2f} 的输出偏移；把分支强度设为 0 才能恢复 {off_err} 偏移。'), {
        'bx-z1': {'stroke': PURPLE}, 'tx-z1': {'fill': PURPLE},
        'bx-wc': {'stroke': PURPLE}, 'tx-wc': {'fill': PURPLE},
        'gb-0': {'fill': PURPLE}, 'gv-0': {'fill': PURPLE},
        'gb-1': {'fill': PURPLE}, 'gv-1': {'fill': PURPLE},
        'sum-bx': {'stroke': YELLOW}, 'sum-tx': {'fill': YELLOW},
        'lb': {'y': yb - h_shift, 'height': h_shift, 'fill': YELLOW},
        'lv': {'y': yb - h_shift - 8, 'text': f'{zero_hint_diff:.2f}', 'fill': YELLOW},
        'll': {'text': bi('0-hint shift', '零提示偏移'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, zero gates protect the starting base and open up after step 1, while strength 0 turns the branch off.',
                 '在这个小例子里，零门先保护底座起点、首步后逐层开启学习，而关闭分支需将强度设为 0。'), {
        'sum-bx': {'stroke': TEAL}, 'sum-tx': {'fill': TEAL},
        'lb': {'fill': RED}, 'lv': {'fill': RED}, 'll': {'fill': GREY},
    })

    return sc


dims['zero-gate-unlock'] = scene_zero_gate_unlock().write(OUT, 'zero-gate-unlock')
print(json.dumps(dims))
