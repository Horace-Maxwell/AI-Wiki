import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('customer-support-ai')
N_tot = int(ns['N'])
INTENTS = ns['INTENTS']
true_lbl = ns['true']
run_fn = ns['run']

OUT = R / 'public' / 'anim' / 'customer-support-ai'


def scene_handoff_and_article_gate():
    ref_idx = INTENTS.index('refund_policy')

    def stats(tau, gate):
        auto, wrong, _ = run_fn(tau, gate)
        ok_pct = float(np.sum(auto & ~wrong)) / N_tot * 100.0
        err_pct = float(np.sum(wrong)) / N_tot * 100.0
        hum_pct = float(np.sum(~auto)) / N_tot * 100.0
        pol_cnt = int(np.sum(wrong & (true_lbl == ref_idx)))
        return ok_pct, err_pct, hum_pct, pol_cnt

    tau_lo, tau_hi, tau_95 = 0.50, 0.90, 0.95
    ok_50, err_50, hum_50, pol_50 = stats(tau_lo, False)
    auto_50 = ok_50 + err_50
    ok_50g, err_50g, hum_50g, pol_50g = stats(tau_lo, True)
    ok_90g, err_90g, hum_90g, pol_90g = stats(tau_hi, True)
    ok_95g, err_95g, hum_95g, pol_95g = stats(tau_95, True)

    sc = Scene(bi('When to answer, and when to hand off',
                  '客服 AI 何时自动答、何时转人工'), h=256)

    bx0 = 46.0
    bw_tot = 308.0
    y_bar = 86.0
    bh = 28.0

    def seg_geom(ok_p, err_p, hum_p):
        w_ok = ok_p / 100.0 * bw_tot
        w_err = max(2.0, err_p / 100.0 * bw_tot)
        w_hum = max(2.0, bw_tot - w_ok - w_err)
        return (bx0, w_ok), (bx0 + w_ok, w_err), (bx0 + w_ok + w_err, w_hum)

    (x_ok0, w_ok0), (x_er0, w_er0), (x_hu0, w_hu0) = seg_geom(ok_50, err_50, hum_50)

    # Policy-error bar scale (max 850 across 210px -> right edge <= 256, readout at x=268)
    pol_max = 850.0
    pol_span = 210.0
    y_pol = 188.0
    bh_pol = 20.0

    def Wp(cnt):
        return max(3.0, float(cnt) / pol_max * pol_span)

    # Declare ALL rect elements before ALL text elements
    sc.rect('seg-ok', x_ok0, y_bar, w_ok0, bh, fill=TEAL, rx=2, o=0)
    sc.rect('seg-err', x_er0, y_bar, w_er0, bh, fill=RED, rx=2, o=0)
    sc.rect('seg-hum', x_hu0, y_bar, w_hu0, bh, fill=BLUE, rx=2, o=0)

    sc.rect('gh-pol', bx0, y_pol, Wp(pol_50), bh_pol, fill='none', stroke=RED, rx=2, o=0)
    sc.rect('bar-pol', bx0, y_pol, Wp(pol_50), bh_pol, fill=RED, rx=2, o=0)

    # Declare ALL text elements
    sc.text('badge', 200, 24,
            bi(f'cut-off {tau_lo:.2f} (no article gate)',
               f'置信度门槛 {tau_lo:.2f}（无知识库门控）'),
            size=13, color=WHITE, weight=700, o=0)

    sc.text('hd-q', bx0, 54,
            bi(f'how {N_tot} incoming tickets are handled:',
               f'{N_tot} 张客服工单的处理去向：'),
            size=13, color=GREY, anchor='start', o=0)

    sc.text('leg-ok', 88, 75, bi('✓ auto right', '✓ 自动答对'), size=13, color=TEAL, weight=600, o=0)
    sc.text('leg-err', 200, 75, bi('✗ auto wrong', '✗ 自动答错'), size=13, color=RED, weight=600, o=0)
    sc.text('leg-hum', 312, 75, bi('→ human', '→ 转人工'), size=13, color=BLUE, weight=600, o=0)

    def split_lbl(ok_p, err_p, hum_p):
        return bi(f'{ok_p:.1f}% right  |  {err_p:.1f}% wrong  |  {hum_p:.1f}% human',
                  f'{ok_p:.1f}% 答对  |  {err_p:.1f}% 答错  |  {hum_p:.1f}% 转人工')

    sc.text('txt-split', 200, 134, split_lbl(ok_50, err_50, hum_50),
            size=13, color=WHITE, weight=600, o=0)

    sc.text('hd-pol', bx0, 175,
            bi('invented refund-policy errors (no article exists):',
               '编造的退款政策错答数（知识库无此文章）：'),
            size=13, color=GREY, anchor='start', o=0)

    sc.text('val-pol', 266, 203,
            bi(f'{pol_50} errors', f'{pol_50} 条错答'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    # Step 1: Loose 0.50 threshold without article gate
    sc.change(bi(f'At a loose {tau_lo:.2f} confidence cut-off, the bot answers {auto_50:.1f}% of tickets itself, sending {err_50:.1f}% wrong replies and {pol_50} bad refund answers.',
                 f'把置信度门槛放宽到 {tau_lo:.2f} 时，机器人独自回答 {auto_50:.1f}% 的工单，导致全队列 {err_50:.1f}% 被答错，并编出 {pol_50} 条错误退款回答。'), {
        'badge': {'o': 1, 'fill': YELLOW},
        'hd-q': {'o': 1}, 'leg-ok': {'o': 1}, 'leg-err': {'o': 1}, 'leg-hum': {'o': 1},
        'seg-ok': {'o': 0.85}, 'seg-err': {'o': 1, 'fill': YELLOW}, 'seg-hum': {'o': 0.85},
        'txt-split': {'o': 1},
        'hd-pol': {'o': 1},
        'bar-pol': {'o': 1, 'fill': YELLOW},
        'val-pol': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Require a retrieved KB article (at 0.50) -> refund errors plunge 789 -> 84
    (x_ok1, w_ok1), (x_er1, w_er1), (x_hu1, w_hu1) = seg_geom(ok_50g, err_50g, hum_50g)
    sc.change(bi(f'Refusing to answer when no help article was retrieved cuts wrong refund-policy answers from {pol_50} to {pol_50g} at the same {tau_lo:.2f} cut-off.',
                 f'加上“未检索到知识库文章就不答”的门控后，在同样 {tau_lo:.2f} 门槛下，错误退款回答从 {pol_50} 条骤降至 {pol_50g} 条。'), {
        'seg-ok': {'x': x_ok1, 'width': w_ok1},
        'seg-err': {'x': x_er1, 'width': w_er1, 'fill': RED},
        'seg-hum': {'x': x_hu1, 'width': w_hu1},
        'txt-split': {'text': split_lbl(ok_50g, err_50g, hum_50g)},
        'gh-pol': {'o': 0.5},
        'bar-pol': {'width': Wp(pol_50g), 'fill': YELLOW},
        'val-pol': {'fill': YELLOW, 'text': bi(f'{pol_50g} (was {pol_50})', f'{pol_50g}（原 {pol_50}）')},
        'badge': {'fill': YELLOW,
                  'text': bi(f'cut-off {tau_lo:.2f} + article gate → {pol_50g} policy errors',
                             f'门槛 {tau_lo:.2f} + 知识库门控 → {pol_50g} 条政策错答')},
    })

    # Step 3: Raise confidence cut-off to 0.90 (with KB gate)
    (x_ok2, w_ok2), (x_er2, w_er2), (x_hu2, w_hu2) = seg_geom(ok_90g, err_90g, hum_90g)
    sc.change(bi(f'Raising the cut-off to {tau_hi:.2f} hands {hum_90g:.1f}% of tickets to humans, shrinking wrong answers across the queue to {err_90g:.1f}% ({pol_90g} refund errors).',
                 f'再把门槛提高到 {tau_hi:.2f}，会把 {hum_90g:.1f}% 的工单转给人工，全队列错答率降至 {err_90g:.1f}%（剩 {pol_90g} 条退款错答）。'), {
        'seg-ok': {'x': x_ok2, 'width': w_ok2},
        'seg-err': {'x': x_er2, 'width': w_er2},
        'seg-hum': {'x': x_hu2, 'width': w_hu2, 'fill': YELLOW},
        'txt-split': {'fill': YELLOW, 'text': split_lbl(ok_90g, err_90g, hum_90g)},
        'bar-pol': {'width': Wp(pol_90g), 'fill': RED},
        'val-pol': {'fill': WHITE, 'text': bi(f'{pol_90g} errors', f'{pol_90g} 条错答')},
        'badge': {'fill': YELLOW,
                  'text': bi(f'cut-off {tau_hi:.2f} + article gate → {hum_90g:.1f}% to humans',
                             f'门槛 {tau_hi:.2f} + 知识库门控 → {hum_90g:.1f}% 转人工')},
    })

    # Step 4: Even at 0.95, misrouted tickets still leak 14 confident errors
    (x_ok3, w_ok3), (x_er3, w_er3), (x_hu3, w_hu3) = seg_geom(ok_95g, err_95g, hum_95g)
    sc.change(bi(f'Even at {tau_95:.2f} ({hum_95g:.1f}% sent to humans), {pol_95g} refund errors slip past because misrouted tickets pull another topic article confidently.',
                 f'即便收紧到 {tau_95:.2f}（{hum_95g:.1f}% 转人工），仍有 {pol_95g} 条退款错答漏过，因为分错意图的工单会自信地引用别的文章。'), {
        'seg-ok': {'x': x_ok3, 'width': w_ok3},
        'seg-err': {'x': x_er3, 'width': w_er3, 'fill': YELLOW},
        'seg-hum': {'x': x_hu3, 'width': w_hu3, 'fill': BLUE},
        'txt-split': {'fill': WHITE, 'text': split_lbl(ok_95g, err_95g, hum_95g)},
        'bar-pol': {'width': Wp(pol_95g), 'fill': YELLOW},
        'val-pol': {'fill': YELLOW, 'text': bi(f'{pol_95g} misrouted', f'{pol_95g} 条因分错漏过')},
        'badge': {'fill': YELLOW,
                  'text': bi(f'cut-off {tau_95:.2f} + gate: {err_95g:.1f}% wrong remain',
                             f'门槛 {tau_95:.2f} + 门控：仍剩 {err_95g:.1f}% 错答')},
    })

    # Step 5: Settle takeaway
    sc.change(bi('Safe support AI combines strict handoff thresholds with article grounding—and keeps people in the loop when mistakes carry real liability.',
                 '稳妥的客服 AI 把高门槛转人工与知识库依据门控结合起来，并在出错代价高的场景保留人工把关。'), {
        'seg-ok': {'fill': TEAL, 'o': 1},
        'seg-err': {'fill': RED},
        'seg-hum': {'fill': BLUE, 'o': 1},
        'bar-pol': {'fill': RED},
        'val-pol': {'fill': RED},
        'badge': {'fill': TEAL,
                  'text': bi(f'✓ article gate + strict handoff ({pol_50} → {pol_95g} policy errors)',
                             f'✓ 知识库门控 + 严格转人工（政策错答 {pol_50} → {pol_95g}）')},
    })

    return sc


dims = {'handoff-and-article-gate': scene_handoff_and_article_gate().write(OUT, 'handoff-and-article-gate')}
print(json.dumps(dims))
