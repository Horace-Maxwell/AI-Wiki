import json, random, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('agent-workflows')
chain = ns['chain']
rate = ns['rate']

n_trials = 20000
rng = random.Random(0)
res = {}
for key, recall, retries in [('none', 0.0, 0), ('stop', 0.8, 0), ('retry', 0.8, 1)]:
    runs = [chain(rng, gate_recall=recall, retries=retries) for _ in range(n_trials)]
    # rounded from the four decimals the article prints, so both show the same percentages
    pct = lambda share: round(100 * round(share, 4) + 1e-6, 1)
    good, flagged = rate([r[0] for r in runs]), rate([r[2] for r in runs])
    ok, flg, sil = pct(good), pct(flagged), pct(1 - good - flagged)
    calls = round(sum(r[1] for r in runs) / n_trials, 2)
    res[key] = (ok, flg, sil, calls)

ok_no, _, sil_no, c_no = res['none']
ok_st, flg_st, sil_st, c_st = res['stop']
ok_rt, flg_rt, sil_rt, c_rt = res['retry']
step_pct = 95

OUT = R / 'public' / 'anim' / 'agent-workflows'
dims = {}


def scene_chain_gates_and_retries():
    sc = Scene(bi('How checks and retries steady a 4-step chain',
                  '代码检查与重试如何稳住四步流水线'), h=256)

    # Top pipeline: 4 sequential model calls (95% each) with 3 gates between them
    sx = [22, 118, 214, 310]
    for i, x in enumerate(sx):
        sc.rect(f'st-{i}', x, 18, 68, 30, fill='#172136', stroke=BLUE, sw=1.5, rx=5, o=0)
        sc.text(f'st-t{i}', x + 34, 38, bi(f'Step {i + 1}', f'第{i + 1}步'), size=13, color=WHITE, weight=600, o=0)
    for i in range(3):
        gx = sx[i] + 68
        sc.line(f'ln-{i}', gx + 2, 33, gx + 26, 33, stroke=GREY, width=1.8, o=0)
        sc.rect(f'gt-{i}', gx + 10, 23, 8, 20, fill=YELLOW, rx=2, o=0)

    # Bottom 100%-stacked outcome bars (Teal = right, Blue = caught/stopped, Red = silent wrong)
    bx, bw = 124, 190
    s = bw / 100.0
    rows = [
        ('no', 78, bi('No checks', '不加检查'), ok_no, 0.0, sil_no, f'{ok_no:.1f}% ✓'),
        ('st', 132, bi('Check & stop', '检查即停'), ok_st, flg_st, sil_st, f'{sil_st:.1f}% ✗'),
        ('rt', 186, bi('Check + retry', '检查+重试'), ok_rt, flg_rt, sil_rt, f'{ok_rt:.1f}% ✓'),
    ]
    for key, yy, label, ok_v, flg_v, sil_v, rtag in rows:
        sc.text(f'lbl-{key}', bx - 8, yy + 16, label, size=13, color=WHITE, anchor='end', o=0)
        sc.rect(f'ok-{key}', bx, yy, ok_v * s, 22, fill=TEAL, rx=2, o=0)
        if flg_v > 0:
            sc.rect(f'fl-{key}', bx + ok_v * s, yy, max(2, flg_v * s), 22, fill=BLUE, rx=0, o=0)
        sc.rect(f'si-{key}', bx + (ok_v + flg_v) * s, yy, max(3, sil_v * s), 22, fill=RED, rx=2, o=0)
        sc.text(f'tag-{key}', bx + bw + 8, yy + 16, rtag, size=13, color=WHITE, anchor='start', weight=700, o=0)

    # Legend row at bottom
    sc.text('leg-ok', 76, 238, bi('✓ Right', '✓ 全对'), size=13, color=TEAL, weight=600, o=0)
    sc.text('leg-fl', 200, 238, bi('! Caught error', '! 检出拦截'), size=13, color=BLUE, weight=600, o=0)
    sc.text('leg-si', 326, 238, bi('✗ Silent error', '✗ 静默出错'), size=13, color=RED, weight=600, o=0)

    # Step 1: 4 steps at 95% each -> 81.6% right, 18.4% silent failure
    s1 = {'lbl-no': {'o': 1, 'fill': YELLOW}, 'ok-no': {'o': 1},
          'si-no': {'o': 1, 'fill': YELLOW},
          'tag-no': {'o': 1, 'fill': YELLOW, 'text': f'{sil_no:.1f}% ✗'},
          'leg-ok': {'o': 1}, 'leg-si': {'o': 1}}
    for i in range(4):
        s1[f'st-{i}'] = {'o': 1}
        s1[f'st-t{i}'] = {'o': 1}
    for i in range(3):
        s1[f'ln-{i}'] = {'o': 1}
    sc.change(bi(f'Four chained calls at {step_pct}% each finish right {ok_no:.1f}% of the time, leaving {sil_no:.1f}% silently wrong.',
                 f'四步各 {step_pct}% 可靠的调用串起来只有 {ok_no:.1f}% 全对，{sil_no:.1f}% 会悄无声息地出错。'), s1)

    # Step 2: Code checks (gates, 80% catch rate) turn most silent errors into caught stops (only 3.7% silent)
    sc.change(bi(f'Adding code checks that catch 80% of bad steps cuts silent errors from {sil_no:.1f}% to {sil_st:.1f}% by flagging {flg_st:.1f}%.',
                 f'在步骤间加入能抓出 80% 错误的代码检查，可拦下 {flg_st:.1f}%，把静默错误从 {sil_no:.1f}% 压到 {sil_st:.1f}%。'), {
        'lbl-no': {'fill': WHITE}, 'si-no': {'fill': RED}, 'tag-no': {'fill': TEAL, 'text': f'{ok_no:.1f}% ✓'},
        'gt-0': {'o': 1, 'fill': YELLOW}, 'gt-1': {'o': 1, 'fill': YELLOW}, 'gt-2': {'o': 1, 'fill': YELLOW},
        'leg-fl': {'o': 1},
        'lbl-st': {'o': 1, 'fill': YELLOW}, 'ok-st': {'o': 1},
        'fl-st': {'o': 1, 'fill': YELLOW}, 'si-st': {'o': 1},
        'tag-st': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Pairing each check with 1 retry lifts success to 95.2% at 4.15 calls
    sc.change(bi(f'Retrying a caught step once lifts end-to-end success to {ok_rt:.1f}%, averaging {c_rt:.2f} calls instead of 4.',
                 f'发现错误后重试一次，端到端成功率升至 {ok_rt:.1f}%，平均仅花 {c_rt:.2f} 次调用（原为 4 次）。'), {
        'gt-0': {'fill': BLUE}, 'gt-1': {'fill': BLUE}, 'gt-2': {'fill': BLUE},
        'lbl-st': {'fill': WHITE}, 'fl-st': {'fill': BLUE}, 'tag-st': {'fill': RED},
        'lbl-rt': {'o': 1, 'fill': YELLOW},
        'ok-rt': {'o': 1, 'fill': YELLOW}, 'fl-rt': {'o': 1}, 'si-rt': {'o': 1},
        'tag-rt': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Remaining 4.2% silent errors — retries cannot fix what a check misses
    sc.change(bi(f'Because the check misses 1 in 5 bad outputs, {sil_rt:.1f}% still slip through unseen—retries only fix caught errors.',
                 f'由于检查仍会漏掉五分之一的坏输出，{sil_rt:.1f}% 仍会溜过——重试只能修补被抓住的错。'), {
        'lbl-rt': {'fill': WHITE}, 'ok-rt': {'fill': TEAL},
        'si-rt': {'fill': YELLOW},
        'tag-rt': {'fill': YELLOW, 'text': f'{sil_rt:.1f}% ✗'},
    })

    # Step 5: Takeaway
    sc.change(bi('Code checks expose hidden multi-step errors, and pairing a check with a retry recovers accuracy cheaply.',
                 '固定代码检查能把多步串联的隐蔽错误暴露出来，再配一次重试就能低成本找回正确率。'), {
        'si-rt': {'fill': RED},
        'tag-rt': {'fill': TEAL, 'text': f'{ok_rt:.1f}% ✓'},
    })

    return sc


dims['chain-gates-and-retries'] = scene_chain_gates_and_retries().write(OUT, 'chain-gates-and-retries')
print(json.dumps(dims))
