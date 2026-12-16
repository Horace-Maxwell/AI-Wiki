import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ai-cost-models')
mem_gb = round(ns['MEM'] / 1e9)
w_gb = round(ns['w_bytes'] / 1e9)
ctx_toks = 1024
kv_seq_gb = ctx_toks * ns['kv_token'] / 1e9
max_b = int((ns['MEM'] - ns['w_bytes']) // (ctx_toks * ns['kv_token']))
batches = [1, 8, 32, max_b]
costs = [round(ns['PRICE_X'] / (ns['tokens_per_second'](b, ctx_toks) * 3600) * 1e6, 2) for b in batches]

OUT = R / 'public' / 'anim' / 'ai-cost-models'
dims = {}


def scene_batching_and_kv_memory():
    sc = Scene(bi('Batching cuts cost until memory fills',
                  '批处理降低成本，直到内存装满'), h=258)

    mx, my, mw, mh = 24, 42, 352, 22
    w_px = mw * (w_gb / mem_gb)
    kv_pxs = [mw * (b * kv_seq_gb / mem_gb) for b in batches]

    sc.text('mem-l', mx, 32,
            bi(f'Weights {w_gb} / {mem_gb} GB', f'权重 {w_gb} / {mem_gb} GB'),
            size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.text('mem-r', mx + mw, 32,
            bi(f'KV cache: batch {batches[0]}', f'KV 缓存：批 {batches[0]}'),
            size=13, fill=PURPLE, anchor='end', weight=700, o=0)
    sc.rect('mem-bg', mx, my, mw, mh, fill='#152036', stroke=GREY, sw=1.4, rx=4, o=0)
    sc.rect('mem-w', mx, my, w_px, mh, fill=BLUE, rx=3, o=0)
    sc.rect('mem-kv', mx + w_px, my, kv_pxs[0], mh, fill=PURPLE, rx=3, o=0)

    yb = 214
    cscale = 11.2
    cxs = [60, 152, 244, 336]
    bw = 44

    sc.text('cost-hdr', 200, 90,
            bi('USD per 1M tokens (made-up price)', '每百万词元成本（美元，虚构单价）'),
            size=13, fill=GREY, weight=700, o=0)
    sc.line('base', 24, yb, 376, yb, stroke=GREY, width=1.4, o=0)

    for i, (cx, b, c) in enumerate(zip(cxs, batches, costs)):
        sc.rect(f'cbar-{i}', cx - bw / 2, yb, bw, 0, fill=TEAL, rx=3, o=0)
        sc.text(f'cval-{i}', cx, yb - c * cscale - 9, f'{c:.2f}',
                size=13, fill=WHITE, weight=700, o=0)
        sc.text(f'clbl-{i}', cx, yb + 22, bi(f'Batch {b}', f'批 {b}'),
                size=13, fill=GREY, o=0)

    # Step 1: Batch 1 -> 26 GB weights + tiny KV cache, $9.32 per 1M tokens
    h0 = costs[0] * cscale
    sc.change(bi(f'In this made-up example, one request at a time costs {costs[0]:.2f} dollars per million tokens. Purple is its memory notes (KV cache).',
                 f'在这个虚构例子里，一次只服务一个请求，每百万词元要 {costs[0]:.2f} 美元。紫色是它的记忆笔记（KV 缓存）。'), {
        'mem-l': {'o': 1},
        'mem-r': {'o': 1, 'fill': YELLOW},
        'mem-bg': {'o': 1},
        'mem-w': {'o': 1},
        'mem-kv': {'o': 1, 'fill': YELLOW},
        'cost-hdr': {'o': 1},
        'base': {'o': 1},
        'cbar-0': {'o': 1, 'y': yb - h0, 'height': h0, 'fill': YELLOW},
        'cval-0': {'o': 1, 'fill': YELLOW},
        'clbl-0': {'o': 1},
    })

    # Step 2: Batch 8 -> shared weight read cuts cost from 9.32 to 1.29
    h1 = costs[1] * cscale
    sc.change(bi(f'Serving {batches[1]} requests together shares one pass over the model, so cost falls from {costs[0]:.2f} to {costs[1]:.2f} dollars.',
                 f'同时服务 {batches[1]} 个请求，可以共用一次读取模型，成本从 {costs[0]:.2f} 降到 {costs[1]:.2f} 美元。'), {
        'mem-r': {'text': bi(f'KV cache: batch {batches[1]}', f'KV 缓存：批 {batches[1]}'), 'fill': YELLOW},
        'mem-kv': {'width': kv_pxs[1], 'fill': YELLOW},
        'cbar-0': {'fill': RED},
        'cval-0': {'fill': WHITE},
        'cbar-1': {'o': 1, 'y': yb - h1, 'height': h1, 'fill': YELLOW},
        'cval-1': {'o': 1, 'fill': YELLOW},
        'clbl-1': {'o': 1},
    })

    # Step 3: Batch 32 -> KV cache fills half spare memory, cost drops to 0.50
    h2 = costs[2] * cscale
    sc.change(bi(f'With {batches[2]} requests, the purple notes fill half the spare memory and the cost falls to {costs[2]:.2f} dollars.',
                 f'同时服务 {batches[2]} 个请求，紫色笔记占去一半剩余内存，成本降到 {costs[2]:.2f} 美元。'), {
        'mem-r': {'text': bi(f'KV cache: batch {batches[2]}', f'KV 缓存：批 {batches[2]}'), 'fill': YELLOW},
        'mem-kv': {'width': kv_pxs[2], 'fill': YELLOW},
        'cbar-1': {'fill': BLUE},
        'cval-1': {'fill': WHITE},
        'cbar-2': {'o': 1, 'y': yb - h2, 'height': h2, 'fill': YELLOW},
        'cval-2': {'o': 1, 'fill': YELLOW},
        'clbl-2': {'o': 1},
    })

    # Step 4: Batch 64 -> KV cache hits 80 GB wall, cost reaches 0.43
    h3 = costs[3] * cscale
    sc.change(bi(f'With {batches[3]} requests the memory is full, so no more fit. The cost is {costs[3]:.2f} dollars.',
                 f'同时服务 {batches[3]} 个请求时内存已满，再多就装不下了。成本是 {costs[3]:.2f} 美元。'), {
        'mem-r': {'text': bi(f'KV cache: {batches[3]} (full)', f'KV 缓存：批 {batches[3]}（满）'), 'fill': YELLOW},
        'mem-kv': {'width': kv_pxs[3], 'fill': YELLOW},
        'cbar-2': {'fill': BLUE},
        'cval-2': {'fill': WHITE},
        'cbar-3': {'o': 1, 'y': yb - h3, 'height': h3, 'fill': YELLOW},
        'cval-3': {'o': 1, 'fill': YELLOW},
        'clbl-3': {'o': 1},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small run, serving more requests together cuts the cost, until the memory for their notes runs out.',
                 '在这个小例子里，同时服务的请求越多成本越低，直到存放笔记的内存用完。'), {
        'mem-r': {'fill': PURPLE},
        'mem-kv': {'fill': PURPLE},
        'cbar-3': {'fill': TEAL},
        'cval-3': {'fill': TEAL},
    })

    return sc


dims['batching-and-kv-memory'] = scene_batching_and_kv_memory().write(OUT, 'batching-and-kv-memory')
print(json.dumps(dims))
