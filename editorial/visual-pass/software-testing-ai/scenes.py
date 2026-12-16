import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('software-testing-ai')
BRANCHES = ns['BRANCHES']
mutants = ns['mutants']
EQUIVALENT = ns['EQUIVALENT']
suites = ns['suites']
triangle_traced = ns['triangle_traced']
outcomes = ns['outcomes']

suite_keys = list(suites.keys())
sA, sB, sC = [suites[k] for k in suite_keys]


def eval_suite(suite):
    cov = set()
    for x, _ in suite:
        cov |= outcomes(triangle_traced(*x)[1])
    cov_pct = round(100 * len(cov) / len(BRANCHES))
    killed = {i for i, m in enumerate(mutants) if any(not ok(m(*x)) for x, ok in suite)}
    ms_pct = round(100 * len(killed) / (len(mutants) - len(EQUIVALENT)))
    return cov_pct, killed, ms_pct


covA, killA, msA = eval_suite(sA)
covB, killB, msB = eval_suite(sB)
covC, killC, msC = eval_suite(sC)
n_mut = len(mutants)
n_real = n_mut - len(EQUIVALENT)
kA, kB, kC = len(killA), len(killB), len(killC)

OUT = R / 'public' / 'anim' / 'software-testing-ai'
dims = {}


