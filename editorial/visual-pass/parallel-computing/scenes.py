import contextlib, io, json, re, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

# Load the article code into module globals so spawn workers can import task_sum cleanly
_mdx = (R / 'src' / 'content' / 'articles' / 'en' / 'parallel-computing.mdx').read_text()
_code = re.findall(r'```python\n(.*?)```', _mdx, re.S)[0]
if __name__ == '__main__':
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(_code, 'parallel-computing.mdx', 'exec'), globals())
else:
    _defs = {'__name__': __name__}
    exec(compile(_code, 'parallel-computing.mdx', 'exec'), _defs)
    task_sum = _defs['task_sum']
    task_sum.__module__ = __name__


def build_scene(sample_jobs, ordered):
    b1, b2, b3 = [n for _, n in sample_jobs]
    s1, s2, s3 = [r['sum'] for r in ordered]
    n_workers = 2

    sc = Scene(bi('Keep each parallel answer with its own row',
                  '让并行结果回到原本的数据行'), h=246)

    # Column headers
    sc.text('hdr-in', 60, 22, bi('input rows', '输入行'), size=13, color=GREY, weight=700, o=0)
    sc.text('hdr-wk', 195, 22, bi('2 workers (time →)', '2 个进程（时间 →）'), size=13, color=GREY, weight=700, o=0)
    sc.text('hdr-out', 335, 22, bi('output rows', '输出行'), size=13, color=GREY, weight=700, o=0)

    ys = [42, 112, 182]
    bounds = [b1, b2, b3]

    # Left: input rows in original order
    for idx, (y_top, bnd) in enumerate(zip(ys, bounds), 1):
        sc.rect(f'in-{idx}', 16, y_top, 88, 34, fill='#172136', stroke=BLUE, sw=1.5, rx=5, o=0)
        sc.text(f'in-t{idx}', 60, y_top + 22,
                bi(f'#{idx} (n={bnd})', f'行{idx} (n={bnd})'),
                size=13, color=BLUE, weight=700, o=0)

    # Middle: two worker timelines showing short jobs (#2, #3) finishing before long job (#1)
    sc.text('wk1-lbl', 126, 56, bi('worker A', '进程 A'), size=13, color=GREY, anchor='start', o=0)
    sc.rect('wk-b1', 126, 64, 138, 32, fill=BLUE, fill_opacity=0.25, stroke=BLUE, sw=1.6, rx=5, o=0)
    sc.text('wk-t1', 195, 85, bi(f'#1 → {s1}', f'行1 → {s1}'), size=13, color=WHITE, weight=700, o=0)

    sc.text('wk2-lbl', 126, 146, bi('worker B', '进程 B'), size=13, color=GREY, anchor='start', o=0)
    sc.rect('wk-b2', 126, 154, 54, 32, fill=PURPLE, fill_opacity=0.25, stroke=PURPLE, sw=1.6, rx=5, o=0)
    sc.text('wk-t2', 153, 175, bi(f'#{2}→{s2}', f'行2→{s2}'), size=13, color=WHITE, weight=700, o=0)

    sc.rect('wk-b3', 186, 154, 64, 32, fill=PURPLE, fill_opacity=0.25, stroke=PURPLE, sw=1.6, rx=5, o=0)
    sc.text('wk-t3', 218, 175, bi(f'#{3}→{s3}', f'行3→{s3}'), size=13, color=WHITE, weight=700, o=0)

    # Right: three output row slots
    for idx, y_top in enumerate(ys, 1):
        sc.rect(f'slot-{idx}', 286, y_top, 98, 34, fill='#172136', stroke=DIM, sw=1.3, rx=5, o=0)

    # Movable answer badges: start in arrival order (#2 in row 1, #3 in row 2, #1 in row 3)
    sc.rect('ans-2', 288, ys[0] + 2, 94, 30, fill='#2a1a22', stroke=RED, sw=1.6, rx=4, o=0)
    sc.text('txt-2', 335, ys[0] + 22, bi(f'✕ #2: {s2}', f'✕ 行2: {s2}'), size=13, color=RED, weight=700, o=0)

    sc.rect('ans-3', 288, ys[1] + 2, 94, 30, fill='#2a1a22', stroke=RED, sw=1.6, rx=4, o=0)
    sc.text('txt-3', 335, ys[1] + 22, bi(f'✕ #3: {s3}', f'✕ 行3: {s3}'), size=13, color=RED, weight=700, o=0)

    sc.rect('ans-1', 288, ys[2] + 2, 94, 30, fill='#2a1a22', stroke=RED, sw=1.6, rx=4, o=0)
    sc.text('txt-1', 335, ys[2] + 22, bi(f'✕ #1: {s1}', f'✕ 行1: {s1}'), size=13, color=RED, weight=700, o=0)

    # Step 1: Three jobs enter in row order (made-up example)
    sc.change(bi(
        f'In this made-up example, three sum-of-squares jobs enter in row order with bounds {b1}, {b2}, and {b3}.',
        f'看一个虚构例子：三个平方和任务按行顺序进入，上限分别为 {b1}、{b2} 和 {b3}。'
    ), {
        'hdr-in': {'o': 1}, 'hdr-out': {'o': 1},
        'slot-1': {'o': 1}, 'slot-2': {'o': 1}, 'slot-3': {'o': 1},
        'in-1': {'o': 1, 'stroke': YELLOW}, 'in-t1': {'o': 1, 'fill': YELLOW},
        'in-2': {'o': 1, 'stroke': YELLOW}, 'in-t2': {'o': 1, 'fill': YELLOW},
        'in-3': {'o': 1, 'stroke': YELLOW}, 'in-t3': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Two workers execute; short jobs (#2, #3) finish before long job (#1)
    sc.change(bi(
        f'Across {n_workers} workers in this example, the short jobs finish first ({s2} and {s3}) while the long job finishes last ({s1}).',
        f'交给 {n_workers} 个进程后，在这个例子里两个短任务先算出 {s2} 和 {s3}，长任务最后才算出 {s1}。'
    ), {
        'in-1': {'stroke': BLUE}, 'in-t1': {'fill': BLUE},
        'in-2': {'stroke': BLUE}, 'in-t2': {'fill': BLUE},
        'in-3': {'stroke': BLUE}, 'in-t3': {'fill': BLUE},
        'hdr-wk': {'o': 1}, 'wk1-lbl': {'o': 1}, 'wk2-lbl': {'o': 1},
        'wk-b1': {'o': 1}, 'wk-t1': {'o': 1},
        'wk-b2': {'o': 1, 'stroke': YELLOW}, 'wk-t2': {'o': 1, 'fill': YELLOW},
        'wk-b3': {'o': 1, 'stroke': YELLOW}, 'wk-t3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Naive arrival-order attachment misassigns every row
    sc.change(bi(
        f'Writing results in arrival order puts {s2} into row 1 and {s1} into row 3: every row gets the wrong answer.',
        f'若按到达先后直接填入，第 1 行会拿到 {s2}，第 3 行拿到 {s1}，所有行都配错了结果。'
    ), {
        'wk-b2': {'stroke': PURPLE}, 'wk-t2': {'fill': WHITE},
        'wk-b3': {'stroke': PURPLE}, 'wk-t3': {'fill': WHITE},
        'ans-2': {'o': 1, 'stroke': YELLOW}, 'txt-2': {'o': 1, 'fill': YELLOW},
        'ans-3': {'o': 1, 'stroke': YELLOW}, 'txt-3': {'o': 1, 'fill': YELLOW},
        'ans-1': {'o': 1, 'stroke': YELLOW}, 'txt-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Slide each badge smoothly to its original input slot by job ID
    sc.change(bi(
        f'Routing each result back by its job ID moves {s1}, {s2}, and {s3} smoothly into their matching input rows.',
        f'按每个任务携带的身份编号写回原位，{s1}、{s2} 和 {s3} 就会移回各自对应的输入行。'
    ), {
        'ans-1': {'y': ys[0] + 2, 'fill': '#142929', 'stroke': YELLOW},
        'txt-1': {'y': ys[0] + 22, 'text': bi(f'✓ #1: {s1}', f'✓ 行1: {s1}'), 'fill': YELLOW},
        'ans-2': {'y': ys[1] + 2, 'fill': '#142929', 'stroke': YELLOW},
        'txt-2': {'y': ys[1] + 22, 'text': bi(f'✓ #2: {s2}', f'✓ 行2: {s2}'), 'fill': YELLOW},
        'ans-3': {'y': ys[2] + 2, 'fill': '#142929', 'stroke': YELLOW},
        'txt-3': {'y': ys[2] + 22, 'text': bi(f'✓ #3: {s3}', f'✓ 行3: {s3}'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(
        'Small jobs may finish before large ones: carry a stable row ID with each task so completion order never scrambles your data.',
        '小任务可能先于大任务完成：让每个并行任务带上稳定身份，完成先后就不会打乱数据行。'
    ), {
        'ans-1': {'stroke': TEAL}, 'txt-1': {'fill': TEAL},
        'ans-2': {'stroke': TEAL}, 'txt-2': {'fill': TEAL},
        'ans-3': {'stroke': TEAL}, 'txt-3': {'fill': TEAL},
    })

    return sc


if __name__ == '__main__':
    sample_jobs = [('row-1', 5), ('row-2', 2), ('row-3', 3)]
    ordered = run_jobs(sample_jobs, workers=2)
    assert [r['id'] for r in ordered] == ['row-1', 'row-2', 'row-3']

    OUT = R / 'public' / 'anim' / 'parallel-computing'
    dims = {'preserve-row-identity': build_scene(sample_jobs, ordered).write(OUT, 'preserve-row-identity')}
    print(json.dumps(dims))
