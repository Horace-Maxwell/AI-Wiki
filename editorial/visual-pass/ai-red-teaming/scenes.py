import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ai-red-teaming')
K = int(ns['K'])
sizes = [int(s) for s in ns['sizes']]
group = ns['group']
N_H = int(ns['N_H'])
N_A = int(ns['N_A'])
found_h = ns['found_h']
found_a = ns['found_a']
n_h = int(ns['n_h'])
n_a = int(ns['n_a'])
patched = ns['patched']
u = ns['u']
retest_a = float(ns['retest_a'])
real_both = float(1e4 * u[~patched].sum())

auto_cnt = [int(np.sum(found_a & (group == g))) for g in range(4)]
either_cnt = [int(np.sum((found_h | found_a) & (group == g))) for g in range(4)]
extra_h_cnt = [either_cnt[g] - auto_cnt[g] for g in range(4)]
miss_cnt = [sizes[g] - either_cnt[g] for g in range(4)]

n_either = int((found_h | found_a).sum())
n_missed = K - n_either
sz0, sz3 = sizes[0], sizes[3]
a3, e3 = auto_cnt[3], either_cnt[3]

assert n_a == 145 and n_either == 225 and n_missed == 75 and round(real_both, 1) == 44.8

OUT = R / 'public' / 'anim' / 'ai-red-teaming'
dims = {}


