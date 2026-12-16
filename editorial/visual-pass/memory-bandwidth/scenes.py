import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('memory-bandwidth')
PEAK = float(ns['PEAK_FP16_TC'])
BW = float(ns['BW'])
attainable = ns['attainable']
ops = ns['ops']

peak_tf = PEAK / 1e12
bw_gbs = BW / 1e9
ridge = PEAK / BW

i_add = ops['add two vectors'][0] / ops['add two vectors'][1]
p_add = attainable(i_add, PEAK) / 1e12

i_mv = ops['matrix-vector 4096'][0] / ops['matrix-vector 4096'][1]
p_mv = attainable(i_mv, PEAK) / 1e12

i_512 = ops['matmul 512^3'][0] / ops['matmul 512^3'][1]
p_512 = attainable(i_512, PEAK) / 1e12

i_4k = ops['matmul 4096^3'][0] / ops['matmul 4096^3'][1]
p_4k = attainable(i_4k, PEAK) / 1e12

b_val = int(ns['b'])
flops_attn = float(ns['flops_attn'])
std_vals = float(ns['std'])
flash_vals = float(ns['flash'])
i_std = flops_attn / (std_vals * b_val)
p_std = attainable(i_std, PEAK) / 1e12
i_fl = flops_attn / (flash_vals * b_val)
p_fl = attainable(i_fl, PEAK) / 1e12
mb_fl = flash_vals * b_val / 1e6
attn_ratio = std_vals / flash_vals

psi_13b = float(ns['psi'])
psi_b = int(psi_13b / 1e9)
tok_cap = BW / (b_val * psi_13b)

OUT = R / 'public' / 'anim' / 'memory-bandwidth'
dims = {}


