import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('human-robot-interaction')
S_pt = ns['S']
TARGET = ns['TARGET']
OTHER = ns['OTHER']
T_steps = int(ns['T'])
direct = ns['direct']
bent = ns['bent']
length_fn = ns['length']
legibility_fn = ns['legibility']
goals = ns['goals']

OUT = R / 'public' / 'anim' / 'human-robot-interaction'


def scene_predictable_versus_legible_reach():
    t_total = T_steps   # 60
    q_idx = 15          # 25% of 60 steps (p index 14)

    leg_dir, p_dir = legibility_fn(direct, goals)
    leg_bnt, p_bnt = legibility_fn(bent, goals)

    p25_dir = float(p_dir[q_idx - 1] * 100.0)   # 57.3%
    p25_bnt = float(p_bnt[q_idx - 1] * 100.0)   # 78.5%

    step80_dir = int(next(k + 1 for k, v in enumerate(p_dir) if v >= 0.8))   # 38
    step80_bnt = int(next(k + 1 for k, v in enumerate(p_bnt) if v >= 0.8))   # 17

    len_dir = float(length_fn(direct))   # 1.011
    len_bnt = float(length_fn(bent))     # 1.086
    extra_pct = (len_bnt / len_dir - 1.0) * 100.0   # 7.4%

    sc = Scene(bi('Straight reach vs intent-revealing curve',
                  '直线伸手与尽早表明意图的弧线'), h=256)

    # Left panel: 2-D tabletop with exact 1:1 equal metre scale (1.0 m = 144 px)
    scale = 144.0
    ox, oy = 84.0, 206.0

    def TX(xm):
        return ox + float(xm) * scale

    def TY(ym):
        return oy - float(ym) * scale

    def traj_d(arr, upto):
        pts = arr[:upto + 1]
        return ' '.join(f'{"M" if i == 0 else "L"} {TX(p[0]):.2f} {TY(p[1]):.2f}'
                        for i, p in enumerate(pts))

    # Start hand and two nearby cups
    sc.circle('pt-s', TX(S_pt[0]), TY(S_pt[1]), 4.8, fill=GREY, o=0)
    sc.text('lbl-s', TX(S_pt[0]), TY(S_pt[1]) + 20, bi('start', '起点'), size=13, color=GREY, o=0)

    sc.circle('cup-l', TX(OTHER[0]), TY(OTHER[1]), 5.8, fill=DIM, o=0)
    sc.circle('cup-r', TX(TARGET[0]), TY(TARGET[1]), 5.8, fill=TEAL, o=0)
    sc.text('lbl-cups', ox, 34, bi('two close cups', '两只靠近的杯子'),
            size=13, color=WHITE, weight=600, o=0)

    sc.path('tr-dir', traj_d(direct, q_idx), color=BLUE, sw=2.4, o=0)
    sc.circle('hd-dir', TX(direct[q_idx, 0]), TY(direct[q_idx, 1]), 4.6, fill=BLUE, o=0)

    sc.path('tr-bnt', traj_d(bent, q_idx), color=TEAL, sw=2.6, o=0)
    sc.circle('hd-bnt', TX(bent[q_idx, 0]), TY(bent[q_idx, 1]), 4.8, fill=TEAL, o=0)

    # Right panel: observer certainty in the true cup over steps 0..60
    ax = Axes(sc, 'ax', x=214, y=48, w=162, h=156,
              xlim=(0, 60), ylim=(0.5, 1.0),
              xticks=[0, 20, 40, 60], yticks=[0.5, 0.75, 1.0], shown=False)

    sc.text('xl', 295, 242, bi('motion step', '运动步数'), size=13, color=GREY, o=0)
    sc.text('rh', 295, 28, bi('observer certainty', '旁观者把握'),
            size=13, color=GREY, weight=600, o=0)

    # 0.80 confidence threshold guide
    sc.line('thr-80', ax.X(0), ax.Y(0.8), ax.X(60), ax.Y(0.8),
            color=DIM, sw=1.2, dash='3 3', o=0)

    ks = np.arange(0, t_total + 1)
    p_dir_full = np.concatenate([[0.5], p_dir])
    p_bnt_full = np.concatenate([[0.5], p_bnt])

    def prob_d(p_arr, upto):
        return ' '.join(f'{"M" if k == 0 else "L"} {ax.X(float(ks[k])):.2f} {ax.Y(float(p_arr[k])):.2f}'
                        for k in range(upto + 1))

    sc.path('cp-dir', prob_d(p_dir_full, q_idx), color=BLUE, sw=2.3, o=0)
    sc.circle('mk-dir', ax.X(q_idx), ax.Y(float(p_dir_full[q_idx])), 4.4, fill=BLUE, o=0)

    sc.path('cp-bnt', prob_d(p_bnt_full, q_idx), color=TEAL, sw=2.5, o=0)
    sc.circle('mk-bnt', ax.X(q_idx), ax.Y(float(p_bnt_full[q_idx])), 4.6, fill=TEAL, o=0)

    # Step 1: Two close cups make intent ambiguous at the start (50% guess)
    s1 = ax.show(1)
    s1.update({
        'xl': {'o': 1}, 'rh': {'o': 1}, 'thr-80': {'o': 1},
        'pt-s': {'o': 1, 'fill': YELLOW}, 'lbl-s': {'o': 1},
        'cup-l': {'o': 1}, 'cup-r': {'o': 1, 'fill': YELLOW},
        'lbl-cups': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('In this synthetic reach, a robot hand starts facing two nearby cups; an onlooker starts at 0.50 certainty.',
                 '在这个合成伸手例子中，机械手面对两只挨近的杯子出发，旁观者起初只有 0.50 的把握。'), s1)

    # Step 2: Quarter-way along the straight reach, certainty is still only 57%
    sc.change(bi(f'A quarter of the way along the straight reach (step {q_idx} of {t_total}), certainty is only {p25_dir:.0f}%, near a coin flip.',
                 f'沿直线伸手走到四分之一时（{t_total} 步中的第 {q_idx} 步），旁观者把握只有 {p25_dir:.0f}%，几乎仍靠猜。'), {
        'pt-s': {'fill': GREY}, 'cup-r': {'fill': TEAL}, 'lbl-cups': {'fill': WHITE},
        'tr-dir': {'o': 1, 'stroke': YELLOW}, 'hd-dir': {'o': 1, 'fill': YELLOW},
        'cp-dir': {'o': 1, 'stroke': YELLOW}, 'mk-dir': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Quarter-way along the outward-curved reach, certainty jumps to 79%
    sc.change(bi(f'Bending outward away from the left cup lifts certainty to {p25_bnt:.0f}% by step {q_idx}, making the goal clear early.',
                 f'向右侧弯出、远离左杯后，第 {q_idx} 步的把握就升到 {p25_bnt:.0f}%，提早亮明目标。'), {
        'tr-dir': {'stroke': BLUE}, 'hd-dir': {'fill': BLUE},
        'cp-dir': {'stroke': BLUE}, 'mk-dir': {'fill': BLUE},
        'tr-bnt': {'o': 1, 'stroke': YELLOW}, 'hd-bnt': {'o': 1, 'fill': YELLOW},
        'cp-bnt': {'o': 1, 'stroke': YELLOW}, 'mk-bnt': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Finish all 60 steps — bent crosses 0.80 at step 17 vs step 38, for 7.4% extra distance
    sc.change(bi(f'Over the full reach, the curve passes 0.80 certainty at step {step80_bnt} instead of {step80_dir}, for {extra_pct:.1f}% extra length.',
                 f'走完全程时，弧线在第 {step80_bnt} 步就超过 0.80 把握（直线需第 {step80_dir} 步），路程仅多 {extra_pct:.1f}%。'), {
        'tr-dir': {'d': traj_d(direct, t_total)},
        'hd-dir': {'cx': TX(direct[-1, 0]), 'cy': TY(direct[-1, 1])},
        'cp-dir': {'d': prob_d(p_dir_full, t_total)},
        'mk-dir': {'cx': ax.X(step80_dir), 'cy': ax.Y(float(p_dir_full[step80_dir]))},
        'tr-bnt': {'d': traj_d(bent, t_total), 'stroke': YELLOW},
        'hd-bnt': {'cx': TX(bent[-1, 0]), 'cy': TY(bent[-1, 1]), 'fill': YELLOW},
        'cp-bnt': {'d': prob_d(p_bnt_full, t_total), 'stroke': YELLOW},
        'mk-bnt': {'cx': ax.X(step80_bnt), 'cy': ax.Y(float(p_bnt_full[step80_bnt])), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this example, a straight path is what you expect once you know the goal, but a slight curve lets a person read the goal early.',
                 '在这个例子里，已知目标时直线最符合预期，但稍微绕弯能让旁观的人更早读懂目标。'), {
        'tr-bnt': {'stroke': TEAL}, 'hd-bnt': {'fill': TEAL},
        'cp-bnt': {'stroke': TEAL}, 'mk-bnt': {'fill': TEAL},
    })

    return sc


dims = {'predictable-versus-legible-reach': scene_predictable_versus_legible_reach().write(OUT, 'predictable-versus-legible-reach')}
print(json.dumps(dims))
