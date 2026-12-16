import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('moco')
normalize = ns['normalize']
step_fn = ns['step']
w0, v0, queue0, xq, xk = ns['initial']()

q_init, _ = normalize(xq @ w0)
w1, v1, queue1, loss1, pos1 = step_fn(w0, v0, queue0, xq, xk)
lag1 = float(np.linalg.norm(w1 - v1))

w2, v2, queue2, loss2, pos2 = step_fn(w1, v1, queue1, xq, xk)
lag2 = float(np.linalg.norm(w2 - v2))

q_shift1 = float(np.linalg.norm(w1 - w0))
k_shift1 = float(np.linalg.norm(v1 - v0))
q_shift2 = float(np.linalg.norm(w2 - w0))
k_shift2 = float(np.linalg.norm(v2 - v0))

OUT = R / 'public' / 'anim' / 'moco'


def fmt_vec(vec, mark=''):
    s = f'({vec[0] + 0.0:.2f}, {vec[1] + 0.0:.2f})'
    return f'{s} {mark}'.strip()


def fmt_int_vec(vec, mark=''):
    s = f'({int(round(vec[0]))}, {int(round(vec[1]))})'
    return f'{s} {mark}'.strip()


def scene_sliding_queue():
    sc = Scene(bi('A sliding queue with a slow key encoder',
                  '滑动队列与慢速更新的键编码器'), h=262)

    cx, cy, rad = 102, 124, 60
    qx, qw, qh = 210, 170, 28
    qcx = qx + qw / 2
    ys = [48, 82, 116, 150]

    def px(vec):
        return cx + rad * float(vec[0])

    def py(vec):
        return cy - rad * float(vec[1])

    # All rects first so no rect is ever drawn over text
    for idx in range(4):
        sc.rect(f'b0-{idx}', qx, ys[idx], qw, qh, fill='#172136', stroke=DIM, sw=1.4, rx=6, o=0)
    for idx in range(2):
        sc.rect(f'b1-{idx}', qx, ys[2 + idx] + 24, qw, qh, fill='#172136', stroke=TEAL, sw=1.5, rx=6, o=0)
    for idx in range(2):
        sc.rect(f'b2-{idx}', qx, ys[2 + idx] + 24, qw, qh, fill='#172136', stroke=TEAL, sw=1.5, rx=6, o=0)

    # Unit circle & faint axes
    sc.circle('ring', cx, cy, rad, fill='none', stroke=DIM, sw=1.6, o=0)
    sc.line('ax-h', cx - rad, cy, cx + rad, cy, stroke=DIM, width=1, o=0)
    sc.line('ax-v', cx, cy - rad, cx, cy + rad, stroke=DIM, width=1, o=0)

    # Query spokes & batch key dots on unit circle
    for idx in range(2):
        sc.line(f'qsp-{idx}', cx, cy, px(q_init[idx]), py(q_init[idx]), stroke=BLUE, width=2, dash='3 3', o=0)
    for idx in range(4):
        sc.circle(f'd0-{idx}', px(queue0[idx]), py(queue0[idx]), 4.8, fill=BLUE, o=0)
    for idx in range(2):
        sc.circle(f'd1-{idx}', px(pos1[idx]), py(pos1[idx]), 5.2, fill=TEAL, o=0)
    for idx in range(2):
        sc.circle(f'd2-{idx}', px(pos2[idx]), py(pos2[idx]), 5.2, fill=TEAL, o=0)

    # Encoder movement track at bottom
    tx0, scale = 86, 4800.0
    sc.line('trk', tx0, 212, 314, 212, stroke=DIM, width=2, o=0)
    sc.circle('enc-q', tx0, 212, 5.5, fill=BLUE, o=0)
    sc.circle('enc-k', tx0, 212, 5.5, fill=PURPLE, o=0)

    # Headers & queue slot texts
    sc.text('c-hdr', cx, 32, bi('Unit circle', '单位圆'), size=14, fill=GREY, weight=600, o=0)
    sc.text('q-hdr', qcx, 32, bi('Queue (oldest top)', '队列（上旧下新）'), size=14, fill=GREY, weight=600, o=0)

    for idx in range(4):
        sc.text(f't0-{idx}', qcx, ys[idx] + 19, fmt_int_vec(queue0[idx]), size=13, fill=WHITE, weight=600, o=0)
    for idx in range(2):
        sc.text(f't1-{idx}', qcx, ys[2 + idx] + 24 + 19, fmt_vec(pos1[idx], '✓'), size=13, fill=TEAL, weight=600, o=0)
    for idx in range(2):
        sc.text(f't2-{idx}', qcx, ys[2 + idx] + 24 + 19, fmt_vec(pos2[idx], '✓'), size=13, fill=TEAL, weight=600, o=0)

    sc.text('status', 200, 244,
            bi(f'loss {loss1:.3f}', f'损失 {loss1:.3f}'),
            size=14, fill=WHITE, weight=600, o=0)

    n_q = len(queue0)
    n_b = len(xq)

    # Step 1: Start with the 4 old queued keys
    s1 = {
        'ring': {'o': 1}, 'ax-h': {'o': 1}, 'ax-v': {'o': 1},
        'c-hdr': {'o': 1}, 'q-hdr': {'o': 1, 'fill': YELLOW},
    }
    for idx in range(4):
        s1[f'b0-{idx}'] = {'o': 1, 'stroke': YELLOW}
        s1[f't0-{idx}'] = {'o': 1, 'fill': YELLOW}
        s1[f'd0-{idx}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Start with a queue (first in, first out) holding {n_q} old key vectors on the unit circle.',
                 f'先看一个队列（先进先出）：里面存着单位圆上的 {n_q} 个旧键向量。'), s1)

    # Step 2: Score current batch against positive keys and the 4 old queued keys
    s2 = {'q-hdr': {'fill': GREY}, 'status': {'o': 1, 'fill': YELLOW}}
    for idx in range(4):
        s2[f'b0-{idx}'] = {'stroke': DIM}
        s2[f't0-{idx}'] = {'fill': WHITE}
        s2[f'd0-{idx}'] = {'fill': BLUE}
    for idx in range(2):
        s2[f'qsp-{idx}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'd1-{idx}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Score the batch of {n_b} queries against their own positive keys and the {n_q} old keys first, giving loss {loss1:.3f}.',
                 f'先把本批 {n_b} 个查询与各自正键及 {n_q} 个旧键对比，算得损失 {loss1:.3f}。'), s2)

    # Step 3: Query encoder steps by gradient; key encoder moves 1/10 as far (lag 0.009)
    s3 = {
        'qsp-0': {'stroke': BLUE}, 'qsp-1': {'stroke': BLUE},
        'd1-0': {'fill': TEAL}, 'd1-1': {'fill': TEAL},
        'trk': {'o': 1},
        'enc-q': {'o': 1, 'cx': tx0 + scale * q_shift1, 'fill': BLUE},
        'enc-k': {'o': 1, 'cx': tx0 + scale * k_shift1, 'fill': YELLOW},
        'status': {
            'fill': YELLOW,
            'text': bi(f'loss {loss1:.3f} · encoder lag {lag1:.3f}',
                       f'损失 {loss1:.3f} · 编码器差距 {lag1:.3f}')
        },
    }
    sc.change(bi(f'Only the query encoder takes the gradient step; the key encoder moves one-tenth as far, trailing by {lag1:.3f}.',
                 f'只有查询编码器按梯度更新；键编码器只跟进十分之一，差距为 {lag1:.3f}。'), s3)

    # Step 4: Slide the queue (FIFO) — oldest 2 drop out, next 2 move up, 2 new keys enter at bottom
    s4 = {
        'enc-k': {'fill': PURPLE},
        'status': {'fill': WHITE},
        'b0-0': {'y': ys[0] - 20, 'o': 0}, 't0-0': {'y': ys[0] - 1, 'o': 0}, 'd0-0': {'o': 0},
        'b0-1': {'y': ys[1] - 20, 'o': 0}, 't0-1': {'y': ys[1] - 1, 'o': 0}, 'd0-1': {'o': 0},
        'b0-2': {'y': ys[0]}, 't0-2': {'y': ys[0] + 19},
        'b0-3': {'y': ys[1]}, 't0-3': {'y': ys[1] + 19},
        'b1-0': {'y': ys[2], 'o': 1, 'stroke': YELLOW}, 't1-0': {'y': ys[2] + 19, 'o': 1, 'fill': YELLOW},
        'b1-1': {'y': ys[3], 'o': 1, 'stroke': YELLOW}, 't1-1': {'y': ys[3] + 19, 'o': 1, 'fill': YELLOW},
        'd1-0': {'fill': YELLOW}, 'd1-1': {'fill': YELLOW},
    }
    sc.change(bi(f'Now slide the queue: drop the {n_b} oldest keys at the top and place the {n_b} newly computed keys at the bottom.',
                 f'随后滑动队列：丢掉顶部的 {n_b} 个最旧键，把刚算好的 {n_b} 个新键排到底部。'), s4)

    # Step 5: Second step replaces remaining 2 original keys; loss 0.762, lag 0.016
    s5 = {
        'qsp-0': {'o': 0}, 'qsp-1': {'o': 0},
        'b0-2': {'y': ys[0] - 20, 'o': 0}, 't0-2': {'y': ys[0] - 1, 'o': 0}, 'd0-2': {'o': 0},
        'b0-3': {'y': ys[1] - 20, 'o': 0}, 't0-3': {'y': ys[1] - 1, 'o': 0}, 'd0-3': {'o': 0},
        'b1-0': {'y': ys[0], 'stroke': DIM}, 't1-0': {'y': ys[0] + 19, 'fill': WHITE, 'text': fmt_vec(pos1[0])},
        'b1-1': {'y': ys[1], 'stroke': DIM}, 't1-1': {'y': ys[1] + 19, 'fill': WHITE, 'text': fmt_vec(pos1[1])},
        'd1-0': {'fill': BLUE}, 'd1-1': {'fill': BLUE},
        'b2-0': {'y': ys[2], 'o': 1, 'stroke': YELLOW}, 't2-0': {'y': ys[2] + 19, 'o': 1, 'fill': YELLOW},
        'b2-1': {'y': ys[3], 'o': 1, 'stroke': YELLOW}, 't2-1': {'y': ys[3] + 19, 'o': 1, 'fill': YELLOW},
        'd2-0': {'o': 1, 'fill': YELLOW}, 'd2-1': {'o': 1, 'fill': YELLOW},
        'enc-q': {'cx': tx0 + scale * q_shift2},
        'enc-k': {'cx': tx0 + scale * k_shift2, 'fill': YELLOW},
        'status': {
            'fill': YELLOW,
            'text': bi(f'loss {loss2:.3f} · encoder lag {lag2:.3f}',
                       f'损失 {loss2:.3f} · 编码器差距 {lag2:.3f}')
        },
    }
    sc.change(bi(f'One step later, {n_b} newer keys replace the rest; loss becomes {loss2:.3f} on the updated queue, and lag is {lag2:.3f}.',
                 f'再走一步，又有 {n_b} 个新键入队；面对新队列损失变为 {loss2:.3f}，编码器差距为 {lag2:.3f}。'), s5)

    # Step 6: Takeaway
    s6 = {
        'b2-0': {'stroke': TEAL}, 't2-0': {'fill': TEAL},
        'b2-1': {'stroke': TEAL}, 't2-1': {'fill': TEAL},
        'd2-0': {'fill': TEAL}, 'd2-1': {'fill': TEAL},
        'enc-k': {'fill': PURPLE},
        'status': {'fill': WHITE},
    }
    sc.change(bi('A sliding queue reuses past keys cheaply, while a slow key encoder keeps old and new keys compatible.',
                 '滑动队列能低成本复用历史键，慢速键编码器则让新旧键保持可比。'), s6)

    return sc


dims = {'sliding-queue-momentum': scene_sliding_queue().write(OUT, 'sliding-queue-momentum')}
print(json.dumps(dims))
