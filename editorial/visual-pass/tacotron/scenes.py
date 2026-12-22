import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('tacotron')
d = ns['demo']()

t_mel = np.array(d['teacher']['mel'])       # (8, 2)
i_mel = np.array(d['inference']['mel'])     # (8, 2)
t_f0 = t_mel[:, 0].tolist()
i_f0 = i_mel[:, 0].tolist()

# Group-wise mean L1 gap across both acoustic features (4 groups of r=2 frames)
g_diff = [float(np.mean(np.abs(t_mel[2 * g:2 * g + 2] - i_mel[2 * g:2 * g + 2]))) for g in range(4)]
g1_diff = g_diff[0]
late_diff = float(np.mean(np.abs(t_mel[2:] - i_mel[2:])))
max_g_diff = max(g_diff)

all_v = t_f0 + i_f0
ymax = max(0.8, round(max(all_v) + 0.15, 1))
if int(round(ymax * 10)) % 2 == 1:
    ymax = round(ymax + 0.1, 1)
ymin = min(0.0, round(min(all_v) - 0.1, 1))
if ymin < 0.0:
    ymin = -0.2
y_ticks = [ymin, round((ymin + ymax) / 2.0, 2), ymax]

OUT = R / 'public' / 'anim' / 'tacotron'


def scene_teacher_vs_predicted_feedback():
    sc = Scene(bi('Given true frames, or left on its own?',
                  '有真实帧提示，还是独自生成？'), h=304)

    xs = list(range(1, 9))
    ax = Axes(sc, 'ax', x=48, y=24, w=328, h=124,
              xlim=(1, 8), ylim=(ymin - 0.04, ymax + 0.04),
              xticks=[2, 4, 6, 8], yticks=y_ticks,
              xlabel=bi('acoustic frame (4 groups of 2)', '声学帧（每 2 帧为 1 组，共 4 组）'),
              ylabel=bi('feature 1', '特征 1'), shown=False)

    # Shaded highlight band over active frame group (starts over Group 1: frames 1..2)
    sc.rect('g-band', ax.X(1) - 4, 24, ax.X(2) - ax.X(1) + 8, 124,
            fill=YELLOW, fill_opacity=0.14, stroke=YELLOW, sw=1.0, rx=3, o=0)

    # Teacher-forced reference curve (BLUE)
    sc.polyline('t-curve', ax.pts(xs, t_f0), stroke=BLUE, sw=2.2, o=0)
    # Inference curve: starts identical to teacher-forced, then diverges on frames 3..8!
    sc.polyline('i-curve', ax.pts(xs, t_f0), stroke=TEAL, sw=2.6, dash='5 3', o=0)

    # Frame-8 zero-pad marker dot
    sc.circle('pad-dot', ax.X(8), ax.Y(i_f0[7]), 4.5, fill=RED, o=0)

    # Live readout card below axes
    sc.rect('info-b', 18, 198, 364, 38, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('info-t', 200, 222,
            bi('Blue: teacher feedback · Dashed: predicted feedback',
               '蓝线：真实反馈 · 虚线：预测反馈'),
            size=13, fill=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 248, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 271,
            bi('First pair matches; later pairs differ',
               '第 1 组一致，后面几组出现差别'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Teacher-forced curve across 8 padded frames (4 groups of 2)
    s1 = ax.show(1)
    s1.update({
        't-curve': {'o': 1, 'stroke': YELLOW},
        'info-b': {'o': 1, 'stroke': YELLOW},
        'info-t': {'o': 1, 'text': bi('Solid line: each step is told true frames',
                                      '实线：每步都告诉它真实帧'), 'fill': YELLOW},
    })
    sc.change(
        bi('Made-up example: the line is the model’s output when each step is told the true previous frame (teacher forcing).',
           '虚构例子：曲线是模型的输出，每一步都告诉它上一个真实帧（这叫教师强制）。'),
        s1,
    )

    # Step 2: Inference Group 1 uses same zero GO frame -> exact match (diff = 0.00)
    sc.change(
        bi(f'Now it runs on its own (dashed). The first 2 frames start from the same all-zero input, so the gap is {g1_diff:.2f}.',
           f'现在让它独立生成（虚线）。前 2 帧同样从全零输入起步，两线的差距是 {g1_diff:.2f}。'),
        {
            't-curve': {'stroke': BLUE},
            'i-curve': {'o': 1, 'stroke': YELLOW},
            'g-band': {'o': 1, 'stroke': YELLOW},
            'info-b': {'stroke': YELLOW},
            'info-t': {'text': bi(f'Dashed: on its own · first pair gap {g1_diff:.2f}',
                                  f'虚线：独立生成 · 第 1 组差距 {g1_diff:.2f}'), 'fill': YELLOW},
        },
    )

    # Step 3: Groups 2..4 receive predicted frames instead of true frames -> inference curve diverges in place!
    sc.change(
        bi(f'From frame 3 on, it is fed its own predictions instead of true frames, and the lines split (average gap {late_diff:.2f}).',
           f'从第 3 帧起，喂给它的是自己的预测而不是真实帧，两条线分开了（平均差距 {late_diff:.2f}）。'),
        {
            'g-band': {'x': ax.X(3) - 4, 'width': ax.X(8) - ax.X(3) + 8, 'stroke': YELLOW},
            'i-curve': {'points': pts_str(ax.pts(xs, i_f0)), 'stroke': YELLOW},
            'info-t': {'text': bi(f'Dashed: on its own · later gap {late_diff:.2f}',
                                  f'虚线：独立生成 · 后续差距 {late_diff:.2f}'), 'fill': YELLOW},
        },
    )

    # Step 4: Highlight padded frame 8 (included in L1 loss, inference stops by fixed limit)
    sc.change(
        bi('The gap is widest at frames 5 and 6. Frame 8 is only padding, and the run stops at a fixed limit of 4 pairs.',
           '第 5、6 帧差得最多。第 8 帧只是补位帧，生成到固定的 4 组上限就停。'),
        {
            'g-band': {'x': ax.X(5) - 4, 'width': ax.X(6) - ax.X(5) + 8, 'stroke': YELLOW},
            'i-curve': {'stroke': TEAL},
            'pad-dot': {'o': 1, 'fill': YELLOW},
            'info-b': {'stroke': RED},
            'info-t': {'text': bi(f'Widest pair gap {max_g_diff:.2f} · frame 8 is padding',
                                  f'单组最大差距 {max_g_diff:.2f} · 第 8 帧为补位'), 'fill': YELLOW},
        },
    )

    # Step 5: Takeaway
    sc.change(
        bi('In this small example, a model can behave differently on its own than when told the truth, so test it on its own.',
           '在这个小例子里，模型独立生成时的表现和有真实帧提示时不同，所以要单独测试。'),
        {
            'pad-dot': {'fill': RED},
            'g-band': {'o': 0}, 'info-b': {'stroke': DIM}, 'info-t': {'fill': TEAL},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'teacher-vs-predicted-feedback': scene_teacher_vs_predicted_feedback().write(OUT, 'teacher-vs-predicted-feedback')}
print(json.dumps(dims))
