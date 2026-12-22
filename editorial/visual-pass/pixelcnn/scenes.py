import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('pixelcnn')
p_fit, _ = ns['fit']()
forward = ns['forward']
sigmoid = ns['sigmoid']

# Trace sample 0 from demo()'s exact seed=12, count=8 ancestral sampling
rng = np.random.default_rng(12)
x_batch = np.zeros((8, 2, 3))
probs, vals = [], []
for idx in range(6):
    r, c = divmod(idx, 3)
    logits, _ = forward(p_fit, x_batch)
    p1 = sigmoid(logits[:, r, c])
    probs.append(float(p1[0]))
    draws = rng.random(8) < p1
    x_batch[:, r, c] = draws
    vals.append(int(x_batch[0, r, c]))

OUT = R / 'public' / 'anim' / 'pixelcnn'
dims = {}


def scene_sequential_sampling():
    sc = Scene(bi('Generating a 2×3 image one pixel at a time',
                  '逐像素生成一张 2×3 图像'), h=256)

    # Grid geometry
    gx0, gy0, cw, gap = 24, 42, 58, 6
    sc.text('g-lbl', gx0 + (3 * cw + 2 * gap) / 2, 24,
            bi('2×3 image (row by row)', '2×3 图像（逐行生成）'),
            size=13, color=GREY, weight=700, o=0)

    cell_xy = []
    for idx in range(6):
        r, c = divmod(idx, 3)
        cx = gx0 + c * (cw + gap)
        cy = gy0 + r * (cw + gap)
        cell_xy.append((cx, cy))
        sc.rect(f'c{idx}', cx, cy, cw, cw, fill='#172136', stroke=DIM, sw=1.4, rx=6, o=0)
        sc.text(f'v{idx}', cx + cw / 2, cy + cw / 2 + 6, '?', size=18, color=GREY, weight=700, o=0)

    # Moving highlight cursor around the active pixel
    sc.rect('cur', cell_xy[0][0] - 2, cell_xy[0][1] - 2, cw + 4, cw + 4,
            fill='none', stroke=YELLOW, sw=2.4, rx=7, o=0)

    # Right panel: live probability bar for current pixel
    bx, by, bw, bh = 242, 60, 134, 24
    sc.text('p-lbl', bx + bw / 2, 24, bi('Chance of 1', '当前取 1 概率'),
            size=13, color=GREY, weight=700, o=0)
    sc.rect('bar-bg', bx, by, bw, bh, fill='#172136', stroke=DIM, sw=1.2, rx=5, o=0)
    sc.rect('bar-fill', bx, by, 1, bh, fill=YELLOW, rx=5, o=0)
    sc.text('p-val', bx + bw / 2, by + bh + 28, '', size=15, color=YELLOW, weight=700, o=0)
    sc.text('d-val', bx + bw / 2, by + bh + 56, '', size=13, color=WHITE, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 18, 198, 364, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 198 + 19 + 5,
            bi('Each new pixel feeds later ones: 6 runs in order',
               '新像素送给后面使用：网络按顺序运行 6 次'),
            size=13, color=YELLOW, weight=700, o=0)

    step_caps = [
        bi(f'In this made-up example, the top-left cell has no past neighbors, so its chance of being 1 is {probs[0]:.2f} and it draws {vals[0]}.',
           f'在这个虚构例子里，左上格没有过去邻居，取 1 概率为 {probs[0]:.2f}，抽得 {vals[0]}。'),
        bi(f'The top-middle cell sees that first draw ({vals[0]}). That neighbor shifts its chance to {probs[1]:.2f}, drawing {vals[1]}.',
           f'第一行中格看到首格的值（{vals[0]}），概率随之变为 {probs[1]:.2f}，抽得 {vals[1]}。'),
        bi(f'The top-right cell sees the first two draws. Its chance updates to {probs[2]:.2f}, and it draws {vals[2]}.',
           f'右上格看到前两格的值，概率更新为 {probs[2]:.2f}，抽得 {vals[2]}。'),
        bi(f'Second row, left: this small network sees only two of the three pixels above, a blind spot. Chance {probs[3]:.2f}, draws {vals[3]}.',
           f'第二行左格：这个小网络只能看到上排三格中的前两格，看不到的是盲区。概率 {probs[3]:.2f}，抽得 {vals[3]}。'),
        bi(f'The bottom-middle cell sees the top row and its left neighbor. Its chance updates to {probs[4]:.2f}, drawing {vals[4]}.',
           f'下排中格看到第一行和左侧邻居，概率更新为 {probs[4]:.2f}，抽得 {vals[4]}。'),
        bi(f'The last cell sees all five earlier pixels. Its chance is {probs[5]:.2f}, and it draws {vals[5]}.',
           f'最后一格看到前面全部五个像素，概率为 {probs[5]:.2f}，抽得 {vals[5]}。'),
    ]

    for idx in range(6):
        cx, cy = cell_xy[idx]
        ch = {}
        if idx == 0:
            ch['g-lbl'] = {'o': 1}
            ch['p-lbl'] = {'o': 1}
            ch['bar-bg'] = {'o': 1}
            ch['bar-fill'] = {'o': 1, 'width': max(4, bw * probs[0]), 'fill': YELLOW}
            ch['p-val'] = {'o': 1, 'text': f'p = {probs[0]:.2f}', 'fill': YELLOW}
            ch['d-val'] = {'o': 1, 'text': bi(f'pixel 1 → {vals[0]}', f'像素 1 → {vals[0]}'), 'fill': WHITE}
            for j in range(6):
                ch[f'c{j}'] = {'o': 1}
                ch[f'v{j}'] = {'o': 1}
            ch['cur'] = {'o': 1, 'x': cx - 2, 'y': cy - 2, 'stroke': YELLOW}
        else:
            prev = idx - 1
            ch[f'c{prev}'] = {'fill': '#162844', 'stroke': BLUE}
            ch[f'v{prev}'] = {'fill': BLUE}
            ch['cur'] = {'x': cx - 2, 'y': cy - 2, 'stroke': YELLOW}
            ch['bar-fill'] = {'width': max(4, bw * probs[idx]), 'fill': YELLOW}
            ch['p-val'] = {'text': f'p = {probs[idx]:.2f}', 'fill': YELLOW}
            ch['d-val'] = {'text': bi(f'pixel {idx + 1} → {vals[idx]}', f'像素 {idx + 1} → {vals[idx]}'), 'fill': WHITE}

        ch[f'c{idx}'] = {**ch.get(f'c{idx}', {}), 'fill': '#2a2414', 'stroke': YELLOW}
        ch[f'v{idx}'] = {**ch.get(f'v{idx}', {}), 'text': str(vals[idx]), 'fill': YELLOW}
        sc.change(step_caps[idx], ch)

    # Step 7: Takeaway
    s7 = {'cur': {'o': 0}, 'bar-fill': {'fill': TEAL}, 'p-val': {'fill': TEAL},
          'd-val': {'text': bi('done: 6 pixels', '完成：6 个像素'), 'fill': TEAL},
          'tbar': {'o': 1}, 'ttxt': {'o': 1}}
    for j in range(6):
        s7[f'c{j}'] = {'fill': '#132b28', 'stroke': TEAL}
        s7[f'v{j}'] = {'fill': TEAL}
    sc.change(bi('Because each pixel depends on earlier draws, sampling in this small run must move one pixel at a time.',
                 '因为每个像素都依赖前面抽出的值，在这个小例子里采样必须逐像素依次进行。'), s7)

    return sc


dims['sequential-sampling'] = scene_sequential_sampling().write(OUT, 'sequential-sampling')
print(json.dumps(dims))
