import json, sys, math
sys.path.insert(0, '/Users/horacedong/Desktop/Github/AI-Wiki-interactive/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('reparameterization')
estimates = ns['estimates']
bernoulli = ns['bernoulli']

sigma = math.exp(-0.3)
eps_fixed = 0.5
mu1, mu2 = 0.7, 0.9
f1, path1, _ = estimates([eps_fixed], mu=mu1, rho=-0.3, target=-0.2)
f2, path2, _ = estimates([eps_fixed], mu=mu2, rho=-0.3, target=-0.2)
z1 = mu1 + sigma * eps_fixed
z2 = mu2 + sigma * eps_fixed
loss1, loss2 = float(f1[0]), float(f2[0])

bern = bernoulli(0.3)
p1, p2, u_fixed = 0.30, 0.40, 0.55

OUT = R / 'public' / 'anim' / 'reparameterization'
dims = {}


def scene_smooth_vs_threshold():
    sc = Scene(bi('Can a small nudge be followed to the sample?',
                  '微小的调整，样本感受得到吗'), h=304)

    # Top panel: Gaussian z = mu + sigma * eps (smooth movement!)
    sc.rect('top-bg', 18, 16, 364, 96, fill='#172136', stroke=DIM, sw=1.2, rx=8, o=0)
    sc.text('t-hdr', 30, 36, bi('Smooth: z = μ + σε, ε = 0.5', '光滑：z = μ + σε，ε = 0.5'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('t-stat', 370, 36, f'μ = {mu1:.1f} → z = {z1:.2f}', size=13, color=YELLOW, anchor='end', weight=700, o=0)

    gx0, gx1, gy = 40, 260, 74
    def GX(v):
        return gx0 + (v - 0.5) / 1.1 * (gx1 - gx0)

    sc.line('g-ax', gx0, gy, gx1, gy, color=GREY, sw=1.5, o=0)
    sc.circle('g-dot', GX(z1), gy, 6.0, fill=YELLOW, o=0)
    sc.text('g-z', GX(z1), gy + 22, f'z = {z1:.2f}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('g-slp', 322, 78, bi('slope 1 ✓', '斜率 1 ✓'), size=13, color=TEAL, weight=700, o=0)

    # Bottom panel: Bernoulli b = 1[u < p] (stuck flat at 0!)
    sc.rect('bot-bg', 18, 128, 364, 96, fill='#172136', stroke=DIM, sw=1.2, rx=8, o=0)
    sc.text('b-hdr', 30, 148, bi('Yes/no: b = 1 if u < p', '是非：u < p 时 b = 1'),
            size=13, color=RED, anchor='start', weight=700, o=0)
    sc.text('b-stat', 370, 148, f'p = {p1:.1f} → b = 0', size=13, color=GREY, anchor='end', weight=700, o=0)

    bx0, bx1, by = 40, 260, 186
    def BX(v):
        return bx0 + v * (bx1 - bx0)

    sc.line('b-ax', bx0, by, bx1, by, color=GREY, sw=1.5, o=0)
    # Threshold marker at p and fixed noise dot at u = 0.55
    sc.line('b-thr', BX(p1), by - 14, BX(p1), by + 14, color=YELLOW, sw=2.4, o=0)
    sc.text('b-pt', BX(p1), by + 26, f'p={p1:.1f}', size=13, color=YELLOW, weight=700, o=0)
    sc.circle('b-u', BX(u_fixed), by, 5.5, fill=BLUE, o=0)
    sc.text('b-ut', BX(u_fixed), by - 12, 'u=0.55', size=13, color=BLUE, o=0)
    sc.text('b-slp', 322, 190, bi('slope 0 ✕', '斜率 0 ✕'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 16, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 248 + 19 + 5,
            bi('Smooth z follows μ; yes/no b shows nothing',
               'z 跟着 μ 走；b 却看不出变化'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Gaussian with fixed eps = 0.5 at mu = 0.7
    sc.change(bi(f'Made-up draw with the noise held at ε = 0.5. With centre μ = {mu1:.1f}, the sample z lands at {z1:.2f}.',
                 f'虚构例子：噪声固定为 ε = 0.5。中心 μ = {mu1:.1f} 时，样本 z 落在 {z1:.2f}。'), {
        'top-bg': {'o': 1, 'stroke': YELLOW}, 't-hdr': {'o': 1}, 't-stat': {'o': 1},
        'g-ax': {'o': 1}, 'g-dot': {'o': 1, 'fill': YELLOW}, 'g-z': {'o': 1},
    })

    # Step 2: Nudge mu 0.7 -> 0.9: z slides smoothly by +0.20!
    sc.change(bi(f'Move μ to {mu2:.1f} with the same noise: z moves along to {z2:.2f}. How z responds can be measured: slope 1.',
                 f'噪声不变，把 μ 移到 {mu2:.1f}：z 跟着移到 {z2:.2f}。z 的反应可以量出来：斜率 1。'), {
        't-stat': {'text': f'μ = {mu2:.1f} → z = {z2:.2f}', 'fill': YELLOW},
        'g-dot': {'cx': GX(z2), 'fill': YELLOW},
        'g-z': {'x': GX(z2), 'text': f'z = {z2:.2f}', 'fill': YELLOW},
        'g-slp': {'o': 1, 'fill': TEAL},
    })

    # Step 3: Bernoulli threshold at p = 0.30, u = 0.55 -> b = 0
    sc.change(bi(f'A yes/no sample: b is 1 only if the random number u = {u_fixed:.2f} is below p = {p1:.1f}. It is not, so b = 0.',
                 f'是非样本：随机数 u = {u_fixed:.2f} 小于 p = {p1:.1f} 时 b 才为 1。这里不小于，所以 b = 0。'), {
        'top-bg': {'stroke': TEAL}, 'g-dot': {'fill': TEAL}, 'g-z': {'fill': TEAL}, 't-stat': {'fill': TEAL},
        'bot-bg': {'o': 1, 'stroke': YELLOW}, 'b-hdr': {'o': 1}, 'b-stat': {'o': 1, 'fill': YELLOW},
        'b-ax': {'o': 1}, 'b-thr': {'o': 1}, 'b-pt': {'o': 1}, 'b-u': {'o': 1}, 'b-ut': {'o': 1},
    })

    # Step 4: Nudge p 0.30 -> 0.40: threshold moves, b stays stuck at 0!
    sc.change(bi(f'Raise p to {p2:.1f}: b stays 0, so this draw shows slope 0. Yet the average of b rises as fast as p: slope 1.',
                 f'把 p 提到 {p2:.1f}：b 仍是 0，这次抽样的斜率为 0。但 b 的平均值随 p 同步上升，斜率是 1。'), {
        'b-thr': {'x1': BX(p2), 'x2': BX(p2), 'stroke': YELLOW},
        'b-pt': {'x': BX(p2), 'text': f'p={p2:.1f}', 'fill': YELLOW},
        'b-stat': {'text': f'p = {p2:.1f} → b = 0', 'fill': YELLOW},
        'b-slp': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Following a sample works when it moves smoothly with the setting. A yes/no jump hides the change.',
                 '样本随参数平滑移动时，顺着样本求斜率才行得通；是非跳变会把变化藏起来。'), {
        'bot-bg': {'stroke': RED}, 'b-thr': {'stroke': RED}, 'b-pt': {'fill': RED},
        'b-stat': {'fill': RED}, 'b-slp': {'fill': RED},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['smooth-vs-threshold'] = scene_smooth_vs_threshold().write(OUT, 'smooth-vs-threshold')
print(json.dumps(dims))
