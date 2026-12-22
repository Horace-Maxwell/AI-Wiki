import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *

ns = article_ns('elbo')
discrete = ns['discrete']

joint = [0.1, 0.4]
res_rest = discrete(joint, [1.0, 0.0])   # elbo -2.30, gap 1.61
res_unif = discrete(joint, [0.5, 0.5])   # elbo -0.92, gap 0.22, single terms [-1.61, -0.22]
res_true = discrete(joint, [0.2, 0.8])   # elbo -0.69, gap 0.00

log_ev = res_unif['log_evidence']        # -0.6931
e_rest, g_rest = res_rest['elbo'], res_rest['gap']
e_unif, g_unif = res_unif['elbo'], res_unif['gap']
e_true, g_true = res_true['elbo'], res_true['gap']
samp_hi = max(res_unif['single_sample_terms'])  # -0.2231 > log_ev!

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'elbo'
dims = {}


def scene_tightening_the_gap():
    sc = Scene(bi('How a better guess closes the ELBO gap',
                  '更好的猜测怎样缩小 ELBO 差距'), h=290)

    # Top banner
    sc.rect('hdr', 18, 10, 364, 28, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('htxt', 200, 29, bi('q = (1.0, 0.0): far below the line',
                                'q = (1.0, 0.0)：远低于虚线'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Vertical number-line axes on left (values from -2.6 to 0.0)
    ax = Axes(sc, 'ax', x=52, y=62, w=178, h=158,
              xlim=(0, 3), ylim=(-2.6, 0.1),
              xticks=[], yticks=[-2.5, -1.5, -0.5],
              ylabel=bi('log value', '对数值'), shown=False)

    # Fixed ceiling line: log p(x) = -0.69
    y_ev = ax.Y(log_ev)
    sc.line('ev-ln', ax.X(0), y_ev, ax.X(3), y_ev, stroke=TEAL, width=2.2, dash='5 3', o=0)
    sc.text('ev-lbl', ax.X(2.95), y_ev - 10, bi(f'log p(x) = {log_ev:.2f}', f'对数概率 {log_ev:.2f}'),
            size=13, fill=TEAL, anchor='end', weight=700, o=0)

    # Moving ELBO horizontal marker + vertical KL gap segment between ELBO and log_ev
    x_mid = ax.X(0.55)
    y_r = ax.Y(e_rest)
    sc.line('gap-ln', x_mid, y_ev, x_mid, y_r, stroke=RED, width=4.0, o=0)
    sc.circle('elbo-pt', x_mid, y_r, 6.5, fill=BLUE, o=0)

    # Single-sample dot (appears at step 4 above log_ev!)
    x_smp = ax.X(2.2)
    sc.circle('smp-pt', x_smp, ax.Y(samp_hi), 6.0, fill=RED, o=0)
    sc.text('smp-lbl', x_smp, ax.Y(samp_hi) - 11, f'{samp_hi:.2f}', size=13, fill=RED, weight=700, o=0)

    # Right readout card (x=244..384)
    sc.rect('card', 244, 56, 140, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('c-q', 314, 86, 'q = (1.0, 0.0)', size=13, fill=WHITE, weight=700, o=0)
    sc.text('c-elbo', 314, 122, bi(f'ELBO {e_rest:.2f}', f'下界 {e_rest:.2f}'), size=13, fill=BLUE, weight=700, o=0)
    sc.text('c-gap', 314, 158, bi(f'KL gap {g_rest:.2f}', f'KL 差距 {g_rest:.2f}'),
            size=13, fill=RED, weight=700, o=0)
    sc.text('c-note', 314, 196, bi('below the line', '低于虚线'), size=13, fill=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 18, 244, 364, 30, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('ttxt', 200, 264, bi('Exact guess: no gap. One sample can overshoot',
                                 '猜准则无差距；单次抽样仍可能越线'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: q = (1.0, 0.0) -> ELBO = -2.30, huge KL gap = 1.61
    s1 = ax.show(1)
    s1.update({
        'hdr': {'o': 1, 'stroke': YELLOW}, 'htxt': {'o': 1},
        'ev-ln': {'o': 1}, 'ev-lbl': {'o': 1},
        'gap-ln': {'o': 1, 'stroke': YELLOW}, 'elbo-pt': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1, 'stroke': YELLOW},
        'c-q': {'o': 1}, 'c-elbo': {'o': 1, 'fill': YELLOW}, 'c-gap': {'o': 1, 'fill': YELLOW}, 'c-note': {'o': 1},
    })
    sc.change(bi('A hidden choice has two states; q is our guess. All on the first, the lower bound (ELBO) is −2.30, far under −0.69.',
                 '一个看不见的选择有两种状态，q 是我们的猜测。全押第一种时，下界（ELBO）是 −2.30，远低于 −0.69。'), s1)

    # Step 2: q = (0.5, 0.5) -> ELBO climbs to -0.92, gap shrinks to 0.22
    y_u = ax.Y(e_unif)
    sc.change(bi('Split the guess evenly between the two. The ELBO rises to −0.92, so the gap to −0.69 shrinks to 0.22.',
                 '把猜测平分给两种状态。ELBO 升到 −0.92，与 −0.69 的差距缩到 0.22。'), {
        'htxt': {'text': bi('q = (0.5, 0.5): gap shrinks to 0.22', 'q = (0.5, 0.5)：差距缩小到 0.22'), 'fill': YELLOW},
        'gap-ln': {'y2': y_u, 'stroke': YELLOW},
        'elbo-pt': {'cy': y_u, 'fill': YELLOW},
        'c-q': {'text': 'q = (0.5, 0.5)'},
        'c-elbo': {'text': bi(f'ELBO {e_unif:.2f}', f'下界 {e_unif:.2f}'), 'fill': YELLOW},
        'c-gap': {'text': bi(f'KL gap {g_unif:.2f}', f'KL 差距 {g_unif:.2f}'), 'fill': YELLOW},
    })

    # Step 3: q = (0.2, 0.8) = true posterior -> ELBO touches log_ev (-0.69), gap = 0.00!
    y_t = ax.Y(e_true)
    sc.change(bi('Now guess the exact answer, 0.2 and 0.8. The ELBO touches −0.69 and the gap is gone.',
                 '改用准确答案 0.2 和 0.8 作猜测。ELBO 碰到 −0.69，差距消失。'), {
        'htxt': {'text': bi('q = (0.2, 0.8): exact answer, gap 0', 'q = (0.2, 0.8)：准确答案，差距为 0'), 'fill': YELLOW},
        'gap-ln': {'y2': y_t, 'o': 0},
        'elbo-pt': {'cy': y_t, 'fill': YELLOW},
        'c-q': {'text': 'q = (0.2, 0.8)', 'fill': YELLOW},
        'c-elbo': {'text': bi(f'ELBO {e_true:.2f}', f'下界 {e_true:.2f}'), 'fill': YELLOW},
        'c-gap': {'text': bi('KL gap 0.00 ✓', 'KL 差距 0.00 ✓'), 'fill': YELLOW},
        'c-note': {'text': bi('on the line', '正好在线上'), 'fill': TEAL},
    })

    # Step 4: Warning! Single Monte Carlo draw under uniform q jumps ABOVE log_ev to -0.22!
    sc.change(bi('Back to the even guess. One random sample can give −0.22, above the line, though the average stays below.',
                 '回到平分的猜测。单次随机抽样可能得到 −0.22，越过那条线，但平均值仍在线下。'), {
        'htxt': {'text': bi('one sample from even q overshoots', '平分猜测下，单次抽样越线'), 'fill': YELLOW},
        'elbo-pt': {'cy': y_u, 'fill': BLUE},
        'gap-ln': {'y2': y_u, 'o': 1, 'stroke': RED},
        'smp-pt': {'o': 1, 'fill': YELLOW},
        'smp-lbl': {'o': 1, 'fill': YELLOW},
        'card': {'stroke': RED},
        'c-q': {'text': 'q = (0.5, 0.5)', 'fill': WHITE},
        'c-elbo': {'text': bi(f'ELBO {e_unif:.2f}', f'下界 {e_unif:.2f}'), 'fill': BLUE},
        'c-gap': {'text': bi(f'1 sample: {samp_hi:.2f}', f'单次抽样：{samp_hi:.2f}'), 'fill': YELLOW},
        'c-note': {'text': bi('above the line!', '高于虚线！'), 'fill': RED},
    })

    # Step 5: Takeaway
    sc.change(bi('So the ELBO is a floor under the data’s log probability on average. A single sample of it can land above.',
                 '所以 ELBO 平均来说不超过数据的对数概率，但单次抽样的结果可能超过。'), {
        'hdr': {'stroke': TEAL}, 'htxt': {'fill': WHITE},
        'smp-pt': {'fill': RED}, 'smp-lbl': {'fill': RED},
        'c-gap': {'fill': RED},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['tightening-the-gap'] = scene_tightening_the_gap().write(OUT, 'tightening-the-gap')
print(json.dumps(dims))
