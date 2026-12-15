import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('epochs-steps')
train_epochs = ns['train_epochs']

res_kf = train_epochs(10, 4, 2, 2, drop_last=False, flush=True)
res_dl = train_epochs(10, 4, 2, 2, drop_last=True, flush=True)
res_kd = train_epochs(10, 4, 2, 2, drop_last=False, flush=False)

batches = [list(range(0, 4)), list(range(4, 8)), list(range(8, 10))]
b_means = [F(sum(b), len(b)) for b in batches]
naive_mean = sum(b_means) / len(b_means)
weighted_mean = F(sum(sum(b) for b in batches), sum(map(len, batches)))


def fmt_frac(v):
    return str(v).replace('-', '−')


def fmt_f(v, n=3):
    return f'{float(v):.{n}f}'.replace('-', '−')


OUT = R / 'public' / 'anim' / 'epochs-steps'
dims = {}

# Shared colour convention across both scenes:
# BLUE = keep+flush / microbatch bars, TEAL = example-weighted union mean,
# WHITE = drop_last, PURPLE = keep+discard, RED = naive equal average


def scene_example_weighted_accumulation():
    sc = Scene(bi('Weight batch means by example count',
                  '批量大小不同时应按样本数加权'), h=320)

    # Legend
    sc.rect('lg1-b', 16, 30, 11, 11, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 32, 40, bi('batch mean', '批均值'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 120, 36, 136, 36, color=RED, sw=2.2, dash='4 3', o=0)
    sc.text('lg2-t', 142, 40, bi('equal avg', '等权平均'), size=13, color=RED, weight=700, anchor='start', o=0)
    sc.line('lg3-l', 228, 36, 244, 36, color=TEAL, sw=2.2, o=0)
    sc.text('lg3-t', 250, 40, bi('weighted', '样本加权'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=164, h=124,
              xlim=(0.4, 3.6), ylim=(0.0, 10.0),
              xticks=[], yticks=[0, 2.5, 5, 7.5, 10],
              xlabel='', ylabel=bi('mean', '均值'), shown=False)

    y0 = ax.Y(0.0)
    bw = 26
    blabels = [bi('b1(4)', '批1(4)'), bi('b2(4)', '批2(4)'), bi('b3(2)', '批3(2)')]
    for idx, (bm, lbl) in enumerate(zip(b_means, blabels)):
        cx = ax.X(idx + 1)
        yv = ax.Y(float(bm))
        sc.line(f'xtk-{idx}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{idx}', cx, y0 + 17, lbl, size=13, color=GREY, weight=700, o=0)
        sc.rect(f'bm{idx}', cx - bw / 2, yv, bw, y0 - yv,
                fill=BLUE, stroke=WHITE, sw=0.8, rx=2, o=0)

    # Reference lines: naive (31/6) and weighted (9/2)
    sc.line('ln-naive', ax.X(0.4), ax.Y(float(naive_mean)), ax.X(3.6), ax.Y(float(naive_mean)),
            color=RED, sw=2.0, dash='4 3', o=0)
    sc.line('ln-wt', ax.X(0.4), ax.Y(float(weighted_mean)), ax.X(3.6), ax.Y(float(weighted_mean)),
            color=TEAL, sw=2.2, o=0)

    # Right summary card
    sc.rect('card', 220, 54, 172, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 72, bi('Targets 0..9 (4,4,2)', '目标 0..9 (4,4,2)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 98, bi(f'means: {fmt_frac(b_means[0])}, {fmt_frac(b_means[1])}, {fmt_frac(b_means[2])}', f'均值: {fmt_frac(b_means[0])}, {fmt_frac(b_means[1])}, {fmt_frac(b_means[2])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 306, 126, bi(f'equal: {fmt_frac(naive_mean)} ≈ {fmt_f(naive_mean)}', f'等权: {fmt_frac(naive_mean)} ≈ {fmt_f(naive_mean)}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 306, 154, bi(f'weighted: {fmt_frac(weighted_mean)} = {fmt_f(weighted_mean, 1)}', f'加权: {fmt_frac(weighted_mean)} = {fmt_f(weighted_mean, 1)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 306, 178, bi('Σ bⱼ gⱼ / Σ bⱼ', 'Σ bⱼ gⱼ / Σ bⱼ'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 306, 204, bi('Same fixed θ required', '需在相同固定 θ 求值'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Divide summed gradients by actual example count',
               '累加全部样本梯度后，除以实际使用的样本数'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Three batch means 3/2, 11/2, 17/2
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'bm0': {'o': 1, 'fill': YELLOW}, 'bm1': {'o': 1, 'fill': YELLOW}, 'bm2': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Splitting targets 0..9 into sizes 4, 4, and 2 gives batch target means {fmt_frac(b_means[0])}, {fmt_frac(b_means[1])}, and {fmt_frac(b_means[2])}.',
                 f'将目标 0..9 分成 4、4、2 条微批量，各批目标均值依次为 {fmt_frac(b_means[0])}、{fmt_frac(b_means[1])} 和 {fmt_frac(b_means[2])}。'), s1)

    # Step 2: Equal average differs from union mean
    sc.change(bi(f'Averaging the three batch means with equal weights gives {fmt_frac(naive_mean)} ≈ {fmt_f(naive_mean)}, which differs from the union mean.',
                 f'把三个批均值直接等权平均得到 {fmt_frac(naive_mean)} ≈ {fmt_f(naive_mean)}，与整体均值不同。'), {
        'bm0': {'fill': BLUE}, 'bm1': {'fill': BLUE}, 'bm2': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'ln-naive': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Example-weighted average recovers union mean 9/2 = 4.5
    sc.change(bi(f'Weighting by example count (Σ bⱼ gⱼ / Σ bⱼ) recovers the union mean {fmt_frac(weighted_mean)} = {fmt_f(weighted_mean, 1)} at fixed θ.',
                 f'按样本数加权（Σ bⱼ gⱼ / Σ bⱼ）才能在固定 θ 处恢复整体目标均值 {fmt_frac(weighted_mean)} = {fmt_f(weighted_mean, 1)}。'), {
        'ln-naive': {'stroke': RED}, 'r2': {'fill': RED},
        'lg3-l': {'o': 1}, 'lg3-t': {'o': 1},
        'ln-wt': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Summing example gradients and dividing by actual count makes a partial window update meaningful without pretending missing examples ran.',
                 '累加样本梯度再除以实际样本数，未满窗口也能得到有意义的更新，不必假装缺失样本已处理。'), {
        'ln-wt': {'stroke': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_tail_and_flush_policies():
    sc = Scene(bi('Three tail policies (N=10, B=4, K=2, E=2)',
                  'N=10、B=4、K=2、两轮下的三种尾部策略'), h=320)

    # Legend (BLUE=keep+flush, WHITE=drop_last, PURPLE=discard; TEAL reserved for weighted mean)
    sc.rect('lg1-b', 16, 30, 11, 11, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 32, 40, bi('keep+flush', '保留+执行'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 124, 30, 11, 11, fill=WHITE, stroke=GREY, sw=0.7, rx=2, o=0)
    sc.text('lg2-t', 140, 40, bi('drop_last', '丢弃尾批'), size=13, color=WHITE, weight=700, anchor='start', o=0)
    sc.rect('lg3-b', 228, 30, 11, 11, fill=PURPLE, stroke='none', rx=2, o=0)
    sc.text('lg3-t', 244, 40, bi('discard', '丢弃窗口'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=164, h=124,
              xlim=(0.4, 2.6), ylim=(0.0, 24.0),
              xticks=[], yticks=[0, 6, 12, 18, 24],
              xlabel='', ylabel=bi('examples', '样本数'), shown=False)

    y0 = ax.Y(0.0)
    for gid, xi, lbl in [('1', 1, bi('fetched', '送达')), ('2', 2, bi('used', '使用'))]:
        cx = ax.X(xi)
        sc.line(f'xtk-{gid}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{gid}', cx, y0 + 17, lbl, size=13, color=GREY, weight=700, o=0)

    bw = 16
    policies = [
        ('kf', res_kf, BLUE, WHITE, -bw - 2),
        ('dl', res_dl, WHITE, GREY, 0),
        ('kd', res_kd, PURPLE, WHITE, bw + 2),
    ]
    for key, res, col, scol, dx in policies:
        yf = ax.Y(res['fetched'])
        yu = ax.Y(res['used'])
        sc.rect(f'bf-{key}', ax.X(1) + dx - bw / 2, yf, bw, y0 - yf, fill=col, stroke=scol, sw=0.8, rx=2, o=0)
        sc.rect(f'bu-{key}', ax.X(2) + dx - bw / 2, yu, bw, y0 - yu, fill=col, stroke=scol, sw=0.8, rx=2, o=0)

    # Right summary card
    sc.rect('card', 220, 54, 172, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 72, bi('steps / final θ', '步数 / 终值 θ'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 95, bi(f'keep+flush: {res_kf["steps"]} steps', f'保留+执行: {res_kf["steps"]} 步'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 306, 114, f'20/20, θ≈{fmt_f(res_kf["theta"])}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 306, 140, bi(f'drop_last: {res_dl["steps"]} steps', f'丢弃尾批: {res_dl["steps"]} 步'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 306, 159, f'16/16, θ={fmt_f(res_dl["theta"])}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 306, 185, bi(f'discard: {res_kd["steps"]} steps', f'丢弃窗口: {res_kd["steps"]} 步'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r6', 306, 204, f'20/16 (−{res_kd["discarded_gradients"]}), θ={fmt_f(res_kd["theta"])}', size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Same 16 used examples, different stage & counters',
               '同样只用 16 条更新，但发生阶段与计数不同'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: keep+flush
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'bf-kf': {'o': 1, 'fill': YELLOW}, 'bu-kf': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Keeping and flushing tails runs {res_kf["microbatches"]} microbatches and {res_kf["steps"]} steps (sizes 8, 2, 8, 2), fetching and using {res_kf["used"]} examples (θ ≈ {fmt_f(res_kf["theta"])}).',
                 f'保留并执行尾部产生 {res_kf["microbatches"]} 微批量、{res_kf["steps"]} 步更新（8、2、8、2 条），送达并使用 {res_kf["used"]} 条，θ ≈ {fmt_f(res_kf["theta"])}。'), s1)

    # Step 2: drop_last
    sc.change(bi(f'Dropping the loader tail runs {res_dl["microbatches"]} microbatches and {res_dl["steps"]} steps (8, 8), fetching and using {res_dl["used"]} examples (θ = {fmt_f(res_dl["theta"])}).',
                 f'丢弃加载器尾批只产生 {res_dl["microbatches"]} 微批量、{res_dl["steps"]} 步更新（8、8 条），送达并使用 {res_dl["used"]} 条，θ = {fmt_f(res_dl["theta"])}。'), {
        'bf-kf': {'fill': BLUE}, 'bu-kf': {'fill': BLUE}, 'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'bf-dl': {'o': 1, 'fill': YELLOW}, 'bu-dl': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: keep+discard
    sc.change(bi(f'Keeping the loader tail but discarding partial windows fetches {res_kd["fetched"]} examples across {res_kd["microbatches"]} microbatches, uses {res_kd["used"]}, and discards {res_kd["discarded_gradients"]} examples.',
                 f'保留加载尾批但丢弃未满窗口，{res_kd["microbatches"]} 微批量送达 {res_kd["fetched"]} 条，但只用 {res_kd["used"]} 条更新，丢弃 {res_kd["discarded_gradients"]} 条样本。'), {
        'bf-dl': {'fill': WHITE}, 'bu-dl': {'fill': WHITE}, 'r3': {'fill': WHITE}, 'r4': {'fill': WHITE},
        'lg3-b': {'o': 1}, 'lg3-t': {'o': 1},
        'bf-kd': {'o': 1, 'fill': YELLOW}, 'bu-kd': {'o': 1, 'fill': YELLOW},
        'r5': {'o': 1, 'fill': YELLOW}, 'r6': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this fixed-order loop both omissions drop indices 8 and 9 and end at θ = 133/200, yet they happen at different stages with different counters.',
                 '在固定顺序下两种遗漏都排除了索引 8 和 9 并得到 θ = 133/200，但发生阶段与计数不同。'), {
        'bf-kd': {'fill': PURPLE}, 'bu-kd': {'fill': PURPLE}, 'r5': {'fill': PURPLE}, 'r6': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('example-weighted-accumulation', scene_example_weighted_accumulation),
                 ('tail-and-flush-policies', scene_tail_and_flush_policies)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
