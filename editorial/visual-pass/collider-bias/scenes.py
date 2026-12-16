import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('collider-bias')
np = ns['np']
T1, T2, sel = ns['T1'], ns['T2'], ns['sel']

r_all = round(float(np.corrcoef(T1, T2)[0, 1]), 2) + 0.0
r_sel = round(float(np.corrcoef(T1[sel], T2[sel])[0, 1]), 2)
pct_sel = round(100 * float(sel.mean()))

# Fit regression lines on everyone and on selected
b0_all, b1_all = [float(v) for v in np.linalg.lstsq(np.column_stack([np.ones(len(T1)), T1]), T2, rcond=None)[0]]
b0_sel, b1_sel = [float(v) for v in np.linalg.lstsq(np.column_stack([np.ones(int(sel.sum())), T1[sel]]), T2[sel], rcond=None)[0]]

# Deterministic subsample of points from T1, T2 inside [-2.2, 2.2]^2
pts_rej, pts_adm = [], []
for x, y, s in zip(T1[:400], T2[:400], sel[:400]):
    xf, yf = float(x), float(y)
    if abs(xf) <= 2.15 and abs(yf) <= 2.15:
        if s and len(pts_adm) < 22:
            pts_adm.append((xf, yf))
        elif (not s) and len(pts_rej) < 38:
            pts_rej.append((xf, yf))
    if len(pts_adm) == 22 and len(pts_rej) == 38:
        break

OUT = R / 'public' / 'anim' / 'collider-bias'


