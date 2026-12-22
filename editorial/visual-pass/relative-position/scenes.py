import json, sys
sys.path.insert(0, '/Users/horacedong/Desktop/Github/AI-Wiki-interactive/scripts')
from animkit import *
import numpy as np

R = Path(__file__).resolve().parents[3]
ns = article_ns('relative-position')
d = ns['demo']()
offs = d['clipped_offsets']    # [1, 2, 8, 50]
logits = d['clipped_logits']   # logits for offsets 1, 2, 8, 50 at K=2

OUT = R / 'public' / 'anim' / 'relative-position'
dims = {}


def scene_clipped_offsets():
    sc = Scene(bi('Why all far positions look the same',
                  '为什么远处的位置看起来都一样'), h=298)

    # Top: Query (at 0) and Key (at 1, 2, 8, 50)
    sc.text('hdr', 200, 24, bi('Table slots: distances −2 to +2', '表格槽位：距离 −2 到 +2'),
            size=13, color=GREY, weight=700, o=0)

    sc.rect('qbox', 30, 44, 110, 42, fill='#172136', stroke=BLUE, sw=1.4, rx=7, o=0)
    sc.text('qt', 85, 70, bi('Query at 0', 'Query 在 0'), size=13, color=BLUE, weight=700, o=0)

    sc.rect('kbox', 260, 44, 110, 42, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('kt', 315, 70, bi('Key at 1', 'Key 在 1'), size=13, color=YELLOW, weight=700, o=0)

    sc.arrow('arr', 144, 65, 254, 65, color=YELLOW, sw=2.0, o=0)
    sc.text('off-t', 200, 56, bi('distance +1', '距离 +1'), size=13, color=YELLOW, weight=700, o=0)

    # Middle: 5-slot relative table [-2, -1, 0, +1, +2]
    slots = ['−2', '−1', '0', '+1', '+2']
    sw, sh = 62, 42
    sx0 = 26
    sy = 122
    for i, sl in enumerate(slots):
        x = sx0 + i * 71
        sc.rect(f'sl-{i}', x, sy, sw, sh, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
        sc.text(f'st-{i}', x + sw / 2, sy + 26, sl, size=14, color=WHITE, weight=700, o=0)

    # Moving pointer cursor above the active table slot
    sc.rect('cur', sx0 + 3 * 71 - 3, sy - 3, sw + 6, sh + 6,
            fill='none', stroke=YELLOW, sw=2.4, rx=8, o=0)

    # Resulting relative-key logit readout below table
    sc.rect('lbox', 86, 184, 228, 36, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    sc.text('ltxt', 200, 207, bi(f'Position score: {logits[0]:.3f}', f'位置分：{logits[0]:.3f}'),
            size=14, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 16, 244, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 244 + 19 + 5,
            bi('Distances 2, 8 and 50 all use slot +2',
               '距离 2、8、50 都用 +2 这一格'),
            size=13, color=YELLOW, weight=700, o=0)

    def frame(idx, slot_i, final=False):
        off = offs[idx]
        lg = logits[idx]
        col = TEAL if final else YELLOW
        ch = {
            'kt': {'o': 1, 'text': bi(f'Key at {off}', f'Key 在 {off}'), 'fill': col},
            'kbox': {'o': 1, 'stroke': col},
            'off-t': {'o': 1, 'text': bi(f'distance +{off}', f'距离 +{off}'), 'fill': col},
            'arr': {'o': 1, 'stroke': col},
            'cur': {'o': 1, 'x': sx0 + slot_i * 71 - 3, 'stroke': col},
            'ltxt': {'o': 1, 'text': bi(f'Position score: {lg:.3f}', f'位置分：{lg:.3f}'), 'fill': col},
            'lbox': {'o': 1, 'stroke': col},
        }
        for i in range(5):
            ch[f'sl-{i}'] = {'o': 1, 'stroke': col if i == slot_i else DIM}
            ch[f'st-{i}'] = {'o': 1, 'fill': col if i == slot_i else WHITE}
        return ch

    # Step 1: offset +1 -> slot 3 (+1)
    s1 = {'hdr': {'o': 1}, 'qbox': {'o': 1}, 'qt': {'o': 1}}
    s1.update(frame(0, 3))
    sc.change(bi(f'Made-up table: a query at position 0 looks at a key one step ahead. Slot +1 gives a position score of {logits[0]:.3f}.',
                 f'虚构表格：位置 0 的 query 去看前面一步的 key，用 +1 这一格，位置分是 {logits[0]:.3f}。'), s1)

    # Step 2: offset +2 -> slot 4 (+2)
    sc.change(bi(f'Two steps ahead uses the last slot, +2. The position score changes to {logits[1]:.3f}.',
                 f'前面两步用最末一格 +2，位置分变为 {logits[1]:.3f}。'),
              frame(1, 4))

    # Step 3: offset +8 -> clipped to slot 4 (+2), same logit!
    sc.change(bi(f'Eight steps ahead is cut back to +2 (called clipping), so it gets the same slot and the same score.',
                 f'前面八步被压回 +2（叫作截断），用同一格，分数也相同。'),
              frame(2, 4))

    # Step 4: offset +50 -> still slot 4 (+2), same logit!
    sc.change(bi(f'Even 50 steps ahead lands in slot +2: {logits[3]:.3f} again, because these keys have the same content.',
                 f'前面 50 步还是落在 +2：又是 {logits[3]:.3f}，因为这些 key 的内容相同。'),
              frame(3, 4))

    # Step 5: Takeaway
    s5 = frame(3, 4, final=True)
    s5.update({'tbar': {'o': 1}, 'ttxt': {'o': 1}})
    sc.change(bi('So a small table can serve longer inputs, but it cannot tell apart distances past the last slot.',
                 '小表因此能应付更长的输入，但最末一格之外的远近它分不出来。'), s5)

    return sc


dims['clipped-offsets'] = scene_clipped_offsets().write(OUT, 'clipped-offsets')
print(json.dumps(dims))
