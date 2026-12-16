import json, random, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('random-seeds')
task_stream = ns['task_stream']
draw_batch = ns['draw_batch']

master_seed = 2026
shared_seed = 31
stage = 'augment/epoch-1'
ids = ('tile-7', 'tile-8', 'tile-9')
tile_nums = [int(k.split('-')[1]) for k in ids]

sh_fwd_gen = random.Random(shared_seed)
shared_fwd = {k: draw_batch(sh_fwd_gen, 2) for k in ids}
sh_rev_gen = random.Random(shared_seed)
shared_rev = {k: draw_batch(sh_rev_gen, 2) for k in reversed(ids)}
assert shared_fwd != shared_rev

priv_fwd = {k: draw_batch(task_stream(master_seed, stage, k), 2) for k in ids}
priv_rev = {k: draw_batch(task_stream(master_seed, stage, k), 2) for k in reversed(ids)}
assert priv_fwd == priv_rev

s_first = [shared_fwd[k][0] for k in ids]
p_first = [priv_fwd[k][0] for k in ids]
sf0, sf1, sf2 = s_first
pf0, pf1, pf2 = p_first

OUT = R / 'public' / 'anim' / 'random-seeds'
dims = {}


def scene_shared_vs_task_streams():
    sc = Scene(bi('Why tasks need their own random streams',
                  '为什么每个任务要有独立随机流'), h=266)

    def y_tile(i):
        return 84 + i * 52

    # Headers and run-order indicator
    sc.text('hdr-L', 76, 20,
            bi(f'shared (seed {shared_seed})', f'共享流（种子 {shared_seed}）'),
            size=13, fill=GREY, weight=600, o=0)
    sc.text('hdr-R', 324, 20,
            bi(f'per-tile ({master_seed})', f'私有流（{master_seed}）'),
            size=13, fill=GREY, weight=600, o=0)

    sc.rect('ord-box', 142, 30, 116, 24, rx=6,
            fill='#172136', stroke=DIM, sw=1.3, o=0)
    sc.text('ord-txt', 200, 47,
            bi('order: 7 → 8 → 9', '顺序：7 → 8 → 9'),
            size=13, fill=WHITE, weight=600, o=0)

    # Left: one shared generator container holding 3 sequential draw slots
    sc.rect('sh-wrap', 16, 60, 68, 152, rx=8,
            fill='#141d30', stroke=BLUE, sw=1.5, o=0)
    for i, val in enumerate(s_first):
        yt = y_tile(i)
        sc.rect(f'sh-{i}', 22, yt - 13, 56, 26, rx=5,
                fill='#1b2944', stroke=BLUE, sw=1.3, o=0)
        sc.text(f'sht-{i}', 50, yt + 5, f'{val:.2f}',
                size=13, fill=WHITE, weight=700, o=0)
        sc.arrow(f'sha-{i}', 88, yt, 154, yt, stroke=BLUE, width=2.1, o=0)

    # Center: the 3 image tiles
    for i, num in enumerate(tile_nums):
        yt = y_tile(i)
        sc.rect(f'tile-{i}', 160, yt - 15, 80, 30, rx=6,
                fill='#17243d', stroke=GREY, sw=1.6, o=0)
        sc.text(f'tilet-{i}', 200, yt + 5,
                bi(f'tile {num}', f'图块 {num}'),
                size=13, fill=WHITE, weight=700, o=0)

    # Right: 3 independent task-owned stream boxes
    for i, val in enumerate(p_first):
        yt = y_tile(i)
        sc.rect(f'pr-{i}', 318, yt - 13, 64, 26, rx=5,
                fill='#162a2e', stroke=TEAL, sw=1.5, o=0)
        sc.text(f'prt-{i}', 350, yt + 5, f'{val:.2f}',
                size=13, fill=WHITE, weight=700, o=0)
        sc.arrow(f'pra-{i}', 312, yt, 246, yt, stroke=TEAL, width=2.1, o=0)

    # Bottom verdicts
    sc.text('ver-L', 86, 242,
            bi('✗ swaps on reorder', '✗ 改顺序会串位'),
            size=13, fill=RED, weight=700, o=0)
    sc.text('ver-R', 314, 242,
            bi('✓ same draws', '✓ 改顺序也不变'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Shared seed in order 7 -> 8 -> 9
    s1 = {
        'hdr-L': {'o': 1},
        'ord-box': {'o': 1}, 'ord-txt': {'o': 1},
        'sh-wrap': {'o': 1, 'stroke': YELLOW},
    }
    for i in range(3):
        s1[f'tile-{i}'] = {'o': 1}
        s1[f'tilet-{i}'] = {'o': 1}
        s1[f'sh-{i}'] = {'o': 1, 'stroke': YELLOW if i == 0 else BLUE}
        s1[f'sht-{i}'] = {'o': 1, 'fill': YELLOW if i == 0 else WHITE}
        s1[f'sha-{i}'] = {'o': 1, 'stroke': YELLOW if i == 0 else BLUE}
    s1['tile-0']['stroke'] = YELLOW
    sc.change(bi(f'With one shared seed ({shared_seed}), tasks take values in arrival order, so tile 7 gets {sf0:.2f} first.',
                 f'共用一个种子（{shared_seed}）时，谁先调用谁先取值，图块 7 先拿到 {sf0:.2f}。'), s1)

    # Step 2: Reverse order 9 -> 8 -> 7 crosses the shared arrows!
    s2 = {
        'sh-wrap': {'stroke': RED},
        'sh-0': {'stroke': YELLOW}, 'sht-0': {'fill': YELLOW},
        'sh-2': {'stroke': YELLOW}, 'sht-2': {'fill': YELLOW},
        'ord-box': {'stroke': YELLOW},
        'ord-txt': {'fill': YELLOW,
                    'text': bi('order: 9 → 8 → 7', '逆序：9 → 8 → 7')},
        'sha-0': {'y2': y_tile(2), 'stroke': YELLOW},
        'sha-1': {'stroke': GREY},
        'sha-2': {'y2': y_tile(0), 'stroke': YELLOW},
        'tile-0': {'stroke': YELLOW},
        'tile-2': {'stroke': YELLOW},
        'ver-L': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Reverse the schedule so tile 9 runs first: it takes {sf0:.2f}, pushing tile 7 to {sf2:.2f} instead.',
                 f'改成逆序让图块 9 先跑：它拿走了 {sf0:.2f}，图块 7 被挤成了 {sf2:.2f}。'), s2)

    # Step 3: Introduce per-tile private streams (seed 2026 + tile ID) in order 7 -> 8 -> 9
    s3 = {
        'sh-0': {'stroke': RED}, 'sht-0': {'fill': WHITE},
        'sh-2': {'stroke': RED}, 'sht-2': {'fill': WHITE},
        'sha-0': {'stroke': RED}, 'sha-2': {'stroke': RED},
        'ver-L': {'fill': RED},
        'tile-2': {'stroke': GREY},
        'ord-box': {'stroke': DIM},
        'ord-txt': {'fill': WHITE,
                    'text': bi('order: 7 → 8 → 9', '顺序：7 → 8 → 9')},
        'hdr-R': {'o': 1},
    }
    for i in range(3):
        s3[f'pr-{i}'] = {'o': 1, 'stroke': YELLOW}
        s3[f'prt-{i}'] = {'o': 1, 'fill': YELLOW if i == 0 else WHITE}
        s3[f'pra-{i}'] = {'o': 1, 'stroke': YELLOW}
    s3['tile-0'] = {'stroke': YELLOW}
    sc.change(bi(f'Now derive a private stream per tile from seed {master_seed} and its name; tile 7 gets {pf0:.2f}.',
                 f'改用主种子 {master_seed} 加任务名派生私有流；图块 7 固定拿到 {pf0:.2f}。'), s3)

    # Step 4: Reverse order 9 -> 8 -> 7 again -> private arrows stay completely straight
    s4 = {
        'ord-box': {'stroke': YELLOW},
        'ord-txt': {'fill': YELLOW,
                    'text': bi('order: 9 → 8 → 7', '逆序：9 → 8 → 7')},
        'pr-1': {'stroke': TEAL}, 'pr-2': {'stroke': TEAL},
        'pra-1': {'stroke': TEAL}, 'pra-2': {'stroke': TEAL},
        'pr-0': {'stroke': YELLOW}, 'prt-0': {'fill': YELLOW},
        'pra-0': {'stroke': YELLOW},
        'tile-0': {'stroke': YELLOW},
        'ver-R': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Run in reverse order again: each tile reads its own stream, so tile 7 still gets {pf0:.2f}.',
                 f'再次逆序执行：每个图块只读自己的流，图块 7 依然拿到 {pf0:.2f}。'), s4)

    # Step 5: Takeaway
    s5 = {
        'ord-box': {'stroke': DIM},
        'ord-txt': {'fill': WHITE},
        'pr-0': {'stroke': TEAL}, 'prt-0': {'fill': WHITE},
        'pra-0': {'stroke': TEAL},
        'tile-0': {'stroke': GREY},
        'ver-R': {'fill': TEAL},
    }
    sc.change(bi('A seed alone is not enough: tie each random stream to a task name so worker order cannot mix draws.',
                 '光设种子还不够：把随机流绑定到任务身份，执行顺序才不会打乱抽样。'), s5)

    return sc


dims['shared-vs-task-streams'] = scene_shared_vs_task_streams().write(OUT, 'shared-vs-task-streams')
print(json.dumps(dims))
