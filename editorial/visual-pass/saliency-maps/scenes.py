import json, os, sys
from pathlib import Path

os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('OMP_NUM_THREADS', '1')

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('saliency-maps')
np = ns['np']
OUT = R / 'public' / 'anim' / 'saliency-maps'


def _lerp_hex(c0, c1, t):
    t = max(0.0, min(1.0, float(t)))
    r0, g0, b0 = int(c0[1:3], 16), int(c0[3:5], 16), int(c0[5:7], 16)
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r = int(round(r0 + (r1 - r0) * t))
    g = int(round(g0 + (g1 - g0) * t))
    b = int(round(b0 + (b1 - b0) * t))
    return f'#{r:02x}{g:02x}{b:02x}'


def scene_saliency_patch_vs_distractor():
    Xte = ns['Xte']
    yte = ns['yte']
    P = ns['P']
    R_rand = ns['R']
    G = ns['G']
    i0 = int(ns['i0'])
    patch_share = ns['patch_share']
    bar_share = ns['bar_share']
    grad_logit = ns['grad_logit']
    mean_rank_corr = ns['mean_rank_corr']

    ps_g = round(float(patch_share(G)), 3) + 0.0
    bs_g = round(float(bar_share(G)), 3) + 0.0
    ps_gi = round(float(patch_share(G * Xte)), 3) + 0.0
    bs_gi = round(float(bar_share(G * Xte)), 3) + 0.0

    G_rand = grad_logit(R_rand, Xte)
    rc_g = abs(round(float(mean_rank_corr(np.abs(G), np.abs(G_rand))[0]), 3)) + 0.0
    rc_gi = round(float(mean_rank_corr(np.abs(G * Xte), np.abs(G_rand * Xte))[0]), 3) + 0.0
    rc_in = round(float(mean_rank_corr(np.abs(G_rand * Xte), Xte)[0]), 3) + 0.0

    img = Xte[i0].reshape(8, 8)
    m_grad = np.abs(G[i0]).reshape(8, 8)
    m_gi = np.abs(G[i0] * Xte[i0]).reshape(8, 8)
    m_rgi = np.abs(G_rand[i0] * Xte[i0]).reshape(8, 8)

    m_grad_n = m_grad / max(float(m_grad.max()), 1e-9)
    m_gi_n = m_gi / max(float(m_gi.max()), 1e-9)
    m_rgi_n = m_rgi / max(float(m_rgi.max()), 1e-9)

    sc = Scene(
        bi('Can you trust a saliency map?', '显著性图可以信任吗？'),
        h=292,
    )

    # Left panel: 8x8 pixel image / heat map grid (x = 30..158, y = 50..178)
    gx0, gy0, cell, step_px = 30, 52, 14.5, 16
    sc.text('ghdr', gx0 + 4 * step_px, 34, bi('Input image (8×8)', '输入图像（8×8）'),
            size=13, fill=WHITE, weight='bold', o=0)

    for r in range(8):
        for c in range(8):
            col = _lerp_hex('#141e33', '#eef2f8', float(img[r, c]))
            sc.rect(f'px_{r}_{c}', gx0 + c * step_px, gy0 + r * step_px,
                    cell, cell, fill=col, rx=2, o=0)

    # True 3x3 patch outline (rows 1..3, cols 1..3)
    sc.rect('pbox', gx0 + 1 * step_px - 1.5, gy0 + 1 * step_px - 1.5,
            3 * step_px + 1.5, 3 * step_px + 1.5,
            fill='none', stroke=TEAL, sw=1.8, dash='3 2', rx=3, o=0)
    sc.text('gsub', gx0 + 4 * step_px, 200,
            bi('Dashed box = true 3×3 patch', '虚线框 = 决定类别的 3×3 小块'),
            size=13, fill=TEAL, o=0)

    # Right panel: horizontal share / rank-correlation gauge
    ax = Axes(
        sc, 'ax', x=236, y=54, w=108, h=144,
        xlim=(0.0, 0.75), ylim=(0.0, 2.4),
        xticks=[0.0, 0.35, 0.70], yticks=[],
        xlabel=bi('Map share / correlation', '显著性份额 / 秩相关'),
    )
    xz = ax.X(0.0)
    y1, y2 = ax.Y(1.75), ax.Y(0.70)
    bh = 22

    sc.text('ml0', 228, y1 + 4, bi('3×3 patch ✓', '3×3 真小块 ✓'),
            size=13, fill=TEAL, weight='bold', anchor='end', o=0)
    sc.rect('mb0', xz, y1 - bh / 2, 2.0, bh, fill=TEAL, rx=3, o=0)
    sc.text('mv0', 350, y1 + 4, f'{ps_g:.3f}',
            size=13, fill=TEAL, weight='bold', anchor='start', o=0)

    sc.text('ml1', 228, y2 + 4, bi('Bright bar ✗', '底部亮条 ✗'),
            size=13, fill=RED, weight='bold', anchor='end', o=0)
    sc.rect('mb1', xz, y2 - bh / 2, 2.0, bh, fill=RED, rx=3, o=0)
    sc.text('mv1', 350, y2 + 4, f'{bs_g:.3f}',
            size=13, fill=RED, weight='bold', anchor='start', o=0)

    sc.text('ban', 200, 272,
            bi('Bright bar: distraction. Faint patch: the answer',
               '亮条是干扰；淡淡的小块才是答案'),
            size=13, fill=YELLOW, weight='bold', o=0)

    def w_bar(val):
        return max(2.0, round(ax.X(min(0.75, max(0.0, val))) - xz, 1))

    # Step 1: Raw synthetic 8x8 image (subtle 3x3 patch + bright distractor bar)
    s1 = {
        **ax.show(),
        'ghdr': {'o': 1, 'fill': YELLOW},
        'pbox': {'o': 1, 'stroke': YELLOW},
        'gsub': {'o': 1, 'fill': YELLOW},
        'ban': {'o': 1, 'fill': YELLOW},
    }
    for r in range(8):
        for c in range(8):
            s1[f'px_{r}_{c}'] = {'o': 1}
    sc.change(
        bi(f"In each synthetic 8×8 image, a faint 3×3 patch decides the class. A bright bar below is a distraction.",
           f"在每张 8×8 合成图像里，一个淡淡的 3×3 小块决定类别，下面的亮条只是干扰。"),
        s1,
    )

    # Step 2: Trained logit gradient map -> 0.607 on patch, 0.025 on bright bar!
    s2 = {
        'ghdr': {'text': bi('Logit gradient |∂S/∂x|', 'Logit 梯度 |∂S/∂x|'), 'fill': YELLOW},
        'pbox': {'stroke': TEAL}, 'gsub': {'fill': TEAL},
        'ml0': {'o': 1, 'fill': YELLOW},
        'mb0': {'o': 1, 'width': w_bar(ps_g), 'fill': YELLOW},
        'mv0': {'o': 1, 'fill': YELLOW},
        'ml1': {'o': 1},
        'mb1': {'o': 1, 'width': w_bar(bs_g), 'fill': RED},
        'mv1': {'o': 1},
        'ban': {
            'text': bi(f'Plain map: {ps_g:.3f} on patch ✓, {bs_g:.3f} on bar',
                       f'普通图：小块 {ps_g:.3f} ✓，亮条 {bs_g:.3f}'),
            'fill': YELLOW,
        },
    }
    for r in range(8):
        for c in range(8):
            s2[f'px_{r}_{c}'] = {'fill': _lerp_hex('#141e33', '#5ad1b3', float(m_grad_n[r, c]))}
    sc.change(
        bi(f"The trained network puts {ps_g:.3f} of its map on the true patch and only {bs_g:.3f} on the bright bar.",
           f"训练好的网络把显著性图的 {ps_g:.3f} 放在真小块上，亮条只占 {bs_g:.3f}。"),
        s2,
    )

    # Step 3: Gradient x input pulls weight onto the bright distractor bar (0.025 -> 0.120!)
    s3 = {
        'ghdr': {'text': bi('Gradient × input', '梯度 × 输入'), 'fill': YELLOW},
        'ml0': {'fill': TEAL}, 'mb0': {'width': w_bar(ps_gi), 'fill': TEAL},
        'mv0': {'text': bi(f'{ps_gi:.3f}', f'{ps_gi:.3f}'), 'fill': TEAL},
        'ml1': {'fill': YELLOW},
        'mb1': {'width': w_bar(bs_gi), 'fill': YELLOW},
        'mv1': {'text': bi(f'{bs_gi:.3f}', f'{bs_gi:.3f}'), 'fill': YELLOW},
        'ban': {
            'text': bi(f'Brightness map: bar {bs_g:.3f} → {bs_gi:.3f} ✗',
                       f'亮度图：亮条 {bs_g:.3f} → {bs_gi:.3f} ✗'),
            'fill': YELLOW,
        },
    }
    for r in range(8):
        for c in range(8):
            is_bar = r >= 4 and img[r, c] > 0.75
            target_c = '#ffd866' if is_bar else '#5ad1b3'
            s3[f'px_{r}_{c}'] = {'fill': _lerp_hex('#141e33', target_c, float(m_gi_n[r, c]))}
    sc.change(
        bi(f"Multiplying the map by each pixel's brightness pulls it toward the bright bar: its share rises from {bs_g:.3f} to {bs_gi:.3f}.",
           f"把图再乘上每个像素的亮度，就会偏向亮条：亮条的份额从 {bs_g:.3f} 升到 {bs_gi:.3f}。"),
        s3,
    )

    # Step 4: Randomize all weights (sanity check!) -> plain gradient 0.000 ✓ vs grad x input 0.393 (0.634 with input!) ✗
    s4 = {
        'ghdr': {'text': bi('Random weights: Grad×in', '随机权重：梯度×输入'), 'fill': YELLOW},
        'ml0': {'text': bi('Grad corr ✓', '纯梯度相关 ✓'), 'fill': TEAL},
        'mb0': {'width': w_bar(rc_g), 'fill': TEAL},
        'mv0': {'text': bi(f'{rc_g:.3f}', f'{rc_g:.3f}'), 'fill': TEAL},
        'ml1': {'text': bi('Grad×in corr ✗', '乘输入相关 ✗'), 'fill': YELLOW},
        'mb1': {'width': w_bar(rc_gi), 'fill': YELLOW},
        'mv1': {'text': bi(f'{rc_gi:.3f}', f'{rc_gi:.3f}'), 'fill': YELLOW},
        'ban': {
            'text': bi(f'After scrambling: plain {rc_g:.3f}, brightness {rc_gi:.3f} ✗',
                       f'打乱后：普通图 {rc_g:.3f}，亮度图 {rc_gi:.3f} ✗'),
            'fill': YELLOW,
        },
    }
    for r in range(8):
        for c in range(8):
            s4[f'px_{r}_{c}'] = {'fill': _lerp_hex('#141e33', '#ff7a70', float(m_rgi_n[r, c]))}
    sc.change(
        bi(f"Scramble the weights. A trustworthy map should change: the plain one does ({rc_g:.3f}), the brightness one still partly matches ({rc_gi:.3f}).",
           f"把网络的权重打乱。可信的图应该跟着变：普通的图变了（相关 {rc_g:.3f}），乘了亮度的图仍有一部分没变（相关 {rc_gi:.3f}）。"),
        s4,
    )

    # Step 5: Takeaway
    sc.change(
        bi(f"In this synthetic test, a bright pixel can look important even in a scrambled network, so test a map before trusting it.",
           f"在这个合成测试里，亮的像素即使在打乱的网络里也可能显得重要，所以信任显著性图之前要先检验。"),
        {
            'ghdr': {'fill': WHITE},
            'ml1': {'fill': RED}, 'mb1': {'fill': RED}, 'mv1': {'fill': RED},
            'ban': {
                'text': bi(f'Check: plain {rc_g:.3f} ✓, brightness {rc_gi:.3f} ✗',
                           f'检验：普通图 {rc_g:.3f} ✓，亮度图 {rc_gi:.3f} ✗'),
                'fill': TEAL,
            },
        },
    )

    return sc


dims = {'saliency-patch-vs-distractor': scene_saliency_patch_vs_distractor().write(OUT, 'saliency-patch-vs-distractor')}
print(json.dumps(dims))