def scene_admission_collider():
    sc = Scene(bi('How a cut-off links two unrelated scores',
                  '录取线如何让两门无关分数变相关'), h=256)

    ax = Axes(sc, 'ax', x=42, y=24, w=184, h=184,
              xlim=(-2.5, 2.5), ylim=(-2.5, 2.5),
              xticks=[-2, 0, 2], yticks=[-2, 0, 2],
              xlabel=bi('Test 1 score', '考试 1 分数'),
              ylabel=bi('Test 2', '考试 2'),
              shown=False, equal=True)

    # Scatter dots
    for i, (px, py) in enumerate(pts_rej):
        sc.circle(f'pr-{i}', ax.X(px), ax.Y(py), 3.0, fill=BLUE, o=0)
    for i, (px, py) in enumerate(pts_adm):
        sc.circle(f'pa-{i}', ax.X(px), ax.Y(py), 3.2, fill=BLUE, o=0)

    # Trend line for everyone
    sc.line('l-all', ax.X(-2.2), ax.Y(b0_all - 2.2 * b1_all),
            ax.X(2.2), ax.Y(b0_all + 2.2 * b1_all), color=BLUE, sw=2.0, o=0)

    # Cut-off line T1 + T2 = 1 -> from (-1.3, 2.3) to (2.3, -1.3)
    sc.line('l-cut', ax.X(-1.3), ax.Y(2.3), ax.X(2.3), ax.Y(-1.3),
            color=GREY, sw=1.8, dash='4 3', o=0)

    # Trend line for admitted only
    sc.line('l-sel', ax.X(-0.35), ax.Y(b0_sel - 0.35 * b1_sel),
            ax.X(2.2), ax.Y(b0_sel + 2.2 * b1_sel), color=RED, sw=2.4, o=0)

    # Right column: mini collider diagram + correlation readouts
    sc.rect('nt1-b', 252, 30, 34, 24, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('nt1-t', 269, 47, 'T_1', size=14, color=WHITE, weight=700, o=0)

    sc.rect('nt2-b', 344, 30, 34, 24, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('nt2-t', 361, 47, 'T_2', size=14, color=WHITE, weight=700, o=0)

    sc.rect('nc-b', 274, 84, 82, 26, fill='#172136', stroke=GREY, sw=1.6, rx=6, o=0)
    sc.text('nc-t', 315, 102, bi('Admitted', '被录取'), size=13, color=WHITE, weight=700, o=0)

    sc.arrow('e1-c', 276, 56, 298, 82, color=BLUE, sw=2.0, o=0)
    sc.arrow('e2-c', 354, 56, 332, 82, color=BLUE, sw=2.0, o=0)

    sc.text('txt-all', 315, 144,
            bi(f'All: {abs(r_all):.2f}', f'全体相关：{abs(r_all):.2f}'),
            size=14, color=BLUE, weight=700, o=0)
    sc.text('txt-cut', 315, 174, 'T_1 + T_2 > 1', size=13, color=GREY, weight=600, o=0)
    sc.text('txt-sel', 315, 204,
            bi(f'Admitted: {r_sel:.2f}', f'录取者：{r_sel:.2f}'),
            size=14, color=RED, weight=700, o=0)

    # Step 1: Unrelated in everyone
    s1 = ax.show(1)
    for i in range(len(pts_rej)):
        s1[f'pr-{i}'] = {'o': 0.8}
    for i in range(len(pts_adm)):
        s1[f'pa-{i}'] = {'o': 0.8}
    s1.update({
        'nt1-b': {'o': 1}, 'nt1-t': {'o': 1},
        'nt2-b': {'o': 1}, 'nt2-t': {'o': 1},
        'nc-b': {'o': 1}, 'nc-t': {'o': 1},
        'e1-c': {'o': 1}, 'e2-c': {'o': 1},
        'l-all': {'o': 1, 'stroke': YELLOW},
        'txt-all': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this simulation, across everyone the two test scores are unrelated: the cloud is round with correlation {abs(r_all):.2f}.',
                 f'在这个模拟里，全体申请人的两门考试分数互不相干：散点呈圆形，相关系数为 {abs(r_all):.2f}。'), s1)

    # Step 2: Admission cut-off T1 + T2 > 1
    sc.change(bi(f'Now admit only applicants whose two scores add up to more than 1 (the top {pct_sel}% above the line).',
                 f'现在只录取两门总分超过 1 的人（斜线上方前 {pct_sel}% 的申请人）。'), {
        'l-all': {'stroke': BLUE, 'o': 0.3}, 'txt-all': {'fill': BLUE},
        'l-cut': {'o': 1, 'stroke': YELLOW},
        'txt-cut': {'o': 1, 'fill': YELLOW},
        'nc-b': {'stroke': YELLOW},
    })

    # Step 3: Filter to admitted points only
    s3 = {'l-cut': {'stroke': GREY}, 'txt-cut': {'fill': GREY}}
    for i in range(len(pts_rej)):
        s3[f'pr-{i}'] = {'o': 0.16, 'fill': DIM}
    for i in range(len(pts_adm)):
        s3[f'pa-{i}'] = {'o': 1, 'fill': YELLOW, 'r': 3.6}
    sc.change(bi('Look only at the admitted group: anyone low on Test 1 had to score high on Test 2 to get in.',
                 '只看被录取的人群：考试 1 分数低的人，考试 2 必须够高才能过线。'), s3)

    # Step 4: Negative correlation among admitted (-0.62)
    s4 = {
        'nc-b': {'stroke': RED},
        'l-sel': {'o': 1, 'stroke': YELLOW},
        'txt-sel': {'o': 1, 'fill': YELLOW},
    }
    for i in range(len(pts_adm)):
        s4[f'pa-{i}'] = {'fill': TEAL}
    sc.change(bi(f'Inside this selected group, the two unrelated scores now tilt downward with correlation {r_sel:.2f}.',
                 f'在这个被筛选出的群体内部，原本无关的两门分数出现 {r_sel:.2f} 的负相关。'), s4)

    # Step 5: Takeaway
    sc.change(bi('Filtering or adjusting on a shared outcome—a collider—creates a fake link between independent causes.',
                 '按共同结果（碰撞变量）做筛选或调整，会在独立的原因之间凭空造出关联。'), {
        'l-sel': {'stroke': RED}, 'txt-sel': {'fill': RED},
    })

    return sc


dims = {'admission-collider': scene_admission_collider().write(OUT, 'admission-collider')}
print(json.dumps(dims))
