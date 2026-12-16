import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ml-incident-response')
np_mod = ns['np']
simulate = ns['simulate']

strats = ['roll_forward', 'rollback', 'fallback', 'kill_switch']
ttms = []
harms = []
for s in strats:
    ttm, harm, _ = simulate('upstream_bug', s, 0.0)
    ttms.append(round(float(np_mod.median(ttm))))
    harms.append(round(float(harm.mean())))

OUT = R / 'public' / 'anim' / 'ml-incident-response'
dims = {}


def scene_matched_mitigation_harm():
    sc = Scene(bi('Stop the harm first with a matched tool',
                  '先用对症的工具止损，再查根因'), h=248)

    x0 = 114
    w_max = 140.0 / harms[1]
    ys = [52, 92, 132, 172]
    bh = 22

    sc.text('hdr', 200, 28,
            bi('Extra wrong decisions after a bug in another team\'s data', '另一个团队的数据出错后，多出的错误决策数'),
            size=13, fill=GREY, weight=700, o=0)

    labels = [
        bi('Fix forward', '等彻底修复'),
        bi('Roll back', '回滚旧模型'),
        bi('Fallback', '后备模型'),
        bi('Kill switch', '关停坏特征'),
    ]
    cols = [RED, RED, BLUE, TEAL]
    marks = ['', ' ✗', '', ' ✓']

    for i, (y, lbl, hval, tval, col, mk) in enumerate(zip(ys, labels, harms, ttms, cols, marks)):
        w = hval * w_max
        sc.text(f'rl-{i}', x0 - 8, y + 16, lbl, size=13, fill=WHITE, anchor='end', o=0)
        sc.rect(f'rb-{i}', x0, y, 0, bh, fill=col, rx=3, o=0)
        sc.text(f'rv-{i}', x0 + w + 8, y + 16,
                bi(f'{hval} ({tval} min){mk}', f'{hval}（{tval} 分钟）{mk}'),
                size=13, fill=col, anchor='start', weight=700, o=0)

    # Step 1: Waiting for full root-cause fix -> 199 min, 29247 wrong decisions
    sc.change(bi(f'Made-up example: a bug in another team\'s data makes the model err. The full fix takes about {ttms[0]} minutes: {harms[0]} extra wrong decisions.',
                 f'虚构例子：另一个团队的数据出了错，让模型总出错。等约 {ttms[0]} 分钟把问题彻底修好，会多出 {harms[0]} 次错误决策。'), {
        'hdr': {'o': 1},
        'rl-0': {'o': 1, 'fill': YELLOW},
        'rb-0': {'o': 1, 'width': harms[0] * w_max, 'fill': YELLOW},
        'rv-0': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Mismatched rollback fails on an upstream input bug -> 205 min, 30060 wrong decisions
    sc.change(bi(f'Going back to the old model does not help: it reads the same broken data. It takes {ttms[1]} minutes and costs {harms[1]} extra wrong decisions.',
                 f'换回旧模型没有用，它读的是同样的坏数据。这要 {ttms[1]} 分钟，多出 {harms[1]} 次错误决策。'), {
        'rl-0': {'fill': WHITE}, 'rb-0': {'fill': RED}, 'rv-0': {'fill': RED},
        'rl-1': {'o': 1, 'fill': YELLOW},
        'rb-1': {'o': 1, 'width': harms[1] * w_max, 'fill': YELLOW},
        'rv-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Universal fallback model switches in 21 min -> 6955 wrong decisions (small residual leak)
    sc.change(bi(f'A simpler fallback model that skips that data takes over in {ttms[2]} minutes. Extra wrong decisions fall to {harms[2]}, but a few remain.',
                 f'一个不用那份数据的简单后备模型，{ttms[2]} 分钟内接手。多出的错误决策降到 {harms[2]} 次，但仍有一些。'), {
        'rl-1': {'fill': WHITE}, 'rb-1': {'fill': RED}, 'rv-1': {'fill': RED},
        'rl-2': {'o': 1, 'fill': YELLOW},
        'rb-2': {'o': 1, 'width': harms[2] * w_max, 'fill': YELLOW},
        'rv-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Matched feature kill switch mitigates in 19 min -> 4707 wrong decisions
    sc.change(bi(f'A kill switch, built in advance, turns off just that input in {ttms[3]} minutes. Extra wrong decisions fall to {harms[3]}.',
                 f'提前做好的“关停开关”，{ttms[3]} 分钟内只关掉那一项输入。多出的错误决策降到 {harms[3]} 次。'), {
        'rl-2': {'fill': WHITE}, 'rb-2': {'fill': BLUE}, 'rv-2': {'fill': BLUE},
        'rl-3': {'o': 1, 'fill': YELLOW},
        'rb-3': {'o': 1, 'width': harms[3] * w_max, 'fill': YELLOW},
        'rv-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this made-up run, stopping the harm fast beat waiting for the root cause, but only when the tool matched the fault.',
                 '在这个虚构例子里，先快速止损比等查出根因好得多，但前提是所用的工具对得上故障。'), {
        'rl-3': {'fill': WHITE},
        'rb-3': {'fill': TEAL},
        'rv-3': {'fill': TEAL},
    })

    return sc


dims['matched-mitigation-harm'] = scene_matched_mitigation_harm().write(OUT, 'matched-mitigation-harm')
print(json.dumps(dims))
