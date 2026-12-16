import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('adamw')
update = ns['update']
initial = ns['initial']

s0 = initial()
w0 = float(s0[0][0])
m0 = float(s0[1][0])

dec1 = update(s0, [0, 0], decoupled=True)
dec2 = update(dec1, [0, 0], decay=0, decoupled=True)
w_dec1, m_dec1 = float(dec1[0][0]), float(dec1[1][0])
w_dec2, m_dec2 = float(dec2[0][0]), float(dec2[1][0])

coup1 = update(s0, [0, 0], decoupled=False)
coup2 = update(coup1, [0, 0], decay=0, decoupled=False)
w_coup1, m_coup1 = float(coup1[0][0]), float(coup1[1][0])
w_coup2, m_coup2 = float(coup2[0][0]), float(coup2[1][0])

OUT = R / 'public' / 'anim' / 'adamw'


def scene_separate_shrinkage():
    sc = Scene(bi('Why AdamW keeps weight shrinkage separate',
                  '为什么 AdamW 把权重收缩与记忆分开'), h=252)

    x_lo, x_hi = 1.85, 2.00
    sx0, sw = 34.0, 224.0

    def wx(v):
        return sx0 + (v - x_lo) / (x_hi - x_lo) * sw

    # Weight number line at y = 202
    y_ax = 202
    sc.line('scale', sx0, y_ax, sx0 + sw, y_ax, stroke=GREY, width=1.5, o=0)
    ticks = [1.85, 1.90, 1.95, 2.00]
    for i, tv in enumerate(ticks):
        tx = wx(tv)
        sc.line(f'tk-{i}', tx, y_ax, tx, y_ax + 5, stroke=GREY, width=1.5, o=0)
        sc.text(f'tl-{i}', tx, y_ax + 20, f'{tv:.2f}', size=13, fill=GREY, o=0)
    sc.text('ax-lbl', sx0 + sw / 2, 240, bi('weight', '权重'), size=13, fill=GREY, o=0)

    # Top track: AdamW (separate)
    y_top = 68
    sc.text('lbl-dec', sx0, 34, bi('AdamW (separate)', 'AdamW（单独收缩）'),
            size=14, fill=TEAL, anchor='start', weight=700, o=0)
    sc.line('rail-dec', sx0, y_top, sx0 + sw, y_top, stroke=DIM, width=1.5, dash='3 3', o=0)
    sc.circle('ghost-dec0', wx(w0), y_top, 3.8, fill=DIM, o=0)
    sc.arrow('arr-dec1', wx(w0) - 8, y_top, wx(w_dec1) + 9, y_top, stroke=YELLOW, width=2, o=0)
    sc.circle('dot-dec', wx(w0), y_top, 6.5, fill=YELLOW, o=0)
    sc.text('val-dec', wx(w0), y_top - 16, f'{w0:.2f}', size=13, fill=YELLOW, weight=700, o=0)

    # Bottom track: Coupled penalty
    y_bot = 152
    sc.text('lbl-coup', sx0, 118, bi('Coupled penalty', '耦合惩罚'),
            size=14, fill=RED, anchor='start', weight=700, o=0)
    sc.line('rail-coup', sx0, y_bot, sx0 + sw, y_bot, stroke=DIM, width=1.5, dash='3 3', o=0)
    sc.circle('ghost-coup0', wx(w0), y_bot, 3.8, fill=DIM, o=0)
    sc.circle('ghost-coup1', wx(w_coup1), y_bot, 3.8, fill=DIM, o=0)
    sc.arrow('arr-coup1', wx(w0) - 8, y_bot, wx(w_coup1) + 9, y_bot, stroke=YELLOW, width=2, o=0)
    sc.arrow('arr-coup2', wx(w_coup1) - 8, y_bot, wx(w_coup2) + 9, y_bot, stroke=YELLOW, width=2, o=0)
    sc.circle('dot-coup', wx(w0), y_bot, 6.5, fill=YELLOW, o=0)
    sc.text('val-coup', wx(w0), y_bot - 16, f'{w0:.2f}', size=13, fill=YELLOW, weight=700, o=0)

    # Right column: Running memory meters
    mx, mw = 294.0, 86.0
    sc.text('mem-hdr', mx + mw / 2, 20, bi('push memory', '推力记忆'), size=13, fill=GREY, o=0)

    sc.rect('mem-bg-dec', mx, 58, mw, 16, fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.rect('mem-fill-dec', mx, 58, 0, 16, fill=TEAL, rx=4, o=0)
    sc.text('mem-val-dec', mx + mw / 2, 91, f'{m0:.1f}', size=13, fill=GREY, weight=700, o=0)

    sc.rect('mem-bg-coup', mx, 142, mw, 16, fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.rect('mem-fill-coup', mx, 142, 0, 16, fill=RED, rx=4, o=0)
    sc.text('mem-val-coup', mx + mw / 2, 175, f'{m0:.1f}', size=13, fill=GREY, weight=700, o=0)

    # Step 1: Start both at weight 2.00 and memory 0.0
    s1 = {
        'scale': {'o': 1}, 'ax-lbl': {'o': 1},
        'lbl-dec': {'o': 1}, 'rail-dec': {'o': 1}, 'dot-dec': {'o': 1, 'fill': YELLOW}, 'val-dec': {'o': 1, 'fill': YELLOW},
        'lbl-coup': {'o': 1}, 'rail-coup': {'o': 1}, 'dot-coup': {'o': 1, 'fill': YELLOW}, 'val-coup': {'o': 1, 'fill': YELLOW},
        'mem-hdr': {'o': 1},
        'mem-bg-dec': {'o': 1}, 'mem-fill-dec': {'o': 1}, 'mem-val-dec': {'o': 1},
        'mem-bg-coup': {'o': 1}, 'mem-fill-coup': {'o': 1}, 'mem-val-coup': {'o': 1},
    }
    for i in range(len(ticks)):
        s1[f'tk-{i}'] = {'o': 1}
        s1[f'tl-{i}'] = {'o': 1}
    sc.change(bi(f'Both start at weight {w0:.0f} with {m0:.0f} in memory (a running average of past pushes) and no push from data.',
                 f'两种方法都从权重 {w0:.0f} 出发，记忆（过去推力的平均值）为 {m0:.0f}，数据推力也为零。'), s1)

    # Step 2: AdamW step 1 -> shrinks directly to 1.96, memory stays 0.0
    sc.change(bi(f'AdamW shrinks the weight directly to {w_dec1:.2f}, so its memory of past pushes stays at {m_dec1:.1f}.',
                 f'AdamW 直接把权重收缩到 {w_dec1:.2f}，不改写记忆，记忆仍为 {m_dec1:.1f}。'), {
        'dot-coup': {'fill': BLUE}, 'val-coup': {'fill': BLUE},
        'ghost-dec0': {'o': 1}, 'arr-dec1': {'o': 1, 'stroke': YELLOW},
        'dot-dec': {'cx': wx(w_dec1), 'fill': YELLOW},
        'val-dec': {'x': wx(w_dec1), 'text': f'{w_dec1:.2f}', 'fill': YELLOW},
        'mem-val-dec': {'fill': YELLOW},
    })

    # Step 3: Coupled step 1 -> mixes penalty into gradient, weight 1.92, memory 0.2
    w_bar1 = mw * (m_coup1 / m_coup1)
    sc.change(bi(f'A coupled penalty mixes shrinkage into the push: weight drops to {w_coup1:.2f} and {m_coup1:.1f} enters memory.',
                 f'耦合惩罚把收缩混入推力：权重降到 {w_coup1:.2f}，记忆中也存入了 {m_coup1:.1f}。'), {
        'arr-dec1': {'stroke': TEAL}, 'dot-dec': {'fill': TEAL}, 'val-dec': {'fill': TEAL}, 'mem-val-dec': {'fill': TEAL},
        'ghost-coup0': {'o': 1}, 'arr-coup1': {'o': 1, 'stroke': YELLOW},
        'dot-coup': {'cx': wx(w_coup1), 'fill': YELLOW},
        'val-coup': {'x': wx(w_coup1), 'text': f'{w_coup1:.2f}', 'fill': YELLOW},
        'mem-fill-coup': {'width': w_bar1, 'fill': YELLOW},
        'mem-val-coup': {'text': f'{m_coup1:.1f}', 'fill': YELLOW},
    })

    # Step 4: Turn shrinkage OFF -> AdamW stays at 1.96, Coupled drifts to 1.88
    w_bar2 = mw * (m_coup2 / m_coup1)
    sc.change(bi(f'Now turn shrinkage off. AdamW stays at {w_dec2:.2f}, while leftover memory pushes the coupled weight to about {w_coup2:.2f}.',
                 f'现在关掉收缩。AdamW 停在 {w_dec2:.2f}，残留记忆却把耦合权重继续推到约 {w_coup2:.2f}。'), {
        'arr-coup1': {'stroke': DIM}, 'ghost-coup1': {'o': 1},
        'val-dec': {'text': f'{w_dec2:.2f} ✓'},
        'arr-coup2': {'o': 1, 'stroke': YELLOW},
        'dot-coup': {'cx': wx(w_coup2), 'fill': YELLOW},
        'val-coup': {'x': wx(w_coup2), 'text': f'{w_coup2:.2f} ×', 'fill': YELLOW},
        'mem-fill-coup': {'width': w_bar2, 'fill': YELLOW},
        'mem-val-coup': {'text': f'{m_coup2:.1f}', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Keeping weight shrinkage separate from the running memory stops old penalties from moving future steps.',
                 '把权重收缩与推力记忆分开，过去的惩罚就不会继续推动后续更新。'), {
        'arr-coup2': {'stroke': RED},
        'dot-coup': {'fill': RED},
        'val-coup': {'fill': RED},
        'mem-fill-coup': {'fill': RED},
        'mem-val-coup': {'fill': RED},
    })

    return sc


dims = {'separate-shrinkage': scene_separate_shrinkage().write(OUT, 'separate-shrinkage')}
print(json.dumps(dims))
