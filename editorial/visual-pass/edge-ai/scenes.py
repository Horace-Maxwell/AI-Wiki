import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('edge-ai')
KB = ns['KB']
budget_kb = int(round(ns['SRAM_BUDGET'] / KB))              # 128
wt_kb = round(ns['total_params'] / KB, 1)                   # 24.2
stage = int(ns['STAGE'])                                    # 4
n_layers = len(ns['LAYERS'])                                # 13

naive_kb = [v / KB for v in ns['peak_naive']]
inplace_kb = [v / KB for v in ns['peak_inplace']]
patch4_bytes, mac4, _ = ns['patch_stage'](4, stage)
patch4_kb = round(patch4_bytes / KB, 1)                     # 35.6

peak_naive_kb = round(max(naive_kb), 1)                     # 150.0
dw5_inplace_kb = round(inplace_kb[5], 1)                    # 76.6
both_bars_kb = [patch4_kb if i < stage else inplace_kb[i] for i in range(n_layers)]
peak_both_kb = round(max(both_bars_kb), 1)                  # 112.5
extra_mac_pct = round(100.0 * (mac4 - ns['base_macs']) / sum(ns['macs']), 1)  # 4.7

OUT = R / 'public' / 'anim' / 'edge-ai'
dims = {}


def scene_taming_sram_peaks():
    sc = Scene(bi('Fitting peak memory under a 128 kB ceiling',
                  '把激活峰值压进 128 kB 内存上限'), h=218)

    base_y = 180.0
    scale = 0.84  # px per kB (150 kB -> 126 px, top y = 54)
    x0, bw, gap = 30.0, 19.0, 7.0
    y_ceil = base_y - budget_kb * scale

    sc.text('status', 30, 26,
            bi(f'✗ peak: {peak_naive_kb:.1f} kB', f'✗ 峰值：{peak_naive_kb:.1f} kB'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    sc.line('ceil', 24, y_ceil, 376, y_ceil, color=RED, sw=1.6, dash='4 3', o=0)
    sc.text('ceil-lbl', 374, y_ceil - 8,
            bi(f'{budget_kb} kB SRAM limit', f'{budget_kb} kB 内存上限'),
            size=13, color=GREY, anchor='end', weight=600, o=0)
    sc.line('base', 24, base_y, 376, base_y, color=GREY, sw=1.4, o=0)

    for i, v in enumerate(naive_kb):
        xi = x0 + i * (bw + gap)
        bh = v * scale
        col = RED if v > budget_kb else BLUE
        sc.rect(f'b-{i}', xi, base_y - bh, bw, bh, fill=col, rx=2.5, o=0)

    cx_early = (x0 + (x0 + (stage - 1) * (bw + gap) + bw)) / 2
    cx_late = ((x0 + stage * (bw + gap)) + (x0 + (n_layers - 1) * (bw + gap) + bw)) / 2
    sc.text('grp-e', cx_early, 201,
            bi(f'layers 1–{stage}', f'前 {stage} 层'),
            size=13, color=GREY, weight=600, o=0)
    sc.text('grp-l', cx_late, 201,
            bi(f'layers {stage + 1}–{n_layers}', f'第 {stage + 1}–{n_layers} 层'),
            size=13, color=GREY, weight=600, o=0)

    # Step 1: Layer-by-layer schedule breaches 128 kB twice at 150.0 kB (despite 24.2 kB weights)
    s1 = {
        'status': {'o': 1, 'fill': YELLOW},
        'ceil': {'o': 1, 'stroke': YELLOW},
        'ceil-lbl': {'o': 1},
        'base': {'o': 1},
        'grp-e': {'o': 1},
        'grp-l': {'o': 1},
    }
    for i, v in enumerate(naive_kb):
        s1[f'b-{i}'] = {'o': 1, 'fill': YELLOW if v > budget_kb else BLUE}
    sc.change(bi(f'In this made-up chip, weights take {wt_kb} kB of flash, yet two layers reach {peak_naive_kb:.1f} kB of working SRAM—past the {budget_kb} kB limit.',
                 f'在这块虚构芯片上，权重只占 {wt_kb} kB 闪存，但有两层的激活峰值达 {peak_naive_kb:.1f} kB，超出 {budget_kb} kB 上限。'), s1)

    # Step 2: In-place depthwise cuts dw1 and dw5 (150.0 -> 76.6 kB), but pw2 stays at 150.0 kB
    s2 = {'status': {'fill': RED}, 'ceil': {'stroke': RED}}
    for i in range(n_layers):
        v_old, v_new = naive_kb[i], inplace_kb[i]
        bh = v_new * scale
        if v_new < v_old - 0.1:
            s2[f'b-{i}'] = {'y': base_y - bh, 'height': bh, 'fill': YELLOW}
        else:
            s2[f'b-{i}'] = {'fill': RED if v_new > budget_kb else BLUE}
    sc.change(bi(f'Overwriting channels in place drops the later spike from {peak_naive_kb:.1f} to {dw5_inplace_kb:.1f} kB, while layer 3 still mixes channels at {peak_naive_kb:.1f} kB.',
                 f'逐通道原地覆盖能把后面的峰值从 {peak_naive_kb:.1f} 压到 {dw5_inplace_kb:.1f} kB，但第 3 层仍停在 {peak_naive_kb:.1f} kB。'), s2)

    # Step 3: 4x4 patches on the first 4 layers drop early peak to 35.6 kB -> network fits at 112.5 kB!
    s3 = {
        'grp-e': {'fill': YELLOW},
        'status': {'text': bi(f'✓ peak: {peak_both_kb:.1f} kB', f'✓ 峰值：{peak_both_kb:.1f} kB'), 'fill': YELLOW},
        'ceil': {'stroke': TEAL},
    }
    for i in range(n_layers):
        if i < stage:
            bh = patch4_kb * scale
            s3[f'b-{i}'] = {'y': base_y - bh, 'height': bh, 'fill': YELLOW}
        else:
            s3[f'b-{i}'] = {'fill': BLUE}
    sc.change(bi(f'Running the first {stage} layers on four-by-four image patches cuts their memory to {patch4_kb:.1f} kB, bringing the whole peak down to {peak_both_kb:.1f} kB.',
                 f'对前四层改按 4×4 图像小块分批计算，可把该段压到 {patch4_kb:.1f} kB，使全网峰值降至 {peak_both_kb:.1f} kB。'), s3)

    # Step 4: Highlight the small recomputation cost (+4.7% MACs) on the tallest remaining bar (pw6 = 112.5 kB)
    idx_peak = int(ns['np'].argmax(both_bars_kb))  # layer 6 (pw6)
    s4 = {'grp-e': {'fill': GREY}, 'status': {'fill': TEAL}, f'b-{idx_peak}': {'fill': YELLOW}}
    for i in range(stage):
        s4[f'b-{i}'] = {'fill': TEAL}
    sc.change(bi(f'Every layer now sits under {budget_kb} kB (tallest at {peak_both_kb:.1f} kB), paying {extra_mac_pct:.1f}% extra work where neighbouring patches overlap.',
                 f'所有层都降到了 {budget_kb} kB 以下（最高 {peak_both_kb:.1f} kB），代价是相邻图块重叠处多算 {extra_mac_pct:.1f}%。'), s4)

    # Step 5: Takeaway
    sc.change(bi('On tiny edge chips, fitting a model means lowering its single largest working-memory spike, not only shrinking its weights.',
                 '在微型边缘芯片上，模型能否装下取决于最高那一层的运行内存峰值，而不只是权重大小。'), {
        f'b-{idx_peak}': {'fill': TEAL},
    })

    return sc


dims['taming-sram-peaks'] = scene_taming_sram_peaks().write(OUT, 'taming-sram-peaks')
print(json.dumps(dims))
