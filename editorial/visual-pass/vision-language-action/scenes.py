import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('vision-language-action')
a0 = ns['a0']
lo_q = ns['lo_q']
hi_q = ns['hi_q']
tok0 = ns['tok0']
decode = ns['decode']
tokens_per_step = int(ns['tokens_per_step'])

OUT = R / 'public' / 'anim' / 'vision-language-action'


def scene_actions_as_tokens():
    n_bins = 256
    max_bin = n_bins - 1
    n_slots = tokens_per_step   # 8
    toks = [int(v) for v in tok0.tolist()] + [0]
    dec0 = decode(tok0[None, :], lo_q, hi_q, n_bins)[0]
    grip_tok = int(tok0[6])
    grip_val = float(dec0[6])   # ~0.9746 -> rounds to 0.97

    sc = Scene(bi('Turning robot motions into tokens like words',
                  '把机器人动作变成像词语一样的编号'), h=252)

    # Top row: inputs -> one VLA model
    sc.rect('box-in', 22, 14, 158, 32, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('txt-in', 101, 35, bi('image + instruction', '相机画面 + 文字指令'),
            size=13, color=BLUE, weight=600, o=0)
    sc.arrow('arr-in', 186, 30, 218, 30, color=GREY, sw=1.8, o=0)
    sc.rect('box-m', 224, 14, 154, 32, fill='#172136', stroke=PURPLE, sw=1.5, rx=6, o=0)
    sc.text('txt-m', 301, 35, bi('shared model', '共享模型'),
            size=13, color=PURPLE, weight=700, o=0)

    # 8-slot 256-bin grid
    gx0, gx1 = 64.0, 368.0
    gy_top, gy_bot = 88.0, 206.0
    gh = gy_bot - gy_top
    col_w = (gx1 - gx0) / n_slots

    def Ybin(b):
        return gy_bot - (float(b) / n_bins) * gh

    grid_ids = []
    for gi, b in enumerate((0, 64, 128, 192, n_bins)):
        gid = f'gl-{gi}'
        yv = Ybin(b)
        sc.line(gid, gx0, yv, gx1, yv, color=DIM if b > 0 else GREY,
                sw=1.4 if b == 0 else 1.0, dash='3 3' if b > 0 else '', o=0)
        grid_ids.append(gid)

    sc.text('lbl-0', gx0 - 8, gy_bot + 4, '0', size=13, color=GREY, anchor='end', o=0)
    sc.text('lbl-max', gx0 - 8, gy_top + 5, str(max_bin), size=13, color=GREY, anchor='end', o=0)

    # 8 decoded action bars and 8 token dots
    bar_ids = []
    dot_ids = []
    for i, tb in enumerate(toks):
        cx = gx0 + (i + 0.5) * col_w
        bw = 20.0
        bid = f'bar-{i}'
        did = f'dot-{i}'
        # Start bar at zero height at bottom, dot at top near model output
        sc.rect(bid, cx - bw / 2, gy_bot, bw, 0.1, fill=BLUE if i < 6 else TEAL, rx=3, o=0)
        sc.circle(did, cx, 56.0, 4.5, fill=YELLOW, o=0)
        bar_ids.append((bid, cx, tb))
        dot_ids.append((did, cx, tb))

    sc.text('txt-grip', 298, 72,
            bi(f'slice {grip_tok} → {grip_val:.2f}', f'分箱 {grip_tok} → {grip_val:.2f}'),
            size=13, color=TEAL, weight=700, o=0)

    sc.text('txt-slots', 204, 236,
            bi(f'{n_slots} action tokens: 6 arm, 1 gripper, 1 stop',
               f'{n_slots} 个动作词元：6 位移、1 夹爪、1 停止'),
            size=13, color=GREY, weight=600, o=0)

    # Step 1: Inputs enter one shared VLA network
    sc.change(bi('A vision-language-action model reads a camera view and a text instruction in one shared network.',
                 '视觉语言动作模型用同一个神经网络读取相机画面和文字指令。'), {
        'box-in': {'o': 1, 'stroke': YELLOW}, 'txt-in': {'o': 1, 'fill': YELLOW},
        'arr-in': {'o': 1, 'stroke': YELLOW},
        'box-m': {'o': 1, 'stroke': YELLOW}, 'txt-m': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Reveal the 256-slice grid across 8 action slots
    s2 = {
        'box-in': {'stroke': BLUE}, 'txt-in': {'fill': BLUE},
        'arr-in': {'stroke': GREY},
        'box-m': {'stroke': PURPLE}, 'txt-m': {'fill': PURPLE},
        'lbl-0': {'o': 1, 'fill': YELLOW}, 'lbl-max': {'o': 1, 'fill': YELLOW},
        'txt-slots': {'o': 1, 'fill': YELLOW},
    }
    for gid in grid_ids:
        s2[gid] = {'o': 1}
    sc.change(bi(f'Each movement range is cut into {n_bins} equal slices (0 to {max_bin}), turning one robot step into {n_slots} slots.',
                 f'每个动作范围等分为 {n_bins} 个分箱（0 到 {max_bin}），一步动作变成 {n_slots} 个槽位。'), s2)

    # Step 3: Model writes 8 integer slice tokens (dots land at their bin heights)
    s3 = {'lbl-0': {'fill': GREY}, 'lbl-max': {'fill': GREY}, 'txt-slots': {'fill': GREY}}
    for did, cx, tb in dot_ids:
        yv = Ybin(tb + 0.5 if tb > 0 else 0)
        s3[did] = {'o': 1, 'cy': yv, 'fill': YELLOW}
    sc.change(bi('Instead of words, the model writes one slice number per slot, just like predicting the next word piece.',
                 '模型不再输出词语，而是在每个槽位写出一个分箱编号，就像预测下一个词片段。'), s3)

    # Step 4: Slice numbers decode to continuous movement bars; highlight gripper slice 249 -> 0.97
    s4 = {'txt-grip': {'o': 1, 'fill': YELLOW}}
    for i, (bid, cx, tb) in enumerate(bar_ids):
        center_b = (tb + 0.5) if tb > 0 else 2.0
        yv = Ybin(center_b)
        bh = max(2.0, gy_bot - yv)
        is_grip = (i == 6)
        s4[bid] = {'o': 0.85, 'y': gy_bot - bh, 'height': bh,
                   'fill': YELLOW if is_grip else (BLUE if i < 6 else DIM)}
        s4[dot_ids[i][0]] = {'fill': YELLOW if is_grip else TEAL}
    sc.change(bi(f'Each number decodes to its slice centre: in this synthetic example, slice {grip_tok} sets the gripper to {grip_val:.2f}.',
                 f'每个编号解码为分箱中点：在此合成例子中，编号 {grip_tok} 把夹爪开度设为 {grip_val:.2f}。'), s4)

    # Step 5: Takeaway
    s5 = {
        'txt-grip': {'fill': TEAL},
        'bar-6': {'fill': TEAL},
        'dot-6': {'fill': TEAL},
        'txt-slots': {'fill': WHITE},
    }
    sc.change(bi('Turning motions into numbered slices lets a vision-language model drive a robot the way it writes text.',
                 '把连续动作变成编号分箱，视觉语言模型就能像写文本一样直接驱动机器人。'), s5)

    return sc


dims = {'actions-as-tokens': scene_actions_as_tokens().write(OUT, 'actions-as-tokens')}
print(json.dumps(dims))
