import json, random, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('agent-reflection')
make_task = ns['make_task']
self_tests = ns['self_tests']
run = ns['run']

n_tasks = 1000
rng = random.Random(0)
tasks = [make_task(rng) for _ in range(n_tasks)]
suites = [self_tests(t, rng) for t in tasks]

p_first = round(100 * sum(t['prior'][0] == t['correct'] for t in tasks) / n_tasks, 1)


def eval_setting(evaluator, window):
    r = random.Random(1)
    right = fix = brk = 0
    for task, tests in zip(tasks, suites):
        cand, _ = run(task, r, evaluator, window, tests)
        ok = cand == task['correct']
        first_ok = task['prior'][0] == task['correct']
        right += ok
        fix += ok and not first_ok
        brk += first_ok and not ok
    return round(100 * right / n_tasks, 1), fix, brk


p_ora1, _, _ = eval_setting('oracle', 1)
p_ora3, _, _ = eval_setting('oracle', 3)
p_self3, _, _ = eval_setting('self-tests', 3)
p_int3, fix_int, brk_int = eval_setting('intrinsic', 3)

OUT = R / 'public' / 'anim' / 'agent-reflection'
dims = {}


def scene_reflection_needs_signal():
    sc = Scene(bi('Reflection only helps with a signal to trust',
                  '反思只有在反馈可信时才有帮助'), h=248)

    bx = 142
    scale = 1.92  # 100% -> 192 px (ends at 334, leaving room for % label)
    x_base = bx + p_first * scale

    # First-attempt baseline header and vertical dashed line
    sc.text('base-lbl', x_base, 22,
            bi(f'First try: {p_first:.1f}%', f'首次：{p_first:.1f}%'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.line('base-ln', x_base, 30, x_base, 226, stroke=YELLOW, width=1.6, dash='4 3', o=0)

    rows = [
        ('ora1', 46, bi('True tests (1 note)', '真测试（记1条）'), p_ora1),
        ('ora3', 92, bi('True tests (3 notes)', '真测试（记3条）'), p_ora3),
        ('self', 138, bi('Self-written tests', '自写含噪测试'), p_self3),
        ('intr', 184, bi('No tests (doubt)', '无测试纯怀疑'), p_int3),
    ]

    for key, yy, label, val in rows:
        sc.text(f'lbl-{key}', bx - 8, yy + 16, label, size=13, color=WHITE, anchor='end', o=0)
        # Start bar at first-try width so the reader sees each regime grow or shrink from 37.1%
        sc.rect(f'bar-{key}', bx, yy, p_first * scale, 22, fill=YELLOW, rx=3, o=0)
        tx = bx + max(val, p_first) * scale + 8 if key != 'intr' else bx + p_first * scale + 8
        sc.text(f'pct-{key}', tx, yy + 16, f'{val:.1f}%',
                size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Step 1: First-try baseline (37.1%) + True tests with 1 saved note -> 75.9%
    sc.change(bi(f'Made-up coding tasks: first tries succeed {p_first:.1f}% of the time. With true test feedback and 1 saved note, retries climb to {p_ora1:.1f}%.',
                 f'虚构编程任务：首次尝试正确率 {p_first:.1f}%。有真实测试反馈并记住 1 条教训时，重试升至 {p_ora1:.1f}%。'), {
        'base-lbl': {'o': 1, 'fill': YELLOW}, 'base-ln': {'o': 1, 'stroke': YELLOW},
        'lbl-ora1': {'o': 1, 'fill': YELLOW},
        'bar-ora1': {'o': 1, 'width': p_ora1 * scale, 'fill': YELLOW},
        'pct-ora1': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Keeping 3 notes stops repeating earlier mistakes -> 99.2%
    sc.change(bi(f'Keeping 3 failure notes instead of 1 stops the agent from repeating earlier mistakes, reaching {p_ora3:.1f}%.',
                 f'保留 3 条失败教训而非 1 条，能避免重犯早期错误，正确率升至 {p_ora3:.1f}%。'), {
        'base-lbl': {'fill': GREY}, 'base-ln': {'stroke': GREY},
        'lbl-ora1': {'fill': WHITE}, 'bar-ora1': {'fill': BLUE}, 'pct-ora1': {'fill': BLUE},
        'lbl-ora3': {'o': 1, 'fill': YELLOW},
        'bar-ora3': {'o': 1, 'width': p_ora3 * scale, 'fill': YELLOW},
        'pct-ora3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Self-written noisy tests -> 54.4% due to false passes
    sc.change(bi(f'When the agent writes its own noisy tests, wrong code often passes them, capping accuracy at {p_self3:.1f}%.',
                 f'若改用智能体自写的含噪测试，错误程序常被误判通过，正确率止步于 {p_self3:.1f}%。'), {
        'lbl-ora3': {'fill': WHITE}, 'bar-ora3': {'fill': TEAL}, 'pct-ora3': {'fill': TEAL},
        'lbl-self': {'o': 1, 'fill': YELLOW},
        'bar-self': {'o': 1, 'width': p_self3 * scale, 'fill': YELLOW},
        'pct-self': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: No external tests (uninformative self-doubt) -> shrinks below 37.1% down to 30.6%
    sc.change(bi(f'With no tests at all, self-doubt breaks {brk_int} right answers while fixing {fix_int}, dropping accuracy to {p_int3:.1f}%.',
                 f'完全没有外部测试时，盲目怀疑改坏 {brk_int} 题、仅修好 {fix_int} 题，正确率反降至 {p_int3:.1f}%。'), {
        'lbl-self': {'fill': WHITE}, 'bar-self': {'fill': PURPLE}, 'pct-self': {'fill': PURPLE},
        'lbl-intr': {'o': 1, 'fill': YELLOW},
        'bar-intr': {'o': 1, 'width': p_int3 * scale, 'fill': YELLOW},
        'pct-intr': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Reflection turns feedback into useful notes, but it cannot invent truth: in this test, retrying with no real check made things worse.',
                 '反思能把反馈转化为有用的教训，却无法凭空制造真知；在这个测试里，没有可靠检查的重试反而更糟。'), {
        'lbl-intr': {'fill': WHITE}, 'bar-intr': {'fill': RED}, 'pct-intr': {'fill': RED},
    })

    return sc


dims['reflection-needs-signal'] = scene_reflection_needs_signal().write(OUT, 'reflection-needs-signal')
print(json.dumps(dims))
