import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('activation-patching')
run = ns['run']
metrics = ns['metrics']
clean_r0 = ns['clean_r0']
corr_r0 = ns['corr_r0']
clean = ns['clean']
base_c = ns['base_c']
base_x = ns['base_x']

ld_clean, p_clean = float(base_c[0]), float(base_c[1])
ld_corr, p_corr = float(base_x[0]), float(base_x[1])


def norm_effects(logits):
    ld, pr = metrics(logits)
    eld = float((ld - ld_corr) / (ld_clean - ld_corr))
    epr = float((pr - p_corr) / (p_clean - p_corr))
    return eld, epr


eff_m1, _ = norm_effects(run(corr_r0, patch={'M1': clean['M1']})[0])
eff_m2, _ = norm_effects(run(corr_r0, patch={'M2': clean['M2']})[0])
eff_h, _ = norm_effects(run(corr_r0, patch={'H': clean['H']})[0])
eff_n, pr_n = norm_effects(run(corr_r0, patch={'N': clean['N']})[0])

path_dir, _ = norm_effects(run(corr_r0, path={('M1', 'logits'): clean['M1']})[0])
path_h, _ = norm_effects(run(corr_r0, path={('M1', 'H'): clean['M1']})[0])
path_n, _ = norm_effects(run(corr_r0, path={('M1', 'N'): clean['M1']})[0])

OUT = R / 'public' / 'anim' / 'activation-patching'
dims = {}


def bar_geom(eff, y0=162.0, scale=116.0):
    if eff >= 0:
        h = max(2.0, scale * eff)
        return y0 - scale * eff, h
    return y0, max(2.0, scale * abs(eff))


