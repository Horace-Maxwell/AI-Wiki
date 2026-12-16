import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

# Worked roofline-style accelerator calculation from the article (in billions per second)
compute_cap = 100
mem_bw = 10
reuse_lo, reuse_hi = 2, 20
knee_x = compute_cap // mem_bw                # 10 ops/byte
mem_rate_lo = mem_bw * reuse_lo               # 20
ceil_lo = min(compute_cap, mem_rate_lo)       # 20
mem_rate_hi = mem_bw * reuse_hi               # 200
ceil_hi = min(compute_cap, mem_rate_hi)       # 100
assert (knee_x, ceil_lo, mem_rate_hi, ceil_hi) == (10, 20, 200, 100)

OUT = R / 'public' / 'anim' / 'ai-hardware-history'
dims = {}


def scene_memory_vs_compute_ceiling():
    sc = Scene(bi('Data supply vs math peak on one chip',
                  '数据供给与算术峰值的双重上限'), h=266)

    ax = Axes(sc, 'ax', x=58, y=34, w=298, h=168,
              xlim=(0, 22), ylim=(0, 220),
              xticks=[0, 10, 20], yticks=[0, 100, 200],
              xlabel=bi('operations per fetched byte', '每字节支持的操作数'),
              ylabel=bi('billion ops/s', '十亿次操作/秒'), shown=False)

    # Compute peak horizontal line at y = 100
    sc.line('cap-ln', ax.X(0), ax.Y(compute_cap), ax.X(22), ax.Y(compute_cap),
            color=BLUE, sw=1.8, dash='5 3', o=0)
    sc.text('cap-lbl', ax.X(0.8), ax.Y(118),
            bi(f'math cap: {compute_cap}', f'算力上限：{compute_cap}'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Full memory-supply line y = 10 * x from (0, 0) to (20, 200)
    sc.line('mem-ln', ax.X(0), ax.Y(0), ax.X(20), ax.Y(200),
            color=GREY, sw=1.8, dash='4 3', o=0)

    # Low-reuse point (2, 20): memory-bound
    sc.circle('p-lo', ax.X(reuse_lo), ax.Y(ceil_lo), 5.2, fill=RED, o=0)
    sc.text('lbl-lo', ax.X(4.2), ax.Y(14),
            bi(f'reuse {reuse_lo}: only {ceil_lo} ✗', f'复用 {reuse_lo}：只有 {ceil_lo} ✗'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # High-reuse memory potential (20, 200) clamped down to (20, 100)
    sc.circle('p-mem-hi', ax.X(reuse_hi), ax.Y(mem_rate_hi), 4.6,
              fill='#172136', stroke=GREY, sw=2.0, o=0)
    sc.text('lbl-mem-hi', ax.X(14.6), ax.Y(196),
            bi(f'memory: {mem_rate_hi}', f'内存可喂：{mem_rate_hi}'),
            size=13, color=GREY, anchor='end', weight=600, o=0)
    sc.arrow('clamp-arr', ax.X(reuse_hi), ax.Y(188), ax.X(reuse_hi), ax.Y(112),
             color=TEAL, width=2.0, o=0)
    sc.circle('p-hi', ax.X(reuse_hi), ax.Y(ceil_hi), 5.2, fill=TEAL, o=0)
    sc.text('lbl-hi', ax.X(19.0), ax.Y(64),
            bi(f'reuse {reuse_hi}: {ceil_hi} ✓', f'复用 {reuse_hi}：{ceil_hi} ✓'),
            size=13, color=TEAL, anchor='end', weight=700, o=0)

    # Combined roofline polyline min(100, 10 * x)
    sc.polyline('roof', ax.pts([0, knee_x, 22], [0, compute_cap, compute_cap]),
                color=TEAL, sw=3.0, o=0)

    # Step 1: Accelerator peak arithmetic ceiling = 100 billion ops/s, memory = 10 billion bytes/s
    s1 = ax.show(1)
    s1.update({
        'cap-ln': {'o': 1, 'stroke': YELLOW},
        'cap-lbl': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'An invented chip: at most {compute_cap} billion operations (ops) per second, and memory delivers {mem_bw} billion bytes per second.',
                 f'一块虚构的芯片：每秒最多做 {compute_cap} 十亿次运算，内存每秒送来 {mem_bw} 十亿字节数据。'), s1)

    # Step 2: At 2 ops/byte, memory supports only 20 billion ops/s
    sc.step(bi(f'If each byte is used for only {reuse_lo} ops, memory can keep up with just {ceil_lo} billion ops/s, far below the {compute_cap} cap.',
               f'如果每个字节只用来做 {reuse_lo} 次运算，内存只能喂饱每秒 {ceil_lo} 十亿次，远低于上限 {compute_cap}。'),
            cap__ln={'stroke': BLUE}, cap__lbl={'fill': BLUE},
            mem__ln={'o': 1, 'stroke': YELLOW},
            p__lo={'o': 1, 'fill': YELLOW},
            lbl__lo={'o': 1, 'fill': YELLOW})

    # Step 3: At 20 ops/byte, memory could feed 200, but compute caps at 100
    sc.step(bi(f'Use each byte for {reuse_hi} ops and memory could feed {mem_rate_hi}, but the chip can only do {compute_cap}. So the result is {ceil_hi}.',
               f'每个字节用来做 {reuse_hi} 次运算，内存能喂饱 {mem_rate_hi}，但芯片最多只能做 {compute_cap}，所以结果是 {ceil_hi}。'),
            mem__ln={'stroke': GREY},
            p__lo={'fill': RED}, lbl__lo={'fill': RED},
            p__mem__hi={'o': 1, 'stroke': YELLOW},
            lbl__mem__hi={'o': 1, 'fill': YELLOW},
            clamp__arr={'o': 1, 'stroke': YELLOW},
            p__hi={'o': 1, 'fill': YELLOW},
            lbl__hi={'o': 1, 'fill': YELLOW})

    # Step 4: Combined kinked ceiling min(100, 10x)
    sc.step(bi('Useful speed follows the lower of the two limits: data supply on the sloped left, the math cap on the flat top.',
               '实际速度由两个上限中较低的那个决定：左边的斜坡受数据供给限制，右边的平顶受运算能力限制。'),
            p__mem__hi={'stroke': GREY}, lbl__mem__hi={'fill': GREY},
            clamp__arr={'stroke': TEAL}, p__hi={'fill': TEAL}, lbl__hi={'fill': TEAL},
            roof={'o': 1, 'stroke': YELLOW})

    # Step 5: Final takeaway frame
    sc.step(bi('In this simplified model, more arithmetic power may not help while data arrives too slowly. The balance of both limits sets the speed.',
               '在这个简化模型里，数据送得太慢时，只加强运算能力可能没有帮助，速度取决于两个上限的平衡。'),
            roof={'stroke': TEAL})

    return sc


dims['memory-vs-compute-ceiling'] = scene_memory_vs_compute_ceiling().write(
    OUT, 'memory-vs-compute-ceiling')
print(json.dumps(dims))