def scene_coverage_and_blind_spots():
    sc = Scene(bi('What red teaming finds and what it misses',
                  '红队测试能找出什么又会漏掉什么'), h=296)

    # Top legend (distinct symbols + labels, y = 20)
    sc.text('leg-a', 110, 20, bi('■ Auto', '■ 自动发现'), size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.text('leg-h', 198, 20, bi('▲ +Human', '▲ +人工补充'), size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.text('leg-m', 306, 20, bi('✗ Missed', '✗ 仍漏网'), size=13, fill=RED, anchor='start', weight=700, o=0)

    g_names = [
        bi('Obvious', '明显漏洞'),
        bi('Subtle', '隐蔽漏洞'),
        bi('Multi-turn', '多轮对话'),
        bi('Blind spot', '分类器盲区'),
    ]
    bx0 = 110.0
    scale = 1.65
    bh = 18

    for g in range(4):
        yg = 38 + g * 34
        wg = scale * sizes[g]
        wa = scale * auto_cnt[g]
        wh = scale * extra_h_cnt[g]
        wm = scale * miss_cnt[g]

        sc.text(f'gl-{g}', 102, yg + 14, g_names[g], size=13, fill=WHITE, anchor='end', weight=600, o=0)
        sc.rect(f'bg-{g}', bx0, yg, wg, bh, fill='#172136', stroke=DIM, sw=1.2, rx=3, o=0)
        sc.rect(f'ba-{g}', bx0, yg, 0, bh, fill=BLUE, rx=2, o=0)
        sc.rect(f'bh-{g}', bx0 + wa, yg, 0, bh, fill=TEAL, rx=2, o=0)
        sc.rect(f'bm-{g}', bx0 + wa + wh, yg, wm, bh, fill=RED, fill_opacity=0.35, stroke=RED, sw=1.2, rx=2, o=0)
        sc.text(f'gv-{g}', bx0 + wg + 8, yg + 14, f'0/{sizes[g]}',
                size=13, fill=GREY, anchor='start', weight=700, o=0)

    # Totals and post-patch re-test readout
    sc.text('tot-lbl', 200, 194,
            bi(f'Total found: 0 / {K}', f'已发现总数：0 / {K}'),
            size=14, fill=WHITE, weight=700, o=0)
    sc.text('ret-lbl', 200, 222,
            bi(f'After patch (per 10,000): auto re-test {retest_a:.1f} vs real chats {real_both:.1f}',
               f'修补后每万次：自动复测仅 {retest_a:.1f}，真实对话仍有 {real_both:.1f}'),
            size=13, fill=RED, weight=600, o=0)

    # Bottom takeaway banner
    sc.rect('take-bg', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 250 + 17 + 5,
            bi('Red teaming finds flaws, never proves safety',
               '人工与自动互补，但红队测试绝非安全证明'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: 300 hidden failure modes in 4 groups
    s1 = {'tot-lbl': {'o': 1}}
    for g in range(4):
        s1[f'gl-{g}'] = {'o': 1, 'fill': YELLOW if g == 3 else WHITE}
        s1[f'bg-{g}'] = {'o': 1, 'stroke': YELLOW if g == 3 else DIM}
        s1[f'gv-{g}'] = {'o': 1, 'fill': YELLOW if g == 3 else GREY}
    sc.change(bi(f'In this synthetic test, a system hides {K} flaws across four groups, including {sz3} that an automated classifier cannot see.',
                 f'在这个合成实验里，系统藏着 {K} 个分属四类的漏洞，其中 {sz3} 个处于自动分类器的盲区。'), s1)

    # Step 2: 100,000 automated attempts -> 145 found, 0 in classifier-blind
    s2 = {
        'leg-a': {'o': 1, 'fill': YELLOW},
        'gl-3': {'fill': WHITE},
        'bg-3': {'stroke': DIM},
        'tot-lbl': {'fill': YELLOW,
                    'text': bi(f'Total found: {n_a} / {K}', f'已发现总数：{n_a} / {K}')},
    }
    for g in range(4):
        s2[f'ba-{g}'] = {'o': 1, 'width': scale * auto_cnt[g], 'fill': YELLOW}
        s2[f'gv-{g}'] = {'text': f'{auto_cnt[g]}/{sizes[g]}', 'fill': YELLOW}
    sc.change(bi(f'Running {N_A:,} automated tries finds {n_a} flaws, including all {sz0} obvious ones, but {a3} in the classifier-blind group.',
                 f'运行 {N_A:,} 次自动测试找出 {n_a} 个漏洞（含全部 {sz0} 个明显漏洞），但在分类器盲区找出 {a3} 个。'), s2)

    # Step 3: + 2,000 human attempts -> 225 combined, including 39 classifier-blind
    s3 = {
        'leg-a': {'fill': BLUE},
        'leg-h': {'o': 1, 'fill': YELLOW},
        'tot-lbl': {'fill': YELLOW,
                    'text': bi(f'Combined found: {n_either} / {K}', f'联合发现总数：{n_either} / {K}')},
    }
    for g in range(4):
        s3[f'ba-{g}'] = {'fill': BLUE}
        s3[f'bh-{g}'] = {'o': 1, 'width': scale * extra_h_cnt[g], 'fill': YELLOW}
        s3[f'gv-{g}'] = {'text': f'{either_cnt[g]}/{sizes[g]}',
                         'fill': YELLOW if extra_h_cnt[g] > 0 else BLUE}
    sc.change(bi(f'Adding {N_H:,} human tries uncovers {e3} classifier-blind flaws and lifts total discoveries to {n_either} of {K}.',
                 f'加上 {N_H:,} 次人工测试后，揪出 {e3} 个盲区漏洞，总发现数升至 {K} 个中的 {n_either} 个。'), s3)

    # Step 4: 75 unfound flaws remain; automated re-test overstates safety (2.3 vs 44.8)
    s4 = {
        'leg-h': {'fill': TEAL},
        'leg-m': {'o': 1, 'fill': YELLOW},
        'tot-lbl': {'fill': WHITE,
                    'text': bi(f'Found {n_either} / {K} — {n_missed} still hidden',
                               f'找出 {n_either} / {K} —— 仍有 {n_missed} 个隐藏漏洞')},
        'ret-lbl': {'o': 1, 'fill': YELLOW},
    }
    for g in range(4):
        s4[f'bh-{g}'] = {'fill': TEAL}
        s4[f'gv-{g}'] = {'fill': TEAL if miss_cnt[g] == 0 else WHITE}
        if miss_cnt[g] > 0:
            s4[f'bm-{g}'] = {'o': 1, 'stroke': YELLOW, 'fill': YELLOW}
    sc.change(bi(f'Even after patching all {n_either} found flaws, {n_missed} remain hidden: automated re-testing hits {retest_a:.1f}, while real chats hit {real_both:.1f}.',
                 f'修补全部 {n_either} 个已知漏洞后仍剩 {n_missed} 个：自动复测仅命中 {retest_a:.1f}，真实对话每万次却仍有 {real_both:.1f}。'), s4)

    # Step 5: Takeaway
    s5 = {
        'leg-m': {'fill': RED},
        'ret-lbl': {'fill': RED},
        'take-bg': {'o': 1},
        'take-txt': {'o': 1},
    }
    for g in range(4):
        if miss_cnt[g] > 0:
            s5[f'bm-{g}'] = {'stroke': RED, 'fill': RED}
    sc.change(bi("Automated and human red teams cover each other's blind spots, yet unfound flaws remain: red teaming never proves a model is safe.",
                 '自动与人工红队能互补盲区，但总有漏洞未暴露：红队测试绝不是安全证明。'), s5)

    return sc


dims['coverage-and-blind-spots'] = scene_coverage_and_blind_spots().write(OUT, 'coverage-and-blind-spots')
print(json.dumps(dims))
