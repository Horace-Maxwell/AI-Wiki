import json, math, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('clip')
features = ns['features']
normalize = ns['normalize']
objective = ns['objective']

x, y = features()
theta = np.r_[np.random.default_rng(7).normal(size=8), np.log(2.)]

snapshots = {}
for step in range(801):
    loss, g, score = objective(theta, x, y)
    if step in (0, 60, 200, 800):
        wi, wt = theta[:4].reshape(2, 2), theta[4:8].reshape(2, 2)
        u, _ = normalize(x @ wi)
        v, _ = normalize(y @ wt)
        acc = int(np.sum(np.argmax(score, axis=1) == np.arange(8)))
        snapshots[step] = {'u': u.copy(), 'v': v.copy(), 'loss': float(loss), 'acc': acc}
    if step < 800:
        theta = theta - 0.08 * g
        theta[-1] = np.clip(theta[-1], -3, np.log(50))

OUT = R / 'public' / 'anim' / 'clip'
dims = {}


def scene_shared_circle_alignment():
    sc = Scene(bi('How training aligns image and text pairs',
                  '训练如何把图文配对拉到同一几何位置'), h=284)

    # Equal-aspect axes on the left for the unit circle
    ax = Axes(sc, 'ax', x=36, y=38, w=186, h=186,
              xlim=(-1.25, 1.25), ylim=(-1.25, 1.25),
              xticks=[-1, 0, 1], yticks=[-1, 0, 1],
              equal=True, shown=False)

    # Unit circle guide
    ang = np.linspace(0, 2 * math.pi, 65)
    sc.polyline('ucirc', ax.pts(np.cos(ang), np.sin(ang)), color=DIM, sw=1.4, dash='3 3', o=0)

    # Connecting lines and dots for 8 pairs (start at step 0)
    u0, v0 = snapshots[0]['u'], snapshots[0]['v']
    for i in range(8):
        sc.line(f'lnk-{i}', ax.X(u0[i, 0]), ax.Y(u0[i, 1]), ax.X(v0[i, 0]), ax.Y(v0[i, 1]),
                stroke=RED, width=1.4, dash='2 2', o=0)
    for i in range(8):
        sc.circle(f'u-{i}', ax.X(u0[i, 0]), ax.Y(u0[i, 1]), 5.0, fill=BLUE, o=0)
        sc.circle(f'v-{i}', ax.X(v0[i, 0]), ax.Y(v0[i, 1]), 4.2, fill=TEAL, stroke='#0f1626', sw=1.0, o=0)

    # Right summary card (x=236..384)
    sc.rect('card', 236, 38, 148, 186, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('c-step', 310, 68, bi('update 0', '第 0 步'), size=14, fill=YELLOW, weight=700, o=0)
    sc.text('c-loss', 310, 102, bi(f'loss: {snapshots[0]["loss"]:.2f}', f'损失：{snapshots[0]["loss"]:.2f}'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('c-acc', 310, 134, bi(f'matched: {snapshots[0]["acc"]}/8', f'配对：{snapshots[0]["acc"]}/8'),
            size=13, fill=RED, weight=700, o=0)

    # Legend inside card bottom
    sc.circle('lg-u', 260, 174, 4.5, fill=BLUE, o=0)
    sc.text('lt-u', 272, 179, bi('image side', '图像端'), size=13, fill=BLUE, anchor='start', o=0)
    sc.circle('lg-v', 260, 202, 4.5, fill=TEAL, o=0)
    sc.text('lt-v', 272, 207, bi('text side', '文本端'), size=13, fill=TEAL, anchor='start', o=0)

    def move_to(step_k, highlight_color, lnk_color):
        u, v = snapshots[step_k]['u'], snapshots[step_k]['v']
        loss, acc = snapshots[step_k]['loss'], snapshots[step_k]['acc']
        shown = f'{loss:.4f}' if step_k == 800 else f'{loss:.2f}'
        ch = {
            'c-step': {'text': bi(f'update {step_k}', f'第 {step_k} 步'), 'fill': highlight_color},
            'c-loss': {'text': bi(f'loss: {shown}', f'损失：{shown}'), 'fill': highlight_color},
            'c-acc': {'text': bi(f'matched: {acc}/8', f'配对：{acc}/8'),
                      'fill': TEAL if acc == 8 else RED},
        }
        for i in range(8):
            ch[f'lnk-{i}'] = {'x1': ax.X(u[i, 0]), 'y1': ax.Y(u[i, 1]),
                              'x2': ax.X(v[i, 0]), 'y2': ax.Y(v[i, 1]), 'stroke': lnk_color}
            ch[f'u-{i}'] = {'cx': ax.X(u[i, 0]), 'cy': ax.Y(u[i, 1])}
            ch[f'v-{i}'] = {'cx': ax.X(v[i, 0]), 'cy': ax.Y(v[i, 1])}
        return ch

    # Step 1: Initial random towers (step 0)
    s1 = ax.show(1)
    s1.update({'ucirc': {'o': 1}, 'card': {'o': 1, 'stroke': YELLOW},
               'c-step': {'o': 1}, 'c-loss': {'o': 1, 'fill': YELLOW}, 'c-acc': {'o': 1},
               'lg-u': {'o': 1}, 'lt-u': {'o': 1}, 'lg-v': {'o': 1}, 'lt-v': {'o': 1}})
    for i in range(8):
        s1[f'lnk-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'u-{i}'] = {'o': 1}; s1[f'v-{i}'] = {'o': 1}
    sc.change(bi(f'Synthetic data: image points should meet their text points. At first, error (loss) is {snapshots[0]["loss"]:.2f} and only {snapshots[0]["acc"]} of 8 match.',
                 f'合成数据：图像点要找到各自的文本点。起初误差（损失）为 {snapshots[0]["loss"]:.2f}，8 对只配上 {snapshots[0]["acc"]} 对。'), s1)

    # Step 2: Update 60 -> pairs swing toward each other
    ch2 = move_to(60, YELLOW, YELLOW)
    sc.change(bi(f'Each training step pulls true pairs together and pushes others apart. After 60 steps, loss is {snapshots[60]["loss"]:.2f} and all {snapshots[60]["acc"]} match.',
                 f'每步训练把正确的一对拉近、把其他的推开。60 步后损失为 {snapshots[60]["loss"]:.2f}，{snapshots[60]["acc"]} 对全部配上。'), ch2)

    # Step 3: Update 200 -> all 8 pairs align
    ch3 = move_to(200, YELLOW, YELLOW)
    sc.change(bi(f'By step 200, all {snapshots[200]["acc"]} pairs sit close together around the circle and the loss is nearly zero.',
                 f'到第 200 步，{snapshots[200]["acc"]} 对点在圆周上各自靠在一起，损失接近零。'), ch3)

    # Step 4: Update 800 -> snapped tightly together, loss near 0
    ch4 = move_to(800, YELLOW, TEAL)
    sc.change(bi(f'By step 800, each image point sits on its text point and the loss is {snapshots[800]["loss"]:.4f}.',
                 f'到第 800 步时，每个图像点紧贴对应文本点，损失降到 {snapshots[800]["loss"]:.4f}。'), ch4)

    # Step 5: Takeaway
    sc.change(bi('In this synthetic example, two separate sides learn to give each matching pair nearly the same direction.',
                 '在这个合成例子里，两端各学各的参数，最后让每一对图文指向几乎相同的方向。'), {
        'card': {'stroke': TEAL},
        'c-step': {'fill': WHITE},
        'c-loss': {'fill': TEAL},
    })

    return sc


dims['shared-circle-alignment'] = scene_shared_circle_alignment().write(OUT, 'shared-circle-alignment')
print(json.dumps(dims))
