import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('epochs-steps')
train_epochs = ns['train_epochs']

n_ex, b_sz, k_acc, n_ep = 10, 4, 2, 2
res_kf = train_epochs(n_ex, b_sz, k_acc, n_ep, drop_last=False, flush=True)
res_dl = train_epochs(n_ex, b_sz, k_acc, n_ep, drop_last=True, flush=True)
res_kd = train_epochs(n_ex, b_sz, k_acc, n_ep, drop_last=False, flush=False)

batches = [list(range(0, 4)), list(range(4, 8)), list(range(8, 10))]
b_sizes = [len(b) for b in batches]
n_targets = sum(b_sizes)
b_means = [F(sum(b), len(b)) for b in batches]
naive_mean = sum(b_means) / len(b_means)
weighted_mean = F(sum(sum(b) for b in batches), n_targets)


def fmt_frac(v):
    return str(v).replace('-', '−')


def fmt_f(v, n=3):
    return f'{float(v):.{n}f}'.replace('-', '−')


OUT = R / 'public' / 'anim' / 'epochs-steps'
dims = {}

# Shared colour convention across both scenes:
# BLUE = update tail / microbatch bars, TEAL = example-weighted union mean,
# WHITE = drop tail, PURPLE = drop leftover, RED = naive equal average


def scene_example_weighted_accumulation():
    sc = Scene(bi('Unequal batches need weighting by size',
                  '批量大小不同时，按样本数加权'), h=320)

    # Legend
    sc.rect('lg1-b', 16, 30, 11, 11, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 31, 40, bi('batch mean', '各批均值'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 118, 36, 134, 36, color=RED, sw=2.2, dash='4 3', o=0)
    sc.text('lg2-t', 139, 40, bi('equal weight', '等权平均'), size=13, color=RED, weight=700, anchor='start', o=0)
    sc.line('lg3-l', 234, 36, 250, 36, color=TEAL, sw=2.2, o=0)
    sc.text('lg3-t', 255, 40, bi('by item count', '按样本数加权'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=44, y=72, w=162, h=124,
              xlim=(0.4, 3.6), ylim=(0.0, 10.0),
              xticks=[], yticks=[0, 2.5, 5, 7.5, 10],
              xlabel='', ylabel=bi('mean', '均值'), shown=False)

    y0 = ax.Y(0.0)
    bw = 26
    blabels = [bi(f'size {sz}', f'{sz} 条') for sz in b_sizes]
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
    sc.rect('card', 216, 54, 176, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 304, 72, bi(f'{n_targets} targets (0 to 9)', f'{n_targets} 个目标值（0 到 9）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 304, 98, bi(f'means: {fmt_frac(b_means[0])}, {fmt_frac(b_means[1])}, {fmt_frac(b_means[2])}',
                               f'各批均值：{fmt_frac(b_means[0])}、{fmt_frac(b_means[1])}、{fmt_frac(b_means[2])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 304, 126, bi(f'equal ({fmt_frac(naive_mean)}): {fmt_f(naive_mean)}',
                               f'等权（{fmt_frac(naive_mean)}）：{fmt_f(naive_mean)}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 304, 154, bi(f'by count ({fmt_frac(weighted_mean)}): {fmt_f(weighted_mean, 1)}',
                               f'按样本数（{fmt_frac(weighted_mean)}）：{fmt_f(weighted_mean, 1)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 304, 178, bi('sum all ÷ items used', '总和 ÷ 实际样本数'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 304, 204, bi('at fixed model weight', '需在同一模型参数下'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 280,
            bi('Sum item gradients, then divide by items used',
               '累加各样本梯度，再除以实际使用的样本数'),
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
    sc.change(bi(f'In this made-up example, ten targets split into batches of {b_sizes[0]}, {b_sizes[1]}, and {b_sizes[2]}; the short tail batch has the highest average ({fmt_frac(b_means[2])}).',
                 f'在这个虚构例子里，十个目标值分成 {b_sizes[0]}、{b_sizes[1]}、{b_sizes[2]} 三批，末尾短批的均值最高（{fmt_frac(b_means[2])}）。'), s1)

    # Step 2: Equal average differs from union mean
    sc.change(bi(f'Averaging the three batch means equally gives the {b_sizes[2]}-item batch a full vote, pulling the result up to {fmt_frac(naive_mean)} (about {fmt_f(naive_mean)}).',
                 f'把三个批均值直接等权平均，会让仅 {b_sizes[2]} 条的短批占同样权重，把结果拉高到 {fmt_frac(naive_mean)}（约 {fmt_f(naive_mean)}）。'), {
        'bm0': {'fill': BLUE}, 'bm1': {'fill': BLUE}, 'bm2': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'ln-naive': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Example-weighted average recovers union mean 9/2 = 4.5
    sc.change(bi(f'Weighting each batch by its item count — at fixed model weights — recovers the true overall average of {fmt_frac(weighted_mean)} ({fmt_f(weighted_mean, 1)}).',
                 f'在同一模型参数下按各批样本数加权，才能恢复真实的整体均值 {fmt_frac(weighted_mean)}（即 {fmt_f(weighted_mean, 1)}）。'), {
        'ln-naive': {'stroke': RED}, 'r2': {'fill': RED},
        'lg3-l': {'o': 1}, 'lg3-t': {'o': 1},
        'ln-wt': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, summing per-item gradients (update directions) and dividing by items used handles short batches cleanly.',
                 '在这个小例子里，把逐样本梯度（更新方向）相加再除以实际样本数，就能自然处理末尾短批。'), {
        'ln-wt': {'stroke': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_tail_and_flush_policies():
    sc = Scene(bi('How leftover batches change step counts',
                  '末尾零头怎么处理，会改变更新步数'), h=320)

    # Legend
    sc.rect('lg1-b', 14, 30, 11, 11, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 29, 40, bi('update tail', '尾批也更新'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 124, 30, 11, 11, fill=WHITE, stroke=GREY, sw=0.7, rx=2, o=0)
    sc.text('lg2-t', 139, 40, bi('drop tail', '丢弃尾批'), size=13, color=WHITE, weight=700, anchor='start', o=0)
    sc.rect('lg3-b', 224, 30, 11, 11, fill=PURPLE, stroke='none', rx=2, o=0)
    sc.text('lg3-t', 239, 40, bi('drop leftover', '丢弃未满组'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=44, y=72, w=162, h=124,
              xlim=(0.4, 2.6), ylim=(0.0, 24.0),
              xticks=[], yticks=[0, 6, 12, 18, 24],
              xlabel='', ylabel=bi('examples', '样本数'), shown=False)

    y0 = ax.Y(0.0)
    for gid, xi, lbl in [('1', 1, bi('delivered', '送达')), ('2', 2, bi('used', '实际更新'))]:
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
    sc.rect('card', 216, 54, 176, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 304, 72, bi('Steps & final weight', '更新步数与最终参数'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 304, 95, bi(f'update tail: {res_kf["steps"]} steps', f'尾批也更新：{res_kf["steps"]} 步'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 304, 114, bi(f'use {res_kf["used"]}/{res_kf["fetched"]}, end {fmt_f(res_kf["theta"])}',
                               f'用 {res_kf["used"]}/{res_kf["fetched"]} 条，终值 {fmt_f(res_kf["theta"])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 304, 140, bi(f'drop tail: {res_dl["steps"]} steps', f'丢弃尾批：{res_dl["steps"]} 步'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 304, 159, bi(f'use {res_dl["used"]}/{res_dl["fetched"]}, end {fmt_f(res_dl["theta"])}',
                               f'用 {res_dl["used"]}/{res_dl["fetched"]} 条，终值 {fmt_f(res_dl["theta"])}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 304, 185, bi(f'drop leftover: {res_kd["steps"]} steps', f'丢弃未满组：{res_kd["steps"]} 步'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r6', 304, 204, bi(f'use {res_kd["used"]}/{res_kd["fetched"]}, end {fmt_f(res_kd["theta"])}',
                               f'用 {res_kd["used"]}/{res_kd["fetched"]} 条，终值 {fmt_f(res_kd["theta"])}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 280,
            bi(f'Both omissions use {res_dl["used"]} items, at different stages',
               f'后两种做法都只用 {res_dl["used"]} 条更新，但丢弃阶段不同'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: update tail (keep+flush)
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'bf-kf': {'o': 1, 'fill': YELLOW}, 'bu-kf': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Made-up run: ten items, batches of {b_sz}, two passes, one update per two batches. Keeping the short last batches uses all {res_kf["used"]} items in {res_kf["steps"]} updates.',
                 f'虚构训练：十条样本、每批 {b_sz} 条、跑两轮、每两批更新一次。保留末尾短批时，{res_kf["steps"]} 次更新共用到全部 {res_kf["used"]} 条。'), s1)

    # Step 2: drop tail (drop_last)
    sc.change(bi(f'Dropping each short final batch before loading delivers and uses only {res_dl["used"]} items across {res_dl["steps"]} updates, ending at weight {fmt_f(res_dl["theta"])}.',
                 f'若在加载阶段就丢掉末尾短批，两轮只送达并使用 {res_dl["used"]} 条样本、完成 {res_dl["steps"]} 步更新，最终参数为 {fmt_f(res_dl["theta"])}。'), {
        'bf-kf': {'fill': BLUE}, 'bu-kf': {'fill': BLUE}, 'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'bf-dl': {'o': 1, 'fill': YELLOW}, 'bu-dl': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: drop leftover (keep+discard)
    sc.change(bi(f'Loading the short batch but dropping unfinished two-batch groups delivers {res_kd["fetched"]} items, discards {res_kd["discarded_gradients"]}, and still uses {res_kd["used"]}.',
                 f'若送达短批却在轮末丢弃未满两批的累积组，会送达 {res_kd["fetched"]} 条、丢弃 {res_kd["discarded_gradients"]} 条梯度，最终仍只用 {res_kd["used"]} 条。'), {
        'bf-dl': {'fill': WHITE}, 'bu-dl': {'fill': WHITE}, 'r3': {'fill': WHITE}, 'r4': {'fill': WHITE},
        'lg3-b': {'o': 1}, 'lg3-t': {'o': 1},
        'bf-kd': {'o': 1, 'fill': YELLOW}, 'bu-kd': {'o': 1, 'fill': YELLOW},
        'r5': {'o': 1, 'fill': YELLOW}, 'r6': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'In this fixed-order example, both omissions skip the same tail items and end at {fmt_f(res_dl["theta"])}, yet their delivery counts differ.',
                 f'在这个固定顺序的小例子里，后两种做法都漏掉末尾样本并停在 {fmt_f(res_dl["theta"])}，但送达与丢弃计数不同。'), {
        'bf-kd': {'fill': PURPLE}, 'bu-kd': {'fill': PURPLE}, 'r5': {'fill': PURPLE}, 'r6': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('example-weighted-accumulation', scene_example_weighted_accumulation),
                 ('tail-and-flush-policies', scene_tail_and_flush_policies)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
