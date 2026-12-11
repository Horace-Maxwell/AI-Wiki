import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('limits-continuity')
punctured_quotient = ns['punctured_quotient']
continuous_extension = ns['continuous_extension']
square_delta = ns['square_delta']

h1 = F(1, 10)
left1 = punctured_quotient(1 - h1)    # 19/10
right1 = punctured_quotient(1 + h1)   # 21/10
ext1 = continuous_extension(1)        # 2

eps = ns['eps']                       # 1/100
delta = ns['delta']                   # 1/300
errs = ns['errors']                   # [1199/360000, 1201/360000]

OUT = R / 'public' / 'anim' / 'limits-continuity'
dims = {}


def scene_gap_vs_jump():
    sc = Scene(bi('Removable gap vs. unrepairable jump', '可去空缺对比不可修复的跳跃'), h=305)

    # Left plot: punctured quotient (x^2-1)/(x-1) around x=1
    axL = Axes(sc, 'axL', x=36, y=64, w=146, h=144,
               xlim=(0.0, 2.0), ylim=(0.5, 3.5),
               xticks=[0, 1, 2], yticks=[1, 2, 3],
               xlabel='x', ylabel='f(x)', shown=False)
    sc.text('hl', 109, 48, '(x²−1)/(x−1)', size=13, color=BLUE, weight=700, o=0)
    sc.line('q-l', axL.X(0.0), axL.Y(1.0), axL.X(0.95), axL.Y(1.95), color=BLUE, sw=2.4, o=0)
    sc.line('q-r', axL.X(1.05), axL.Y(2.05), axL.X(2.0), axL.Y(3.0), color=BLUE, sw=2.4, o=0)
    sc.circle('hole', axL.X(1.0), axL.Y(2.0), 5.0, fill='#0f172a', stroke=YELLOW, sw=2.2, o=0)
    sc.circle('dl', axL.X(float(1 - h1)), axL.Y(float(left1)), 3.0, fill=YELLOW, o=0)
    sc.circle('dr', axL.X(float(1 + h1)), axL.Y(float(right1)), 3.0, fill=YELLOW, o=0)
    sc.circle('fill-pt', axL.X(1.0), axL.Y(float(ext1)), 5.0, fill=YELLOW, o=0)

    # Right plot: threshold step function at x=0
    axR = Axes(sc, 'axR', x=228, y=64, w=146, h=144,
               xlim=(-1.0, 1.0), ylim=(-0.4, 1.4),
               xticks=[-1, 0, 1], yticks=[0, 1],
               xlabel='x', ylabel='y', shown=False)
    sc.text('hr', 301, 48, bi('Threshold jump', '阈值跳跃'), size=13, color=RED, weight=700, o=0)
    sc.line('st-l', axR.X(-1.0), axR.Y(0.0), axR.X(-0.04), axR.Y(0.0), color=BLUE, sw=2.6, o=0)
    sc.line('st-r', axR.X(0.0), axR.Y(1.0), axR.X(1.0), axR.Y(1.0), color=BLUE, sw=2.6, o=0)
    sc.circle('st-h', axR.X(0.0), axR.Y(0.0), 4.8, fill='#0f172a', stroke=RED, sw=2.0, o=0)
    sc.circle('st-s', axR.X(0.0), axR.Y(1.0), 4.8, fill=RED, o=0)
    sc.line('jump-v', axR.X(0.0), axR.Y(0.08), axR.X(0.0), axR.Y(0.92), color=YELLOW, sw=2.4, dash='4 3', o=0)
    sc.text('j-lbl', axR.X(0.14), axR.Y(0.5) + 4, bi('0 ≠ 1', '0 ≠ 1'), size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 248, 364, 34, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('bar-t', 200, 248 + 17 + 5,
            bi('Equal limits → fillable gap; unequal → unfixable jump',
               '左右极限相等可补全；左右极限不等则无法修补'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Punctured quotient approaches 2 from both sides
    s1 = axL.show(1)
    s1.update({'hl': {'o': 1}, 'q-l': {'o': 1}, 'q-r': {'o': 1}, 'hole': {'o': 1}, 'dl': {'o': 1}, 'dr': {'o': 1}})
    sc.change(bi(f'At x = 1 ± {h1}, (x²−1)/(x−1) gives {left1} and {right1}: both sides approach {ext1}, leaving a hole at x = 1.',
                 f'在 x = 1 ± {h1} 处，(x²−1)/(x−1) 取值 {left1} 与 {right1}：两侧都趋近 {ext1}，只在 x = 1 留下一处空缺。'), s1)

    # Step 2: Filling x=1 with 2 creates a continuous extension
    sc.change(bi(f'Assigning value {ext1} at x = 1 matches the two-sided limit and creates a continuous extension.',
                 f'把 x = 1 处的取值补为 {ext1}，就与双侧极限一致，得到连续延拓。'), {
        'dl': {'fill': BLUE, 'o': 0.7}, 'dr': {'fill': BLUE, 'o': 0.7},
        'hole': {'o': 0}, 'fill-pt': {'o': 1},
    })

    # Step 3: Threshold classifier has left limit 0 and right limit 1
    s3 = axR.show(1)
    s3.update({'fill-pt': {'fill': TEAL}, 'hr': {'o': 1},
               'st-l': {'o': 1}, 'st-r': {'o': 1}, 'st-h': {'o': 1}, 'st-s': {'o': 1},
               'jump-v': {'o': 1}, 'j-lbl': {'o': 1}})
    sc.change(bi('For the threshold function at x = 0, the left limit is 0 and the right limit is 1—a jump of 1.',
                 '阈值函数在 x = 0 的左极限为 0、右极限为 1，存在高度为 1 的跳跃。'), s3)

    # Step 4: Takeaway
    sc.change(bi('No single value at x = 0 can equal both 0 and 1, so the jump cannot be repaired.',
                 'x = 0 处的单一取值不可能同时等于 0 和 1，因此这种跳跃无法修补。'), {
        'jump-v': {'stroke': RED}, 'j-lbl': {'fill': RED},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


def scene_epsilon_delta_box():
    sc = Scene(bi('ε–δ guarantee for x² near x = 1', 'x² 在 x = 1 处的 ε–δ 容差保证'), h=305)

    ef = float(eps)      # 0.01
    df = float(delta)    # 0.003333...
    ax = Axes(sc, 'ax', x=62, y=56, w=310, h=156,
              xlim=(0.992, 1.008), ylim=(0.985, 1.015),
              xticks=[0.995, 1.0, 1.005], yticks=[0.99, 1.0, 1.01],
              xlabel='x', ylabel='x²', shown=False)

    xs = [0.992 + i * 0.016 / 40 for i in range(41)]
    sc.polyline('curve', ax.pts(xs, [v * v for v in xs]), color=BLUE, sw=2.5, o=0)

    # Horizontal epsilon band: y in [1 - eps, 1 + eps]
    ey_top, ey_bot = ax.Y(1.0 + ef), ax.Y(1.0 - ef)
    sc.rect('eband', ax.X(0.992), ey_top, ax.X(1.008) - ax.X(0.992), ey_bot - ey_top,
            fill=YELLOW, fill_opacity=0.14, stroke='none', o=0)
    sc.line('etop', ax.X(0.992), ey_top, ax.X(1.008), ey_top, color=YELLOW, sw=1.5, dash='4 3', o=0)
    sc.line('ebot', ax.X(0.992), ey_bot, ax.X(1.008), ey_bot, color=YELLOW, sw=1.5, dash='4 3', o=0)
    sc.text('elbl', ax.X(0.9924), ey_top - 6, '1 + ε', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Vertical delta band: x in [1 - delta, 1 + delta]
    dx_l, dx_r = ax.X(1.0 - df), ax.X(1.0 + df)
    sc.rect('dband', dx_l, ax.Y(1.015), dx_r - dx_l, ax.Y(0.985) - ax.Y(1.015),
            fill=YELLOW, fill_opacity=0.16, stroke='none', o=0)
    sc.line('dl', dx_l, ax.Y(1.015), dx_l, ax.Y(0.985), color=YELLOW, sw=1.6, dash='4 3', o=0)
    sc.line('dr', dx_r, ax.Y(1.015), dx_r, ax.Y(0.985), color=YELLOW, sw=1.6, dash='4 3', o=0)
    sc.text('dlbl', dx_r + 6, ax.Y(0.996), f'δ = {delta}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Sample points at 1 - delta/2 and 1 + delta/2
    x_s1, x_s2 = 1.0 - df / 2, 1.0 + df / 2
    sc.circle('p0', ax.X(1.0), ax.Y(1.0), 4.0, fill=WHITE, o=0)
    sc.circle('ps1', ax.X(x_s1), ax.Y(x_s1 * x_s1), 4.8, fill=YELLOW, o=0)
    sc.circle('ps2', ax.X(x_s2), ax.Y(x_s2 * x_s2), 4.8, fill=YELLOW, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 248, 364, 34, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('bar-t', 200, 248 + 17 + 5,
            bi(f'δ = min(1, ε/3) = {delta}  ⇒  |x² − 1| < 3δ = ε',
               f'取 δ = min(1, ε/3) = {delta}  ⇒  |x² − 1| < 3δ = ε'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Curve y=x^2 and requested epsilon band
    s1 = ax.show(1)
    s1.update({'curve': {'o': 1}, 'p0': {'o': 1},
               'eband': {'o': 1}, 'etop': {'o': 1}, 'ebot': {'o': 1}, 'elbl': {'o': 1}})
    sc.change(bi(f'Set output tolerance ε = {eps} around L = 1 for f(x) = x²: we must keep y inside (1 − ε, 1 + ε).',
                 f'对 f(x) = x² 在 L = 1 处给定输出容差 ε = {eps}，要求输出落在 (1 − ε, 1 + ε) 内。'), s1)

    # Step 2: Choose delta = min(1, eps/3) = 1/300
    sc.change(bi(f'Choose input radius δ = min(1, ε/3) = {delta}: inside this strip, |x+1| < 3 keeps |x²−1| < 3δ = ε.',
                 f'取输入半径 δ = min(1, ε/3) = {delta}：在此区间内 |x+1| < 3，保证 |x²−1| < 3δ = ε。'), {
        'eband': {'fill': TEAL, 'fill_opacity': 0.10}, 'etop': {'stroke': TEAL}, 'ebot': {'stroke': TEAL}, 'elbl': {'fill': TEAL},
        'dband': {'o': 1}, 'dl': {'o': 1}, 'dr': {'o': 1}, 'dlbl': {'o': 1},
    })

    # Step 3: Sample two points at 1 +/- delta/2
    sc.change(bi(f'At x = 1 ± δ/2, exact errors are {errs[0]} and {errs[1]}—both strictly smaller than ε = {eps}.',
                 f'取样点 x = 1 ± δ/2，精确误差为 {errs[0]} 与 {errs[1]}，都严格小于 ε = {eps}。'), {
        'dband': {'fill': TEAL, 'fill_opacity': 0.12}, 'dl': {'stroke': TEAL}, 'dr': {'stroke': TEAL}, 'dlbl': {'fill': TEAL},
        'ps1': {'o': 1}, 'ps2': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('Sample points only illustrate the claim; the inequality |x−1||x+1| < 3δ proves it for every x in the strip.',
                 '样点只作示例；不等式 |x−1||x+1| < 3δ 才对区间内所有 x 给出完整证明。'), {
        'ps1': {'fill': TEAL}, 'ps2': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('gap-vs-jump', scene_gap_vs_jump), ('epsilon-delta-box', scene_epsilon_delta_box)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
