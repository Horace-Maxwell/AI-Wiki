import json, re, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('model-registry')
reg = ns['reg']
holdout = ns['holdout']
scores_fn = ns['scores']

n_ver = len(reg.versions)
all_s = [float(scores_fn(e, holdout)['all']) for e in reg.versions]
slb_s = [float(scores_fn(e, holdout)['B']) for e in reg.versions]
drop_v4_b = slb_s[2] - slb_s[3]

# Extract v6's week-1 live accuracy directly from the rollback log entry
rb_reason = reg.log[-1][3]
live_v6 = float(re.search(r'live ([0-9.]+)', rb_reason).group(1))

OUT = R / 'public' / 'anim' / 'model-registry'
dims = {}


def scene_registry_gate_and_rollback():
    sc = Scene(bi('Slice gates, aliases and instant rollback',
                  '切片把关、别名指针与一步回滚'), h=298)

    ax = Axes(sc, 'ax', x=46, y=58, w=214, h=136,
              xlim=(0.6, 6.4), ylim=(0.50, 1.00),
              xticks=[1, 2, 3, 4, 5, 6], yticks=[0.50, 0.75, 1.00],
              xlabel=bi('model version', '模型版本'),
              ylabel=bi('accuracy', '准确率'),
              shown=False)

    # Movable @champion badge + downward pointer above the plot (y = 14..52)
    cx1 = ax.X(1)
    sc.rect('ch-box', cx1 - 34, 10, 68, 22, fill='#172136', stroke=TEAL, sw=1.5, rx=5, o=0)
    sc.text('ch-txt', cx1, 26, bi('champion', '冠军别名'), size=13, color=TEAL, weight=700, o=0)
    sc.arrow('ch-arr', cx1, 34, cx1, 53, color=TEAL, width=2.0, o=0)

    # Overall holdout accuracy bars / dots & Slice B dots for v1..v6
    for i in range(n_ver):
        vnum = i + 1
        vx = ax.X(vnum)
        vy_all = ax.Y(all_s[i])
        vy_b = ax.Y(slb_s[i])
        sc.line(f'stem-{vnum}', vx, ax.Y(0.50), vx, vy_all, color=DIM, width=4.0, o=0)
        sc.circle(f'all-{vnum}', vx, vy_all, 4.4, fill=BLUE, o=0)
        sc.circle(f'slb-{vnum}', vx, vy_b, 3.6, fill='none', stroke=PURPLE, sw=1.8, o=0)

    # v6 live crash arrow & dot (0.951 down to 0.788)
    sc.arrow('live-drop', ax.X(6), ax.Y(all_s[5]), ax.X(6), ax.Y(live_v6),
             color=RED, width=2.2, o=0)
    sc.circle('live-v6', ax.X(6), ax.Y(live_v6), 4.4, fill=RED, o=0)

    # Dedicated right-margin readouts (x = 332, clear of plot)
    sc.text('r-1', 332, 68,
            bi(f'v3: {all_s[2]:.3f} ✓', f'v3: {all_s[2]:.3f} ✓'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r-2', 332, 108,
            bi(f'v4 B: −{drop_v4_b:.3f} ✗', f'v4切片B −{drop_v4_b:.3f} ✗'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r-3', 332, 148,
            bi(f'v6 live {live_v6:.3f} ✗', f'v6线上 {live_v6:.3f} ✗'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r-4', 332, 188,
            bi(f'back → v5 ({all_s[4]:.3f})', f'回滚 → v5 ({all_s[4]:.3f})'),
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 252, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 252 + 17 + 5,
            bi('Check slices at the gate; roll back via alias',
               '上线前按切片把关；出故障时挪回别名即可回滚'),
            size=13, color=YELLOW, weight=700, o=0)

    def move_champ(vnum, col):
        cx = ax.X(vnum)
        return {
            'ch-box': {'o': 1, 'x': cx - 34, 'stroke': col},
            'ch-txt': {'o': 1, 'x': cx, 'fill': col},
            'ch-arr': {'o': 1, 'x1': cx, 'x2': cx, 'stroke': col},
        }

    # Step 1: v1 starts, v2 rejected, v3 promoted to champion
    s1 = ax.show(1)
    s1.update(move_champ(3, YELLOW))
    s1.update({
        'stem-1': {'o': 1, 'stroke': BLUE}, 'all-1': {'o': 1, 'fill': BLUE}, 'slb-1': {'o': 1},
        'stem-2': {'o': 1, 'stroke': DIM}, 'all-2': {'o': 1, 'fill': GREY}, 'slb-2': {'o': 1},
        'stem-3': {'o': 1, 'stroke': YELLOW}, 'all-3': {'o': 1, 'fill': YELLOW}, 'slb-3': {'o': 1, 'stroke': YELLOW},
        'r-1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Synthetic example: version 1 starts live; a tiny gain is rejected, then version 3 jumps from {all_s[0]:.3f} to {all_s[2]:.3f} and takes the champion pointer.',
                 f'合成例子：版本 1 率先上线；微弱提升被拒后，版本 3 从 {all_s[0]:.3f} 跃升至 {all_s[2]:.3f}，接过冠军指针。'), s1)

    # Step 2: v4 beats v3 overall (0.858) but slice B drops 0.192 -> blocked!
    s2 = move_champ(3, TEAL)
    s2.update({
        'stem-3': {'stroke': TEAL}, 'all-3': {'fill': TEAL}, 'slb-3': {'stroke': PURPLE},
        'r-1': {'fill': TEAL},
        'stem-4': {'o': 1, 'stroke': RED},
        'all-4': {'o': 1, 'fill': BLUE},
        'slb-4': {'o': 1, 'stroke': YELLOW, 'fill': YELLOW},
        'r-2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Version 4 raises average accuracy to {all_s[3]:.3f}, yet slice B plunges from {slb_s[2]:.3f} to {slb_s[3]:.3f}: the slice gate blocks it.',
                 f'版本 4 把总体准确率升至 {all_s[3]:.3f}，但切片 B 从 {slb_s[2]:.3f} 暴跌到 {slb_s[3]:.3f}，被关卡拦截。'), s2)

    # Step 3: v5 wins fairly, then leaky v6 (0.951 holdout) slips past offline gate
    s3 = move_champ(6, YELLOW)
    s3.update({
        'slb-4': {'stroke': RED, 'fill': 'none'},
        'r-2': {'fill': RED},
        'stem-5': {'o': 1, 'stroke': TEAL}, 'all-5': {'o': 1, 'fill': TEAL}, 'slb-5': {'o': 1},
        'stem-6': {'o': 1, 'stroke': YELLOW}, 'all-6': {'o': 1, 'fill': YELLOW}, 'slb-6': {'o': 1},
    })
    sc.change(bi(f'Version 5 ({all_s[4]:.3f}) wins fairly, then version 6 reaches {all_s[5]:.3f} offline via a leaked column and slips past the gate.',
                 f'版本 5（{all_s[4]:.3f}）稳健晋升；版本 6 因泄漏列在留出集拿到 {all_s[5]:.3f}，混过了离线关卡。'), s3)

    # Step 4: v6 plunges to 0.788 live -> instant 1-step alias rollback to v5!
    s4 = move_champ(5, YELLOW)
    s4.update({
        'stem-6': {'stroke': RED}, 'all-6': {'fill': GREY},
        'live-drop': {'o': 1, 'stroke': YELLOW},
        'live-v6': {'o': 1, 'fill': YELLOW},
        'stem-5': {'stroke': YELLOW}, 'all-5': {'fill': YELLOW},
        'r-3': {'o': 1, 'fill': YELLOW},
        'r-4': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In live traffic, version 6 plunges to {live_v6:.3f} and trips the alarm, so the pointer moves back to version 5 in one step.',
                 f'面对真实流量，版本 6 跌至 {live_v6:.3f} 触发报警，只需一步把指针挪回版本 5 即可回滚。'), s4)

    # Step 5: Takeaway
    s5 = move_champ(5, TEAL)
    s5.update({
        'live-drop': {'stroke': RED},
        'live-v6': {'fill': RED},
        'stem-5': {'stroke': TEAL}, 'all-5': {'fill': TEAL},
        'r-3': {'fill': RED},
        'r-4': {'fill': TEAL},
        'bar': {'o': 1},
        'bt': {'o': 1},
    })
    sc.change(bi('Check data slices before promotion, keep retired versions, and point serving at a movable alias for fast rollback.',
                 '晋升前同时检查总体与子群切片，保留旧版本，并用可移动别名实现一步快速回滚。'), s5)

    return sc


dims['registry-gate-and-rollback'] = scene_registry_gate_and_rollback().write(OUT, 'registry-gate-and-rollback')
print(json.dumps(dims))
