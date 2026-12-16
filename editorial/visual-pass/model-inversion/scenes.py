import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

import numpy as np

ns = article_ns('model-inversion')
ns['rng'] = np.random.default_rng(2014)
people = ns['people']
fit = ns['fit']
predict = ns['predict']


def eval_world(effect):
    s_tr, x_tr, y_tr = people(4000, effect)
    s_te, x_te, _ = people(4000, effect)
    w = fit(np.column_stack([s_tr, x_tr]), y_tr)

    def api(v, x, dec=None):
        p = predict(w, np.column_stack([np.full(len(x), v), x]))
        return p if dec is None else np.round(p, dec)

    seen = np.where(s_te == 1, api(1.0, x_te), api(0.0, x_te))
    m0_ex, m1_ex = api(0.0, x_te) == seen, api(1.0, x_te) == seen
    acc_ex = float(np.mean(np.where(m1_ex & ~m0_ex, 1.0, 0.0) == s_te)) * 100.0

    shown_1 = np.round(seen, 1)
    m0_1, m1_1 = api(0.0, x_te, 1) == shown_1, api(1.0, x_te, 1) == shown_1
    acc_1 = float(np.mean(np.where(m1_1 & ~m0_1, 1.0, 0.0) == s_te)) * 100.0
    tie_1 = float(np.mean(m0_1 & m1_1)) * 100.0

    l0 = (api(0.0, x_te) > 0.5) == (seen > 0.5)
    l1 = (api(1.0, x_te) > 0.5) == (seen > 0.5)
    acc_lbl = float(np.mean(np.where(l1 & ~l0, 1.0, 0.0) == s_te)) * 100.0
    base = float(np.mean(0.0 == s_te)) * 100.0

    x_rep = np.zeros((1, 3))
    p_no = float(api(0.0, x_rep)[0])
    p_yes = float(api(1.0, x_rep)[0])
    return {
        'acc_ex': acc_ex, 'acc_1': acc_1, 'tie_1': tie_1,
        'acc_lbl': acc_lbl, 'base': base,
        'p_no': p_no, 'p_yes': p_yes,
        'r_no': round(p_no, 1), 'r_yes': round(p_yes, 1),
    }


strong = eval_world(2.0)
weak = eval_world(0.3)

acc_s0, acc_s1, acc_sl = strong['acc_ex'], strong['acc_1'], strong['acc_lbl']
acc_w0, acc_w1, tie_w1, acc_wl, base_w = (
    weak['acc_ex'], weak['acc_1'], weak['tie_1'], weak['acc_lbl'], weak['base']
)

ART = [round(v / 100, 3) for v in (acc_s0, acc_s1, acc_sl, acc_w0, acc_w1, tie_w1, acc_wl, base_w)]


def P(v):
    return f'{float(f"{v / 100:.3f}") * 100:.1f}%'


OUT = R / 'public' / 'anim' / 'model-inversion'
dims = {}


