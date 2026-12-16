import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

sys.argv = [sys.argv[0]]
ns = article_ns('notebook-practice')
nb = ns['make_notebook']()

# Execute the article's real baseline notebook cells in a clean namespace
env_clean = {}
for cell in nb['cells']:
    if 'print(' not in cell['source']:
        exec(cell['source'], env_clean)
    else:
        for ln in cell['source'].splitlines():
            if not ln.strip().startswith('print('):
                exec(ln, env_clean)

vals = env_clean['values']          # [1, 3, 8]
sc_val = env_clean['scale']         # 2
res_val = env_clean['result']       # 8.0
v0, v1, v2 = vals

OUT = R / 'public' / 'anim' / 'notebook-practice'
dims = {}


def scene_stale_output_vs_fresh_kernel():
    sc = Scene(bi('Saved output can outlive deleted code',
                  '保存的旧输出不代表当前代码还能跑通'), h=248)

    # Headers
    sc.text('hdr-nb', 112, 20, bi('notebook file', 'Notebook 文档'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('hdr-mem', 315, 20, bi('kernel memory', '内核内存'),
            size=13, color=GREY, weight=700, o=0)

    # Left: Notebook cells and saved output
    sc.rect('c1-box', 18, 32, 188, 52, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('c1-t1', 112, 51,
            bi(f'data: [{v0}, {v1}, {v2}]', f'数据: [{v0}, {v1}, {v2}]'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('c1-t2', 112, 72,
            bi(f'scale: {sc_val}', f'倍数: {sc_val}'),
            size=13, color=BLUE, weight=700, o=0)

    sc.rect('c2-box', 18, 94, 188, 42, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('c2-t1', 112, 120,
            bi(f'scale × mean({v0},{v1},{v2})', f'倍数 × 均值({v0},{v1},{v2})'),
            size=13, color=WHITE, o=0)

    sc.rect('sav-box', 18, 148, 188, 34, fill='#142929', stroke=TEAL, sw=1.5, rx=5, o=0)
    sc.text('sav-txt', 112, 170,
            bi(f'✓ saved output: {res_val:.1f}', f'✓ 保存输出: {res_val:.1f}'),
            size=13, color=TEAL, weight=700, o=0)

    sc.rect('run-box', 18, 192, 188, 34, fill='#142929', stroke=TEAL, sw=1.5, rx=5, o=0)
    sc.text('run-txt', 112, 214,
            bi(f'✓ check: {res_val:.1f}', f'✓ 断言通过: {res_val:.1f}'),
            size=13, color=TEAL, weight=700, o=0)

    # Arrows between notebook cells and live kernel memory
    sc.arrow('arr-w', 208, 58, 242, 58, color=GREY, sw=1.8, o=0)
    sc.arrow('arr-r', 242, 114, 208, 114, color=GREY, sw=1.8, o=0)

    # Right: Kernel memory state
    sc.rect('mem-frame', 244, 32, 142, 150, fill='#131c30', stroke=DIM, sw=1.4, rx=7, o=0)
    sc.rect('m-vals', 254, 46, 122, 34, fill='#172136', stroke=BLUE, sw=1.4, rx=5, o=0)
    sc.text('mt-vals', 315, 68,
            bi(f'data: [{v0}, {v1}, {v2}]', f'数据: [{v0}, {v1}, {v2}]'),
            size=13, color=BLUE, weight=700, o=0)

    sc.rect('m-scale', 254, 92, 122, 34, fill='#172136', stroke=PURPLE, sw=1.4, rx=5, o=0)
    sc.text('mt-scale', 315, 114,
            bi(f'scale: {sc_val}', f'倍数: {sc_val}'),
            size=13, color=PURPLE, weight=700, o=0)

    sc.text('mt-stat', 315, 162,
            bi('live memory', '当前内存'),
            size=13, color=GREY, o=0)

    # Step 1: Setup cell populates live kernel memory
    sc.change(bi(
        f'The first cell stores numbers {v0}, {v1}, {v2} and multiplier {sc_val} in live kernel memory.',
        f'第一个单元格把数据 {v0}、{v1}、{v2} 和倍数 {sc_val} 放进当前内核内存。'
    ), {
        'hdr-nb': {'o': 1}, 'hdr-mem': {'o': 1},
        'c1-box': {'o': 1, 'stroke': YELLOW}, 'c1-t1': {'o': 1}, 'c1-t2': {'o': 1, 'fill': YELLOW},
        'arr-w': {'o': 1, 'stroke': YELLOW},
        'mem-frame': {'o': 1},
        'm-vals': {'o': 1, 'stroke': YELLOW}, 'mt-vals': {'o': 1, 'fill': YELLOW},
        'm-scale': {'o': 1, 'stroke': YELLOW}, 'mt-scale': {'o': 1, 'fill': YELLOW},
        'mt-stat': {'o': 1},
    })

    # Step 2: Compute & check read live memory and store 8.0 in the file
    sc.change(bi(
        f'The next cells average those three numbers, multiply by {sc_val}, and save output {res_val:.1f} inside the notebook file.',
        f'后续单元格算出三数均值再乘 {sc_val}，把输出 {res_val:.1f} 与通过标记保存在文档里。'
    ), {
        'c1-box': {'stroke': BLUE}, 'c1-t2': {'fill': BLUE},
        'arr-w': {'stroke': GREY},
        'm-vals': {'stroke': BLUE}, 'mt-vals': {'fill': BLUE},
        'm-scale': {'stroke': PURPLE}, 'mt-scale': {'fill': PURPLE},
        'arr-r': {'o': 1, 'stroke': YELLOW},
        'c2-box': {'o': 1, 'stroke': YELLOW}, 'c2-t1': {'o': 1},
        'sav-box': {'o': 1, 'stroke': YELLOW}, 'sav-txt': {'o': 1, 'fill': YELLOW},
        'run-box': {'o': 1, 'stroke': YELLOW}, 'run-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Delete scale = 2 and save -> saved output 8.0 remains visibly stuck in file
    sc.change(bi(
        f'Delete the multiplier {sc_val} line and save. The file still shows the old {res_val:.1f} output from before the edit.',
        f'删掉定义倍数 {sc_val} 的那行并保存，文档里依然显示修改前算出的旧输出 {res_val:.1f}。'
    ), {
        'arr-r': {'stroke': GREY},
        'c2-box': {'stroke': BLUE},
        'run-box': {'stroke': DIM}, 'run-txt': {'fill': GREY},
        'c1-box': {'stroke': YELLOW},
        'c1-t2': {'text': bi('✕ scale deleted', '✕ 倍数已删'), 'fill': YELLOW},
        'sav-box': {'fill': '#232030', 'stroke': YELLOW},
        'sav-txt': {'text': bi(f'! stale saved: {res_val:.1f}', f'! 旧输出仍在: {res_val:.1f}'), 'fill': YELLOW},
        'mt-stat': {'text': bi('old memory kept', '旧内存未清')},
    })

    # Step 4: Fresh kernel restart wipes memory -> missing-name error
    sc.change(bi(
        f'Restart with fresh memory and run from the top: the multiplier is gone, so execution stops with an error instead of {res_val:.1f}.',
        f'换用干净的新内核从头运行：内存里没有倍数，执行直接报未定义错误，算不出 {res_val:.1f}。'
    ), {
        'c1-box': {'stroke': RED}, 'c1-t2': {'fill': RED},
        'sav-box': {'stroke': PURPLE}, 'sav-txt': {'fill': PURPLE},
        'mem-frame': {'stroke': YELLOW},
        'm-scale': {'fill': '#2a1a22', 'stroke': YELLOW},
        'mt-scale': {'text': bi('✕ no scale', '✕ 无倍数'), 'fill': YELLOW},
        'mt-stat': {'text': bi('fresh restart', '重启干净内核'), 'fill': YELLOW},
        'arr-r': {'stroke': YELLOW},
        'c2-box': {'stroke': YELLOW},
        'run-box': {'fill': '#2a1a22', 'stroke': YELLOW},
        'run-txt': {'text': bi('✕ fresh run: error', '✕ 重跑: 未定义错误'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(
        'A saved output may come from an older session: restart with fresh memory and run from the top to check that your code still works.',
        '保存的输出可能来自更早的一次运行：重启干净内核并从头跑一遍，才能确认当前代码还能用。'
    ), {
        'mem-frame': {'stroke': DIM},
        'm-scale': {'stroke': RED}, 'mt-scale': {'fill': RED},
        'mt-stat': {'fill': TEAL},
        'arr-r': {'stroke': RED},
        'c2-box': {'stroke': RED},
        'run-box': {'stroke': RED}, 'run-txt': {'fill': RED},
    })

    return sc


dims['stale-output-vs-fresh-kernel'] = scene_stale_output_vs_fresh_kernel().write(OUT, 'stale-output-vs-fresh-kernel')
print(json.dumps(dims))
