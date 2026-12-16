import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('git-reproducibility')
rep = ns['experiment']()

f_base = int(rep['layers']['head'])
f_idx = int(rep['layers']['index'])
f_wt = int(rep['layers']['worktree'])
f_comm = int(rep['committed_factor'])

res_base = int(rep['baseline']['result'])
res_staged = int(rep['staged']['result'])
res_comm = int(rep['committed']['result'])
res_rest = int(rep['restored']['result'])
res_chg = int(rep['changed_data']['result'])

assert (f_base, f_idx, f_wt) == (1, 2, 3)
assert (res_base, res_staged, res_comm, res_rest, res_chg) == (5, 15, 15, 10, 12)
assert rep['restored']['commit'] == rep['changed_data']['commit']
assert rep['restored']['status'] == rep['changed_data']['status'] == ''
assert rep['restored']['sha256']['observations.json'] != rep['changed_data']['sha256']['observations.json']

OUT = R / 'public' / 'anim' / 'git-reproducibility'
dims = {}


def scene_commit_vs_what_actually_ran():
    sc = Scene(bi('Why a Git commit is not the whole run',
                  '为什么同一提交会跑出不同结果'), h=262)

    # Dashed Git tracking boundary
    sc.rect('git-scope', 16, 12, 368, 92, rx=8,
            fill='none', stroke=DIM, sw=1.3, dash='5 4', o=0)
    sc.text('git-lbl', 200, 28,
            bi('tracked config (factor)', 'Git 已跟踪配置（系数）'),
            size=13, fill=GREY, weight=600, o=0)

    cxs = [74, 200, 326]
    slot_names = [
        bi('commit', '提交'),
        bi('staged', '暂存区'),
        bi('working', '工作文件'),
    ]
    for i, cx in enumerate(cxs):
        sc.text(f'slbl-{i}', cx, 50, slot_names[i],
                size=13, fill=GREY, weight=600, o=0)
        sc.rect(f'sbox-{i}', cx - 42, 58, 84, 36, rx=6,
                fill='#17243d', stroke=BLUE, sw=1.6, o=0)
        sc.text(f'sval-{i}', cx, 81, f'{f_base}',
                size=14, fill=WHITE, weight=700, o=0)

    sc.arrow('arr-commit', 152, 76, 122, 76, stroke=BLUE, width=2.0, o=0)
    sc.arrow('arr-restore', 248, 76, 278, 76, stroke=TEAL, width=2.0, o=0)

    # Ignored data file (outside Git scope)
    sc.rect('ign-box', 24, 146, 136, 38, rx=6,
            fill='#17243d', stroke=BLUE, sw=1.6, o=0)
    sc.text('ign-val', 92, 170, '[2, 3]',
            size=14, fill=WHITE, weight=700, o=0)
    sc.text('ign-lbl', 92, 204,
            bi('ignored data', '被忽略的数据'),
            size=13, fill=GREY, weight=600, o=0)

    # Program execution result (reads ONLY working file + ignored data)
    sc.arrow('feed-wt', 326, 100, 326, 140, stroke=TEAL, width=2.1, o=0)
    sc.arrow('feed-dat', 166, 165, 234, 165, stroke=TEAL, width=2.1, o=0)

    sc.rect('out-box', 240, 146, 136, 38, rx=6,
            fill='#15292e', stroke=TEAL, sw=1.7, o=0)
    sc.text('out-val', 308, 170, f'{res_base}',
            size=14, fill=TEAL, weight=700, o=0)
    sc.text('out-lbl', 308, 204,
            bi('run output', '程序输出'),
            size=13, fill=GREY, weight=600, o=0)

    # Bottom status / evidence bar
    sc.rect('stat-bar', 24, 222, 352, 28, rx=6,
            fill='#172136', stroke=DIM, sw=1.3, o=0)
    sc.text('stat-txt', 200, 241,
            bi('Git status: clean', 'Git 状态：干净'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Initial commit (1, 1, 1) with [2, 3] -> 5
    s1 = {
        'git-scope': {'o': 1}, 'git-lbl': {'o': 1},
        'ign-box': {'o': 1, 'stroke': YELLOW}, 'ign-val': {'o': 1}, 'ign-lbl': {'o': 1},
        'feed-wt': {'o': 1, 'stroke': YELLOW}, 'feed-dat': {'o': 1, 'stroke': YELLOW},
        'out-box': {'o': 1, 'stroke': YELLOW}, 'out-val': {'o': 1, 'fill': YELLOW}, 'out-lbl': {'o': 1},
    }
    for i in range(3):
        s1[f'slbl-{i}'] = {'o': 1}
        s1[f'sbox-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'sval-{i}'] = {'o': 1}
    sc.change(bi(f'At the first commit, all three Git slots hold factor {f_base}; with data [2, 3], the run outputs {res_base}.',
                 f'初始提交时，Git 三处系数都是 {f_base}；配合数据 [2, 3]，程序算出 {res_base}。'), s1)

    # Step 2: Stage 2, then edit working file to 3 -> program reads 3 -> 15
    s2 = {
        'sbox-0': {'stroke': BLUE},
        'ign-box': {'stroke': BLUE},
        'feed-dat': {'stroke': TEAL},
        'sbox-1': {'stroke': YELLOW}, 'sval-1': {'text': f'{f_idx}', 'fill': YELLOW},
        'sbox-2': {'stroke': YELLOW}, 'sval-2': {'text': f'{f_wt}', 'fill': YELLOW},
        'feed-wt': {'stroke': YELLOW},
        'out-box': {'stroke': YELLOW}, 'out-val': {'text': f'{res_staged}', 'fill': YELLOW},
    }
    sc.change(bi(f'Stage factor {f_idx}, then edit the working file to {f_wt}: the program reads the working file and outputs {res_staged}.',
                 f'暂存系数 {f_idx} 后又把工作文件改成 {f_wt}：程序读取工作文件，算出 {res_staged}。'), s2)

    # Step 3: Commit copies staged 2 into commit, but working file stays 3 -> still 15
    s3 = {
        'sbox-1': {'stroke': BLUE}, 'sval-1': {'fill': WHITE},
        'arr-commit': {'o': 1, 'stroke': YELLOW},
        'sbox-0': {'stroke': YELLOW}, 'sval-0': {'text': f'{f_comm}', 'fill': YELLOW},
        'sbox-2': {'stroke': RED}, 'sval-2': {'fill': RED},
        'feed-wt': {'stroke': RED},
        'out-box': {'stroke': RED}, 'out-val': {'fill': RED},
    }
    sc.change(bi(f'Committing saves the staged {f_comm} into the commit, while the working file stays {f_wt} and still outputs {res_comm}.',
                 f'执行提交只会把暂存区的 {f_comm} 写入提交；工作文件仍是 {f_wt}，结果仍是 {res_comm}。'), s3)

    # Step 4: Restore working file to 2 -> clean Git status, output 10
    s4 = {
        'arr-commit': {'o': 0},
        'sbox-0': {'stroke': BLUE}, 'sval-0': {'fill': WHITE},
        'arr-restore': {'o': 1, 'stroke': YELLOW},
        'sbox-2': {'stroke': YELLOW}, 'sval-2': {'text': f'{f_comm}', 'fill': YELLOW},
        'feed-wt': {'stroke': YELLOW},
        'out-box': {'stroke': YELLOW}, 'out-val': {'text': f'{res_rest}', 'fill': YELLOW},
        'stat-bar': {'o': 1, 'stroke': YELLOW}, 'stat-txt': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Restore the working file to {f_comm} so Git is clean: with data [2, 3], the clean commit outputs {res_rest}.',
                 f'把工作文件恢复成 {f_comm} 使状态干净：配合数据 [2, 3]，该提交算出 {res_rest}。'), s4)

    # Step 5: Change ignored data to [2, 4] -> commit & clean status unchanged, output jumps to 12!
    s5 = {
        'arr-restore': {'o': 0},
        'sbox-2': {'stroke': BLUE}, 'sval-2': {'fill': WHITE},
        'feed-wt': {'stroke': TEAL},
        'ign-box': {'fill': '#281a24', 'stroke': YELLOW},
        'ign-val': {'text': '[2, 4]', 'fill': YELLOW},
        'feed-dat': {'stroke': YELLOW},
        'out-box': {'fill': '#281a24', 'stroke': YELLOW},
        'out-val': {'text': f'{res_chg}', 'fill': YELLOW},
        'stat-bar': {'stroke': YELLOW},
        'stat-txt': {'text': bi('Git still clean · data hash changed ✗',
                                'Git 仍显示干净 · 数据指纹已变 ✗'),
                     'fill': YELLOW},
    }
    sc.change(bi(f'Change ignored data to [2, 4]: the commit and clean status stay the same, yet the output jumps to {res_chg}.',
                 f'把被忽略的数据改成 [2, 4]：提交与干净状态都没变，结果却变成了 {res_chg}。'), s5)

    # Step 6: Takeaway
    s6 = {
        'ign-box': {'stroke': RED}, 'ign-val': {'fill': RED},
        'feed-dat': {'stroke': RED},
        'out-box': {'stroke': RED}, 'out-val': {'fill': RED},
        'stat-bar': {'stroke': TEAL},
        'stat-txt': {'text': bi('retain commit + exact input bytes ✓',
                                '同时保留提交快照与实际输入文件 ✓'),
                     'fill': TEAL},
    }
    sc.change(bi('A commit ID only records tracked snapshots; reproducing a run also requires the exact config and data bytes that ran.',
                 '提交号只记录已跟踪的快照；复现实验还必须保留实际运行时的配置与数据文件。'), s6)

    return sc


dims['commit-vs-what-actually-ran'] = scene_commit_vs_what_actually_ran().write(
    OUT, 'commit-vs-what-actually-ran')
print(json.dumps(dims))