def scene_roofline_and_intensity():
    sc = Scene(bi('The roofline: waiting on memory vs math',
                  '屋顶线：芯片在等数据还是在全力算'), h=296)

    ax = Axes(sc, 'ax', x=48, y=26, w=186, h=168,
              xlim=(-1.0, 3.4), ylim=(-0.8, 2.7),
              xticks=[], yticks=[],
              xlabel=bi('FLOPs per byte moved', '算术强度 (FLOP / 字节)'),
              ylabel=bi('TFLOP/s', '可达算力 TFLOP/s'))

    for exp, lab in ((-1, '0.1'), (0, '1'), (1, '10'), (2, '100'), (3, '1k')):
        sc.text(f'xt-{exp}', ax.X(exp), 26 + 168 + 17, lab, size=13, fill=GREY, o=0)
    for val, lab in ((1, '1'), (10, '10'), (100, '100'), (312, '312')):
        sc.text(f'yt-{lab}', 42, ax.Y(math.log10(val)) + 4, lab, size=13, fill=GREY, anchor='end', o=0)

    lx_r = math.log10(ridge)
    ly_r = math.log10(peak_tf)
    sc.line('rg-ln', ax.X(lx_r), 26, ax.X(lx_r), 26 + 168, stroke=DIM, width=1.3, dash='4 3', o=0)

    # Slanted bandwidth bound & flat compute roof
    lx_lo = -1.0
    ly_lo = math.log10(attainable(10 ** lx_lo, PEAK) / 1e12)
    sc.line('rf-bw', ax.X(lx_lo), ax.Y(ly_lo), ax.X(lx_r), ax.Y(ly_r), stroke=BLUE, width=2.4, o=0)
    sc.line('rf-cp', ax.X(lx_r), ax.Y(ly_r), ax.X(3.35), ax.Y(ly_r), stroke=PURPLE, width=2.4, o=0)

    def pt(eid, iv, pv, col):
        sc.circle(eid, ax.X(math.log10(iv)), ax.Y(math.log10(pv)), 4.5, fill=col, stroke=BG, sw=1.2, o=0)

    pt('pt-add', i_add, p_add, RED)
    pt('pt-mv', i_mv, p_mv, RED)
    pt('pt-std', i_std, p_std, BLUE)
    pt('pt-fl', i_fl, p_fl, TEAL)
    pt('pt-512', i_512, p_512, BLUE)
    pt('pt-4k', i_4k, p_4k, PURPLE)

    # Arrow sliding attention up the bandwidth slope
    sc.arrow('ar-fl',
             ax.X(math.log10(i_std)) + 4, ax.Y(math.log10(p_std)) - 4,
             ax.X(math.log10(i_fl)) - 4, ax.Y(math.log10(p_fl)) + 4,
             stroke=TEAL, width=2.0, o=0)

    rx = 320
    sc.text('rh', rx, 36, bi(f'ridge: {ridge:.1f} F/B', f'脊点: {ridge:.1f} F/B'),
            size=13, fill=GREY, weight=700, o=0)
    sc.text('r-add', rx, 64, bi(f'add: {p_add:.2f} TF/s', f'向量加: {p_add:.2f} TF/s'),
            size=13, fill=RED, weight=700, o=0)
    sc.text('r-dec', rx, 92, bi(f'decode: {tok_cap:.0f} tok/s', f'单流解码: {tok_cap:.0f} 词元/秒'),
            size=13, fill=RED, weight=700, o=0)
    sc.text('r-std', rx, 122, bi(f'std attn: {i_std:.1f} F/B', f'标准注意力: {i_std:.1f} F/B'),
            size=13, fill=BLUE, weight=700, o=0)
    sc.text('r-fl', rx, 152, bi(f'tiled: {i_fl:.1f} F/B ✓', f'分块注意: {i_fl:.1f} F/B ✓'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('r-4k', rx, 182, bi(f'4k mm: {p_4k:.0f} TF/s ✓', f'4k 乘: {p_4k:.0f} TF/s ✓'),
            size=13, fill=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 22,
            bi('Below the ridge, cut bytes moved—not FLOPs',
               '在脊点左侧受限于带宽，提速靠少搬字节'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Roofline & 200.6 ridge point
    s1 = ax.show()
    s1.update({f'xt-{e}': {'o': 1} for e in (-1, 0, 1, 2, 3)})
    s1.update({f'yt-{l}': {'o': 1} for l in ('1', '10', '100', '312')})
    s1.update({
        'rg-ln': {'o': 1},
        'rf-bw': {'o': 1, 'stroke': YELLOW},
        'rf-cp': {'o': 1, 'stroke': YELLOW},
        'rh': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'This chip can do {peak_tf:.0f} trillion calculations a second but gets {bw_gbs:.0f} GB/s of data. To stay busy it needs {ridge:.1f} calculations per byte.',
                 f'这块芯片每秒能算 {peak_tf:.0f} 万亿次，但数据只有 {bw_gbs:.0f} GB/s 送来。要不闲着，每取 1 字节要做约 {ridge:.1f} 次运算。'), s1)

    # Step 2: Low-intensity memory-bound ops (vector add & batch-1 decode)
    sc.change(bi(f'Adding two lists does few calculations per byte: only {p_add:.2f} TFLOP/s. Answering one person tops out near {tok_cap:.0f} tokens (word pieces) a second.',
                 f'两列数相加每字节算得很少，只达 {p_add:.2f} TFLOP/s。一次只回答一个人，每秒最多约 {tok_cap:.0f} 个词元（词的小块）。'),
              {'rf-bw': {'stroke': BLUE}, 'rf-cp': {'stroke': PURPLE}, 'rh': {'fill': GREY},
               'pt-add': {'o': 1, 'fill': YELLOW},
               'pt-mv': {'o': 1, 'fill': YELLOW},
               'r-add': {'o': 1, 'fill': YELLOW},
               'r-dec': {'o': 1, 'fill': YELLOW}})

    # Step 3: Tiling attention slides up the bandwidth slope (30.1 -> 102.4 FLOP/byte)
    sc.change(bi(f'Working on small pieces that stay on the chip cuts the data moved {attn_ratio:.1f} times, to {mb_fl:.2f} MB. Calculations per byte rise from {i_std:.1f} to {i_fl:.1f}.',
                 f'分成小块、数据留在芯片上，搬运的数据减少到原来的 1/{attn_ratio:.1f}，只剩 {mb_fl:.2f} MB。每字节的运算次数从 {i_std:.1f} 升到 {i_fl:.1f}。'),
              {'pt-add': {'fill': RED}, 'pt-mv': {'fill': RED},
               'r-add': {'fill': RED}, 'r-dec': {'fill': RED},
               'pt-std': {'o': 1}, 'r-std': {'o': 1},
               'ar-fl': {'o': 1, 'stroke': YELLOW},
               'pt-fl': {'o': 1, 'fill': YELLOW},
               'r-fl': {'o': 1, 'fill': YELLOW}})

    # Step 4: 512^3 vs 4096^3 matmul crossing onto the compute roof
    sc.change(bi(f'A medium matrix product ({p_512:.1f} TFLOP/s) still waits on data. A much bigger one does {i_4k:.0f} calculations per byte and reaches the top.',
                 f'中等大小的矩阵相乘（{p_512:.1f} TFLOP/s）仍要等数据；大得多的每字节做 {i_4k:.0f} 次运算，终于跑满。'),
              {'ar-fl': {'stroke': TEAL}, 'pt-fl': {'fill': TEAL}, 'r-fl': {'fill': TEAL},
               'pt-512': {'o': 1, 'fill': YELLOW},
               'pt-4k': {'o': 1, 'fill': YELLOW},
               'r-4k': {'o': 1, 'fill': YELLOW}})

    # Step 5: Takeaway
    sc.change(bi('In this model, a step that waits on data gains nothing from faster math. It gains from moving fewer bytes.',
                 '按这个模型，等数据的步骤算得再快也没用，要靠少搬字节才能变快。'),
              {'pt-512': {'fill': BLUE}, 'pt-4k': {'fill': PURPLE}, 'r-4k': {'fill': PURPLE},
               'bar': {'o': 1}, 'bt': {'o': 1}})

    return sc


dims['roofline-and-intensity'] = scene_roofline_and_intensity().write(OUT, 'roofline-and-intensity')
print(json.dumps(dims))
