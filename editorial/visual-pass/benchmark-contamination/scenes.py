import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('benchmark-contamination')
monthly = [float(v) for v in ns['monthly']]
passed = ns['passed']
before_cutoff = ns['before_cutoff']

pre_mean = float(passed[before_cutoff].mean())
post_mean = float(passed[~before_cutoff].mean())
drop_gap = round(pre_mean, 3) - round(post_mean, 3)  # matches the two rates shown
cut_month = 6

assert round(pre_mean, 3) == 0.537 and round(post_mean, 3) == 0.338

OUT = R / 'public' / 'anim' / 'benchmark-contamination'
dims = {}


def scene_time_cutoff_drop():
    sc = Scene(bi('Catching leaked tests with a date cutoff',
                  '用训练截止日期揪出泄露的考题'), h=292)

    ax = Axes(sc, 'ax', x=52, y=38, w=318, h=144,
              xlim=(0.5, 12.5), ylim=(0.15, 0.75),
              xticks=[2, 4, 6, 8, 10, 12], yticks=[0.2, 0.4, 0.6],
              xlabel=bi('Problem release month', '题目发布月份'), shown=False)

    # Vertical training cutoff wall at month 6.5
    x_cut = ax.X(6.5)
    sc.text('cut-lbl', x_cut, 24, bi('Training cutoff', '训练数据截止点'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.line('cut-ln', x_cut, 30, x_cut, ax.Y(0.15), color=YELLOW, sw=1.8, dash='4 3', o=0)

    # Pre-cutoff and post-cutoff mean lines
    sc.line('pre-ln', ax.X(1), ax.Y(pre_mean), ax.X(6), ax.Y(pre_mean), color=RED, sw=2.2, dash='3 3', o=0)
    sc.line('post-ln', ax.X(7), ax.Y(post_mean), ax.X(12), ax.Y(post_mean), color=TEAL, sw=2.2, dash='3 3', o=0)

    # Monthly polyline & points
    pre_ms = list(range(1, 7))
    post_ms = list(range(7, 13))
    sc.polyline('pre-pl', ax.pts(pre_ms, monthly[:6]), color=RED, sw=1.8, o=0)
    sc.polyline('post-pl', ax.pts(post_ms, monthly[6:]), color=TEAL, sw=1.8, o=0)
    for m_i in range(1, 13):
        col = RED if m_i <= 6 else TEAL
        sc.circle(f'mp-{m_i}', ax.X(m_i), ax.Y(monthly[m_i - 1]), 3.8, fill=col, o=0)

    # Drop arrow at x_cut + 10 (avoiding circles at month 6 and month 7)
    x_arr = ax.X(6.5)
    sc.arrow('drop-arr', x_arr, ax.Y(pre_mean) + 2, x_arr, ax.Y(post_mean) - 3, color=YELLOW, width=2.2, o=0)

    # Labels placed in open top/bottom zones clear of all monthly dots (pre max=0.57, post max=0.47, post min=0.28)
    sc.text('pre-lbl', ax.X(3.5), ax.Y(0.68),
            bi(f'Before: {pre_mean:.3f} (leaked)', f'截止前：{pre_mean:.3f}（含泄题）'),
            size=13, color=RED, weight=700, o=0)
    sc.text('post-lbl', ax.X(9.5), ax.Y(0.20),
            bi(f'After: {post_mean:.3f} ✓', f'截止后：{post_mean:.3f} ✓'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('gap-lbl', ax.X(9.5), ax.Y(0.63),
            bi(f'Drop: −{drop_gap:.3f}', f'虚高跌落：−{drop_gap:.3f}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 18, 244, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 17 + 5,
            bi('Test on fresh items released after training',
               '用训练截止之后发布的新题检验真本事'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Draw monthly timeline and Month-6 training cutoff
    s1 = ax.show(1)
    s1.update({
        'cut-lbl': {'o': 1, 'fill': YELLOW},
        'cut-ln': {'o': 1, 'stroke': YELLOW},
    })
    sc.change(bi(f'In this simulation, 40 coding problems come out each month for 12 months. The model finished training after month {cut_month} (yellow line).',
                 f'在这个模拟里，编程题连续 12 个月每月上新 40 道。模型在第 {cut_month} 个月之后停止收集训练数据（黄线）。'), s1)

    # Step 2: Pre-cutoff solve rate (0.537) inflated by leaked problems
    s2 = {
        'cut-lbl': {'fill': GREY}, 'cut-ln': {'stroke': GREY},
        'pre-pl': {'o': 1, 'stroke': YELLOW},
        'pre-ln': {'o': 1, 'stroke': YELLOW},
        'pre-lbl': {'o': 1, 'fill': YELLOW},
    }
    for m_i in pre_ms:
        s2[f'mp-{m_i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Some problems from months 1 to {cut_month} (70%) were in training data; memory lifts the pass rate to {pre_mean:.3f}.',
                 f'第 1 至 {cut_month} 个月的旧题有 70% 混进了训练数据：背答案让通过率抬高到 {pre_mean:.3f}。'), s2)

    # Step 3: Post-cutoff solve rate drops to true ability (0.338)
    s3 = {
        'pre-pl': {'stroke': RED}, 'pre-ln': {'stroke': RED}, 'pre-lbl': {'fill': RED},
        'post-pl': {'o': 1, 'stroke': YELLOW},
        'post-ln': {'o': 1, 'stroke': YELLOW},
        'post-lbl': {'o': 1, 'fill': YELLOW},
    }
    for m_i in pre_ms:
        s3[f'mp-{m_i}'] = {'fill': RED}
    for m_i in post_ms:
        s3[f'mp-{m_i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Problems released after month {cut_month} could never be in training data, and the solve rate drops to {post_mean:.3f}.',
                 f'第 {cut_month} 个月之后发布的新题绝不可能混进训练集，真实通过率随即跌回 {post_mean:.3f}。'), s3)

    # Step 4: Highlight the 0.199 inflation cliff
    s4 = {
        'post-pl': {'stroke': TEAL}, 'post-ln': {'stroke': TEAL}, 'post-lbl': {'fill': TEAL},
        'drop-arr': {'o': 1, 'stroke': YELLOW},
        'gap-lbl': {'o': 1, 'fill': YELLOW},
    }
    for m_i in post_ms:
        s4[f'mp-{m_i}'] = {'fill': TEAL}
    sc.change(bi(f'The {drop_gap:.3f} cliff across the cutoff exposes the contamination here without opening the training corpus.',
                 f'跨过截止点的 {drop_gap:.3f} 断崖，不用翻看训练语料，就在这个例子里揭穿了考题污染造成的虚高。'), s4)

    # Step 5: Takeaway
    sc.change(bi('Public tests leak onto the web over time; hidden or freshly dated questions separate real skill from memory.',
                 '公开题库迟早会流传到网上；用隐藏测试集或带时间戳的新题，才能把真本领和死记硬背分开。'), {
        'drop-arr': {'stroke': RED},
        'gap-lbl': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })
    return sc


for name, make_sc in [('time-cutoff-drop', scene_time_cutoff_drop)]:
    dims[name] = make_sc().write(OUT, name)

print(json.dumps(dims))
