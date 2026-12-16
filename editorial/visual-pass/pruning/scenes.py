import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('pruning')
dense_macs = int(ns['dense_macs'])          # 2432
half_macs = int(ns['dense_macs'] // 2)      # 1216
pct_budget = 50
keep_in_grp, grp_sz = 2, 4

mk_u = ns['mk_u']['w1']
mk_s = ns['mk_s']['w1']
mk_24 = ns['mk_24']['w1']

kept_cols = [j for j in range(mk_s.shape[1]) if mk_s[0, j] == 1][:2]
drop_cols = [j for j in range(mk_s.shape[1]) if mk_s[0, j] == 0][:2]
cols = [kept_cols[0], drop_cols[0], kept_cols[1], drop_cols[1]]
n_rows, n_cols = 8, 4

OUT = R / 'public' / 'anim' / 'pruning'
dims = {}


def scene_sparsity_patterns():
    sc = Scene(bi('Why the zero pattern decides the speedup',
                  '为什么置零的排列决定能否省时'), h=222)

    cw, ch, gx, gy, grp_gap = 15, 11, 3, 3, 5
    grid_w = n_cols * cw + (n_cols - 1) * gx  # 69
    grid_h = n_rows * ch + (n_rows - 1) * gy + grp_gap  # 114
    y0 = 42
    cxs = [72.0, 200.0, 328.0]

    def row_y(r):
        return y0 + r * (ch + gy) + (grp_gap if r >= 4 else 0)

    panels = [
        ('u', cxs[0], bi('Scattered', '零散置零'), mk_u),
        ('s', cxs[1], bi('Whole units', '整列移除'), mk_s),
        ('t', cxs[2], bi('2 of every 4', '每 4 留 2'), mk_24),
    ]

    for tag, cx, hdr, _ in panels:
        x_left = cx - grid_w / 2
        sc.text(f'hdr-{tag}', cx, 25, hdr, size=13, color=WHITE, weight=600, o=0)
        sc.rect(f'box-{tag}', x_left - 4, y0 - 4, grid_w + 8, grid_h + 8,
                fill='none', stroke=DIM, sw=1.3, rx=4, o=0)
        for r in range(n_rows):
            for c_idx in range(n_cols):
                sc.rect(f'{tag}-{r}-{c_idx}', x_left + c_idx * (cw + gx), row_y(r),
                        cw, ch, fill=PURPLE, rx=2, o=0)

    sc.text('res-u', cxs[0], 180, f'✗ {dense_macs:,}', size=13, color=RED, weight=700, o=0)
    sc.text('res-s', cxs[1], 180, f'✓ {half_macs:,}', size=13, color=TEAL, weight=700, o=0)
    sc.text('res-t', cxs[2], 180, f'✓ {half_macs:,}', size=13, color=TEAL, weight=700, o=0)
    sc.text('unit-lbl', 200, 204,
            bi('multiply-adds run on hardware', '硬件实际执行的乘加次数'),
            size=13, color=GREY, o=0)

    # Step 1: Same 8x4 weight patch across three panels (full network: 2,432 multiply-adds)
    s1 = {'unit-lbl': {'o': 1}}
    for tag, _, _, _ in panels:
        s1[f'hdr-{tag}'] = {'o': 1}
        s1[f'box-{tag}'] = {'o': 1, 'stroke': YELLOW}
        for r in range(n_rows):
            for c_idx in range(n_cols):
                s1[f'{tag}-{r}-{c_idx}'] = {'o': 1, 'fill': PURPLE}
    sc.change(bi(f'Start with the same patch of trained weights across three panels; the full toy network runs {dense_macs:,} multiply-adds.',
                 f'三栏都从同一块训练好的权重出发；整个玩具网络共执行 {dense_macs:,} 次乘加运算。'), s1)

    # Step 2: Scattered (unstructured) 50% pruning -> bounding box unchanged, still 2,432 dense ops
    s2 = {
        'box-u': {'stroke': RED}, 'box-s': {'stroke': DIM}, 'box-t': {'stroke': DIM},
        'hdr-u': {'fill': YELLOW},
        'res-u': {'o': 1, 'fill': YELLOW},
    }
    for r in range(n_rows):
        for c_idx, col_j in enumerate(cols):
            keep = int(mk_u[r, col_j]) == 1
            s2[f'u-{r}-{c_idx}'] = {'fill': YELLOW if keep else '#172136', 'o': 1 if keep else 0.35}
    sc.change(bi(f'Removing the smallest {pct_budget}% wherever they sit leaves scattered zeros: a dense matrix unit still runs all {dense_macs:,} steps.',
                 f'哪里权重小就去哪里的 {pct_budget}% 剪枝会留下零散空位：稠密矩阵单元仍要跑满 {dense_macs:,} 次。'), s2)

    # Step 3: Whole-unit (structured) pruning -> dropped columns vanish, survivors slide left into half-wide block
    x_s_left = cxs[1] - grid_w / 2
    half_grid_w = 2 * cw + gx
    s3 = {
        'hdr-u': {'fill': WHITE},
        'res-u': {'fill': RED},
        'hdr-s': {'fill': YELLOW},
        'box-s': {'width': half_grid_w + 8, 'stroke': YELLOW},
        'res-s': {'o': 1, 'fill': YELLOW},
    }
    for r in range(n_rows):
        for c_idx, col_j in enumerate(cols):
            if int(mk_u[r, col_j]) == 1:
                s3[f'u-{r}-{c_idx}'] = {'fill': PURPLE}
        # cols[0] and cols[2] are kept; cols[1] and cols[3] drop out
        s3[f's-{r}-0'] = {'x': x_s_left, 'fill': YELLOW}
        s3[f's-{r}-1'] = {'o': 0}
        s3[f's-{r}-2'] = {'x': x_s_left + cw + gx, 'fill': YELLOW}
        s3[f's-{r}-3'] = {'o': 0}
    sc.change(bi(f'Removing whole units drops entire columns, so the surviving columns pack into a half-wide dense block of {half_macs:,} steps.',
                 f'按整个单元移除会删掉整列，剩下的列拼成一半宽的稠密矩阵，运算减半至 {half_macs:,} 次。'), s3)

    # Step 4: 2:4 pattern -> in each group of 4 rows, keep 2 and pack them into the top 2 slots of that group
    s4 = {
        'hdr-s': {'fill': WHITE},
        'box-s': {'stroke': TEAL},
        'res-s': {'fill': TEAL},
        'hdr-t': {'fill': YELLOW},
        'box-t': {'stroke': YELLOW},
        'res-t': {'o': 1, 'fill': YELLOW},
    }
    for r in range(n_rows):
        s4[f's-{r}-0'] = {'fill': TEAL}
        s4[f's-{r}-2'] = {'fill': TEAL}
    for c_idx, col_j in enumerate(cols):
        for g_start in (0, 4):
            slot = 0
            for r in range(g_start, g_start + 4):
                if int(mk_24[r, col_j]) == 1:
                    s4[f't-{r}-{c_idx}'] = {'y': row_y(g_start + slot), 'fill': YELLOW}
                    slot += 1
                else:
                    s4[f't-{r}-{c_idx}'] = {'o': 0}
    sc.change(bi(f'Keeping the {keep_in_grp} largest in every group of {grp_sz} packs cleanly, letting GPUs with sparse matrix units run just {half_macs:,} steps.',
                 f'每 {grp_sz} 个相邻权重保留最大的 {keep_in_grp} 个能整齐压缩，让带稀疏矩阵单元的硬件只算 {half_macs:,} 次。'), s4)

    # Step 5: Takeaway
    s5 = {
        'hdr-t': {'fill': WHITE},
        'box-t': {'stroke': TEAL},
        'res-t': {'fill': TEAL},
    }
    for c_idx, col_j in enumerate(cols):
        for r in range(n_rows):
            if int(mk_24[r, col_j]) == 1:
                s5[f't-{r}-{c_idx}'] = {'fill': TEAL}
    sc.change(bi('Retraining can win back accuracy after pruning, but saving run time needs zeros in a regular pattern that hardware can skip.',
                 '剪枝后再重训可以找回一部分精度，但要真正省时间，置零必须排成硬件能跳过的规则形状。'), s5)

    return sc


dims['sparsity-patterns'] = scene_sparsity_patterns().write(OUT, 'sparsity-patterns')
print(json.dumps(dims))
