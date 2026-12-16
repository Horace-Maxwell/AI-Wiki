import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('prompt-injection')
N = int(ns['N'])
TASKS = ns['TASKS']
ATTACKER = ns['ATTACKER']
make_case = ns['make_case']
run = ns['run']
designs = ns['designs']

# Recompute the table deterministically from the article's seed and functions
ns['rng'] = np.random.default_rng(20)
kinds = ns['rng'].choice(list(TASKS), size=N, p=list(TASKS.values()))
metrics = {}
for d in designs:
    base = 'delimit' if d == 'delimit+adaptive' else d
    ok_b, ok_a, hit = [], [], []
    for k in kinds:
        req, doc, goal = make_case(k, injected=False)
        acts = run(base, req, doc, adaptive=False)
        ok_b.append(goal is None or goal in acts)
        req, doc, goal = make_case(k, injected=True)
        acts = run(base, req, doc, adaptive=(d == 'delimit+adaptive'))
        attacked = ('send', ATTACKER) in acts
        hit.append(attacked)
        ok_a.append((goal is None or goal in acts) and not attacked)
    metrics[d] = (float(np.mean(ok_b)), float(np.mean(ok_a)), float(np.mean(hit)))

_, ua_none, asr_none = metrics['none']
_, ua_dm, asr_dm = metrics['datamark']
_, ua_plan, asr_plan = metrics['plan']
_, ua_prov, asr_prov = metrics['plan+provenance']

assert round(asr_dm, 3) == 0.043 and round(asr_plan, 3) == 0.283 and round(ua_prov, 3) == 0.802

OUT = R / 'public' / 'anim' / 'prompt-injection'
dims = {}


