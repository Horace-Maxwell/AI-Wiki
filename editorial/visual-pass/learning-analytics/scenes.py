import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('learning-analytics')
ev = ns['ev']
group_b = ns['group_b']
fails = ns['fails']
flag = ns['flag']

n_ev = int(ev.sum())
cap_pct = int(round(100.0 * float(flag[ev].mean())))


def metrics(mask):
    fail_rate = 100.0 * float(fails[mask].mean())
    flag_rate = 100.0 * float(flag[mask].mean())
    tp = float((flag & fails & mask).sum())
    fp = float((flag & (~fails) & mask).sum())
    prec = 100.0 * tp / max(float(flag[mask].sum()), 1.0)
    rec = 100.0 * tp / float((fails & mask).sum())
    far = 100.0 * fp / float(((~fails) & mask).sum())
    return fail_rate, flag_rate, prec, rec, far


m_a = ev & (~group_b)
m_b = ev & group_b
fail_a, flag_a, prec_a, rec_a, far_a = metrics(m_a)
fail_b, flag_b, prec_b, rec_b, far_b = metrics(m_b)

OUT = R / 'public' / 'anim' / 'learning-analytics'


def scene_early_warning_subgroup_gap():
    sc = Scene(bi('When uneven logs skew an early-warning list',
                  '记录有偏差的日志怎样扭曲预警名单'), h=258)

    # Axes: 3 paired bar groups across y = 0..22%
    ax = Axes(sc, 'ax', x=46, y=38, w=330, h=148,
              xlim=(0, 3), ylim=(0, 22),
              xticks=[], yticks=[0, 10, 20],
              ylabel=bi('share (%)', '比例 (%)'), shown=False)

    # Legend top-right
    sc.text('leg-a', 260, 24, bi('■ Group A', '■ A 组'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('leg-b', 344, 24, bi('▲ Group B', '▲ B 组'),
            size=13, color=PURPLE, weight=700, o=0)

    centers = [0.52, 1.50, 2.48]
    cat_labels = [
        bi('True fail', '真实挂科率'),
        bi('Flagged', '被预警比例'),
        bi('False alarm', '好学生误报'),
    ]
    vals_a = [fail_a, flag_a, far_a]
    vals_b = [fail_b, flag_b, far_b]

    base_y = ax.Y(0)
    bw = 30
    for i, cx in enumerate(centers):
        px = ax.X(cx)
        sc.text(f'cat-{i}', px, base_y + 20, cat_labels[i], size=13, color=GREY, weight=700, o=0)
        sc.rect(f'ba-{i}', px - bw - 4, base_y, bw, 0, fill=BLUE, rx=3, o=0)
        sc.rect(f'bb-{i}', px + 4, base_y, bw, 0, fill=PURPLE, rx=3, o=0)
        ya = ax.Y(vals_a[i])
        yb = ax.Y(vals_b[i])
        sc.text(f'va-{i}', px - 4, ya - 7, f'{vals_a[i]:.1f}%',
                size=13, color=BLUE, anchor='end', weight=700, o=0)
        sc.text(f'vb-{i}', px + 4, yb - 7, f'{vals_b[i]:.1f}%',
                size=13, color=PURPLE, anchor='start', weight=700, o=0)

    # Bottom trade-off note for recall
    sc.text('trade-lbl', 205, base_y + 44,
            bi(f'Recall: A {rec_a:.1f}% vs B {rec_b:.1f}%',
               f'挂科召回率：A {rec_a:.1f}% 对 B {rec_b:.1f}%'),
            size=13, color=TEAL, weight=700, o=0)

    def grow(idx, col_a, col_b):
        ya = ax.Y(vals_a[idx])
        yb = ax.Y(vals_b[idx])
        return {
            f'cat-{idx}': {'o': 1},
            f'ba-{idx}': {'o': 1, 'y': ya, 'height': base_y - ya, 'fill': col_a},
            f'bb-{idx}': {'o': 1, 'y': yb, 'height': base_y - yb, 'fill': col_b},
            f'va-{idx}': {'o': 1, 'fill': col_a},
            f'vb-{idx}': {'o': 1, 'fill': col_b},
        }

    # Step 1: Similar true failure rates (13.5% vs 15.0%)
    s1 = ax.show(1)
    s1.update({'leg-a': {'o': 1}, 'leg-b': {'o': 1}})
    s1.update(grow(0, YELLOW, YELLOW))
    sc.change(bi(f'Synthetic test of {n_ev:,} simulated students. Group A fails the course {fail_a:.1f}% of the time and group B {fail_b:.1f}%: nearly the same.',
                 f'合成数据测试，{n_ev} 名模拟学生。A 组挂科率 {fail_a:.1f}%，B 组 {fail_b:.1f}%，几乎一样。'), s1)

    # Step 2: Flagged share under 10% capacity (6.6% vs 18.3%)
    s2 = {
        'ba-0': {'fill': BLUE}, 'bb-0': {'fill': PURPLE},
        'va-0': {'fill': BLUE}, 'vb-0': {'fill': PURPLE},
    }
    s2.update(grow(1, YELLOW, YELLOW))
    sc.change(bi(f'Group B’s logins are recorded lower and noisier. The warning list has room for {cap_pct}%: it flags {flag_b:.1f}% of group B, only {flag_a:.1f}% of group A.',
                 f'B 组的登录记录偏少且不准。预警名单只有 {cap_pct}% 的名额，却标出了 B 组的 {flag_b:.1f}%，A 组只有 {flag_a:.1f}%。'), s2)

    # Step 3: False-alarm rate jumps nearly 4x in Group B (12.0% vs 3.1%)
    s3 = {
        'ba-1': {'fill': BLUE}, 'bb-1': {'fill': PURPLE},
        'va-1': {'fill': BLUE}, 'vb-1': {'fill': PURPLE},
    }
    s3.update(grow(2, YELLOW, YELLOW))
    sc.change(bi(f"Among students who passed, {far_b:.1f}% of group B were flagged by mistake, nearly four times group A’s {far_a:.1f}%.",
                 f'在最后及格的学生里，B 组有 {far_b:.1f}% 被错误预警，几乎是 A 组（{far_a:.1f}%）的四倍。'), s3)

    # Step 4: Trade-off in recall and precision
    sc.change(bi(f'Group B’s list does catch more failing students ({rec_b:.1f}% vs {rec_a:.1f}%), but fewer of its flags are right ({prec_b:.1f}% vs {prec_a:.1f}%).',
                 f'B 组的名单确实抓到更多挂科生（{rec_b:.1f}% 对 {rec_a:.1f}%），但被标出的人里猜对的更少（{prec_b:.1f}% 对 {prec_a:.1f}%）。'), {
        'ba-2': {'fill': BLUE}, 'bb-2': {'fill': RED},
        'va-2': {'fill': BLUE}, 'vb-2': {'fill': RED},
        'trade-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small simulation, when logs record two groups differently, the same warning rule treats them unequally.',
                 '在这个小模拟里，日志对两个群体的记录不一样，同一条预警规则对他们就不公平。'), {
        'trade-lbl': {'fill': TEAL},
    })

    return sc


dims = {'early-warning-subgroup-gap': scene_early_warning_subgroup_gap().write(OUT, 'early-warning-subgroup-gap')}
print(json.dumps(dims))
