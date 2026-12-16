import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
from animkit import *
import numpy as np

TOPIC = 'canary-shadow'


def build(out_dir):
    ns = article_ns(TOPIC)
    RATE = ns['RATE']
    LOOKS = ns['LOOKS']
    F = ns['F']
    P0 = ns['P0']
    RUNS = ns['RUNS']
    ZA = ns['ZA']
    z_bonf = ns['z_bonf']
    null = ns['null']
    large = ns['large']

    k_one = 'fixed horizon, one look at 60 min'
    k_peek = 'peek every minute, z > 1.645'
    k_bonf = f'alpha split over 60 looks, z > {z_bonf:.2f}'

    fa_one = null[k_one][0] * 100
    fa_peek = null[k_peek][0] * 100
    fa_bonf = null[k_bonf][0] * 100
    stop_bonf = large[k_bonf][1]

    def z_traces(p_canary, seed):
        rng = np.random.default_rng(seed)
        n1 = np.arange(1, LOOKS + 1) * F * RATE
        n0 = np.arange(1, LOOKS + 1) * (1 - F) * RATE
        f1 = rng.binomial(int(F * RATE), p_canary, (RUNS, LOOKS)).cumsum(1)
        f0 = rng.binomial(int((1 - F) * RATE), P0, (RUNS, LOOKS)).cumsum(1)
        d = f1 / n1 - f0 / n0
        pool = (f1 + f0) / (n1 + n0)
        v = pool * (1 - pool) * (1 / n1 + 1 / n0)
        v = np.where(v > 0, v, np.inf)
        return d / np.sqrt(v)

    z0 = z_traces(P0, 1)
    idx0 = None
    for r in range(RUNS):
        tr = z0[r]
        pk = int(np.argmax(tr))
        if (12 <= pk <= 26 and 1.85 <= tr[pk] <= 2.15
                and tr.min() > -1.5 and tr[30:].max() < 0.85 and abs(tr[-1]) < 0.6):
            idx0 = r
            break
    assert idx0 is not None, 'no clean harmless trace found'
    tr0 = z0[idx0]
    t_pk = int(np.argmax(tr0)) + 1
    z_pk = float(tr0[t_pk - 1])

    z1 = z_traces(0.04, 4)
    idx1 = None
    for r in range(RUNS):
        tr = z1[r]
        hits = np.where(tr > z_bonf)[0]
        if len(hits) and 5 <= hits[0] <= 7 and 3.2 <= tr[hits[0]] <= 3.85 and tr[:hits[0]].min() > -0.8:
            idx1 = r
            break
    assert idx1 is not None, 'no clean regression trace found'
    tr1 = z1[idx1]
    hit_i = int(np.where(tr1 > z_bonf)[0][0])
    t_stop = hit_i + 1
    z_stop = float(tr1[hit_i])

    sc = Scene(bi('Peeking inflates canary false alarms', '频繁偷看金丝雀会大幅抬高误报率'), h=256)
    ax = Axes(sc, 'ax', x=46, y=30, w=328, h=176, xlim=(0, 60), ylim=(-2, 4.5),
              xticks=[0, 20, 40, 60], yticks=[-2, 0, 2, 4],
              xlabel=bi('minutes (60 looks)', '分钟（共 60 次查看）'),
              ylabel=bi('z-score gap', 'z 分数差距'))

    sc.line('z-zero', ax.X(0), ax.Y(0), ax.X(60), ax.Y(0), stroke=DIM, width=1, dash='3 3', o=0)

    # 1.645 threshold and 60-min planned check
    sc.line('th-low', ax.X(0), ax.Y(ZA), ax.X(60), ax.Y(ZA), stroke=YELLOW, width=1.8, dash='5 4', o=0)
    sc.text('lbl-low', ax.X(60) - 2, ax.Y(ZA) - 7,
            bi(f'1.645 bar (1 look: {fa_one:.1f}%)', f'1.645 阈值（看 1 次：{fa_one:.1f}%）'),
            size=13, fill=YELLOW, anchor='end', o=0)
    sc.circle('dot-one', ax.X(60), ax.Y(float(tr0[-1])), 4.5, fill=YELLOW, o=0)

    # Harmless identical-version trace
    xs0 = list(range(1, LOOKS + 1))
    sc.polyline('tr-null', ax.pts(xs0, tr0), stroke=BLUE, width=2, o=0)
    sc.circle('dot-false', ax.X(t_pk), ax.Y(z_pk), 5, fill=YELLOW, o=0)
    sc.text('lbl-false', ax.X(t_pk), ax.Y(z_pk) - 10,
            bi(f'noise peek: {fa_peek:.1f}% ✗', f'偷看误报：{fa_peek:.1f}% ✗'),
            size=13, fill=YELLOW, weight='600', o=0)

    # 3.14 split-alpha threshold
    sc.line('th-high', ax.X(0), ax.Y(z_bonf), ax.X(60), ax.Y(z_bonf), stroke=YELLOW, width=2, dash='5 4', o=0)
    sc.text('lbl-high', ax.X(60) - 2, ax.Y(z_bonf) - 7,
            bi(f'{z_bonf:.2f} split bar ({fa_bonf:.1f}% ✓)', f'{z_bonf:.2f} 分摊阈值（{fa_bonf:.1f}% ✓）'),
            size=13, fill=YELLOW, anchor='end', weight='600', o=0)

    # Real 4% error canary trace stopping early
    xs1 = [0] + list(range(1, t_stop + 1))
    ys1 = [0.0] + [float(v) for v in tr1[:t_stop]]
    sc.polyline('tr-bad', ax.pts(xs1, ys1), stroke=YELLOW, width=2.5, o=0)
    sc.circle('dot-catch', ax.X(t_stop), ax.Y(z_stop), 5, fill=YELLOW, o=0)
    sc.text('lbl-catch', ax.X(t_stop) + 9, min(ax.Y(z_stop) + 3, ax.Y(z_bonf) - 22),
            bi(f'4% bug: {stop_bonf:.1f} min ✓', f'4% 故障：{stop_bonf:.1f} 分钟 ✓'),
            size=13, fill=YELLOW, anchor='start', weight='600', o=0)

    # Steps
    s1 = ax.show(1)
    s1.update({
        'z-zero': {'o': 1},
        'th-low': {'o': 1, 'stroke': YELLOW},
        'lbl-low': {'o': 1, 'fill': YELLOW},
        'dot-one': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(
        f'Wait 60 minutes and check once at 1.645: two identical versions trigger a false alarm only {fa_one:.1f}% of the time.',
        f'等满 60 分钟在 1.645 阈值处只看一次：两个相同版本的误报率只有 {fa_one:.1f}%。'
    ), s1)

    sc.step(bi(
        f'Check every minute instead, and random noise gets 60 chances to cross 1.645. False alarms jump to {fa_peek:.1f}%.',
        f'改成每分钟都偷看一次，随机噪声就有 60 次越过 1.645 的机会，误报率飙升到 {fa_peek:.1f}%。'
    ),
        th__low={'stroke': GREY},
        lbl__low={'fill': GREY},
        dot__one={'fill': BLUE},
        tr__null={'o': 1},
        dot__false={'o': 1, 'fill': YELLOW},
        lbl__false={'o': 1, 'fill': YELLOW},
    )

    sc.step(bi(
        f'Splitting the 5% risk across all 60 looks raises the bar to {z_bonf:.2f}. Noise stays below it, cutting false alarms to {fa_bonf:.1f}%.',
        f'把 5% 的风险平摊到 60 次查看，阈值升至 {z_bonf:.2f}；噪声留在下方，误报率降到 {fa_bonf:.1f}%。'
    ),
        dot__false={'fill': RED},
        lbl__false={'fill': RED},
        th__high={'o': 1, 'stroke': YELLOW},
        lbl__high={'o': 1, 'fill': YELLOW},
    )

    sc.step(bi(
        f'When a real 4% error bug hits, the gap climbs past {z_bonf:.2f} and stops the canary in {stop_bonf:.1f} minutes on average, not 60.',
        f'真遇到 4% 错误率的缺陷时，差距迅速越过 {z_bonf:.2f}，平均 {stop_bonf:.1f} 分钟就能叫停，不必等 60 分钟。'
    ),
        th__high={'stroke': PURPLE},
        lbl__high={'fill': PURPLE},
        tr__bad={'o': 1, 'stroke': YELLOW},
        dot__catch={'o': 1, 'fill': YELLOW},
        lbl__catch={'o': 1, 'fill': YELLOW},
    )

    sc.step(bi(
        'Sequential rules keep false alarms under 2% while catching big bugs early, at the cost of lower power on tiny shifts.',
        '序贯规则把误报压在 2% 以下并及早拦住大故障，代价是对微小退化的检出率变低。'
    ),
        tr__bad={'stroke': TEAL},
        dot__catch={'fill': TEAL},
        lbl__catch={'fill': TEAL},
    )

    sc.write(out_dir, 'peeking-false-alarms')


if __name__ == '__main__':
    build(Path(__file__).resolve().parents[3] / 'public' / 'anim' / TOPIC)
