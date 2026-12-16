import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('vectorization')
points = ns['points']
centres = ns['centres']
result = ns['result']

n_pts = int(points.shape[0])
n_ref = int(centres.shape[0])
block_rows = 2
labels = [int(x) for x in result['labels'].tolist()]
n_blocks = int(result['blocks'])
blk_bytes = int(result['distance_buffer_bytes'])
full_bytes = int(result['full_distance_buffer_bytes'])

tie_sq_1 = int(round(float(((points[4] - centres[1]) ** 2).sum())))
tie_sq_2 = int(round(float(((points[4] - centres[2]) ** 2).sum())))
assert tie_sq_1 == tie_sq_2

OUT = R / 'public' / 'anim' / 'vectorization'
dims = {}


def scene_reusable_block_buffers():
    sc = Scene(bi('Why small batches save workspace memory',
                  '为什么分小批处理更省临时空间'), h=286)

    def y_row(i):
        return 44 + i * 32

    def x_col(j):
        return 138 + j * 46

    sc.text('hdr-in', 52, 20, bi(f'{n_pts} readings', f'{n_pts} 条读数'),
            size=13, fill=GREY, weight=600, o=0)
    sc.text('hdr-ref', x_col(1), 20,
            bi('references: 0, 1, 2', '参考点：0、1、2'),
            size=13, fill=GREY, weight=600, o=0)

    for i in range(n_pts):
        yr = y_row(i)
        sc.rect(f'in-{i}', 24, yr - 11, 56, 22, rx=5,
                fill='#17243d', stroke=BLUE, sw=1.5, o=0)
        sc.circle(f'ind-{i}', 52, yr, 4.5, fill=BLUE, o=0)
        for j in range(n_ref):
            sc.rect(f'c-{i}-{j}', x_col(j) - 18, yr - 11, 36, 22, rx=4,
                    fill='#151f33', stroke=DIM, sw=1.2, o=0)

    # Full 5-row workspace outline vs reusable 2-row sliding buffer
    sc.rect('buf-full', 112, 29, 148, 158, rx=7,
            fill='none', stroke=RED, sw=1.6, dash='5 4', o=0)
    sc.rect('buf-blk', 110, 29, 152, 62, rx=7,
            fill='none', stroke=YELLOW, sw=2.3, o=0)

    for i, chosen in enumerate(labels):
        sc.circle(f'win-{i}', x_col(chosen), y_row(i), 5.5, fill=TEAL, o=0)

    sc.text('tag-blk', 270, 64,
            bi(f'pass 1: {blk_bytes} bytes', f'第 1 批：{blk_bytes} 字节'),
            size=13, fill=YELLOW, anchor='start', weight=700, o=0)

    # Bottom proportional memory comparison bars (named distance buffers)
    full_w = 150
    blk_w = round(full_w * blk_bytes / full_bytes, 2)
    sc.rect('bar-full', 24, 232, full_w, 15, rx=4, fill=RED, o=0)
    sc.text('lbl-full', 24 + full_w + 8, 244,
            bi(f'all {n_pts} rows: {full_bytes} bytes ✗',
               f'整块 {n_pts} 行：{full_bytes} 字节 ✗'),
            size=13, fill=RED, anchor='start', weight=600, o=0)

    sc.rect('bar-blk', 24, 258, blk_w, 15, rx=4, fill=TEAL, o=0)
    sc.text('lbl-blk', 24 + blk_w + 8, 270,
            bi(f'{block_rows}-row block: {blk_bytes} bytes ✓',
               f'{block_rows} 行分块：{blk_bytes} 字节 ✓'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)

    # Step 1: 5 input readings and 3 reference columns
    s1 = {'hdr-in': {'o': 1}, 'hdr-ref': {'o': 1}}
    for i in range(n_pts):
        s1[f'in-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'ind-{i}'] = {'o': 1, 'fill': YELLOW}
        for j in range(n_ref):
            s1[f'c-{i}-{j}'] = {'o': 1}
    sc.change(bi(f'Each of the {n_pts} sensor readings (yellow) must find the closest of {n_ref} reference points.',
                 f'左侧 {n_pts} 条传感器读数（黄色），都要找出 {n_ref} 个参考点中最近的一个。'), s1)

    # Step 2: All-at-once 360-byte distance buffer
    s2 = {
        'buf-full': {'o': 1, 'stroke': YELLOW},
        'bar-full': {'o': 1, 'fill': YELLOW},
        'lbl-full': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_pts):
        s2[f'in-{i}'] = {'stroke': BLUE}
        s2[f'ind-{i}'] = {'fill': BLUE}
    sc.change(bi(f'Comparing all {n_pts} rows at once needs {full_bytes} bytes in the two temporary distance buffers.',
                 f'一次比较全部 {n_pts} 行，两个临时距离缓冲区共需 {full_bytes} 字节。'), s2)

    # Step 3: 2-row buffer (144 bytes) on first pair -> matches 0, 0
    s3 = {
        'buf-full': {'stroke': RED, 'o': 0.55},
        'bar-full': {'fill': RED},
        'lbl-full': {'fill': RED},
        'buf-blk': {'o': 1, 'stroke': YELLOW},
        'tag-blk': {'o': 1, 'fill': YELLOW},
        'bar-blk': {'o': 1, 'fill': YELLOW},
        'lbl-blk': {'o': 1, 'fill': YELLOW},
        f'c-0-{labels[0]}': {'stroke': YELLOW, 'sw': 1.8},
        f'c-1-{labels[1]}': {'stroke': YELLOW, 'sw': 1.8},
        'win-0': {'o': 1, 'fill': YELLOW},
        'win-1': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'A {block_rows}-row buffer uses {blk_bytes} bytes and matches the first pair to reference {labels[0]}.',
                 f'改用 {block_rows} 行缓冲区只需 {blk_bytes} 字节，算出前两条都匹配参考点 {labels[0]}。'), s3)

    # Step 4: Slide the same 144-byte buffer to rows 2-3 -> matches 1, 2
    s4 = {
        'bar-blk': {'fill': TEAL},
        'lbl-blk': {'fill': TEAL},
        f'c-0-{labels[0]}': {'stroke': TEAL},
        f'c-1-{labels[1]}': {'stroke': TEAL},
        'win-0': {'fill': TEAL},
        'win-1': {'fill': TEAL},
        'buf-blk': {'y': 93, 'stroke': YELLOW},
        'tag-blk': {'y': 128, 'fill': YELLOW,
                    'text': bi(f'pass 2: {blk_bytes} bytes', f'第 2 批：{blk_bytes} 字节')},
        f'c-2-{labels[2]}': {'stroke': YELLOW, 'sw': 1.8},
        f'c-3-{labels[3]}': {'stroke': YELLOW, 'sw': 1.8},
        'win-2': {'o': 1, 'fill': YELLOW},
        'win-3': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Slide and reuse the same {blk_bytes}-byte buffer on the next pair to get matches {labels[2]} and {labels[3]}.',
                 f'把同一块 {blk_bytes} 字节缓冲区滑到下一对读数，得到匹配结果 {labels[2]} 和 {labels[3]}。'), s4)

    # Step 5: Slide to last row (row 4) -> tie at 16, reference 1 wins
    s5 = {
        f'c-2-{labels[2]}': {'stroke': TEAL},
        f'c-3-{labels[3]}': {'stroke': TEAL},
        'win-2': {'fill': TEAL},
        'win-3': {'fill': TEAL},
        'buf-blk': {'y': 157, 'stroke': YELLOW},
        'tag-blk': {'y': 188, 'fill': YELLOW,
                    'text': bi(f'pass 3: {blk_bytes} bytes', f'第 3 批：{blk_bytes} 字节')},
        f'c-4-{labels[4]}': {'stroke': YELLOW, 'sw': 1.8},
        'win-4': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Reuse it a third time for the last row; tied at squared distance {tie_sq_1}, reference {labels[4]} wins.',
                 f'第三次复用它处理最后一行；平方距离同为 {tie_sq_1} 时，编号更小的 {labels[4]} 胜出。'), s5)

    # Step 6: Takeaway
    s6 = {
        f'c-4-{labels[4]}': {'stroke': TEAL},
        'win-4': {'fill': TEAL},
        'buf-blk': {'stroke': TEAL},
        'tag-blk': {'fill': TEAL,
                    'text': bi(f'reused {n_blocks} times ✓', f'复用 {n_blocks} 次 ✓')},
    }
    sc.change(bi(f'Reusing a small buffer across {n_blocks} passes gives the same matches in {blk_bytes} bytes instead of {full_bytes} here.',
                 f'分 {n_blocks} 批复用小缓冲区，结果相同，本例的距离缓冲区从 {full_bytes} 字节降到 {blk_bytes} 字节。'), s6)

    return sc


dims['reusable-block-buffers'] = scene_reusable_block_buffers().write(OUT, 'reusable-block-buffers')
print(json.dumps(dims))
