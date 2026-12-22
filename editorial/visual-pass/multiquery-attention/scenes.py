import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('multiquery-attention')
q, k, v = ns['example']()
out, p = ns['attention'](q, k, v)

w0 = p[0, -1]
w1 = p[1, -1]
max_gap = float(np.max(np.abs(w0 - w1)))  # gap between the drawn bars
shared_kv = int(k.size + v.size)
expanded_kv = int(4 * shared_kv)
top0 = int(np.argmax(w0))
top1 = int(np.argmax(w1))

OUT = R / 'public' / 'anim' / 'multiquery-attention'


def scene_shared_kv_distinct_weights():
    sc = Scene(bi('Shared keys, yet heads weigh them differently',
                  '共用一套键，各头的权重仍不同'), h=304)

    # Top shared-KV bank card
    sc.rect('kv-box', 18, 14, 364, 38, fill='#172136', stroke=PURPLE, sw=1.4, rx=7, o=0)
    sc.text('kv-txt', 200, 38,
            bi(f'1 shared KV set ({shared_kv} numbers vs {expanded_kv} if copied)',
               f'1 套共享 KV（存 {shared_kv} 个数，复制 4 份要 {expanded_kv} 个）'),
            size=13, fill=PURPLE, weight=700, o=0)

    # Legend / header row above bars
    sc.text('leg0', 110, 74, bi('Head 0', '头 0'), size=13, fill=BLUE, weight=700, o=0)
    sc.text('leg1', 210, 74, bi('Head 1', '头 1'), size=13, fill=TEAL, weight=700, o=0)
    sc.text('gap-t', 320, 74, bi(f'max gap {max_gap:.2f}', f'最大差 {max_gap:.2f}'),
            size=13, fill=RED, weight=700, o=0)

    # Bar chart baseline and 5 key positions
    BASE_Y = 204
    MAX_H = 112
    sc.line('base', 34, BASE_Y, 366, BASE_Y, stroke=GREY, sw=1.4, o=0)

    xs = [68, 134, 200, 266, 332]
    for i, cx in enumerate(xs):
        sc.text(f'pos-{i}', cx, BASE_Y + 18, bi(f'Key {i}', f'键 {i}'), size=13, fill=GREY, o=0)
        # Head 0 bar (left) starts at height 0
        sc.rect(f'b0-{i}', cx - 22, BASE_Y, 20, 0, fill=BLUE, rx=3, o=0)
        # Head 1 bar (right) starts at height of w0[i] so it visibly shifts to w1[i]
        h0 = MAX_H * float(w0[i])
        sc.rect(f'b1-{i}', cx + 2, BASE_Y - h0, 20, h0, fill=TEAL, rx=3, o=0)

    # Peak value labels (placed cleanly above the tallest bar of each head)
    sc.text('pk0', xs[top0] - 20, BASE_Y - MAX_H * float(w0[top0]) - 8,
            f'{w0[top0]:.2f}', size=13, fill=BLUE, weight=700, o=0)
    sc.text('pk1', xs[top1] + 20, BASE_Y - MAX_H * float(w1[top1]) - 8,
            f'{w1[top1]:.2f}', size=13, fill=TEAL, weight=700, o=0)

    # Takeaway bar
    sc.rect('take-box', 18, 246, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 269,
            bi('Same keys, different queries → different weights',
               '键相同但查询不同，算出的注意力权重依然不同'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Shared KV set & 5 key slots
    s1 = {'kv-box': {'o': 1, 'stroke': YELLOW}, 'kv-txt': {'o': 1, 'fill': YELLOW}, 'base': {'o': 1}}
    for i in range(5):
        s1[f'pos-{i}'] = {'o': 1}
    sc.change(
        bi(f'Made-up random example: 4 heads look things up in 1 shared set of keys and values (KV): {shared_kv} numbers, not {expanded_kv}.',
           f'随机虚构例子：4 个头到同一套键和值（KV）里查信息，只需存 {shared_kv} 个数，而不是 {expanded_kv} 个。'),
        s1,
    )

    # Step 2: Head 0 queries the 5 shared keys -> bars grow to w0
    s2 = {'kv-box': {'stroke': PURPLE}, 'kv-txt': {'fill': PURPLE}, 'leg0': {'o': 1, 'fill': YELLOW}, 'pk0': {'o': 1, 'fill': YELLOW}}
    for i in range(5):
        h0 = MAX_H * float(w0[i])
        s2[f'b0-{i}'] = {'o': 1, 'y': BASE_Y - h0, 'height': h0, 'fill': YELLOW}
    sc.change(
        bi(f'Head 0 scores the 5 shared keys with its own query, putting its top weight ({w0[top0]:.2f}) on Key {top0}.',
           f'头 0 用自己的查询给 5 个共享键打分，把最高权重（{w0[top0]:.2f}）放在键 {top0} 上。'),
        s2,
    )

    # Step 3: Head 1 queries the SAME 5 keys -> b1 bars morph from w0 to w1
    s3 = {'leg0': {'fill': BLUE}, 'pk0': {'fill': BLUE}, 'leg1': {'o': 1, 'fill': YELLOW}, 'pk1': {'o': 1, 'fill': YELLOW}}
    for i in range(5):
        h1 = MAX_H * float(w1[i])
        s3[f'b0-{i}'] = {'fill': BLUE}
        s3[f'b1-{i}'] = {'o': 1, 'y': BASE_Y - h1, 'height': h1, 'fill': YELLOW}
    sc.change(
        bi(f'Head 1 reads the exact same keys with a different query; its weights shift, peaking at {w1[top1]:.2f} on Key {top1}.',
           f'头 1 用不同查询读同一套键，权重随即变化，最高值 {w1[top1]:.2f} 落在键 {top1}。'),
        s3,
    )

    # Step 4: Compare both heads -> max gap across all positions is 0.42
    s4 = {'leg1': {'fill': TEAL}, 'pk1': {'fill': TEAL}, 'gap-t': {'o': 1, 'fill': YELLOW}}
    for i in range(5):
        s4[f'b1-{i}'] = {'fill': TEAL}
    sc.change(
        bi(f'Compare each pair of bars: on the same key, the two heads differ by as much as {max_gap:.2f}, though the keys are identical.',
           f'逐对比较柱子：键完全相同，两个头在同一个键上的权重最多仍相差 {max_gap:.2f}。'),
        s4,
    )

    # Step 5: Takeaway
    sc.change(
        bi(f'In this small run, sharing 1 KV set cuts cache from {expanded_kv} to {shared_kv} numbers while letting heads focus differently.',
           f'在这个小例子里，共用 1 套 KV 把缓存从 {expanded_kv} 减到 {shared_kv}，各头仍能关注不同位置。'),
        {
            'gap-t': {'fill': RED},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'shared-kv-distinct-weights': scene_shared_kv_distinct_weights().write(OUT, 'shared-kv-distinct-weights')}
print(json.dumps(dims))
