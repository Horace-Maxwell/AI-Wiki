import json, sys
from pathlib import Path

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
OUT = R / 'public' / 'anim' / 'wgan'
ns = article_ns('wgan')
h = ns['train_linear']()
t0, t10, t20 = h[0][1], h[10][1], h[20][1]
assert t0 == 2 and abs(t10 - 1.5253) < 1e-3 and abs(t20 - 1.0253) < 1e-3 and h[10][2] == -1
X = lambda v: round(70 + 130 * float(v), 2)


def scene():
    sc = Scene(bi('How far is the fake from the real?', '假数据离真数据有多远？'), h=300)
    sc.line('ax', 30, 190, 370, 190, stroke=GREY, width=1.5)
    for t in (0, 1, 2):
        sc.text(f'tk{t}', X(t), 210, str(t), size=13, fill=GREY)
    sc.rect('real', X(0) - 16, 130, 32, 59, fill=TEAL, rx=4)
    sc.text('real-l', X(0), 232, bi('real data', '真数据'), size=13, fill=TEAL)
    sc.rect('fake', X(t0) - 16, 130, 32, 59, fill=BLUE, rx=4)
    sc.text('fake-l', X(t0), 232, bi('model’s fake', '模型造的假数据'), size=13, fill=BLUE)
    sc.text('yn', 200, 30, bi('Do the piles overlap?  No', '两堆重叠吗？　不重叠'), size=15, weight=700, o=0)
    sc.arrow('move', X(t0) - 22, 112, X(0) + 22, 112, color=YELLOW, o=0)
    sc.text('dist', 200, 100, bi(f'distance to move: {t0:g}', f'要搬的距离：{t0:g}'), size=15, weight=700, o=0)
    sc.line('score', X(0) - 20, 48, X(2) + 20, 72, stroke=PURPLE, width=3, o=0)
    sc.text('score-l', 200, 46, bi('critic’s score: higher near real', '评分员打分：离真数据越近越高'), size=13, fill=PURPLE, o=0)
    sc.text('end', 200, 276, bi('“How far” tells the model which way to go.', '知道“差多远”，才知道往哪改。'),
            size=13, fill=YELLOW, weight=700, o=0)

    sc.change(bi('A one-line toy: all real data sits at 0, and all the model’s fake data sits at 2.',
                 '一条线上的玩具例子：真数据全在 0 处，模型造的假数据全在 2 处。'),
              {'real': {'fill': YELLOW}, 'fake': {'fill': YELLOW}})
    sc.change(bi('Just asking “do they overlap?” gives “no” at 2 and still “no” closer in. It gives no direction.',
                 '只问“重叠吗”：在 2 处答不重叠，靠近些还是不重叠，看不出方向。'),
              {'real': {'fill': TEAL}, 'fake': {'fill': BLUE}, 'yn': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('A WGAN asks how much must be moved, and how far. Here: the whole pile, over a distance of 2.',
                 'WGAN 问的是：要搬多少、搬多远？这里是整堆搬过 2 的距离。'),
              {'yn': {'o': 0}, 'move': {'o': 1}, 'dist': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('A helper network, the critic, learns to score places so that real and fake get different scores.',
                 '一个叫“评分员”的辅助网络学着给位置打分，让真假两边得分不同。'),
              {'dist': {'fill': WHITE}, 'move': {'o': 0}, 'score': {'o': 1, 'stroke': YELLOW}, 'score-l': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'The model shifts its pile toward higher scores. After 20 rounds the distance is {t20:.2f}.',
                 f'模型把自己的那堆往高分处挪。练 20 轮后，距离缩到 {t20:.2f}。'),
              {'score': {'stroke': PURPLE}, 'score-l': {'fill': PURPLE}, 'fake': {'x': X(t20) - 16, 'fill': YELLOW},
               'fake-l': {'x': X(t20)}, 'dist': {'text': bi(f'distance to move: {t20:.2f}', f'要搬的距离：{t20:.2f}'), 'fill': YELLOW}})
    sc.change(bi('A measure that shrinks as the fake gets closer can guide learning. That is the idea behind WGAN.',
                 '假数据越靠近、数值就越小，这样的量能指引学习。这就是 WGAN 的思路。'),
              {'fake': {'fill': BLUE}, 'dist': {'fill': WHITE}, 'end': {'o': 1}})
    return sc


print(json.dumps({'move-the-pile': scene().write(OUT, 'move-the-pile')}))
