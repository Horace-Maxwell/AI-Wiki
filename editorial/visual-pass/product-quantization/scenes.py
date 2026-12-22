import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('product-quantization')
res = ns['demo']()
rows = res['rows']   # parts = 1, 2, 4, 8

OUT = R / 'public' / 'anim' / 'product-quantization'
dims = {}


def scene_block_tradeoff():
    sc = Scene(bi('More blocks: longer codes, better matches',
                  '分块越多：编码越长，找得越准'), h=308)

    # Top: 8-coordinate vector divided into m blocks
    vx, vy, vw, vh = 32, 34, 336, 26
    sc.text('v-hdr', 200, 22, bi('a vector of 8 numbers: 1 block', '8 维向量：1 块'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.rect('vec', vx, vy, vw, vh, fill='#172136', stroke=BLUE, sw=1.6, rx=5, o=0)
    # 7 internal divider lines (at 1/8..7/8) that toggle on as m increases
    slot_w = vw / 8
    for k in range(1, 8):
        dx = vx + k * slot_w
        sc.line(f'div-{k}', dx, vy + 2, dx, vy + vh - 2, color=YELLOW, sw=1.8, o=0)

    # Bottom: 3 bar groups (MSE, Recall@5 ADC & SDC, Code bytes)
    base_y = 210
    max_h = 112
    sc.line('base', 24, base_y, 376, base_y, color=GREY, sw=1.4, o=0)

    # Bar positions: mse (x=46), adc (x=148), sdc (x=204), bytes (x=304)
    bw = 46
    xs = {'mse': 46, 'adc': 148, 'sdc': 202, 'byt': 306}
    cols = {'mse': RED, 'adc': TEAL, 'sdc': BLUE, 'byt': PURPLE}
    for k in ('mse', 'adc', 'sdc', 'byt'):
        sc.rect(f'b-{k}', xs[k], base_y, bw, 0, fill=cols[k], rx=4, o=0)
        sc.text(f'v-{k}', xs[k] + bw / 2, base_y - 8, '', size=13, color=WHITE, weight=700, o=0)

    sc.text('l-mse', xs['mse'] + bw / 2, base_y + 18, bi('Error', '误差'), size=13, color=RED, o=0)
    sc.text('l-adc', xs['adc'] + bw / 2, base_y + 18, bi('raw', '原查询'), size=13, color=TEAL, o=0)
    sc.text('l-sdc', xs['sdc'] + bw / 2, base_y + 18, bi('coded', '编码查询'), size=13, color=BLUE, o=0)
    sc.text('l-byt', xs['byt'] + bw / 2, base_y + 18, bi('total bytes', '总字节'), size=13, color=PURPLE, o=0)

    sc.text('g-rec', (xs['adc'] + xs['sdc'] + bw) / 2, base_y + 36,
            bi('query raw or coded: true top 5 found', '两种查询找回真前五的比例'), size=13, color=GREY, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 256 + 19 + 5,
            bi('More blocks cut error and lift recall, using more bytes',
               '分块越细误差越小、召回越高，但编码字节也随之增加'),
            size=13, color=YELLOW, weight=700, o=0)

    mse_max = rows[0]['reconstruction_mse']
    byt_max = rows[-1]['code_bytes']

    def state_for(r, hl_key, final=False):
        m = r['parts']
        mse = r['reconstruction_mse']
        adc_r = r['adc_recall_at5']
        sdc_r = r['sdc_recall_at5']
        cb = r['code_bytes']
        ch = {
            'v-hdr': {'o': 1, 'text': bi(f'a vector of 8 numbers: {m} block{"s" if m > 1 else ""}',
                                         f'8 维向量：{m} 块'),
                      'fill': WHITE if final else YELLOW},
        }
        # Show dividers for m blocks
        active_divs = set(range(8 // m, 8, 8 // m)) if m > 1 else set()
        for k in range(1, 8):
            ch[f'div-{k}'] = {'o': 1 if k in active_divs else 0, 'stroke': TEAL if final else YELLOW}

        vals = [
            ('mse', mse / mse_max, f'{mse:.1f}', RED),
            ('adc', adc_r, f'{adc_r:.2f}', TEAL),
            ('sdc', sdc_r, f'{sdc_r:.2f}', BLUE),
            ('byt', cb / byt_max, f'{cb}', PURPLE),
        ]
        for k, frac, txt, col in vals:
            h = max(4, max_h * frac)
            c = YELLOW if (not final and k == hl_key) else col
            ch[f'b-{k}'] = {'o': 1, 'y': base_y - h, 'height': h, 'fill': c}
            ch[f'v-{k}'] = {'o': 1, 'y': base_y - h - 8, 'text': txt, 'fill': c if c == YELLOW else WHITE}
        return ch

    # Step 1: m = 1
    s1 = {'vec': {'o': 1}, 'base': {'o': 1}, 'l-mse': {'o': 1}, 'l-adc': {'o': 1},
          'l-sdc': {'o': 1}, 'l-byt': {'o': 1}, 'g-rec': {'o': 1}}
    s1.update(state_for(rows[0], 'mse'))
    sc.change(bi(f'128 synthetic vectors, each stored as one ID: {rows[0]["code_bytes"]} bytes for the whole set. Error is high ({rows[0]["reconstruction_mse"]:.1f}).',
                 f'128 个合成向量，每个只存 1 个编号：整批编码共 {rows[0]["code_bytes"]} 字节。误差很大（{rows[0]["reconstruction_mse"]:.1f}）。'), s1)

    # Step 2: m = 2
    s2 = state_for(rows[1], 'adc')
    sc.change(bi(f'With 2 blocks, error drops to {rows[1]["reconstruction_mse"]:.1f}. Keeping the query raw finds more true matches ({rows[1]["adc_recall_at5"]:.2f}) than coding it ({rows[1]["sdc_recall_at5"]:.2f}).',
                 f'分 2 块后误差降到 {rows[1]["reconstruction_mse"]:.1f}。查询保持原样，找回的真近邻比例（{rows[1]["adc_recall_at5"]:.2f}）高于把查询也编码（{rows[1]["sdc_recall_at5"]:.2f}）。'), s2)

    # Step 3: m = 4
    s3 = state_for(rows[2], 'mse')
    sc.change(bi(f'With 4 blocks, error is {rows[2]["reconstruction_mse"]:.1f} and raw-query recall {rows[2]["adc_recall_at5"]:.2f}. All the codes now take {rows[2]["code_bytes"]} bytes, twice as many.',
                 f'分 4 块时误差 {rows[2]["reconstruction_mse"]:.1f}，原查询找回 {rows[2]["adc_recall_at5"]:.2f}。整批编码现在占 {rows[2]["code_bytes"]} 字节，翻了一倍。'), s3)

    # Step 4: m = 8
    s4 = state_for(rows[3], 'byt')
    sc.change(bi(f'With 8 blocks, error is {rows[3]["reconstruction_mse"]:.1f} and recall {rows[3]["adc_recall_at5"]:.2f}, but the codes for the whole set take {rows[3]["code_bytes"]} bytes.',
                 f'分 8 块时误差 {rows[3]["reconstruction_mse"]:.1f}，找回 {rows[3]["adc_recall_at5"]:.2f}，但整批编码要占 {rows[3]["code_bytes"]} 字节。'), s4)

    # Step 5: Takeaway
    s5 = state_for(rows[3], None, final=True)
    s5.update({'tbar': {'o': 1}, 'ttxt': {'o': 1}})
    sc.change(bi('In this small run, more blocks mean less error and better recall but longer codes. A raw query never did worse than a coded one.',
                 '在这个小实验里，分块越多，误差越小、找得越准，但编码越长。原查询从未输给编码后的查询。'), s5)

    return sc


dims['block-tradeoff'] = scene_block_tradeoff().write(OUT, 'block-tradeoff')
print(json.dumps(dims))
