import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('mobile-inference')
OPS = int(ns['OPS'])                                # 60
cpu_ms = round(float(ns['CPU_MS']), 1)              # 0.5
copy_ms = float(ns['COPY_MS'])                      # 0.4
delegated_latency = ns['delegated_latency']

t_cpu = round(OPS * float(ns['CPU_MS']), 1)         # 30.0
t_all, _, sw_all = delegated_latency([])            # 5.6, 2
bad_end = [57, 58, 59]
n_end = len(bad_end)                                # 3
t_end, _, sw_end = delegated_latency(bad_end)       # 6.9, 2
bad_scat = list(range(3, 60, 6))
n_scat = len(bad_scat)                              # 10
t_scat, parts_scat, sw_scat = delegated_latency(bad_scat)  # 17.8, 11, 22

t_all = round(float(t_all), 1)
t_end = round(float(t_end), 1)
t_scat = round(float(t_scat), 1)

OUT = R / 'public' / 'anim' / 'mobile-inference'
dims = {}


def scene_delegate_handoffs():
    sc = Scene(bi('Why scattered CPU fallbacks slow a phone',
                  '为什么分散的回退运算会拖慢手机推理'), h=224)

    # Top 60-operation strip
    sc.text('strip-hdr', 20, 25,
            bi(f'{OPS} operations on CPU', f'全部 {OPS} 步跑在 CPU'),
            size=13, color=WHITE, anchor='start', weight=600, o=0)
    for k in range(OPS):
        sc.rect(f'op-{k}', 20.0 + k * 6.0, 38, 4.6, 24, fill=BLUE, rx=1.2, o=0)

    # Four horizontal comparison latency bars (work + copy penalty)
    x_lbl, x_bar = 124.0, 132.0
    scale = 6.2  # px per ms (30 ms -> 186 px)
    bh = 18.0
    rows = [
        ('cpu', bi('CPU only', '仅用 CPU'), t_cpu, 0.0, BLUE, f'{t_cpu:.1f} ms', 92),
        ('all', bi('All accelerated', '全上加速器'), t_all - sw_all * copy_ms, sw_all * copy_ms, TEAL, f'✓ {t_all:.1f} ms', 126),
        ('end', bi('3 at the end', '末尾 3 步回退'), t_end - sw_end * copy_ms, sw_end * copy_ms, TEAL, f'{t_end:.1f} ms', 160),
        ('sct', bi('10 scattered', '分散 10 步回退'), t_scat - sw_scat * copy_ms, sw_scat * copy_ms, TEAL, f'✗ {t_scat:.1f} ms', 194),
    ]
    for tag, lbl, w_ms, c_ms, col, txt, y in rows:
        ym = y + bh / 2 + 5
        sc.text(f'rl-{tag}', x_lbl, ym, lbl, size=13, color=WHITE, anchor='end', weight=600, o=0)
        sc.rect(f'rw-{tag}', x_bar, y, 0, bh, fill=col, rx=2, o=0)
        sc.rect(f'rc-{tag}', x_bar + w_ms * scale, y, 0, bh, fill=RED, rx=2, o=0)
        tot_w = (w_ms + c_ms) * scale
        val_col = RED if tag == 'sct' else (TEAL if tag == 'all' else WHITE)
        sc.text(f'rv-{tag}', x_bar + tot_w + 6, ym, txt,
                size=13, color=val_col, anchor='start', weight=700, o=0)

    # Step 1: All 60 operations on CPU -> 30.0 ms
    s1 = {
        'strip-hdr': {'o': 1, 'fill': YELLOW},
        'rl-cpu': {'o': 1},
        'rw-cpu': {'o': 1, 'width': t_cpu * scale, 'fill': YELLOW},
        'rv-cpu': {'o': 1, 'fill': YELLOW},
    }
    for k in range(OPS):
        s1[f'op-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this made-up {OPS}-step phone graph, running every step on the CPU at {cpu_ms:.1f} ms each takes {t_cpu:.1f} ms.',
                 f'在这张虚构的 {OPS} 步手机计算图里，全部放在 CPU 上按每步 {cpu_ms:.1f} 毫秒运行共需 {t_cpu:.1f} 毫秒。'), s1)

    # Step 2: All 60 operations on accelerator -> 5.6 ms (including 2 copies)
    s2 = {
        'strip-hdr': {'text': bi(f'All {OPS} on accelerator ({sw_all} copies)', f'全部交给加速器（{sw_all} 次拷贝）'), 'fill': YELLOW},
        'rw-cpu': {'fill': BLUE},
        'rv-cpu': {'fill': WHITE},
        'rl-all': {'o': 1},
        'rw-all': {'o': 1, 'width': (t_all - sw_all * copy_ms) * scale, 'fill': YELLOW},
        'rc-all': {'o': 1, 'width': (sw_all * copy_ms) * scale, 'fill': RED},
        'rv-all': {'o': 1, 'fill': YELLOW},
    }
    for k in range(OPS):
        s2[f'op-{k}'] = {'fill': TEAL}
    sc.change(bi(f'Handing all {OPS} steps to an accelerator cuts time to {t_all:.1f} ms, including {sw_all} memory copies in and out.',
                 f'把全部 {OPS} 步交给手机加速器后，连同一进一出 {sw_all} 次内存拷贝在内，总耗时降至 {t_all:.1f} 毫秒。'), s2)

    # Step 3: 3 unsupported steps clustered at the end -> 6.9 ms (still 2 copies)
    s3 = {
        'strip-hdr': {'text': bi(f'{n_end} unsupported at end ({sw_end} copies)', f'末尾 {n_end} 步不支持（{sw_end} 次拷贝）'), 'fill': WHITE},
        'rw-all': {'fill': TEAL},
        'rv-all': {'fill': TEAL},
        'rl-end': {'o': 1},
        'rw-end': {'o': 1, 'width': (t_end - sw_end * copy_ms) * scale, 'fill': YELLOW},
        'rc-end': {'o': 1, 'width': (sw_end * copy_ms) * scale, 'fill': RED},
        'rv-end': {'o': 1, 'fill': YELLOW},
    }
    for k in bad_end:
        s3[f'op-{k}'] = {'fill': YELLOW}
    sc.change(bi(f'If {n_end} unsupported steps sit together at the end, they run on the CPU with still only {sw_end} copies, taking {t_end:.1f} ms.',
                 f'若末尾有 {n_end} 个连续不支持的运算回退到 CPU，交接拷贝仍只有 {sw_end} 次，总耗时仅 {t_end:.1f} 毫秒。'), s3)

    # Step 4: 10 scattered unsupported steps -> 11 partitions, 22 copies, 17.8 ms
    s4 = {
        'strip-hdr': {'text': bi(f'{n_scat} scattered fallbacks ({sw_scat} copies)', f'{n_scat} 步分散回退（{sw_scat} 次拷贝）'), 'fill': YELLOW},
        'rw-end': {'fill': TEAL},
        'rv-end': {'fill': WHITE},
        'rl-sct': {'o': 1},
        'rw-sct': {'o': 1, 'width': (t_scat - sw_scat * copy_ms) * scale, 'fill': TEAL},
        'rc-sct': {'o': 1, 'width': (sw_scat * copy_ms) * scale, 'fill': YELLOW},
        'rv-sct': {'o': 1, 'fill': YELLOW},
    }
    bad_set = set(bad_scat)
    for k in range(OPS):
        s4[f'op-{k}'] = {'fill': YELLOW if k in bad_set else TEAL}
    sc.change(bi(f'Scattering {n_scat} unsupported steps chops the graph into {parts_scat} pieces: {sw_scat} memory copies swell total time to {t_scat:.1f} ms.',
                 f'但若 {n_scat} 个不支持的运算散在各处，图被切成 {parts_scat} 段，{sw_scat} 次来回拷贝把总耗时推高到 {t_scat:.1f} 毫秒。'), s4)

    # Step 5: Takeaway
    s5 = {
        'strip-hdr': {'fill': WHITE},
        'rc-sct': {'fill': RED},
        'rv-sct': {'fill': RED},
    }
    for k in bad_scat:
        s5[f'op-{k}'] = {'fill': RED}
    sc.change(bi('Phone accelerators speed up supported blocks, but frequent hand-offs back to the CPU can wipe out much of the gain.',
                 '手机加速器能让受支持的整块运算大幅提速，但频繁切回 CPU 拷贝数据会抵消大半收益。'), s5)

    return sc


dims['delegate-handoffs'] = scene_delegate_handoffs().write(OUT, 'delegate-handoffs')
print(json.dumps(dims))
