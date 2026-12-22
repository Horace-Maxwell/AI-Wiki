import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *

ns = article_ns('dino')
initial = ns['initial']
targets = ns['targets']
objective = ns['objective']
step_fn = ns['step']

s = initial()
t = s.copy()
c = np.zeros(3)

mid_step = 35
snaps = {}
for k in range(151):
    if k in (0, mid_step, 150):
        tg = targets(t, c)
        loss = float(objective(s, tg)[0])
        p0 = tg[0]  # (3, 3) first global crop
        p_all = np.concatenate(tg)
        ent = float(-np.mean(np.sum(p_all * np.log(np.clip(p_all, 1e-12, 1.0)), axis=1)))
        mean_p = p_all.mean(axis=0)
        snaps[k] = {'p': p0.copy(), 'loss': loss, 'ent': ent, 'mean': mean_p.copy()}
    if k < 150:
        s, t, c, _ = step_fn(s, t, c)

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'dino'
dims = {}


def scene_teacher_sharpening():
    sc = Scene(bi('How DINO sharpens outputs without collapse',
                  'DINO 如何让输出变尖锐而不坍缩'), h=290)

    # Top status banner
    sc.rect('hdr', 18, 12, 364, 30, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('htxt', 200, 32,
            bi(f'step 0  |  loss {snaps[0]["loss"]:.2f}  |  entropy {snaps[0]["ent"]:.2f}',
               f'第 0 步 ｜ 损失 {snaps[0]["loss"]:.2f} ｜ 熵 {snaps[0]["ent"]:.2f}'),
            size=13, fill=YELLOW, weight=700, o=0)

    # 3 examples x 3 output units grouped vertical bars on left (x=36..270)
    # Plus batch mean on right (x=296..374)
    base_y = 196.0
    max_h = 118.0
    bw = 16.0
    unit_cols = [BLUE, TEAL, PURPLE]

    sc.line('base', 26, base_y, 378, base_y, stroke=GREY, width=1.4, o=0)
    sc.text('ylbl', 24, 68, '1.0', size=13, fill=GREY, anchor='start', o=0)

    group_x = [48, 126, 204]
    for ex in range(3):
        sc.text(f'ex-{ex}', group_x[ex] + 26, base_y + 18,
                bi(f'input {ex + 1}', f'样本 {ex + 1}'), size=13, fill=WHITE, o=0)
        for u in range(3):
            v = float(snaps[0]['p'][ex, u])
            h = max(2.0, v * max_h)
            sc.rect(f'b-{ex}-{u}', group_x[ex] + u * 19, base_y - h, bw, h,
                    fill=unit_cols[u], rx=3, o=0)

    # Batch mean group on right
    mx0 = 298
    sc.line('sep', 280, 62, 280, base_y + 20, stroke=DIM, width=1.2, dash='3 3', o=0)
    sc.text('m-lbl', mx0 + 26, base_y + 18, bi('mean', '批次均值'), size=13, fill=TEAL, weight=700, o=0)
    for u in range(3):
        v = float(snaps[0]['mean'][u])
        h = max(2.0, v * max_h)
        sc.rect(f'mb-{u}', mx0 + u * 19, base_y - h, bw, h, fill=unit_cols[u], rx=3, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 18, 240, 364, 34, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('ttxt', 200, 262, bi('Sharp per example, balanced ~0.33 on average',
                                 '单样本输出尖锐，批次均值仍保持约 0.33'),
            size=13, fill=TEAL, weight=700, o=0)

    def set_snap(k, highlight_peaks=False):
        sn = snaps[k]
        ch = {
            'htxt': {'text': bi(f'step {k}  |  loss {sn["loss"]:.2f}  |  entropy {sn["ent"]:.2f}',
                                f'第 {k} 步 ｜ 损失 {sn["loss"]:.2f} ｜ 熵 {sn["ent"]:.2f}'),
                     'fill': YELLOW},
        }
        for ex in range(3):
            top_u = int(np.argmax(sn['p'][ex]))
            for u in range(3):
                v = float(sn['p'][ex, u])
                h = max(2.0, v * max_h)
                col = YELLOW if (highlight_peaks and u == top_u) else unit_cols[u]
                ch[f'b-{ex}-{u}'] = {'y': base_y - h, 'height': h, 'fill': col}
        for u in range(3):
            v = float(sn['mean'][u])
            h = max(2.0, v * max_h)
            ch[f'mb-{u}'] = {'y': base_y - h, 'height': h}
        return ch

    # Step 1: Initial step 0 (soft probabilities)
    s1 = {'hdr': {'o': 1, 'stroke': YELLOW}, 'htxt': {'o': 1},
          'base': {'o': 1}, 'ylbl': {'o': 1}, 'sep': {'o': 1}, 'm-lbl': {'o': 1}}
    for ex in range(3):
        s1[f'ex-{ex}'] = {'o': 1}
        for u in range(3):
            s1[f'b-{ex}-{u}'] = {'o': 1}
    for u in range(3):
        s1[f'mb-{u}'] = {'o': 1}
    sc.change(bi(f'3 made-up inputs, 3 output slots. Each teacher guess already leans to one slot, not firmly. Entropy measures that doubt: {snaps[0]["ent"]:.2f}.',
                 f'虚构的 3 个样本、3 个输出位置。教师的猜测起初就各偏向一处，但不坚决；熵衡量这种犹豫：{snaps[0]["ent"]:.2f}。'), s1)

    # Step 2: Step 35 -> sharpening begins
    ch2 = set_snap(35, highlight_peaks=True)
    sc.change(bi(f'After 35 updates the tall bars grow. The loss (student–teacher mismatch) falls to {snaps[35]["loss"]:.2f}, entropy to {snaps[35]["ent"]:.2f}.',
                 f'更新 35 步后高柱更高了。损失（师生不一致的程度）降到 {snaps[35]["loss"]:.2f}，熵降到 {snaps[35]["ent"]:.2f}。'), ch2)

    # Step 3: Step 150 -> sharp individual peaks, balanced batch mean (~0.33)
    ch3 = set_snap(150, highlight_peaks=True)
    for u in range(3):
        ch3[f'mb-{u}']['fill'] = YELLOW
    sc.change(bi(f'By step 150 each input is almost certain of its own slot (entropy {snaps[150]["ent"]:.2f}), while each slot averages about 0.33.',
                 f'到第 150 步，每个样本几乎认定了各自的位置（熵 {snaps[150]["ent"]:.2f}），而每个位置的平均值约 0.33。'), ch3)

    # Step 4: Takeaway
    s4 = {'hdr': {'stroke': TEAL}, 'htxt': {'fill': WHITE}, 'tbar': {'o': 1}, 'ttxt': {'o': 1}}
    for ex in range(3):
        for u in range(3):
            s4[f'b-{ex}-{u}'] = {'fill': unit_cols[u]}
    for u in range(3):
        s4[f'mb-{u}'] = {'fill': unit_cols[u]}
    sc.change(bi('In this small run the inputs did not all pile into one slot. DINO uses sharpening plus centering (subtracting a running average) for this.',
                 '在这个小例子里，样本没有全挤到同一位置。DINO 靠锐化加中心化（减去滑动平均）来应对这个问题。'), s4)

    return sc


dims['teacher-sharpening'] = scene_teacher_sharpening().write(OUT, 'teacher-sharpening')
print(json.dumps(dims))
