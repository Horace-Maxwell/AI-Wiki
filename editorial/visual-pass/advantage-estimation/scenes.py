import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('advantage-estimation')
args = ([1., 2., 3.], [0.2, 0.4, 0.6], [0.4, 0.6, 0.8], [False]*3, [False, False, True])
frag = ns['gae'](*args, gamma=0.9, lam=0.8)
lam1 = ns['gae'](*args, gamma=0.9, lam=1.0)

deltas = frag['deltas']        # [1.16, 2.14, 3.12]
adv8 = frag['advantages']      # [4.318208, 4.3864, 3.12]
adv1 = lam1['advantages']      # [5.6132, 4.948, 3.12]
gl = 0.9 * 0.8                 # 0.72
g1 = 0.9 * 1.0                 # 0.9 (gamma times lambda=1)

OUT = R / 'public' / 'anim' / 'advantage-estimation'
dims = {}


def scene_gae_backward_sweep():
    sc = Scene(bi('How GAE sweeps TD errors backward',
                  'GAE 如何把 TD 误差从后往前累加'), h=308)

    # Three step columns: t=0 (x=82), t=1 (x=200), t=2 (x=318)
    cx = [82, 200, 318]
    # Top row: TD residual cards
    for t in range(3):
        sc.rect(f'dbox-{t}', cx[t] - 46, 26, 92, 48, fill='#172136', stroke=BLUE, sw=1.4, rx=7, o=0)
        sc.text(f'dt-{t}', cx[t], 44, f't = {t}', size=13, color=GREY, weight=700, o=0)
        sc.text(f'dv-{t}', cx[t], 64, f'δ_{t} = {deltas[t]:.2f}', size=13, color=BLUE, weight=700, o=0)

    # Backward arrows between advantage bars (right to left)
    sc.arrow('arr-21', cx[2] - 28, 108, cx[1] + 28, 108, stroke=YELLOW, width=2.2, o=0)
    sc.text('al-21', (cx[1] + cx[2]) / 2, 98, f'×{gl:.2f}', size=13, color=YELLOW, weight=700, o=0)
    sc.arrow('arr-10', cx[1] - 28, 108, cx[0] + 28, 108, stroke=YELLOW, width=2.2, o=0)
    sc.text('al-10', (cx[0] + cx[1]) / 2, 98, f'×{gl:.2f}', size=13, color=YELLOW, weight=700, o=0)

    # Bottom bar chart for Advantage A_t (baseline y = 222, max height 90 for value 6.0)
    y_base = 222
    bw = 54
    def bh(v):
        return max(4.0, v / 6.0 * 92.0)
    def by(v):
        return y_base - bh(v)

    sc.line('base', 30, y_base, 370, y_base, color=DIM, sw=1.4, o=0)
    for t in range(3):
        sc.rect(f'ab-{t}', cx[t] - bw / 2, by(deltas[t]), bw, bh(deltas[t]), fill=TEAL, rx=4, o=0)
        sc.text(f'av-{t}', cx[t], by(deltas[t]) - 6, f'{deltas[t]:.2f}', size=13, color=WHITE, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 19 + 5,
            bi('One backward pass adds decayed future errors',
               '一次从后往前的扫描，按衰减权重累加未来误差'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Three one-step TD residuals
    s1 = {'base': {'o': 1}}
    for t in range(3):
        s1[f'dbox-{t}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'dt-{t}'] = {'o': 1}
        s1[f'dv-{t}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In the article’s 3-step example, the one-step TD residuals are {deltas[0]:.2f}, {deltas[1]:.2f}, and {deltas[2]:.2f}.',
                 f'在文中这个 3 步例子里，三步的单步 TD 残差依次是 {deltas[0]:.2f}、{deltas[1]:.2f} 和 {deltas[2]:.2f}。'), s1)

    # Step 2: Start backward sweep at t = 2
    s2 = {
        'dbox-0': {'stroke': BLUE}, 'dv-0': {'fill': BLUE},
        'dbox-1': {'stroke': BLUE}, 'dv-1': {'fill': BLUE},
        'dbox-2': {'stroke': YELLOW}, 'dv-2': {'fill': YELLOW},
        'ab-2': {'o': 1, 'y': by(adv8[2]), 'height': bh(adv8[2]), 'fill': YELLOW},
        'av-2': {'o': 1, 'y': by(adv8[2]) - 6, 'text': f'{adv8[2]:.2f}', 'fill': YELLOW},
    }
    sc.change(bi(f'Start the backward pass at the last step: no later residuals follow, so its advantage stays {adv8[2]:.2f}.',
                 f'从最后一步开始反向累加：后面没有更多残差，因此该步优势就是 {adv8[2]:.2f}。'), s2)

    # Step 3: Sweep to t = 1 (2.14 + 0.72 * 3.12 = 4.39)
    s3 = {
        'dbox-2': {'stroke': BLUE}, 'dv-2': {'fill': BLUE},
        'ab-2': {'fill': TEAL}, 'av-2': {'fill': WHITE},
        'arr-21': {'o': 1, 'stroke': YELLOW}, 'al-21': {'o': 1, 'fill': YELLOW},
        'dbox-1': {'stroke': YELLOW}, 'dv-1': {'fill': YELLOW},
        'ab-1': {'o': 1, 'y': by(adv8[1]), 'height': bh(adv8[1]), 'fill': YELLOW},
        'av-1': {'o': 1, 'y': by(adv8[1]) - 6, 'text': f'{adv8[1]:.2f}', 'fill': YELLOW},
    }
    sc.change(bi(f'Step back one: add {gl:.2f} times {adv8[2]:.2f} to {deltas[1]:.2f}, lifting the middle advantage to {adv8[1]:.2f}.',
                 f'往前退一步：把 {adv8[2]:.2f} 乘以 {gl:.2f} 加到 {deltas[1]:.2f} 上，中间一步的优势升至 {adv8[1]:.2f}。'), s3)

    # Step 4: Sweep to t = 0 (1.16 + 0.72 * 4.3864 = 4.32)
    s4 = {
        'arr-21': {'stroke': GREY}, 'al-21': {'fill': GREY},
        'dbox-1': {'stroke': BLUE}, 'dv-1': {'fill': BLUE},
        'ab-1': {'fill': TEAL}, 'av-1': {'fill': WHITE},
        'arr-10': {'o': 1, 'stroke': YELLOW}, 'al-10': {'o': 1, 'fill': YELLOW},
        'dbox-0': {'stroke': YELLOW}, 'dv-0': {'fill': YELLOW},
        'ab-0': {'o': 1, 'y': by(adv8[0]), 'height': bh(adv8[0]), 'fill': YELLOW},
        'av-0': {'o': 1, 'y': by(adv8[0]) - 6, 'text': f'{adv8[0]:.2f}', 'fill': YELLOW},
    }
    sc.change(bi(f'Step back to the first step: add {gl:.2f} times {adv8[1]:.2f} to {deltas[0]:.2f}, giving {adv8[0]:.2f}.',
                 f'再退到第一步：把 {adv8[1]:.2f} 乘以 {gl:.2f} 加到 {deltas[0]:.2f} 上，得到 {adv8[0]:.2f}。'), s4)

    # Step 5: Raise lambda from 0.8 to 1.0 -> stronger carry (x0.90) -> A_0 rises to 5.61
    s5 = {
        'dbox-0': {'stroke': BLUE}, 'dv-0': {'fill': BLUE},
        'arr-21': {'stroke': PURPLE}, 'al-21': {'text': f'×{g1:.1f}', 'fill': PURPLE},
        'arr-10': {'stroke': PURPLE}, 'al-10': {'text': f'×{g1:.1f}', 'fill': PURPLE},
        'ab-0': {'y': by(adv1[0]), 'height': bh(adv1[0]), 'fill': PURPLE},
        'av-0': {'y': by(adv1[0]) - 6, 'text': f'{adv1[0]:.2f}', 'fill': PURPLE},
        'ab-1': {'y': by(adv1[1]), 'height': bh(adv1[1]), 'fill': PURPLE},
        'av-1': {'y': by(adv1[1]) - 6, 'text': f'{adv1[1]:.2f}', 'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    }
    sc.change(bi(f'Raising λ to 1 passes future residuals back with less decay, lifting A_0 to {adv1[0]:.2f} in this small fragment.',
                 f'在这个小片段里，把 λ 升到 1 会减小衰减，让未来残差传得更远，A_0 升至 {adv1[0]:.2f}。'), s5)

    return sc


for name, fn in [('gae-backward-sweep', scene_gae_backward_sweep)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