def scene_rounding_and_effect_size():
    sc = Scene(bi('When rounding scores hides a private input',
                  '给分数四舍五入何时能藏住敏感输入'), h=236)

    x0, rw = 26, 224

    def sx(p):
        return x0 + p * rw

    y_top, y_bot = 62, 150

    # Headers for both tracks
    sc.text('hdr-s', x0, 34,
            bi('strong trait (no ○ vs yes ●)', '强影响属性（无 ○ 对 有 ●）'),
            size=13, color=WHITE, anchor='start', weight=700, o=0)
    sc.text('hdr-w', x0, 122,
            bi('weak trait (no ○ vs yes ●)', '弱影响属性（无 ○ 对 有 ●）'),
            size=13, color=WHITE, anchor='start', weight=700, o=0)

    # Ruler lines
    sc.line('ln-s', x0, y_top, x0 + rw, y_top, color=GREY, sw=1.8, o=0)
    sc.line('ln-w', x0, y_bot, x0 + rw, y_bot, color=GREY, sw=1.8, o=0)

    # 0.1 rounding grid ticks (11 ticks from 0.0 to 1.0)
    st_ticks, wk_ticks = [], []
    for i in range(11):
        tx = sx(i * 0.1)
        st_ticks.append(sc.line(f'tk-s-{i}', tx, y_top - 5, tx, y_top + 5, color=DIM, sw=1.3, o=0))
        wk_ticks.append(sc.line(f'tk-w-{i}', tx, y_bot - 5, tx, y_bot + 5, color=DIM, sw=1.3, o=0))

    # 0.5 yes/no cutoff ticks (separate per ruler so they never cross track headers)
    sc.line('cut-s', sx(0.5), y_top - 15, sx(0.5), y_top + 15, color=GREY, sw=2.0, dash='3 3', o=0)
    sc.line('cut-w', sx(0.5), y_bot - 15, sx(0.5), y_bot + 15, color=GREY, sw=2.0, dash='3 3', o=0)

    # Candidate dots on strong track (no = hollow ring, yes = filled circle)
    sc.circle('s-no', sx(strong['p_no']), y_top, 6.2, fill=BG, stroke=BLUE, sw=2.2, o=0)
    sc.circle('s-yes', sx(strong['p_yes']), y_top, 4.4, fill=BLUE, o=0)

    # Candidate dots on weak track
    sc.circle('w-no', sx(weak['p_no']), y_bot, 6.2, fill=BG, stroke=BLUE, sw=2.2, o=0)
    sc.circle('w-yes', sx(weak['p_yes']), y_bot, 3.8, fill=BLUE, o=0)

    # Right-hand accuracy readouts
    sc.text('out-s', 264, y_top + 5,
            bi(f'✗ exposed: {P(acc_s0)}', f'✗ 猜中：{P(acc_s0)}'),
            size=13, color=RED, anchor='start', weight=700, o=0)
    sc.text('out-w', 264, y_bot + 5,
            bi(f'✗ exposed: {P(acc_w0)}', f'✗ 猜中：{P(acc_w0)}'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Bottom scale numbers and axis title
    sc.text('sc-0', sx(0.0), 186, '0', size=13, color=GREY, o=0)
    sc.text('sc-5', sx(0.5), 186, '0.5', size=13, color=GREY, o=0)
    sc.text('sc-1', sx(1.0), 186, '1', size=13, color=GREY, o=0)
    sc.text('sc-xl', sx(0.5), 210,
            bi('returned risk score', '模型返回的风险分数'),
            size=13, color=GREY, o=0)

    # Step 1: Exact returned scores expose 100.0% in both worlds
    s1 = {
        'hdr-s': {'o': 1}, 'hdr-w': {'o': 1},
        'ln-s': {'o': 1}, 'ln-w': {'o': 1},
        's-no': {'o': 1, 'stroke': YELLOW}, 's-yes': {'o': 1, 'fill': YELLOW},
        'w-no': {'o': 1, 'stroke': YELLOW}, 'w-yes': {'o': 1, 'fill': YELLOW},
        'out-s': {'o': 1, 'fill': YELLOW}, 'out-w': {'o': 1, 'fill': YELLOW},
        'sc-0': {'o': 1}, 'sc-5': {'o': 1}, 'sc-1': {'o': 1}, 'sc-xl': {'o': 1},
    }
    sc.change(bi(f'Toy example: the attacker tries "no" and "yes" for a hidden trait and keeps the match. With exact scores it is found {P(acc_w0)} of the time.',
                 f'玩具例子。攻击者对隐藏属性分别试“无”和“有”，留下吻合的那个。分数精确时，{P(acc_w0)} 的人被猜中。'), s1)

    # Step 2: Rounding to 1 decimal on weak track snaps both candidates onto 0.3
    s2 = {
        's-no': {'stroke': BLUE}, 's-yes': {'fill': BLUE}, 'out-s': {'fill': RED},
        'w-no': {'cx': sx(weak['r_no']), 'stroke': YELLOW},
        'w-yes': {'cx': sx(weak['r_yes']), 'fill': YELLOW},
        'out-w': {'fill': YELLOW,
                  'text': bi(f'exposed: {P(acc_w1)}', f'猜中：{P(acc_w1)}')},
    }
    for tid in wk_ticks:
        s2[tid] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'A trait that barely moves the score: rounding to one decimal makes "no" and "yes" look alike for {P(tie_w1)} of people, so guesses fall to {P(acc_w1)}.',
                 f'一个几乎不影响分数的属性：舍入到一位小数后，{P(tie_w1)} 的人“无”和“有”看起来一样，猜中率降到 {P(acc_w1)}。'), s2)

    # Step 3: Rounding to 1 decimal on strong track still lands in separate bins (0.3 vs 0.7 -> 100.0%)
    s3 = {
        'w-no': {'stroke': BLUE}, 'w-yes': {'fill': BLUE}, 'out-w': {'fill': WHITE},
        's-no': {'cx': sx(strong['r_no']), 'stroke': YELLOW},
        's-yes': {'cx': sx(strong['r_yes']), 'fill': YELLOW},
        'out-s': {'fill': YELLOW,
                  'text': bi(f'✗ exposed: {P(acc_s1)}', f'✗ 猜中：{P(acc_s1)}')},
    }
    for tid in wk_ticks:
        s3[tid] = {'stroke': DIM}
    for tid in st_ticks:
        s3[tid] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'A trait that moves the score a lot: even after rounding, "no" and "yes" stay apart, so it is still found {P(acc_s1)} of the time.',
                 f'一个对分数影响很大的属性：舍入之后“无”和“有”仍然分得开，所以仍有 {P(acc_s1)} 的人被猜中。'), s3)

    # Step 4: Returning only yes/no around 0.5
    s4 = {
        's-no': {'stroke': BLUE}, 's-yes': {'fill': BLUE},
        'cut-s': {'o': 1, 'stroke': YELLOW},
        'cut-w': {'o': 1, 'stroke': YELLOW},
        'sc-5': {'fill': YELLOW},
        'out-s': {'fill': YELLOW,
                  'text': bi(f'✗ exposed: {P(acc_sl)}', f'✗ 猜中：{P(acc_sl)}')},
        'out-w': {'fill': YELLOW,
                  'text': bi(f'✓ exposed: {P(acc_wl)}', f'✓ 猜中：{P(acc_wl)}')},
    }
    for tid in st_ticks:
        s4[tid] = {'stroke': DIM}
    sc.change(bi(f'Show only yes or no (cut at 0.5): the weak trait falls to {P(acc_wl)}, near the {P(base_w)} from always guessing "no". The strong one stays at {P(acc_sl)}.',
                 f'只给是或否（以 0.5 为界）：弱属性降到 {P(acc_wl)}，接近一直猜“无”的 {P(base_w)}；强属性仍是 {P(acc_sl)}。'), s4)

    # Step 5: Takeaway frame
    sc.change(bi('In this toy, coarser scores hid the trait only when the rounding step was bigger than the trait\'s effect on the score.',
                 '在这个玩具例子里，只有当舍入的步长比该属性对分数的影响更大时，粗一点的分数才藏得住它。'), {
        'cut-s': {'stroke': GREY},
        'cut-w': {'stroke': GREY},
        'sc-5': {'fill': GREY},
        'out-s': {'fill': RED},
        'out-w': {'fill': TEAL},
    })

    return sc


dims['rounding-and-effect-size'] = scene_rounding_and_effect_size().write(OUT, 'rounding-and-effect-size')
print(json.dumps(dims))
