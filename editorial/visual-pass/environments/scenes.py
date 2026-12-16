import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('environments')
EXPECTED = ns['EXPECTED']
audit = ns['audit']
smoke_res = ns['smoke']()

ref_py = EXPECTED['python']
n_pkgs = len(EXPECTED['packages'])

reference = {
    'implementation': 'CPython',
    'python': ref_py,
    'packages': dict(EXPECTED['packages']),
    'prefix': '/example/venv',
    'base_prefix': '/example/base',
}
bad_py = '3.12.5'
changed = {
    'implementation': 'CPython',
    'python': bad_py,
    'packages': {**EXPECTED['packages'], 'numpy': None},
    'prefix': '/example/venv',
    'base_prefix': '/example/base',
}

ref_audit = audit(reference)
chg_audit = audit(changed)
assert ref_audit['matches_reference'] and ref_audit['uses_venv']
assert not chg_audit['matches_reference'] and len(chg_audit['differences']) == 2
assert smoke_res['passes']

sol_x0, sol_x1 = [int(round(v)) for v in smoke_res['solution']]
known_n = int(smoke_res['known'])
sub_val = int(smoke_res['subtotal'])

OUT = R / 'public' / 'anim' / 'environments'
dims = {}


def scene_three_environment_checks():
    sc = Scene(bi('Three checks that verify an environment',
                  '核验运行环境的三道检查'), h=256)

    # Left: Environment container (interpreter + 6-package shelf)
    sc.rect('env-frame', 18, 16, 226, 150, rx=8,
            fill='none', stroke=DIM, sw=1.4, o=0)

    sc.rect('py-box', 28, 26, 206, 32, rx=6,
            fill='#17243d', stroke=BLUE, sw=1.5, o=0)
    sc.text('py-txt', 131, 47,
            bi(f'Python {ref_py}', f'Python 解释器 {ref_py}'),
            size=13, fill=WHITE, weight=700, o=0)

    sc.text('shelf-lbl', 131, 78,
            bi('package shelf: empty', '包目录：空'),
            size=13, fill=GREY, weight=600, o=0)

    # Empty dashed slots on the shelf
    sc.rect('slot-np', 28, 90, 98, 30, rx=5,
            fill='none', stroke=DIM, sw=1.3, dash='4 3', o=0)
    sc.rect('slot-pd', 134, 90, 100, 30, rx=5,
            fill='none', stroke=DIM, sw=1.3, dash='4 3', o=0)
    for j in range(4):
        sc.rect(f'slot-h{j}', 28 + j * 53, 128, 47, 24, rx=4,
                fill='none', stroke=DIM, sw=1.2, dash='3 3', o=0)

    # Solid installed package blocks
    sc.rect('pkg-np', 28, 76, 98, 30, rx=5,
            fill='#15292e', stroke=TEAL, sw=1.5, o=0)
    sc.text('txt-np', 77, 110,
            bi('missing ✗', '缺失 ✗'),
            size=13, fill=RED, weight=700, o=0)

    sc.rect('pkg-pd', 134, 90, 100, 30, rx=5,
            fill='#17243d', stroke=BLUE, sw=1.5, o=0)
    sc.text('txt-pd', 184, 110, bi('pandas', 'pandas 包'),
            size=13, fill=WHITE, weight=700, o=0)

    for j in range(4):
        sc.rect(f'pkg-h{j}', 28 + j * 53, 128, 47, 24, rx=4,
                fill='#17243d', stroke=BLUE, sw=1.3, o=0)

    # Right: 3 distinct verification badges
    sc.rect('chk-1', 258, 26, 126, 32, rx=6,
            fill='#15292e', stroke=TEAL, sw=1.5, o=0)
    sc.text('chkt-1', 321, 47,
            bi('1. isolated ✓', '1. 目录隔离 ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    sc.rect('chk-2', 258, 76, 126, 32, rx=6,
            fill='#281a24', stroke=RED, sw=1.5, o=0)
    sc.text('chkt-2', 321, 97,
            bi('2. versions ✗', '2. 版本不符 ✗'),
            size=13, fill=RED, weight=700, o=0)

    sc.rect('chk-3', 258, 126, 126, 32, rx=6,
            fill='#15292e', stroke=TEAL, sw=1.5, o=0)
    sc.text('chkt-3', 321, 147,
            bi('3. test run ✓', '3. 实测通过 ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Bottom: Actual workload smoke test
    sc.arrow('arr-run', 131, 170, 131, 198, stroke=TEAL, width=2.1, o=0)
    sc.rect('wk-box', 18, 204, 366, 38, rx=7,
            fill='#15292e', stroke=TEAL, sw=1.7, o=0)
    sc.text('wk-txt', 201, 228,
            bi(f'workload: ({sol_x0}, {sol_x1}) · {known_n} known, sum {sub_val} ✓',
               f'冒烟测试：解 ({sol_x0}, {sol_x1}) · {known_n} 项已知，小计 {sub_val} ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Fresh isolated venv has Python, but empty package shelf
    s1 = {
        'env-frame': {'o': 1},
        'py-box': {'o': 1, 'stroke': YELLOW},
        'py-txt': {'o': 1, 'fill': YELLOW},
        'shelf-lbl': {'o': 1, 'fill': YELLOW},
        'slot-np': {'o': 1, 'stroke': YELLOW},
        'slot-pd': {'o': 1, 'stroke': YELLOW},
        'chk-1': {'o': 1, 'stroke': YELLOW},
        'chkt-1': {'o': 1, 'fill': YELLOW},
    }
    for j in range(4):
        s1[f'slot-h{j}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('A fresh virtual environment keeps the Python interpreter, while its isolated package shelf starts empty.',
                 '新建虚拟环境只沿用 Python 解释器，隔离出来的包目录起初是空的。'), s1)

    # Step 2: Version audit catches Python 3.12.5 mismatch and missing NumPy
    s2 = {
        'chk-1': {'stroke': TEAL}, 'chkt-1': {'fill': TEAL},
        'slot-pd': {'stroke': DIM},
        'py-box': {'fill': '#281a24', 'stroke': YELLOW},
        'py-txt': {'text': bi(f'Python {bad_py} ≠', f'解释器 {bad_py} ≠'), 'fill': YELLOW},
        'shelf-lbl': {'text': bi('package shelf: 1 missing', '包目录：缺 1 个包'), 'fill': GREY},
        'slot-np': {'stroke': YELLOW},
        'txt-np': {'o': 1, 'fill': YELLOW},
        'pkg-pd': {'o': 1}, 'txt-pd': {'o': 1},
        'chk-2': {'o': 1, 'stroke': YELLOW},
        'chkt-2': {'o': 1, 'fill': YELLOW},
    }
    for j in range(4):
        s2[f'slot-h{j}'] = {'stroke': DIM}
        s2[f'pkg-h{j}'] = {'o': 1}
    sc.change(bi(f'A version check on a made-up changed setup compares Python and {n_pkgs} listed packages, and catches Python {bad_py} and a missing NumPy.',
                 f'对一份虚构的改动环境做版本核对：比对 Python 与 {n_pkgs} 个清单包，能揪出 {bad_py} 差异和缺失的 NumPy。'), s2)

    # Step 3: Reference environment matches Python 3.12.4 and drops NumPy into place
    s3 = {
        'py-box': {'fill': '#15292e', 'stroke': YELLOW},
        'py-txt': {'text': bi(f'Python {ref_py} ✓', f'解释器 {ref_py} ✓'), 'fill': YELLOW},
        'shelf-lbl': {'text': bi(f'all {n_pkgs} pinned packages ✓', f'全部 {n_pkgs} 个固定包 ✓'),
                      'fill': YELLOW},
        'slot-np': {'stroke': DIM},
        'pkg-np': {'o': 1, 'y': 90, 'stroke': YELLOW},
        'txt-np': {'text': bi('NumPy ✓', 'NumPy 包 ✓'), 'fill': YELLOW},
        'pkg-pd': {'fill': '#15292e', 'stroke': TEAL},
        'chk-2': {'fill': '#15292e', 'stroke': YELLOW},
        'chkt-2': {'text': bi('2. versions ✓', '2. 版本一致 ✓'), 'fill': YELLOW},
    }
    for j in range(4):
        s3[f'pkg-h{j}'] = {'fill': '#15292e', 'stroke': TEAL}
    sc.change(bi(f'In the reference environment, Python {ref_py} and all {n_pkgs} listed packages match the declared list.',
                 f'在参照环境中，Python {ref_py} 与全部 {n_pkgs} 个固定包都与清单一致。'), s3)

    # Step 4: Run actual workload smoke test
    s4 = {
        'py-box': {'stroke': TEAL}, 'py-txt': {'fill': TEAL},
        'shelf-lbl': {'fill': TEAL},
        'pkg-np': {'stroke': TEAL}, 'txt-np': {'fill': WHITE},
        'chk-2': {'stroke': TEAL}, 'chkt-2': {'fill': TEAL},
        'arr-run': {'o': 1, 'stroke': YELLOW},
        'wk-box': {'o': 1, 'stroke': YELLOW},
        'wk-txt': {'o': 1, 'fill': YELLOW},
        'chk-3': {'o': 1, 'stroke': YELLOW},
        'chkt-3': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Version numbers alone do not show the code works: a quick test run solves a tiny problem and adds {known_n} known values to {sub_val}.',
                 f'光看版本号不能说明代码能用：跑一次小测试，解出一个小问题，并把 {known_n} 个已知值加出小计 {sub_val}。'), s4)

    # Step 5: Takeaway
    s5 = {
        'env-frame': {'stroke': TEAL},
        'arr-run': {'stroke': TEAL},
        'wk-box': {'stroke': TEAL}, 'wk-txt': {'fill': TEAL},
        'chk-3': {'stroke': TEAL}, 'chkt-3': {'fill': TEAL},
    }
    sc.change(bi('Trust the interpreter that actually runs your code: check isolation, version pins and a real test together.',
                 '要向真正执行代码的解释器取证：把目录隔离、版本核对与实际任务测试结合起来。'), s5)

    return sc


dims['three-environment-checks'] = scene_three_environment_checks().write(
    OUT, 'three-environment-checks')
print(json.dumps(dims))
