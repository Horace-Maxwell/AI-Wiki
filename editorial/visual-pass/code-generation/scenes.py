import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('code-generation')
candidates = ns['candidates']
names = ns['names']
draws = ns['draws']
passes = ns['passes']
weak_tests = ns['weak_tests']
strong_tests = ns['strong_tests']

n_weak = len(weak_tests)                                # 4
n_strong = len(strong_tests)                            # 509
n_samples = len(draws)                                  # 200

mid_tests = weak_tests + [[7, 7, 3], [-5, -2, -9]]
ok_weak = int(ns['weak_ok'].sum())                      # 178
ok_mid = sum(1 for d in draws if passes(candidates[names[d]], mid_tests))
ok_strong = int(ns['strong_ok'].sum())                  # 68

pct_weak = 100.0 * ok_weak / n_samples                  # 89.0
pct_mid = 100.0 * ok_mid / n_samples
pct_strong = 100.0 * ok_strong / n_samples              # 34.0
pct_gap = pct_weak - pct_strong                         # 55.0

OUT = R / 'public' / 'anim' / 'code-generation'
dims = {}


def scene_weak_vs_strong_tests():
    sc = Scene(bi('Why weak tests overrate generated code',
                  '为什么弱测试会高估生成代码'), h=298)

    sc.text('h-cand', 18, 22, bi('Program variant', '候选程序类型'),
            size=13, color=GREY, anchor='start', weight=700, o=0)
    sc.text('h-weak', 222, 22, bi(f'{n_weak} basic', f'{n_weak} 个基础'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('h-str', 328, 22, bi(f'{n_strong} thorough', f'{n_strong} 个严格'),
            size=13, color=GREY, weight=700, o=0)

    rows = [
        ('correct', bi('Handles all cases', '处理全部情况')),
        ('ignores duplicates', bi('Keeps duplicates', '未去除重复值')),
        ('starts from zero', bi('Assumes positive', '默认全为正数')),
        ('only reads first five items', bi('Reads first 5 only', '只读前 5 项')),
        ('crashes on short input', bi('Crashes on 1 item', '单项输入崩溃')),
    ]

    for i, (key, label) in enumerate(rows):
        ry = 34 + i * 28
        w_ok = passes(candidates[key], weak_tests)
        s_ok = passes(candidates[key], strong_tests)
        sc.text(f'rl-{i}', 18, ry + 15, label, size=13, color=WHITE, anchor='start', o=0)

        wc = TEAL if w_ok else RED
        wt = bi('✓ Pass', '✓ 通过') if w_ok else bi('✗ Fail', '✗ 失败')
        sc.rect(f'wb-{i}', 185, ry, 74, 21, fill='#172136', stroke=wc, sw=1.2, rx=4, o=0)
        sc.text(f'wt-{i}', 222, ry + 15, wt, size=13, color=wc, weight=700, o=0)

        sc_col = TEAL if s_ok else RED
        st = bi('✓ Pass', '✓ 通过') if s_ok else bi('✗ Fail', '✗ 失败')
        sc.rect(f'sb-{i}', 291, ry, 74, 21, fill='#172136', stroke=sc_col, sw=1.2, rx=4, o=0)
        sc.text(f'st-{i}', 328, ry + 15, st, size=13, color=sc_col, weight=700, o=0)

    # Bottom pass-rate bar across 200 drawn samples
    bx, bw = 18, 274
    w_init = bw * pct_weak / 100.0
    w_mid = bw * pct_mid / 100.0
    w_fin = bw * pct_strong / 100.0

    sc.text('plbl', 18, 196,
            bi(f'Reported pass rate ({n_samples} samples)', f'报告通过率（{n_samples} 个样本）'),
            size=13, color=GREY, anchor='start', o=0)
    sc.rect('ptrack', bx, 206, bw, 18, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    sc.rect('pbar', bx, 206, w_init, 18, fill=YELLOW, rx=4, o=0)
    sc.line('ghost', bx + w_init, 202, bx + w_init, 228, color=RED, width=1.8, dash='3 2', o=0)
    sc.text('pval', 302, 220, f'{pct_weak:.1f}%', size=14, color=YELLOW, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 246, 368, 34, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 17 + 5,
            bi('A pass score is only as strong as its tests',
               '代码通过率的可信度取决于测试的严格程度'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: 4 basic tests pass 4 of 5 program types -> 89.0% (178/200)
    s1 = {'h-cand': {'o': 1}, 'h-weak': {'o': 1, 'fill': YELLOW},
          'plbl': {'o': 1}, 'ptrack': {'o': 1}, 'pbar': {'o': 1, 'fill': YELLOW},
          'pval': {'o': 1, 'fill': YELLOW}}
    for i in range(5):
        s1[f'rl-{i}'] = {'o': 1}
        s1[f'wb-{i}'] = {'o': 1}
        s1[f'wt-{i}'] = {'o': 1}
    sc.change(bi(f'In this toy task, {n_weak} basic tests let 3 buggy variants slip through, so {n_samples} simulated samples score {pct_weak:.1f}%.',
                 f'在这个玩具任务里，{n_weak} 个基础测试放过了 3 种有缺陷的代码，{n_samples} 个模拟样本得分 {pct_weak:.1f}%。'), s1)

    # Step 2: Add duplicate & negative edge cases -> rows 1 and 2 flip to FAIL, bar shrinks to pct_mid
    sc.change(bi(f'Adding duplicate and all-negative inputs catches two hidden bugs, shrinking the pass rate across the {n_samples} samples to {pct_mid:.1f}%.',
                 f'加入重复值和全负数边界输入后，抓出两种隐藏错误，{n_samples} 个样本的通过率缩至 {pct_mid:.1f}%。'), {
        'h-weak': {'fill': GREY},
        'h-str': {'o': 1, 'fill': YELLOW},
        'sb-0': {'o': 1}, 'st-0': {'o': 1},
        'sb-4': {'o': 1}, 'st-4': {'o': 1},
        'sb-1': {'o': 1, 'stroke': YELLOW}, 'st-1': {'o': 1, 'fill': YELLOW},
        'sb-2': {'o': 1, 'stroke': YELLOW}, 'st-2': {'o': 1, 'fill': YELLOW},
        'pbar': {'width': w_mid, 'fill': YELLOW},
        'pval': {'text': f'{pct_mid:.1f}%', 'fill': YELLOW},
    })

    # Step 3: Full 509 tests (longer lists + 500 random inputs) catch row 3 too -> 34.0% (68/200)
    sc.change(bi(f'Running all {n_strong} tests also catches the 5-item shortcut, leaving {ok_strong} passing samples ({pct_strong:.1f}%).',
                 f'跑完 {n_strong} 个严格测试又抓出只读前 5 项的偷懒写法，仅剩 {ok_strong} 个样本通过（{pct_strong:.1f}%）。'), {
        'h-str': {'fill': GREY},
        'sb-1': {'stroke': RED}, 'st-1': {'fill': RED},
        'sb-2': {'stroke': RED}, 'st-2': {'fill': RED},
        'sb-3': {'o': 1, 'stroke': YELLOW}, 'st-3': {'o': 1, 'fill': YELLOW},
        'pbar': {'width': w_fin, 'fill': YELLOW},
        'pval': {'text': f'{pct_strong:.1f}%', 'fill': YELLOW},
    })

    # Step 4: Highlight the 55.0-point gap between 89.0% and 34.0%
    sc.change(bi(f'Weak tests overrated the same outputs by {pct_gap:.1f} percentage points ({pct_weak:.1f}% versus {pct_strong:.1f}%).',
                 f'同一批生成代码，弱测试把通过率虚高了 {pct_gap:.1f} 个百分点（{pct_weak:.1f}% 对比 {pct_strong:.1f}%）。'), {
        'sb-3': {'stroke': RED}, 'st-3': {'fill': RED},
        'pbar': {'fill': TEAL}, 'pval': {'fill': TEAL},
        'ghost': {'o': 1, 'stroke': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Generated code can look right and pass easy examples while still failing edge cases the tests never tried.',
                 '生成代码可能看似正确并通过简单示例，但在测试没覆盖的边界输入上依然出错。'), {
        'ghost': {'stroke': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['weak-vs-strong-tests'] = scene_weak_vs_strong_tests().write(OUT, 'weak-vs-strong-tests')
print(json.dumps(dims))