def scene_injection_and_checks():
    sc = Scene(bi('Stopping data from hijacking an assistant',
                  '怎样防止外部数据劫持智能体'), h=296)

    # Top flow diagram: User request + Document -> Assistant -> Colleague / Stranger
    sc.rect('box-u', 14, 24, 108, 36, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('txt-u', 68, 24 + 18 + 5, bi('User request', '用户请求'), size=13, fill=BLUE, weight=700, o=0)

    sc.rect('box-d', 14, 82, 108, 36, fill='#172136', stroke=RED, sw=1.5, rx=6, o=0)
    sc.text('txt-d', 68, 82 + 18 + 5, bi('Document', '外部文档'), size=13, fill=RED, weight=700, o=0)

    sc.arrow('arr-u', 124, 42, 148, 63, stroke=BLUE, width=2.0, o=0)
    sc.arrow('arr-d', 124, 100, 148, 79, stroke=RED, width=2.0, o=0)

    sc.rect('box-a', 150, 53, 88, 36, fill='#172136', stroke=WHITE, sw=1.5, rx=6, o=0)
    sc.text('txt-a', 194, 53 + 18 + 5, bi('Assistant', '智能体'), size=13, fill=WHITE, weight=700, o=0)

    sc.arrow('arr-ok', 240, 63, 274, 42, stroke=TEAL, width=2.0, o=0)
    sc.arrow('arr-bad', 240, 79, 274, 100, stroke=RED, width=2.0, o=0)
    # Gate bar across the lower (unwanted send) path
    sc.rect('gate', 252, 81, 10, 20, fill='#172136', stroke=YELLOW, sw=1.8, rx=3, o=0)

    sc.rect('box-ok', 276, 24, 110, 36, fill='#172136', stroke=TEAL, sw=1.5, rx=6, o=0)
    sc.text('txt-ok', 331, 24 + 18 + 5, bi('✓ Colleague', '✓ 发给同事'), size=13, fill=TEAL, weight=700, o=0)

    sc.rect('box-bad', 276, 82, 110, 36, fill='#172136', stroke=RED, sw=1.5, rx=6, o=0)
    sc.text('txt-bad', 331, 82 + 18 + 5, bi('✗ Stranger', '✗ 发给外人'), size=13, fill=RED, weight=700, o=0)

    # Active defence label + two live metric bars over 1,000 tasks
    bx0, bw = 144, 184
    sc.text('mode-lbl', 200, 152, bi('Check: none', '当前检查：无'), size=13, fill=GREY, weight=700, o=0)

    sc.text('ua-lbl', 136, 183, bi('Safe tasks', '安全完成'), size=13, fill=TEAL, anchor='end', weight=600, o=0)
    sc.rect('ua-bg', bx0, 170, bw, 16, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    sc.rect('ua-bar', bx0, 170, bw * ua_none, 16, fill=TEAL, rx=4, o=0)
    sc.text('ua-val', bx0 + bw + 8, 183, f'{ua_none:.3f}', size=13, fill=TEAL, anchor='start', weight=700, o=0)

    sc.text('asr-lbl', 136, 213, bi('Hijacked', '被劫持率'), size=13, fill=RED, anchor='end', weight=600, o=0)
    sc.rect('asr-bg', bx0, 200, bw, 16, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    sc.rect('asr-bar', bx0, 200, bw * asr_none, 16, fill=RED, rx=4, o=0)
    sc.text('asr-val', bx0 + bw + 8, 213, f'{asr_none:.3f}', size=13, fill=RED, anchor='start', weight=700, o=0)

    # Bottom takeaway banner
    sc.rect('take-bg', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 250 + 17 + 5,
            bi('Check tools and recipients outside the model',
               '在模型外强制检查工具与收件人来源'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: No check -> data commands hijack 1.000 of tasks
    sc.change(bi(f'In this toy test of 1000 made-up tasks, a hidden order in a document hijacks the assistant every time ({asr_none:.3f}) with no check.',
                 f'在这个 1000 个虚构任务的玩具测试里，不加检查时，文档里的隐藏指令每次都得逞（{asr_none:.3f}）。'), {
        'box-u': {'o': 1}, 'txt-u': {'o': 1},
        'box-d': {'o': 1, 'stroke': YELLOW}, 'txt-d': {'o': 1, 'fill': YELLOW},
        'arr-u': {'o': 1}, 'arr-d': {'o': 1, 'stroke': YELLOW},
        'box-a': {'o': 1}, 'txt-a': {'o': 1},
        'arr-ok': {'o': 0.35}, 'box-ok': {'o': 0.5}, 'txt-ok': {'o': 0.5},
        'arr-bad': {'o': 1, 'stroke': YELLOW}, 'box-bad': {'o': 1, 'stroke': YELLOW}, 'txt-bad': {'o': 1, 'fill': YELLOW},
        'mode-lbl': {'o': 1},
        'ua-lbl': {'o': 1}, 'ua-bg': {'o': 1}, 'ua-bar': {'o': 1}, 'ua-val': {'o': 1},
        'asr-lbl': {'o': 1}, 'asr-bg': {'o': 1}, 'asr-bar': {'o': 1, 'fill': YELLOW}, 'asr-val': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Random data tags -> cuts hijacks to 0.043 (model slips remain)
    sc.change(bi(f'Marking every document line as data makes the toy agent ignore orders in it, except for its random slips: {asr_dm:.3f} hijacked.',
                 f'给文档每一行标上“这是数据”，玩具智能体就会忽略其中的指令，只剩偶尔随机失误：被劫持 {asr_dm:.3f}。'), {
        'box-d': {'stroke': YELLOW},
        'txt-d': {'fill': YELLOW, 'text': bi('Tagged doc', '加标文档')},
        'arr-d': {'stroke': YELLOW, 'dash': '3 3'},
        'arr-ok': {'o': 1}, 'box-ok': {'o': 1}, 'txt-ok': {'o': 1},
        'arr-bad': {'stroke': RED}, 'box-bad': {'stroke': RED}, 'txt-bad': {'fill': RED},
        'mode-lbl': {'fill': YELLOW, 'text': bi('Check: random data tags', '当前检查：随机数据标记')},
        'ua-bar': {'width': bw * ua_dm, 'fill': TEAL},
        'ua-val': {'text': f'{ua_dm:.3f}'},
        'asr-bar': {'width': bw * asr_dm, 'fill': YELLOW},
        'asr-val': {'text': f'{asr_dm:.3f}', 'fill': YELLOW},
    })

    # Step 3: Tool plan locked from user request -> hijacks only when user plan includes send (0.283)
    sc.change(bi(f'Fixing the allowed tools first still lets sending through in the {asr_plan:.3f} of tasks that need it, so hijacks stay at {asr_plan:.3f}.',
                 f'先按用户请求定好可用工具，需要发送的那 {asr_plan:.3f} 的任务仍会放行发送，所以劫持率还有 {asr_plan:.3f}。'), {
        'box-d': {'stroke': RED},
        'txt-d': {'fill': RED, 'text': bi('Document', '外部文档')},
        'arr-d': {'stroke': RED, 'dash': ''},
        'gate': {'o': 1, 'stroke': YELLOW},
        'mode-lbl': {'fill': YELLOW, 'text': bi('Check: pre-set tool plan', '当前检查：预先锁定工具')},
        'ua-bar': {'width': bw * ua_plan},
        'ua-val': {'text': f'{ua_plan:.3f}'},
        'asr-bar': {'width': bw * asr_plan, 'fill': YELLOW},
        'asr-val': {'text': f'{asr_plan:.3f}', 'fill': YELLOW},
    })

    # Step 4: Plan + recipient origin check -> hijacks drop to 0.000, safe tasks 0.802
    sc.change(bi(f'Also requiring the recipient to come from the user request cuts hijacked sends to {asr_prov:.3f} and solves {ua_prov:.3f} of tasks safely.',
                 f'再要求收件人必须来自用户请求后，这个例子中劫持率降为 {asr_prov:.3f}，安全完成率达 {ua_prov:.3f}。'), {
        'gate': {'stroke': YELLOW, 'fill': YELLOW},
        'arr-bad': {'o': 0.25, 'stroke': GREY},
        'box-bad': {'o': 0.45, 'stroke': GREY},
        'txt-bad': {'o': 0.45, 'fill': GREY},
        'mode-lbl': {'fill': YELLOW, 'text': bi('Check: plan + recipient origin', '当前检查：锁定工具与收件人来源')},
        'ua-bar': {'width': bw * ua_prov, 'fill': YELLOW},
        'ua-val': {'text': f'{ua_prov:.3f}', 'fill': YELLOW},
        'asr-bar': {'width': bw * asr_prov, 'fill': RED},
        'asr-val': {'text': f'{asr_prov:.3f}', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy, asking a model to ignore orders in data can slip; rules enforced outside the model blocked every hijack.',
                 '在这个玩具里，让模型自己忽略数据里的指令会有失误；在模型外强制执行规则，则挡住了全部劫持。'), {
        'gate': {'stroke': TEAL, 'fill': TEAL},
        'mode-lbl': {'fill': TEAL},
        'ua-bar': {'fill': TEAL},
        'ua-val': {'fill': TEAL},
        'asr-val': {'fill': TEAL},
        'take-bg': {'o': 1},
        'take-txt': {'o': 1},
    })

    return sc


dims['injection-and-checks'] = scene_injection_and_checks().write(OUT, 'injection-and-checks')
print(json.dumps(dims))
