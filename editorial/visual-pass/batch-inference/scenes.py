import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('batch-inference')
n_shards = ns['N_SHARDS']
rows_per = ns['ROWS_PER_SHARD']
crash_at = ns['CRASH_AT']
half_rows = len(ns['half_shard'](crash_at).splitlines())
dup_rows = crash_at * rows_per + half_rows
redone = ns['redone']

OUT = R / 'public' / 'anim' / 'batch-inference'
dims = {}


def scene_crash_and_resume():
    sc = Scene(bi('Resuming after a crash without duplicates',
                  '崩溃后续跑而不产生重复结果'), h=216)

    x0, step_x, bw, bh = 22, 18, 15, 24

    # Top lane: naive append to one shared file
    sc.text('top-lbl', x0, 26,
            bi('One shared file (append)', '追加到同一个文件'),
            size=13, color=WHITE, anchor='start', weight=600, o=0)
    sc.text('top-res', x0 + (n_shards - 1) * step_x + bw, 26,
            bi(f'✗ {dup_rows:,} duplicates', f'✗ 重复 {dup_rows:,} 行'),
            size=13, color=RED, anchor='end', weight=700, o=0)

    for k in range(n_shards):
        xk = x0 + k * step_x
        sc.rect(f'na-bg-{k}', xk, 36, bw, bh, fill='#172136', stroke=DIM, sw=1, rx=3, o=0)
        init_w = bw / 2 if k == crash_at else bw
        sc.rect(f'na-fill-{k}', xk, 36, init_w, bh, fill=BLUE, rx=3, o=0)
        if k <= crash_at:
            dw = bw / 2 if k == crash_at else bw
            sc.rect(f'na-dup-{k}', xk, 64, dw, 8, fill=RED, rx=2, o=0)

    cx7 = x0 + crash_at * step_x + bw / 2
    sc.line('crash-pin', cx7, 75, cx7, 86, color=YELLOW, sw=1.6, o=0)
    sc.text('crash-lbl', cx7, 101,
            bi(f'crash mid-piece {crash_at}', f'第 {crash_at} 块中途崩溃'),
            size=13, color=YELLOW, weight=600, o=0)

    # Bottom lane: one file per piece, renamed when done
    sc.text('bot-lbl', x0, 134,
            bi('One file per piece', '每块单独存文件'),
            size=13, color=WHITE, anchor='start', weight=600, o=0)
    sc.text('bot-res', x0 + (n_shards - 1) * step_x + bw, 134,
            bi('✓ 0 duplicates', '✓ 0 重复'),
            size=13, color=TEAL, anchor='end', weight=700, o=0)

    for k in range(n_shards):
        xk = x0 + k * step_x
        sc.rect(f'id-bg-{k}', xk, 144, bw, bh, fill='#172136', stroke=DIM, sw=1, rx=3, o=0)
        sc.rect(f'id-fill-{k}', xk, 144, bw, bh, fill=TEAL, rx=3, o=0)
    sc.rect('id-tmp-7', x0 + crash_at * step_x, 144, bw / 2, bh, fill=YELLOW, rx=3, o=0)

    skip_cx = (x0 + (x0 + (crash_at - 1) * step_x + bw)) / 2
    redo_cx = ((x0 + redone[0] * step_x) + (x0 + redone[-1] * step_x + bw)) / 2
    sc.text('skip-lbl', skip_cx, 188,
            bi(f'0–{crash_at - 1}: kept', f'0–{crash_at - 1}：保留'),
            size=13, color=TEAL, weight=600, o=0)
    sc.text('redo-lbl', redo_cx, 188,
            bi(f'{redone[0]}–{redone[-1]}: redone', f'{redone[0]}–{redone[-1]}：重算'),
            size=13, color=TEAL, weight=600, o=0)

    # Step 1: First run reaches halfway through piece 7 and crashes
    s1 = {'top-lbl': {'o': 1}, 'crash-pin': {'o': 1}, 'crash-lbl': {'o': 1}}
    for k in range(n_shards):
        s1[f'na-bg-{k}'] = {'o': 1}
    for k in range(crash_at):
        s1[f'na-fill-{k}'] = {'o': 1, 'fill': BLUE}
    s1[f'na-fill-{crash_at}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this example, {n_shards} pieces of {rows_per:,} rows run in order. A crash stops halfway through piece {crash_at}.',
                 f'在这个例子里，{n_shards} 块各 {rows_per:,} 行的数据按序处理，到第 {crash_at} 块一半时崩溃。'), s1)

    # Step 2: Naive append restarts from piece 0, leaving 37,500 duplicates
    s2 = {
        'crash-pin': {'stroke': GREY},
        'crash-lbl': {'fill': GREY},
        f'na-fill-{crash_at}': {'width': bw, 'fill': BLUE},
        'top-res': {'o': 1, 'fill': YELLOW},
    }
    for k in range(crash_at + 1, n_shards):
        s2[f'na-fill-{k}'] = {'o': 1, 'fill': BLUE}
    for k in range(crash_at + 1):
        s2[f'na-dup-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Appending to one shared file keeps the old rows. Restarting from piece 0 writes {dup_rows:,} duplicate rows.',
                 f'追加到同一文件会留下旧数据，从第 0 块重跑会多写出 {dup_rows:,} 行重复结果。'), s2)

    # Step 3: Per-piece files keep 0..6 and ignore unfinished temp piece 7
    s3 = {'top-res': {'fill': RED}, 'bot-lbl': {'o': 1, 'fill': YELLOW},
          'id-tmp-7': {'o': 1, 'fill': YELLOW}, 'skip-lbl': {'o': 1, 'fill': YELLOW}}
    for k in range(crash_at + 1):
        s3[f'na-dup-{k}'] = {'fill': RED}
    for k in range(n_shards):
        s3[f'id-bg-{k}'] = {'o': 1}
    for k in range(crash_at):
        s3[f'id-fill-{k}'] = {'o': 1, 'fill': TEAL}
    sc.change(bi(f'Now save each piece in its own file only when finished. Pieces 0 to {crash_at - 1} are safe; half-done piece {crash_at} is ignored.',
                 f'改用每块写完再单独保存：第 0 到 {crash_at - 1} 块已安全保存，未写完的第 {crash_at} 块不生效。'), s3)

    # Step 4: Resume skips 0..6 and recomputes 7..19
    s4 = {
        'bot-lbl': {'fill': WHITE},
        'skip-lbl': {'fill': TEAL},
        'id-tmp-7': {'o': 0, 'width': 0},
        'redo-lbl': {'o': 1, 'fill': YELLOW},
    }
    for k in redone:
        s4[f'id-fill-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'On restart, the job skips finished pieces 0 to {crash_at - 1} and computes only the missing pieces {redone[0]} to {redone[-1]}.',
                 f'重启后，作业跳过已完成的第 0 到 {crash_at - 1} 块，只重新计算缺失的第 {redone[0]} 到 {redone[-1]} 块。'), s4)

    # Step 5: Lesson takeaway
    s5 = {'redo-lbl': {'fill': TEAL}, 'bot-res': {'o': 1, 'fill': TEAL}}
    for k in redone:
        s5[f'id-fill-{k}'] = {'fill': TEAL}
    sc.change(bi('When the model gives the same answer each run, saving each finished piece separately lets a crashed job resume with zero duplicates.',
                 '只要模型每次输出一致，每块写完再单独保存，就能在崩溃后续跑且不留重复。'), s5)

    return sc


dims['crash-and-resume'] = scene_crash_and_resume().write(OUT, 'crash-and-resume')
print(json.dumps(dims))
