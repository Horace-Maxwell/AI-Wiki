import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('gpu-kernels')
M_sz = int(ns['M'])
A_mat = ns['A']
B_mat = ns['B']
naive_loads = int(ns['naive_loads'])
tiled_matmul = ns['tiled_matmul']

_, l8 = tiled_matmul(A_mat, B_mat, 8)
_, l16 = tiled_matmul(A_mat, B_mat, 16)
_, l32 = tiled_matmul(A_mat, B_mat, 32)
l8, l16, l32 = int(l8), int(l16), int(l32)

th8, th16, th32 = 8 * 8, 16 * 16, 32 * 32
sm32 = 2 * 32 * 32 * 4

OUT = R / 'public' / 'anim' / 'gpu-kernels'
dims = {}


def scene_shared_memory_tiling():
    sc = Scene(bi('Shared-memory tiles cut slow reads',
                  '核函数分块：借片上共享内存少读慢显存'), h=296)

    # Left: 64x64 matrices A, B, shared tile, and output C
    ms = 48.0
    sc.text('la', 40, 34, 'A', size=13, fill=GREY, weight=700, o=0)
    sc.text('lb', 104, 34, 'B', size=13, fill=GREY, weight=700, o=0)
    sc.rect('ma', 16, 42, ms, ms, fill='#131c30', stroke=BLUE, sw=1.3, rx=3, o=0)
    sc.rect('mb', 80, 42, ms, ms, fill='#131c30', stroke=BLUE, sw=1.3, rx=3, o=0)

    sc.text('ls', 40, 122, bi('shared', '共享内存'), size=13, fill=GREY, weight=700, o=0)
    sc.text('lc', 104, 122, 'C', size=13, fill=GREY, weight=700, o=0)
    sc.rect('ms', 16, 130, ms, ms, fill='#131c30', stroke=DIM, sw=1.2, dash='3 2', rx=3, o=0)
    sc.rect('mc', 80, 130, ms, ms, fill='#131c30', stroke=TEAL, sw=1.3, rx=3, o=0)

    # Morphing active tiles inside A, B, shared, and C (start as 1x64 row/col for naive)
    sc.rect('ta', 16, 42, ms, 3, fill=YELLOW, stroke=YELLOW, sw=0.8, o=0)
    sc.rect('tb', 80, 42, 3, ms, fill=YELLOW, stroke=YELLOW, sw=0.8, o=0)
    sc.rect('ts', 18, 132, 6, 6, fill=TEAL, stroke=TEAL, sw=0.8, o=0)
    sc.rect('tc', 80, 130, 3, 3, fill=YELLOW, stroke=YELLOW, sw=0.8, o=0)

    # Right: global load count bars
    sc.text('rh', 268, 22, bi('global memory loads', '全局显存读取次数'),
            size=13, fill=GREY, weight=700, o=0)

    bar_rows = [
        (bi('naive', '不分块'), naive_loads, RED, f'{naive_loads}'),
        (bi('tile 8', '块 8'), l8, BLUE, f'{l8}'),
        (bi('tile 16', '块 16'), l16, TEAL, f'{l16}'),
        (bi('tile 32', '块 32'), l32, TEAL, f'{l32} ✓'),
    ]
    bx0 = 208.0
    bmax = 100.0
    for r, (rlab, val, col, vtxt) in enumerate(bar_rows):
        yr = 44.0 + r * 42.0
        sc.text(f'rn-{r}', 174, yr + 14, rlab, size=13, fill=GREY, weight=700, o=0)
        bw = max(val / naive_loads * bmax, 3.2)
        sc.rect(f'br-{r}', bx0, yr, bw, 18, fill=col, stroke=col, sw=0.8, rx=2, o=0)
        sc.text(f'rv-{r}', 352, yr + 14, vtxt, size=13, fill=col, weight=700, o=0)

    sc.text('blk-lbl', 200, 228,
            bi('1 thread / output → 0 shared reuse', '每线程各自读整行整列 → 零共享复用'),
            size=13, fill=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 22,
            bi('Load a tile to shared memory and reuse it',
               '把数据块读进片上共享内存复用，少读慢显存'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Naive kernel (1 thread per output, 524288 global loads)
    sc.change(bi(f'In this teaching model, without shared tiles, each thread of a {M_sz}×{M_sz} multiply fetches its own row and column from slow memory: {naive_loads} loads.',
                 f'在这个教学模型里，不分块时，{M_sz}×{M_sz} 乘法的每个线程各自从慢显存读整行整列，共读 {naive_loads} 次。'),
              {'la': {'o': 1}, 'lb': {'o': 1}, 'ls': {'o': 1}, 'lc': {'o': 1},
               'ma': {'o': 1}, 'mb': {'o': 1}, 'ms': {'o': 1}, 'mc': {'o': 1},
               'ta': {'o': 1}, 'tb': {'o': 1}, 'tc': {'o': 1},
               'rh': {'o': 1},
               'rn-0': {'o': 1, 'fill': YELLOW},
               'br-0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'rv-0': {'o': 1, 'fill': YELLOW},
               'blk-lbl': {'o': 1, 'fill': YELLOW}})

    # Step 2: 8x8 tile (64 threads, 65,536 loads)
    w8 = ms * 8 / M_sz
    sc.change(bi(f'Grouping {th8} threads into an 8×8 block loads small tiles into fast shared memory for reuse, cutting slow loads to {l8}.',
                 f'把 {th8} 个线程编成 8×8 线程块，将数据块载入片上共享内存复用，慢显存读取骤降至 {l8} 次。'),
              {'rn-0': {'fill': GREY}, 'br-0': {'fill': RED, 'stroke': RED}, 'rv-0': {'fill': RED},
               'ms': {'stroke': TEAL},
               'ta': {'width': w8, 'height': w8},
               'tb': {'width': w8, 'height': w8},
               'ts': {'o': 1, 'x': 16, 'y': 130, 'width': w8, 'height': w8, 'fill': YELLOW, 'stroke': YELLOW},
               'tc': {'width': w8, 'height': w8},
               'rn-1': {'o': 1, 'fill': YELLOW},
               'br-1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'rv-1': {'o': 1, 'fill': YELLOW},
               'blk-lbl': {'text': bi(f'8×8 tile: {th8} threads, 8× reuse',
                                      f'8×8 分块: {th8} 线程协作，片上复用 8 次'), 'fill': YELLOW}})

    # Step 3: 16x16 tile (256 threads, 32,768 loads)
    w16 = ms * 16 / M_sz
    sc.change(bi(f'Widening to a 16-wide tile ({th16} threads) reuses every fetched value 16 times on chip, halving global reads again to {l16}.',
                 f'扩大到边长 16 的分块（{th16} 线程）让每个元素在片上复用 16 次，全局读取再减半至 {l16} 次。'),
              {'rn-1': {'fill': GREY}, 'br-1': {'fill': BLUE, 'stroke': BLUE}, 'rv-1': {'fill': BLUE},
               'ta': {'width': w16, 'height': w16},
               'tb': {'width': w16, 'height': w16},
               'ts': {'width': w16, 'height': w16, 'fill': YELLOW, 'stroke': YELLOW},
               'tc': {'width': w16, 'height': w16},
               'rn-2': {'o': 1, 'fill': YELLOW},
               'br-2': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'rv-2': {'o': 1, 'fill': YELLOW},
               'blk-lbl': {'text': bi(f'16-wide tile: {th16} threads, 16× reuse',
                                      f'16 边长分块: {th16} 线程协作，片上复用 16 次'), 'fill': YELLOW}})

    # Step 4: 32x32 tile (1024 threads = max block cap, 16,384 loads, 8192 B smem)
    w32 = ms * 32 / M_sz
    sc.change(bi(f'A 32-wide tile cuts reads to {l32} ({sm32} shared bytes) and uses {th32} threads—the hardware maximum for a single thread block.',
                 f'边长 32 的分块把读取压到 {l32} 次（占 {sm32} 字节共享内存），刚好用满单块 {th32} 线程上限。'),
              {'rn-2': {'fill': GREY}, 'br-2': {'fill': TEAL, 'stroke': TEAL}, 'rv-2': {'fill': TEAL},
               'ta': {'width': w32, 'height': w32},
               'tb': {'width': w32, 'height': w32},
               'ts': {'width': w32, 'height': w32, 'fill': YELLOW, 'stroke': YELLOW},
               'tc': {'width': w32, 'height': w32},
               'rn-3': {'o': 1, 'fill': YELLOW},
               'br-3': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'rv-3': {'o': 1, 'fill': YELLOW},
               'blk-lbl': {'text': bi(f'32-wide tile: {th32} threads (block cap) ✓',
                                      f'32 边长分块: {th32} 线程 (触达单块上限) ✓'), 'fill': YELLOW}})

    # Step 5: Takeaway
    sc.change(bi('In this teaching model, loading reusable tiles into shared memory cut slow reads by a factor of 32, up to the block limit.',
                 '在这个教学模型里，把可复用的数据块载入共享内存，在线程块上限内将慢速读取减少到三十二分之一。'),
              {'rn-3': {'fill': GREY}, 'br-3': {'fill': TEAL, 'stroke': TEAL}, 'rv-3': {'fill': TEAL},
               'ta': {'fill': BLUE, 'stroke': BLUE},
               'tb': {'fill': BLUE, 'stroke': BLUE},
               'ts': {'fill': TEAL, 'stroke': TEAL},
               'tc': {'fill': TEAL, 'stroke': TEAL},
               'blk-lbl': {'fill': TEAL},
               'bar': {'o': 1}, 'bt': {'o': 1}})

    return sc


dims['shared-memory-tiling'] = scene_shared_memory_tiling().write(OUT, 'shared-memory-tiling')
print(json.dumps(dims))
