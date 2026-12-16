import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

need_a = 3
need_b = 1
tot_work = need_a + need_b                     # 4
fin_a_batch, fin_b_batch = 3, 4
avg_batch = (fin_a_batch + fin_b_batch) / 2    # 3.5
fin_b_turn, fin_a_turn = 2, 4
avg_turn = int((fin_a_turn + fin_b_turn) / 2)  # 3

m0, m1, m2, m3, m4 = 0, 1, 2, 3, 4
assert (tot_work, avg_batch, avg_turn) == (4, 3.5, 3)

OUT = R / 'public' / 'anim' / 'mit-ai-lab'
dims = {}


def scene_time_sharing_schedule():
    sc = Scene(bi('How sharing a machine changes wait times',
                  '共享处理器如何改变实验等待时间'), h=290)

    x0, xw = 112.0, 216.0
    uw = xw / tot_work   # 54 px per minute

    def X(m):
        return x0 + m * uw

    # Time ruler (0 to 4 minutes)
    sc.line('ax-x', x0, 182, x0 + xw, 182, color=GREY, sw=1.5, o=0)
    for mv in (m0, m1, m2, m3, m4):
        tx = X(mv)
        sc.line(f'tk-{mv}', tx, 182, tx, 188, color=GREY, sw=1.4, o=0)
        sc.text(f'tl-{mv}', tx, 205, f'{mv}', size=13, color=GREY, o=0)
    sc.text('ax-lbl', 56, 205, bi('Minutes', '分钟'), size=13, color=GREY, o=0)

    # Row 1 (y=46): Batch schedule (A runs 3 min, then B runs 1 min -> avg 3.5m)
    sc.text('r1-lbl', 102, 64, bi('A then B', '先 A 后 B'),
            size=13, color=GREY, anchor='end', weight=700, o=0)
    for k in range(3):
        sc.rect(f'ba-{k}', X(k) + 1, 46, uw - 2, 26, fill=BLUE, rx=4, o=0)
        sc.text(f'bat-{k}', X(k + 0.5), 64, 'A', size=13, color=BG, weight=700, o=0)
    sc.rect('bb-0', X(3) + 1, 46, uw - 2, 26, fill=TEAL, rx=4, o=0)
    sc.text('bbt-0', X(3.5), 64, 'B', size=13, color=BG, weight=700, o=0)
    sc.text('r1-sum', 336, 64, bi(f'avg {avg_batch}', f'平均 {avg_batch}'),
            size=13, color=GREY, anchor='start', weight=700, o=0)
    sc.text('r1-fin', X(4), 36, bi(f'B done: {fin_b_batch}', f'B 完成：{fin_b_batch}'),
            size=13, color=TEAL, weight=700, o=0)

    # Row 2 (y=120): 1-minute turns (starts stacked as A,A,A,B then B slides into minute 1..2!)
    sc.text('r2-lbl', 102, 138, bi('Turns: 1 min', '轮流 1 分钟'),
            size=13, color=GREY, anchor='end', weight=700, o=0)
    # Slice A0 at 0..1, Slice A1 starts at 1..2 -> slides to 2..3, Slice A2 starts at 2..3 -> slides to 3..4
    sc.rect('ta-0', X(0) + 1, 120, uw - 2, 26, fill=BLUE, rx=4, o=0)
    sc.text('tat-0', X(0.5), 138, 'A', size=13, color=BG, weight=700, o=0)
    sc.rect('ta-1', X(1) + 1, 120, uw - 2, 26, fill=BLUE, rx=4, o=0)
    sc.text('tat-1', X(1.5), 138, 'A', size=13, color=BG, weight=700, o=0)
    sc.rect('ta-2', X(2) + 1, 120, uw - 2, 26, fill=BLUE, rx=4, o=0)
    sc.text('tat-2', X(2.5), 138, 'A', size=13, color=BG, weight=700, o=0)
    # Slice B starts at 3..4 -> slides left into 1..2!
    sc.rect('tb-0', X(3) + 1, 120, uw - 2, 26, fill=TEAL, rx=4, o=0)
    sc.text('tbt-0', X(3.5), 138, 'B', size=13, color=BG, weight=700, o=0)

    sc.text('r2-finb', X(1.5), 110, bi(f'B done: {fin_b_turn} ✓', f'B 完成：{fin_b_turn} ✓'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r2-fina', X(3.5), 110, bi(f'A done: {fin_a_turn}', f'A 完成：{fin_a_turn}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2-sum', 336, 138, bi(f'avg {avg_turn}', f'平均 {avg_turn}'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 234, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 257,
            bi(f'Same {tot_work}-min work; sharing changes who waits',
               f'总工作量同为 {tot_work} 分钟；共享规则改变谁先拿到结果'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Batch schedule -> A takes 3 min, B waits until minute 4
    s1 = {'ax-x': {'o': 1}, 'ax-lbl': {'o': 1},
          'r1-lbl': {'o': 1, 'fill': YELLOW},
          'bb-0': {'o': 1, 'fill': YELLOW}, 'bbt-0': {'o': 1},
          'r1-fin': {'o': 1, 'fill': YELLOW}, 'r1-sum': {'o': 1}}
    for mv in (m0, m1, m2, m3, m4):
        s1[f'tk-{mv}'] = {'o': 1}
        s1[f'tl-{mv}'] = {'o': 1}
    for k in range(3):
        s1[f'ba-{k}'] = {'o': 1}
        s1[f'bat-{k}'] = {'o': 1}
    sc.change(bi('In this exercise, job A needs 3 minutes and job B needs 1. If A runs first, B has to wait until minute 4.',
                 '在这个练习里，任务 A 要跑 3 分钟，B 要 1 分钟。先跑 A 的话，B 要等到第 4 分钟。'), s1)

    # Step 2: Reveal Row 2 and slide B into minute 1..2 (order A, B, A, A) -> B finishes at minute 2!
    sc.change(bi('Now the machine takes one-minute turns: A, B, A, A. The short job B finishes at minute 2.',
                 '改成轮流用机器，每次 1 分钟，顺序是 A、B、A、A。短任务 B 在第 2 分钟就完成了。'), {
        'r1-lbl': {'fill': GREY}, 'bb-0': {'fill': TEAL}, 'r1-fin': {'fill': GREY},
        'r2-lbl': {'o': 1, 'fill': YELLOW},
        'ta-0': {'o': 1}, 'tat-0': {'o': 1},
        'ta-1': {'o': 1, 'x': X(2) + 1}, 'tat-1': {'o': 1, 'x': X(2.5)},
        'ta-2': {'o': 1, 'x': X(3) + 1}, 'tat-2': {'o': 1, 'x': X(3.5)},
        'tb-0': {'o': 1, 'x': X(1) + 1, 'fill': YELLOW}, 'tbt-0': {'o': 1, 'x': X(1.5)},
        'r2-finb': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Trade-off: A finishes at minute 4 instead of 3, average drops from 3.5 to 3
    sc.change(bi('A now finishes at minute 4 instead of 3. In this example, the average finishing time falls from 3.5 to 3 minutes.',
                 'A 现在到第 4 分钟才完成，原来是第 3 分钟。在这个例子里，平均完成时间从 3.5 分钟降到 3 分钟。'), {
        'r2-lbl': {'fill': GREY}, 'tb-0': {'fill': TEAL}, 'r2-finb': {'fill': TEAL},
        'ta-2': {'fill': YELLOW},
        'r2-fina': {'o': 1, 'fill': YELLOW},
        'r1-sum': {'fill': YELLOW},
        'r2-sum': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Both schedules still perform exactly 4 minutes of total processor work
    sc.change(bi('Both ways keep the machine busy for the same 4 minutes. Taking turns does not make it faster.',
                 '两种方式让机器都忙了同样的 4 分钟。轮流使用并不会让机器变快。'), {
        'ta-2': {'fill': BLUE}, 'r2-fina': {'fill': BLUE},
        'r1-sum': {'fill': GREY}, 'r2-sum': {'fill': TEAL},
        'ax-x': {'stroke': YELLOW, 'sw': 2.4},
        'tl-4': {'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this example, sharing changed who waited less, not how much work the machine did.',
                 '在这个例子里，共享改变的是谁等得更短，机器做的工作量并没有变。'), {
        'ax-x': {'stroke': GREY, 'sw': 1.5}, 'tl-4': {'fill': GREY},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['time-sharing-schedule'] = scene_time_sharing_schedule().write(OUT, 'time-sharing-schedule')
print(json.dumps(dims))
