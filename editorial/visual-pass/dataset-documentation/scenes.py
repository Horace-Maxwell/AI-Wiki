import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('dataset-documentation')
n = int(ns['n'])
region = ns['region']
age_missing = ns['age_missing']
text_id = ns['text_id']
total = int(ns['total'])
n_miss = len(ns['missing'])
n_unk = len(ns['unknown'])
n_ans = total - n_miss - n_unk

m_all_pct = float(age_missing.mean() * 100)
m_all_txt = '%.1f' % m_all_pct
m_north_pct = float(age_missing[region == 'north'].mean() * 100)
m_south_pct = float(age_missing[region == 'south'].mean() * 100)
m_coast_pct = float(age_missing[region == 'coast'].mean() * 100)

claimed_dup = int(ns['claimed']['duplicates'])
real_dup = int(n - len(np.unique(text_id)))

OUT = R / 'public' / 'anim' / 'dataset-documentation'
dims = {}


def scene_datasheet_audit():
    sc = Scene(bi('What a datasheet reveals in the data',
                  '数据表如何揭开数据集的隐藏缺口'), h=288)

    # Top: 23-field datasheet completeness bar
    x0_top, w_top = 24, 352
    w_ans = w_top * (n_ans / total) - 3
    w_unk = w_top * (n_unk / total) - 3
    w_mis = w_top * (n_miss / total)

    sc.text('top-lbl', 200, 26,
            bi(f'Sheet: {n_ans}/{total} filled, {n_unk} unknown, {n_miss} blank ✗',
               f'数据表：{total} 项必填，{n_ans} 已填，{n_unk} 未知，{n_miss} 漏填 ✗'),
            size=13, color=WHITE, weight=700, o=0)
    sc.rect('seg-ans', x0_top, 36, w_ans, 14, fill=BLUE, rx=3, o=0)
    sc.rect('seg-unk', x0_top + w_ans + 3, 36, w_unk, 14, fill=PURPLE, rx=3, o=0)
    sc.rect('seg-mis', x0_top + w_ans + w_unk + 6, 36, w_mis, 14, fill=RED, rx=3, o=0)

    # Middle: Missing reviewer age by subgroup
    bx, bw_max, p_max = 92, 212, 36.0

    def bw(pct):
        return max(2.0, bw_max * (pct / p_max))

    x_ov = bx + bw(m_all_pct)
    sc.text('ov-lbl', x_ov + 44, 78,
            bi(f'Overall missing: {m_all_txt}%', f'总体年龄缺失：{m_all_txt}%'),
            size=13, color=GREY, weight=600, o=0)
    sc.line('ov-ln', x_ov, 85, x_ov, 194, color=GREY, sw=1.5, dash='4 3', o=0)

    rows_cfg = [
        ('n', bi('North', '北部'), m_north_pct, 102, BLUE),
        ('s', bi('South', '南部'), m_south_pct, 136, BLUE),
        ('c', bi('Coast', '沿海'), m_coast_pct, 170, RED),
    ]
    for key, r_lbl, pct, ry, col in rows_cfg:
        sc.text(f'rl-{key}', bx - 10, ry + 13, r_lbl, size=13, color=WHITE, anchor='end', weight=600, o=0)
        sc.rect(f'rbg-{key}', bx, ry, bw_max, 17, fill='#1b273d', rx=4, o=0)
        sc.rect(f'rfg-{key}', bx, ry, bw(m_all_pct), 17, fill=BLUE, rx=4, o=0)
        suf = ' ✗' if key == 'c' else ''
        vx = max(bx + bw(pct) + 8, x_ov + 7) if key == 'n' else bx + bw(pct) + 8
        sc.text(f'rv-{key}', vx, ry + 13, f'{pct:.1f}%{suf}',
                size=13, color=col, anchor='start', weight=700, o=0)

    # Claim audit line
    sc.text('claim-t', 200, 222,
            bi(f'Typed: {claimed_dup} duplicates → Computed: {real_dup} ✗',
               f'手写声称：{claimed_dup} 条重复 → 实测：{real_dup} 条 ✗'),
            size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 242, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 242 + 17 + 5,
            bi('Compute the counts; write the human reasons',
               '能算的用代码核实，背后的理由由人写清'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Datasheet completeness check
    sc.change(bi(f'Out of {total} required datasheet questions, {n_ans} are answered, {n_unk} say unknown, and {n_miss} key fields (yellow) are blank.',
                 f'{total} 项数据表必填问题中，{n_ans} 项已答，{n_unk} 项标为未知，另有 {n_miss} 项（黄色）漏填。'), {
        'top-lbl': {'o': 1, 'fill': YELLOW},
        'seg-ans': {'o': 1},
        'seg-unk': {'o': 1},
        'seg-mis': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Overall missing age rate looks harmless (8.7%)
    s2 = {
        'top-lbl': {'fill': WHITE},
        'seg-mis': {'fill': RED},
        'ov-lbl': {'o': 1, 'fill': YELLOW},
        'ov-ln': {'o': 1, 'stroke': YELLOW},
    }
    for key, _, _, _, _ in rows_cfg:
        s2[f'rl-{key}'] = {'o': 1}
        s2[f'rbg-{key}'] = {'o': 1}
        s2[f'rfg-{key}'] = {'o': 1, 'width': bw(m_all_pct), 'fill': YELLOW}
    sc.change(bi(f'In these {n} made-up reviews, reviewer age is missing in only {m_all_txt}% of rows—one overall rate that looks harmless.',
                 f'在这 {n} 条虚构评论中，年龄总体只缺失 {m_all_txt}%——只看总体平均似乎无伤大雅。'), s2)

    # Step 3: Morph bars into subgroup missing rates (4.3%, 10.0%, 31.5%)
    sc.change(bi(f'Splitting by region exposes a hidden gap: coastal reviews miss age {m_coast_pct:.1f}% of the time, versus {m_north_pct:.1f}% in the north.',
                 f'按地区拆开后缺口暴露：沿海评论的年龄缺失率高达 {m_coast_pct:.1f}%，而北部仅为 {m_north_pct:.1f}%。'), {
        'ov-lbl': {'fill': GREY},
        'ov-ln': {'stroke': GREY},
        'rfg-n': {'width': bw(m_north_pct), 'fill': BLUE},
        'rv-n': {'o': 1},
        'rfg-s': {'width': bw(m_south_pct), 'fill': BLUE},
        'rv-s': {'o': 1},
        'rfg-c': {'width': bw(m_coast_pct), 'fill': YELLOW},
        'rv-c': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Catch typed claim mismatch (0 vs 30 duplicates)
    sc.change(bi(f'Checking the data also catches typing errors: the sheet claimed {claimed_dup} duplicates, while the table holds {real_dup}.',
                 f'核对数据还能揪出手写错误：文档声称有 {claimed_dup} 条重复评论，表中实际查出 {real_dup} 条。'), {
        'rfg-c': {'fill': RED},
        'rv-c': {'fill': RED},
        'claim-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Good documentation pairs computed subgroup numbers with human answers about purpose, consent, and limits.',
                 '好的数据集文档既用程序算准子群体统计量，也由人写清用途、知情同意与限制。'), {
        'claim-t': {'fill': RED},
        'bar': {'o': 1},
        'bt': {'o': 1},
    })
    return sc


for name, fn in [('datasheet-audit', scene_datasheet_audit)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
