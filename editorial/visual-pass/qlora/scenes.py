import json, sys
sys.path.insert(0, '/Users/horacedong/Desktop/Github/AI-Wiki-interactive/scripts')
from animkit import *
import numpy as np

R = Path(__file__).resolve().parents[3]
ns = article_ns('qlora')
NF4 = ns['NF4']
encode = ns['encode']
decode = ns['decode']

rng = np.random.default_rng(19)
w = rng.normal(size=(6, 6))
state = encode(w, block=8)
base = decode(state)

# First 4 weights of block 0
s0 = float(state['scales'][0])
raw4 = w.ravel()[:4]
norm4 = raw4 / s0
codes4 = [int(np.argmin(np.abs(v - NF4))) for v in norm4]
snapped4 = [float(NF4[c]) for c in codes4]
deq4 = base.ravel()[:4]
byte0 = int(state['packed'][0])
byte1 = int(state['packed'][1])
rmse = float(np.sqrt(np.mean((w - base) ** 2)))

OUT = R / 'public' / 'anim' / 'qlora'
dims = {}


def scene_nf4_pack_decode():
    sc = Scene(bi('Store weights as 4-bit codes, then rebuild',
                  '把权重存成 4 位编号，用时再还原'), h=298)

    # Number line [-1, 1] showing the 16 non-uniform NF4 ticks
    lx, rx, ny = 30, 370, 74
    def X(v):
        return lx + (v + 1.0) / 2.0 * (rx - lx)

    sc.text('nl-hdr', 200, 22, bi('NF4: 16 allowed values, unevenly spaced', 'NF4 的 16 个可选值（间距不均）'),
            size=13, color=GREY, weight=700, o=0)
    sc.line('axis', lx, ny, rx, ny, color=GREY, sw=1.6, o=0)
    for k, tick in enumerate(NF4):
        sc.line(f'tk-{k}', X(tick), ny - 7, X(tick), ny + 7, color=DIM, sw=1.4, o=0)
    sc.text('ax-m1', lx, ny + 22, '−1', size=13, color=GREY, o=0)
    sc.text('ax-0', X(0.0), ny + 22, '0', size=13, color=GREY, o=0)
    sc.text('ax-p1', rx, ny + 22, '1', size=13, color=GREY, o=0)

    # Four moving dots on the number line (start at norm4, snap to snapped4)
    for i in range(4):
        sc.circle(f'dot-{i}', X(norm4[i]), ny, 5.2, fill=BLUE, o=0)

    # Middle row: 4 four-bit code boxes that pair into 2 packed bytes
    bx_s = [42, 122, 214, 294]
    bw, bh = 66, 36
    by = 128
    for i in range(4):
        sc.rect(f'cb-{i}', bx_s[i], by, bw, bh, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
        sc.text(f'ct-{i}', bx_s[i] + bw / 2, by + 23, f'{codes4[i]}', size=14, color=WHITE, weight=700, o=0)

    # Two packed byte boxes below (y=186)
    sc.rect('pk-0', 54, 184, 122, 34, fill='#172136', stroke=PURPLE, sw=1.5, rx=6, o=0)
    sc.text('pt-0', 115, 206, bi(f'byte 0 = {byte0}', f'字节 0 = {byte0}'), size=13, color=PURPLE, weight=700, o=0)
    sc.rect('pk-1', 226, 184, 122, 34, fill='#172136', stroke=PURPLE, sw=1.5, rx=6, o=0)
    sc.text('pt-1', 287, 206, bi(f'byte 1 = {byte1}', f'字节 1 = {byte1}'), size=13, color=PURPLE, weight=700, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 246 + 19 + 5,
            bi('Small codes to store, rebuilt to calculate',
               '存小编号，计算时再还原'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show 16 NF4 ticks and 4 normalized weights from block 0
    s1 = {'nl-hdr': {'o': 1}, 'axis': {'o': 1}, 'ax-m1': {'o': 1}, 'ax-0': {'o': 1}, 'ax-p1': {'o': 1}}
    for k in range(16):
        s1[f'tk-{k}'] = {'o': 1}
    for i in range(4):
        s1[f'dot-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Divide four weights by {s0:.2f}, the largest size in their block, so each falls between −1 and 1. The ticks are 16 allowed values.',
                 f'把四个权重除以本块最大绝对值 {s0:.2f}，使它们落在 −1 到 1 之间。刻度是 16 个可选值。'), s1)

    # Step 2: Snap dots to nearest NF4 ticks & reveal 4-bit code indices
    s2 = {}
    for i in range(4):
        s2[f'dot-{i}'] = {'cx': X(snapped4[i]), 'fill': YELLOW}
        s2[f'cb-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'ct-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Each weight moves to its nearest tick and is stored as that tick’s number, from 0 to 15. That needs only 4 bits.',
                 '每个权重挪到最近的刻度上，只存刻度的编号（0 到 15），这样只要 4 位。'), s2)

    # Step 3: Pack pairs of 4-bit codes into 2 bytes
    s3 = {
        'pk-0': {'o': 1, 'stroke': YELLOW}, 'pt-0': {'o': 1, 'fill': YELLOW},
        'pk-1': {'o': 1, 'stroke': YELLOW}, 'pt-1': {'o': 1, 'fill': YELLOW},
    }
    for i in range(4):
        s3[f'dot-{i}'] = {'fill': BLUE}
        s3[f'cb-{i}'] = {'stroke': BLUE}
        s3[f'ct-{i}'] = {'fill': WHITE}
    sc.change(bi(f'Two 4-bit numbers fit in one byte (first + 16 × second). These four weights become bytes {byte0} and {byte1}.',
                 f'两个 4 位编号装进一个字节（前者 + 16×后者）。这四个权重变成字节 {byte0} 和 {byte1}。'), s3)

    # Step 4: Dequantize back to float64 for forward math
    s4 = {
        'pk-0': {'stroke': PURPLE}, 'pt-0': {'fill': PURPLE},
        'pk-1': {'stroke': PURPLE}, 'pt-1': {'fill': PURPLE},
    }
    for i in range(4):
        s4[f'cb-{i}'] = {'stroke': YELLOW}
        s4[f'ct-{i}'] = {'text': f'{deq4[i]:.2f}', 'fill': YELLOW}
        s4[f'dot-{i}'] = {'fill': TEAL}
    sc.change(bi(f'To calculate, look up each tick and multiply by {s0:.2f} again. Values come back close, not exact: typical error {rmse:.3f}.',
                 f'计算时查出刻度值，再乘回 {s0:.2f}。还原的数只是接近原值，典型误差 {rmse:.3f}。'), s4)

    # Step 5: Takeaway
    s5 = {'tbar': {'o': 1}, 'ttxt': {'o': 1}}
    for i in range(4):
        s5[f'cb-{i}'] = {'stroke': TEAL}
        s5[f'ct-{i}'] = {'fill': TEAL}
    sc.change(bi('So here the stored codes are small, a few block sizes are kept too, and longer numbers are rebuilt when the model calculates.',
                 '所以在这里：存下来的编号很小，另外还要记几个块的最大值；计算时再还原成更精细的数。'), s5)

    return sc


dims['nf4-pack-decode'] = scene_nf4_pack_decode().write(OUT, 'nf4-pack-decode')
print(json.dumps(dims))
