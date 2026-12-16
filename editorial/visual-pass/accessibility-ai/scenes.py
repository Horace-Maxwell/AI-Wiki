import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('accessibility-ai')
res = ns['res']
wer = ns['wer']
both_wer = float(ns['both']) * 100.0                    # 18.0

typ0 = np.array([wer(p) for p in res['typical'][0]]) * 100.0
atyp0 = np.array([wer(p) for p in res['atypical'][0]]) * 100.0
atyp50 = np.array([wer(p) for p in res['atypical'][50]]) * 100.0

med_typ0 = float(np.median(typ0))                       # 5.0
med_atyp0 = float(np.median(atyp0))                     # 29.2
med_atyp50 = float(np.median(atyp50))                   # 9.0
rel_red = round((med_atyp0 - med_atyp50) / med_atyp0 * 100)  # 69

n_spk = len(atyp0)                                      # 20
over10_0 = int(np.sum(atyp0 > 10.0))                    # 20
over10_50 = int(np.sum(atyp50 > 10.0))                  # 8
target_pct = 10

OUT = R / 'public' / 'anim' / 'accessibility-ai'
dims = {}


def scene_pooled_vs_personalized_wer():
    sc = Scene(bi('Why one average hides disabled users',
                  '为什么单一平均分会掩盖残障用户'), h=292)

    bx, bw, max_pct = 142, 178, 35.0
    x_thr = bx + bw * (target_pct / max_pct)
    vx = bx + bw + 8

    # Vertical 10% target line across the three error bars
    sc.line('thr', x_thr, 30, x_thr, 148, color=TEAL, width=1.4, dash='4 3', o=0)
    sc.text('thr-lbl', x_thr, 22, bi(f'{target_pct}% goal', f'{target_pct}% 目标线'),
            size=13, color=TEAL, weight=700, o=0)

    # Row 1: All 40 speakers pooled WER (18.0%)
    w_pool = bw * (both_wer / max_pct)
    sc.text('p-lbl', 18, 52, bi('All 40 pooled', '40 人汇总均值'),
            size=13, color=GREY, anchor='start', o=0)
    sc.rect('p-tr', bx, 39, bw, 16, fill='#172136', rx=3, o=0)
    sc.rect('p-bar', bx, 39, w_pool, 16, fill=GREY, rx=3, o=0)
    sc.text('p-val', vx, 52, f'{both_wer:.1f}%',
            size=13, color=GREY, anchor='start', weight=700, o=0)

    # Row 2: Typical group median WER (5.0%)
    w_typ = bw * (med_typ0 / max_pct)
    sc.text('t-lbl', 18, 92, bi('Typical median', '典型组中位数'),
            size=13, color=GREY, anchor='start', o=0)
    sc.rect('t-tr', bx, 79, bw, 16, fill='#172136', rx=3, o=0)
    sc.rect('t-bar', bx, 79, w_typ, 16, fill=TEAL, rx=3, o=0)
    sc.text('t-val', vx, 92, f'✓ {med_typ0:.1f}%',
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Row 3: Atypical group median WER (29.2% -> 9.0% after 50 phrases)
    w_at0 = bw * (med_atyp0 / max_pct)
    w_at50 = bw * (med_atyp50 / max_pct)
    sc.text('a-lbl', 18, 132, bi('Atypical median', '非典型组中位数'),
            size=13, color=GREY, anchor='start', o=0)
    sc.rect('a-tr', bx, 119, bw, 16, fill='#172136', rx=3, o=0)
    sc.rect('a-bar', bx, 119, w_at0, 16, fill=RED, rx=3, o=0)
    sc.text('a-val', vx, 132, f'✗ {med_atyp0:.1f}%',
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Row 4: Tail indicator — how many atypical speakers exceed 10% WER (20 dots)
    sc.text('tail-lbl', 18, 182,
            bi(f'Atypical > {target_pct}%: {over10_0}/{n_spk}',
               f'非典型组高于 {target_pct}%：{over10_0}/{n_spk} 人'),
            size=13, color=RED, anchor='start', weight=700, o=0)
    for i in range(n_spk):
        sc.circle(f'sp-{i}', 18 + i * 18, 206, 5.2, fill='#2b1d28', stroke=RED, sw=1.3, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 238, 368, 34, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 238 + 17 + 5,
            bi('Build and score tools with actual users',
               '用真实用户的数据训练，并按群体与尾部评测'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Pooled WER (18.0%) hides both groups
    sc.step(bi(f'Pooled across all 40 synthetic speakers, the word error rate is {both_wer:.1f}%—a single average that describes neither group.',
               f'把全部 40 位合成说话人混在一起算，总词错误率是 {both_wer:.1f}%——这个平均数谁也代表不了。'),
            p__lbl={'o': 1, 'fill': YELLOW}, p__tr={'o': 1},
            p__bar={'o': 1, 'fill': YELLOW},
            p__val={'o': 1, 'fill': YELLOW})

    # Step 2: Split groups -> 5.0% typical median vs 29.2% atypical median (20/20 above 10%)
    s2 = {
        'p-lbl': {'fill': GREY}, 'p-bar': {'fill': DIM}, 'p-val': {'fill': GREY},
        'thr': {'o': 1}, 'thr-lbl': {'o': 1},
        't-lbl': {'o': 1}, 't-tr': {'o': 1}, 't-bar': {'o': 1}, 't-val': {'o': 1},
        'a-lbl': {'o': 1, 'fill': YELLOW}, 'a-tr': {'o': 1},
        'a-bar': {'o': 1, 'fill': YELLOW},
        'a-val': {'o': 1, 'fill': YELLOW},
        'tail-lbl': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_spk):
        s2[f'sp-{i}'] = {'o': 1}
    sc.change(bi(f'Splitting groups reveals a {med_typ0:.1f}% median error for typical speech versus {med_atyp0:.1f}% for atypical speech, with all {n_spk} above {target_pct}%.',
                 f'分组后差距立现：典型组中位数仅 {med_typ0:.1f}%，非典型组却高达 {med_atyp0:.1f}%，{n_spk} 人全部超过 {target_pct}%。'), s2)

    # Step 3: Per-speaker adaptation (50 phrases) cuts atypical median by 69% to 9.0%
    s3 = {
        'a-lbl': {'fill': GREY},
        'a-bar': {'width': w_at50, 'fill': YELLOW},
        'a-val': {'text': f'✓ {med_atyp50:.1f}%', 'fill': YELLOW},
        'tail-lbl': {'text': bi(f'Atypical > {target_pct}%: {over10_50}/{n_spk}',
                                f'非典型组高于 {target_pct}%：{over10_50}/{n_spk} 人'),
                     'fill': GREY},
    }
    for i in range(n_spk - over10_50):
        s3[f'sp-{i}'] = {'fill': TEAL, 'stroke': TEAL}
    sc.change(bi(f'Adapting to 50 sample phrases per speaker cuts the atypical median by {rel_red}% down to {med_atyp50:.1f}%, below the {target_pct}% line.',
                 f'用每人 50 条样本语句做个性化适应后，非典型组中位数下降 {rel_red}% 至 {med_atyp50:.1f}%，跨过 {target_pct}% 目标线。'), s3)

    # Step 4: Highlight the 8/20 speakers still above 10% (why medians still hide the tail)
    s4 = {
        'a-bar': {'fill': TEAL}, 'a-val': {'fill': TEAL},
        'tail-lbl': {'fill': YELLOW},
    }
    for i in range(n_spk - over10_50, n_spk):
        s4[f'sp-{i}'] = {'fill': YELLOW, 'stroke': YELLOW, 'r': 6.0}
    sc.change(bi(f'Yet {over10_50} of {n_spk} atypical speakers stay above {target_pct}% because random errors persist, showing why medians still hide the tail.',
                 f'但 {n_spk} 人中仍有 {over10_50} 人高于 {target_pct}%（随机错误无法靠记忆消除），说明单看中位数仍会漏掉尾部用户。'), s4)

    # Step 5: Takeaway
    s5 = {'tail-lbl': {'fill': RED}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in range(n_spk - over10_50, n_spk):
        s5[f'sp-{i}'] = {'fill': '#2b1d28', 'stroke': RED, 'r': 5.2}
    sc.change(bi('Accessibility systems only serve disabled users when data, personalisation and evaluation include those users directly.',
                 '无障碍系统只有直接纳入目标用户的数据、个性化和分层评测，才能真正服务好需要它的人。'), s5)

    return sc


dims['pooled-vs-personalized-wer'] = scene_pooled_vs_personalized_wer().write(OUT, 'pooled-vs-personalized-wer')
print(json.dumps(dims))