def scene_circuit_patching():
    sc = Scene(bi('Swapping internal parts to trace a fact',
                  '替换内部激活来追踪事实流向'), h=296)

    # Circuit edges (drawn before boxes and labels)
    sc.arrow('e-in-m1', 64, 114, 84, 64, color=DIM, width=2, o=0)
    sc.arrow('e-in-m2', 64, 126, 84, 176, color=DIM, width=2, o=0)
    sc.arrow('e-m1-h', 128, 56, 152, 56, color=DIM, width=2, o=0)
    sc.arrow('e-m1-n', 128, 68, 152, 172, color=DIM, width=1.8, o=0)
    sc.arrow('e-m1-out', 128, 62, 210, 112, color=DIM, width=2, o=0)
    sc.arrow('e-m2-h', 128, 172, 152, 68, color=DIM, width=1.6, o=0)
    sc.arrow('e-m2-n', 128, 182, 152, 182, color=DIM, width=1.6, o=0)
    sc.arrow('e-h-out', 192, 58, 210, 108, color=DIM, width=2, o=0)
    sc.arrow('e-n-out', 192, 182, 210, 132, color=DIM, width=2, o=0)

    # Circuit node boxes and labels
    nodes = [
        ('in', 16, 104, 48, 32, bi('In', '输入')),
        ('m1', 84, 42, 44, 32, 'M1'),
        ('m2', 84, 166, 44, 32, 'M2'),
        ('h', 152, 42, 40, 32, 'H'),
        ('n', 152, 166, 40, 32, 'N'),
        ('out', 210, 104, 48, 32, bi('Out', '输出')),
    ]
    for nid, x, y, w, h, lbl in nodes:
        sc.rect(f'{nid}-box', x, y, w, h, fill='#172136', stroke=GREY, sw=1.6, rx=6, o=0)
        sc.text(f'{nid}-txt', x + w / 2, y + h / 2 + 5, lbl, size=13, color=WHITE, weight=700, o=0)

    # Path contribution labels (Step 5) placed clear of all lines and boxes
    sc.text('lbl-ph', 172, 28, f'+{path_h:.2f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('lbl-pdir', 168, 128, f'+{path_dir:.2f}', size=13, color=BLUE, weight=700, o=0)
    sc.text('lbl-pn', 172, 218, f'{path_n:.2f}', size=13, color=RED, weight=700, o=0)

    # Right-side recovery meter (0 = swapped run, 1 = clean run)
    y0, scale = 162.0, 116.0
    y1 = y0 - scale
    sc.text('m-head', 332, 22, bi('recovery', '恢复度'), size=13, color=GREY, weight=700, o=0)
    sc.line('m-one', 296, y1, 368, y1, color=DIM, sw=1.3, dash='3 3', o=0)
    sc.line('m-zero', 296, y0, 368, y0, color=GREY, sw=1.5, o=0)
    sc.text('m-t1', 290, y1 + 4, '1.0', size=13, color=GREY, anchor='end', o=0)
    sc.text('m-t0', 290, y0 + 4, '0.0', size=13, color=GREY, anchor='end', o=0)

    by0, bh0 = bar_geom(0.0, y0, scale)
    sc.rect('m-bar', 314, by0, 36, bh0, fill=YELLOW, rx=4, o=0)
    sc.text('m-val', 332, 214, '0.00', size=14, color=YELLOW, weight=700, o=0)
    sc.text('m-sub', 332, 234,
            bi(f'gap {ld_corr:.0f}', f'差值 {ld_corr:.0f}'),
            size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi('Patching tests causal use; paths split direct vs indirect',
               '修补检验因果作用；路径修补拆开直接与间接路线'),
            size=13, color=YELLOW, weight=700, o=0)

    all_edges = ['e-in-m1', 'e-in-m2', 'e-m1-h', 'e-m1-n', 'e-m1-out',
                 'e-m2-h', 'e-m2-n', 'e-h-out', 'e-n-out']

    # Step 1: Swapped input baseline (score gap -4, recovery 0.00)
    s1 = {e: {'o': 1, 'stroke': DIM} for e in all_edges}
    for nid, *_ in nodes:
        s1[f'{nid}-box'] = {'o': 1, 'stroke': YELLOW if nid in ('in', 'out') else GREY}
        s1[f'{nid}-txt'] = {'o': 1, 'fill': YELLOW if nid in ('in', 'out') else WHITE}
    s1.update({
        'm-head': {'o': 1}, 'm-one': {'o': 1}, 'm-zero': {'o': 1},
        'm-t1': {'o': 1}, 'm-t0': {'o': 1},
        'm-bar': {'o': 1, 'fill': YELLOW},
        'm-val': {'o': 1, 'fill': YELLOW},
        'm-sub': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Swapping the clean input for a rival flips the answer score gap from +{ld_clean:.0f} down to {ld_corr:.0f} (recovery 0).',
                 f'把干净输入换成对照输入后，答案得分差从 +{ld_clean:.0f} 跌到 {ld_corr:.0f}（恢复度 0）。'), s1)

    # Step 2: Patch clean M1 -> full 1.00 recovery (M2 gives 0.00)
    by_m1, bh_m1 = bar_geom(eff_m1, y0, scale)
    s2 = {
        'in-box': {'stroke': GREY}, 'in-txt': {'fill': WHITE},
        'm1-box': {'stroke': YELLOW}, 'm1-txt': {'fill': YELLOW},
        'm2-box': {'stroke': DIM}, 'm2-txt': {'fill': GREY},
        'h-box': {'stroke': TEAL}, 'h-txt': {'fill': TEAL},
        'n-box': {'stroke': TEAL}, 'n-txt': {'fill': TEAL},
        'out-box': {'stroke': YELLOW}, 'out-txt': {'fill': YELLOW},
        'e-m1-h': {'stroke': YELLOW}, 'e-m1-n': {'stroke': YELLOW},
        'e-m1-out': {'stroke': YELLOW}, 'e-h-out': {'stroke': TEAL}, 'e-n-out': {'stroke': TEAL},
        'm-bar': {'y': by_m1, 'height': bh_m1, 'fill': YELLOW},
        'm-val': {'text': f'{eff_m1:.2f}', 'fill': YELLOW},
        'm-sub': {'text': bi(f'M2: {eff_m2:.2f}', f'M2: {eff_m2:.2f}'), 'fill': GREY},
    }
    sc.change(bi(f'Pasting clean M1 into the swapped run brings back the full {eff_m1:.2f} gap, while M2 changes nothing ({eff_m2:.2f}).',
                 f'把干净的 M1 贴进替换运行可恢复全部 {eff_m1:.2f} 差距，而 M2 毫无改变（{eff_m2:.2f}）。'), s2)

    # Step 3: Patch clean H alone -> 0.75 recovery
    by_h, bh_h = bar_geom(eff_h, y0, scale)
    s3 = {
        'm1-box': {'stroke': GREY}, 'm1-txt': {'fill': WHITE},
        'm2-box': {'stroke': GREY}, 'm2-txt': {'fill': WHITE},
        'h-box': {'stroke': YELLOW}, 'h-txt': {'fill': YELLOW},
        'n-box': {'stroke': GREY}, 'n-txt': {'fill': WHITE},
        'e-m1-h': {'stroke': DIM}, 'e-m1-n': {'stroke': DIM},
        'e-m1-out': {'stroke': DIM}, 'e-n-out': {'stroke': DIM},
        'e-h-out': {'stroke': YELLOW},
        'm-bar': {'y': by_h, 'height': bh_h, 'fill': YELLOW},
        'm-val': {'text': f'{eff_h:.2f}', 'fill': YELLOW},
        'm-sub': {'text': bi('H alone', '仅修补 H'), 'fill': YELLOW},
    }
    sc.change(bi(f'Pasting only clean mover H recovers {eff_h:.2f} of the score gap through its own link to the output.',
                 f'只贴入干净的搬运头 H，仅凭它到输出的连接就能找回 {eff_h:.2f} 的得分差。'), s3)

    # Step 4: Patch negative head N alone -> -0.25 on score gap, -0.016 on probability
    by_n, bh_n = bar_geom(eff_n, y0, scale)
    s4 = {
        'h-box': {'stroke': GREY}, 'h-txt': {'fill': WHITE},
        'e-h-out': {'stroke': DIM},
        'n-box': {'stroke': YELLOW}, 'n-txt': {'fill': YELLOW},
        'e-n-out': {'stroke': YELLOW},
        'm-bar': {'y': by_n, 'height': bh_n, 'fill': RED},
        'm-val': {'text': f'{eff_n:.2f} ✗', 'fill': YELLOW},
        'm-sub': {'text': bi(f'prob: {pr_n:.3f}', f'概率: {pr_n:.3f}'), 'fill': YELLOW},
    }
    sc.change(bi(f'Pasting negative head N pushes the score gap to {eff_n:.2f}; probability barely budges ({pr_n:.3f}) near its {p_corr:.3f} floor.',
                 f'贴入负向头 N 会把得分差拉到 {eff_n:.2f}；但概率因接近下限 {p_corr:.3f}，仅变了 {pr_n:.3f}。'), s4)

    # Step 5: Path patching M1 splits into +0.50 direct, +0.75 via H, -0.25 via N = 1.00
    s5 = {
        'm1-box': {'stroke': YELLOW}, 'm1-txt': {'fill': YELLOW},
        'h-box': {'stroke': TEAL}, 'h-txt': {'fill': TEAL},
        'n-box': {'stroke': RED}, 'n-txt': {'fill': RED},
        'out-box': {'stroke': TEAL}, 'out-txt': {'fill': TEAL},
        'e-m1-h': {'stroke': TEAL}, 'e-h-out': {'stroke': TEAL},
        'e-m1-out': {'stroke': YELLOW},
        'e-m1-n': {'stroke': RED}, 'e-n-out': {'stroke': RED},
        'lbl-ph': {'o': 1, 'fill': YELLOW},
        'lbl-pdir': {'o': 1, 'fill': YELLOW},
        'lbl-pn': {'o': 1, 'fill': YELLOW},
        'm-bar': {'y': by_m1, 'height': bh_m1, 'fill': TEAL},
        'm-val': {'text': f'{eff_m1:.2f} ✓', 'fill': YELLOW},
        'm-sub': {'text': bi('3 paths sum', '三条路径之和'), 'fill': GREY},
    }
    sc.change(bi(f'Path patching splits M1 by route: {path_dir:.2f} direct, +{path_h:.2f} via H and {path_n:.2f} via N.',
                 f'路径修补按路线拆开 M1：直达 {path_dir:.2f}，经 H 为 +{path_h:.2f}，经 N 为 {path_n:.2f}。'), s5)

    # Step 6: Takeaway
    s6 = {
        'm1-box': {'stroke': BLUE}, 'm1-txt': {'fill': BLUE},
        'e-m1-out': {'stroke': BLUE},
        'lbl-ph': {'fill': TEAL},
        'lbl-pdir': {'fill': BLUE},
        'lbl-pn': {'fill': RED},
        'm-val': {'fill': TEAL},
        'bar': {'o': 1},
        'bt': {'o': 1},
    }
    sc.change(bi('Swapping internal values tests which parts drive an answer; path patching separates direct and indirect routes.',
                 '替换内部激活能检验哪些部件真正左右答案；路径修补则把直接与间接路线分开。'), s6)

    return sc


dims['circuit-patching'] = scene_circuit_patching().write(OUT, 'circuit-patching')
print(json.dumps(dims))