def scene_coverage_vs_mutation_score():
    sc = Scene(bi('Why 100% coverage can still miss every bug',
                  '为什么 100% 覆盖率仍可能漏掉所有缺陷'), h=284)

    bx, bw = 138, 184

    # Row 1: Branch coverage bar (stays 100% throughout)
    sc.text('cov-lbl', 18, 36, bi('Branches run', '分支覆盖率'),
            size=13, color=GREY, anchor='start', o=0)
    sc.rect('cov-tr', bx, 23, bw, 16, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    sc.rect('cov-bar', bx, 23, bw * covA / 100.0, 16, fill=BLUE, rx=4, o=0)
    sc.text('cov-val', bx + bw + 8, 36, f'{covA}%',
            size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Row 2: 10 seeded mutants (mutant 5 is equivalent, the other 9 are real bugs)
    sc.text('mut-lbl', 18, 92, bi('10 seeded edits', '10 个植入改动'),
            size=13, color=GREY, anchor='start', o=0)
    for i in range(n_mut):
        cx = 147 + i * 23
        if i in EQUIVALENT:
            sc.circle(f'm-{i}', cx, 88, 8.0, fill='#172136', stroke=GREY, sw=1.4, dash='3 2', o=0)
        else:
            sc.circle(f'm-{i}', cx, 88, 8.0, fill='#2b1d28', stroke=RED, sw=1.5, o=0)

    # Row 3: Bugs caught (mutation score)
    sc.text('ms-lbl', 18, 146, bi('Bugs caught', '抓出缺陷'),
            size=13, color=GREY, anchor='start', o=0)
    sc.rect('ms-tr', bx, 133, bw, 16, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    sc.rect('ms-bar', bx, 133, max(3.0, bw * msA / 100.0), 16, fill=RED, rx=4, o=0)
    sc.text('ms-val', bx + bw + 8, 146, f'{kA}/{n_real}',
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Current test-check mode pill
    sc.rect('mode-box', 60, 178, 280, 28, fill='#172136', stroke=YELLOW, sw=1.2, rx=6, o=0)
    sc.text('mode-txt', 200, 178 + 14 + 5,
            bi('Suite A: only checks label is valid', '套件 A：只检查返回合法标签'),
            size=13, color=YELLOW, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 228, 368, 34, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 228 + 17 + 5,
            bi('Coverage runs code; strong checks catch bugs',
               '跑遍代码只是第一步，严格核对答案才能抓出缺陷'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Suite A runs 100% of branches, catches 0/9 real bugs
    s1 = {
        'cov-lbl': {'o': 1}, 'cov-tr': {'o': 1}, 'cov-bar': {'o': 1}, 'cov-val': {'o': 1},
        'mut-lbl': {'o': 1}, 'ms-lbl': {'o': 1}, 'ms-tr': {'o': 1},
        'ms-bar': {'o': 1, 'fill': YELLOW}, 'ms-val': {'o': 1, 'fill': YELLOW},
        'mode-box': {'o': 1}, 'mode-txt': {'o': 1},
    }
    for i in range(n_mut):
        s1[f'm-{i}'] = {'o': 1}
    sc.change(bi(f'In a made-up program, suite A runs {covA}% of branches, yet catches {kA} of {n_real} seeded bugs because it only checks that some valid label came back.',
                 f'在一个虚构的小程序里，套件 A 跑遍了 {covA}% 的分支，但只检查返回值是否合法，{n_real} 个植入缺陷一个也没抓到（{kA}/{n_real}）。'), s1)

    # Step 2: Suite B uses exact expected answers on the same 6 inputs -> kills 5/9 (56%)
    s2 = {
        'mode-txt': {'text': bi('Suite B: checks exact expected answer', '套件 B：核对精确期望答案'), 'fill': YELLOW},
        'ms-bar': {'width': bw * msB / 100.0, 'fill': YELLOW},
        'ms-val': {'text': f'{kB}/{n_real}', 'fill': YELLOW},
    }
    for i in killB:
        s2[f'm-{i}'] = {'fill': YELLOW, 'stroke': YELLOW, 'r': 9.2}
    sc.change(bi(f'With the exact same inputs, checking the exact expected answer catches {kB} of {n_real} bugs ({msB}%).',
                 f'输入完全不变，改为核对精确的期望答案后，立刻抓出 {n_real} 个植入缺陷中的 {kB} 个（{msB}%）。'), s2)

    # Step 3: Suite C adds 4 boundary inputs -> kills 8/9 (89%)
    s3 = {
        'mode-txt': {'text': bi('Suite C: adds 4 boundary inputs', '套件 C：再加 4 个边界输入'), 'fill': YELLOW},
        'ms-bar': {'width': bw * msC / 100.0, 'fill': YELLOW},
        'ms-val': {'text': f'{kC}/{n_real}', 'fill': YELLOW},
    }
    for i in killB:
        s3[f'm-{i}'] = {'fill': TEAL, 'stroke': TEAL, 'r': 8.0}
    for i in (killC - killB):
        s3[f'm-{i}'] = {'fill': YELLOW, 'stroke': YELLOW, 'r': 9.2}
    sc.change(bi(f'Adding four boundary inputs catches three more bugs, raising the score to {kC} of {n_real} ({msC}%).',
                 f'补充四个边界输入又抓出三个缺陷，得分升至 {kC}/{n_real}（{msC}%）。'), s3)

    # Step 4: Highlight the dashed equivalent edit (edit 5) and the 1 surviving boundary bug (edit 1)
    s4 = {
        'mode-box': {'stroke': DIM}, 'mode-txt': {'fill': GREY},
        'ms-bar': {'fill': TEAL}, 'ms-val': {'fill': TEAL},
    }
    for i in (killC - killB):
        s4[f'm-{i}'] = {'fill': TEAL, 'stroke': TEAL, 'r': 8.0}
    for i in EQUIVALENT:
        s4[f'm-{i}'] = {'stroke': YELLOW, 'sw': 2.2}
    sc.change(bi('The dashed circle is an equivalent edit that changes no behaviour, while 1 boundary bug still needs a targeted test.',
                 '虚线圆圈是行为不变的等价改动，而剩下的 1 个边界缺陷仍需专门的测试才能抓住。'), s4)

    # Step 5: Takeaway
    s5 = {'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in EQUIVALENT:
        s5[f'm-{i}'] = {'stroke': GREY, 'sw': 1.4}
    sc.change(bi('Automated tools can drive code through every branch, but catching bugs depends on having a check that knows the right answer.',
                 '自动工具很容易跑遍所有分支，但能不能抓住缺陷，取决于有没有能分辨对错的检查。'), s5)

    return sc


dims['coverage-vs-mutation-score'] = scene_coverage_vs_mutation_score().write(OUT, 'coverage-vs-mutation-score')
print(json.dumps(dims))
