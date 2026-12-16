import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'fifth-generation'
dims = {}

# Article's idealized parallel speedup calculation
seq_t, par_t = 20, 80
tot_1 = seq_t + par_t                   # 100
p4, p16 = 4, 16
par_4, par_16 = par_t // p4, par_t // p16   # 20, 5
tot_4 = seq_t + par_4                   # 40
tot_16 = seq_t + par_16                 # 25
sp_4 = tot_1 / tot_4                    # 2.5
sp_16 = tot_1 // tot_16                 # 4
sp_max = tot_1 // seq_t                 # 5


def scene_parallel_and_portability():
    sc = Scene(bi('Why parallel machines still hit limits',
                  '为什么并行推理机仍受限于串行与移植'), h=266)

    x0, u = 92, 2.1   # 100 units -> 210 px (x = 92..302)
    x_fl = x0 + seq_t * u   # 134

    # Sequential floor marker at 20 units
    sc.text('fl-t', x_fl, 21, bi(f'serial floor: {seq_t}', f'串行下限 {seq_t}'),
            size=13, color=RED, weight=600, o=0)
    sc.line('fl-ln', x_fl, 27, x_fl, 148, color=RED, sw=1.6, dash='3 3', o=0)

    # Row 1: 1 processor (20 + 80 = 100)
    sc.text('l1', 84, 53, bi('1 proc', '1 处理器'), size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('s1-b', x0, 34, seq_t * u, 26, fill=PURPLE, rx=3, o=0)
    sc.rect('p1-b', x_fl, 34, par_t * u, 26, fill=BLUE, rx=3, o=0)
    sc.text('v1', x0 + tot_1 * u + 8, 53, f'{tot_1} (1×)',
            size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Row 2: 4 processors (20 + 20 = 40, 2.5x)
    sc.text('l4', 84, 93, bi(f'{p4} procs', f'{p4} 处理器'), size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('s4-b', x0, 74, seq_t * u, 26, fill=PURPLE, rx=3, o=0)
    sc.rect('p4-b', x_fl, 74, par_t * u, 26, fill=TEAL, rx=3, o=0)
    sc.text('v4', x0 + tot_4 * u + 10, 93, f'{tot_4} ({sp_4:.1f}×)',
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Row 3: 16 processors (20 + 5 = 25, 4x, ceiling 5x)
    sc.text('l16', 84, 133, bi(f'{p16} procs', f'{p16} 处理器'), size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('s16-b', x0, 114, seq_t * u, 26, fill=PURPLE, rx=3, o=0)
    sc.rect('p16-b', x_fl, 114, par_4 * u, 26, fill=TEAL, rx=3, o=0)
    sc.text('v16', x0 + tot_16 * u + 10, 133,
            bi(f'{tot_16} ({sp_16}×, cap {sp_max}×)', f'{tot_16}（{sp_16}×，上限 {sp_max}×）'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Row 4: Portability follow-on card (KLIC)
    sc.rect('port-b', 22, 162, 356, 34, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('port-t', 200, 184,
            bi('Follow-on (KLIC): compile to C + Unix runtime',
               '后续工程 (KLIC)：编译为 C 并补齐普通系统运行环境'),
            size=13, color=BLUE, weight=600, o=0)

    # Row 5: Takeaway bar
    sc.rect('bar', 20, 210, 360, 38, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('bt', 200, 234,
            bi('Core counts fix neither serial limits nor porting',
               '处理器数量既消不掉串行上限，也代替不了软件移植'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 1-processor workload (20 serial + 80 parallel = 100)
    sc.change(bi(f'In this fictional {tot_1}-unit workload, {seq_t} units must run in sequence and {par_t} units can divide in parallel.',
                 f'在这个耗时 {tot_1} 单位的虚构任务里，{seq_t} 单位必须顺序执行，{par_t} 单位可并行均分。'), {
        'l1': {'o': 1}, 's1-b': {'o': 1, 'fill': YELLOW}, 'p1-b': {'o': 1, 'fill': YELLOW},
        'v1': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: 4 processors -> 20 + 20 = 40 (2.5x)
    sc.change(bi(f'On {p4} processors, the parallel part shrinks to {par_4} units: total time drops to {tot_4}, an idealized {sp_4:.1f}-fold speedup.',
                 f'用 {p4} 个处理器时，并行部分缩至 {par_4} 单位，总耗时降为 {tot_4}，理想加速 {sp_4:.1f} 倍。'), {
        's1-b': {'fill': PURPLE}, 'p1-b': {'fill': BLUE}, 'v1': {'fill': BLUE},
        'l4': {'o': 1, 'fill': YELLOW}, 's4-b': {'o': 1},
        'p4-b': {'o': 1, 'width': par_4 * u, 'fill': YELLOW},
        'v4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 16 processors -> 20 + 5 = 25 (4x), pressed against 20-unit floor (5x ceiling)
    sc.change(bi(f'On {p16} processors, time drops to {tot_16} ({sp_16}× speedup), yet the {seq_t}-unit serial floor caps any idealized gain at fivefold.',
                 f'用 {p16} 个处理器时耗时降至 {tot_16}（{sp_16} 倍加速），但 {seq_t} 单位串行下限将理想上限锁在五倍。'), {
        'l4': {'fill': WHITE}, 'p4-b': {'fill': TEAL}, 'v4': {'fill': TEAL},
        'fl-t': {'o': 1, 'fill': YELLOW}, 'fl-ln': {'o': 1, 'stroke': YELLOW},
        'l16': {'o': 1, 'fill': YELLOW}, 's16-b': {'o': 1},
        'p16-b': {'o': 1, 'width': par_16 * u, 'fill': YELLOW},
        'v16': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Portability hurdle -> KLIC follow-on
    sc.change(bi('Releasing software exposed another limit: programs written for specialized PIM machines needed KLIC and Unix support to travel.',
                 '向外发布软件又暴露第二道门槛：依赖专门推理机的程序，还需 KLIC 编译与普通系统支持才能移植。'), {
        'fl-t': {'fill': RED}, 'fl-ln': {'stroke': RED},
        'l16': {'fill': WHITE}, 'p16-b': {'fill': TEAL}, 'v16': {'fill': TEAL},
        'port-b': {'o': 1, 'stroke': YELLOW}, 'port-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi("Japan's Fifth Generation program (from 1982 into its 1990s follow-on) paired parallel-inference hardware with hard porting lessons.",
                 '日本第五代计算机计划（1982 年起至后续工程）既探索了并行推理机器，也留下了软件移植的工程经验。'), {
        'port-b': {'stroke': BLUE}, 'port-t': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['parallel-and-portability'] = scene_parallel_and_portability().write(OUT, 'parallel-and-portability')
print(json.dumps(dims))
