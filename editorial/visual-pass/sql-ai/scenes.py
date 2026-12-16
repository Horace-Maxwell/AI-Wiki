import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('sql-ai')
closing = ns['closing']
database = ns['database']
fixture = ns['fixture']
features = ns['features']

predictions, sensors, tickets, targets = fixture()
with closing(database(predictions, sensors, tickets, targets)) as con:
    feat_rows = features(con)
    p1_row = next(r for r in feat_rows if r[0] == 'p1')
    elig_vals = [r[0] for r in con.execute('''
        SELECT s.value FROM predictions AS p JOIN sensors AS s
          ON s.entity = p.entity AND s.occurred_at < p.prediction_at
             AND s.available_at < p.prediction_at
        WHERE p.prediction_id = 'p1' ORDER BY s.sensor_id
    ''').fetchall()]
    naive = con.execute('''
        SELECT COUNT(s.sensor_id), SUM(s.value), COUNT(t.ticket_id)
        FROM predictions AS p JOIN sensors AS s
          ON s.entity = p.entity AND s.occurred_at < p.prediction_at
             AND s.available_at < p.prediction_at
        JOIN tickets AS t
          ON t.entity = p.entity AND t.occurred_at < p.prediction_at
             AND t.available_at < p.prediction_at
        WHERE p.prediction_id = 'p1'
    ''').fetchone()

pred_time = int(p1_row[2])
s_cnt = int(p1_row[3])
true_sum = int(p1_row[4])
t_cnt = int(p1_row[6])
v0, v1 = [int(v) for v in elig_vals]
naive_n, naive_sum, _ = [int(x) for x in naive]
assert s_cnt == 2 and t_cnt == 3 and true_sum == v0 + v1 == 12
assert naive_n == s_cnt * t_cnt == 6 and naive_sum == true_sum * t_cnt == 36

OUT = R / 'public' / 'anim' / 'sql-ai'
dims = {}


def scene_summarize_before_joining():
    sc = Scene(bi('Why joining two histories multiplies rows',
                  '为什么直接连接两份历史会重复计数'), h=252)

    # Top inputs for 1 prediction at time 10
    sc.text('in-s-lbl', 94, 18,
            bi(f'{s_cnt} readings', f'{s_cnt} 条读数'),
            size=13, fill=GREY, weight=600, o=0)
    for i, val in enumerate((v0, v1)):
        px = 52 + i * 46
        sc.rect(f'sp-{i}', px, 26, 38, 22, rx=5,
                fill='#17243d', stroke=BLUE, sw=1.5, o=0)
        sc.text(f'spt-{i}', px + 19, 42, f'{val}',
                size=13, fill=WHITE, weight=700, o=0)

    sc.text('in-t-lbl', 300, 18,
            bi(f'{t_cnt} tickets', f'{t_cnt} 张工单'),
            size=13, fill=GREY, weight=600, o=0)
    for j in range(t_cnt):
        sc.circle(f'td-{j}', 274 + j * 26, 37, 6.0, fill=PURPLE, o=0)

    sc.line('div-h', 18, 58, 382, 58, stroke=DIM, width=1.1, o=0)
    sc.line('div-v', 200, 64, 200, 240, stroke=DIM, width=1.1, dash='4 4', o=0)

    # Left panel: direct join produces 2 x 3 = 6 rows
    sc.text('hdr-L', 104, 76,
            bi('direct join ✗', '直接连表 ✗'),
            size=13, fill=RED, weight=700, o=0)

    grid_xs = [56, 104, 152]
    grid_ys = [104, 140]
    for i, val in enumerate((v0, v1)):
        for j, gx in enumerate(grid_xs):
            gy = grid_ys[i]
            sc.rect(f'g-{i}-{j}', gx - 19, gy - 13, 38, 26, rx=4,
                    fill='#281a24', stroke=RED, sw=1.3, o=0)
            sc.text(f'gt-{i}-{j}', gx, gy + 5, f'{val}',
                    size=13, fill=WHITE, weight=700, o=0)

    sc.arrow('arr-L', 104, 162, 104, 194, stroke=RED, width=2.0, o=0)
    sc.rect('res-L', 18, 200, 172, 34, rx=6,
            fill='#281a24', stroke=RED, sw=1.6, o=0)
    sc.text('rest-L', 104, 222,
            bi(f'{naive_n} rows · sum {naive_sum} ✗',
               f'{naive_n} 行 · 总和 {naive_sum} ✗'),
            size=13, fill=RED, weight=700, o=0)

    # Right panel: summarize each table first, then join 1-to-1
    sc.text('hdr-R', 296, 76,
            bi('summarize first ✓', '先各自汇总 ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    sc.rect('sum-s', 212, 96, 80, 36, rx=6,
            fill='#15292e', stroke=TEAL, sw=1.5, o=0)
    sc.text('sum-st', 252, 119,
            bi(f'sum {true_sum}', f'总和 {true_sum}'),
            size=13, fill=WHITE, weight=700, o=0)

    sc.rect('sum-t', 300, 96, 82, 36, rx=6,
            fill='#15292e', stroke=TEAL, sw=1.5, o=0)
    sc.text('sum-tt', 341, 119,
            bi(f'{t_cnt} tickets', f'{t_cnt} 工单'),
            size=13, fill=WHITE, weight=700, o=0)

    sc.arrow('arr-Rs', 252, 138, 282, 194, stroke=TEAL, width=2.0, o=0)
    sc.arrow('arr-Rt', 341, 138, 310, 194, stroke=TEAL, width=2.0, o=0)

    sc.rect('res-R', 210, 200, 172, 34, rx=6,
            fill='#15292e', stroke=TEAL, sw=1.6, o=0)
    sc.text('rest-R', 296, 222,
            bi(f'1 row · sum {true_sum} ✓',
               f'1 行 · 总和 {true_sum} ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Show inputs at prediction time 10 (4 numbers: 10, 4, 8, 3)
    s1 = {
        'in-s-lbl': {'o': 1, 'fill': YELLOW},
        'sp-0': {'o': 1, 'stroke': YELLOW}, 'spt-0': {'o': 1, 'fill': YELLOW},
        'sp-1': {'o': 1, 'stroke': YELLOW}, 'spt-1': {'o': 1, 'fill': YELLOW},
        'in-t-lbl': {'o': 1, 'fill': YELLOW},
        'div-h': {'o': 1}, 'div-v': {'o': 1},
    }
    for j in range(t_cnt):
        s1[f'td-{j}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'At time {pred_time}, one prediction has readings {v0} and {v1}, plus {t_cnt} repair tickets.',
                 f'在时刻 {pred_time}，一次预测有读数 {v0} 和 {v1}，外加 {t_cnt} 张工单。'), s1)

    # Step 2: Direct join multiplies 2 x 3 = 6 rows, sum 36
    s2 = {
        'in-s-lbl': {'fill': GREY}, 'in-t-lbl': {'fill': GREY},
        'sp-0': {'stroke': BLUE}, 'spt-0': {'fill': WHITE},
        'sp-1': {'stroke': BLUE}, 'spt-1': {'fill': WHITE},
        'hdr-L': {'o': 1, 'fill': YELLOW},
        'arr-L': {'o': 1, 'stroke': YELLOW},
        'res-L': {'o': 1, 'stroke': YELLOW},
        'rest-L': {'o': 1, 'fill': YELLOW},
    }
    for j in range(t_cnt):
        s2[f'td-{j}'] = {'fill': PURPLE}
        for i in range(s_cnt):
            s2[f'g-{i}-{j}'] = {'o': 1, 'stroke': YELLOW}
            s2[f'gt-{i}-{j}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Joining both tables directly pairs each reading with all {t_cnt} tickets: {naive_n} rows and false sum {naive_sum}.',
                 f'把两张表直接相连，每条读数都配 {t_cnt} 张工单，膨胀成 {naive_n} 行、假总和 {naive_sum}。'), s2)

    # Step 3: Summarize each table separately first
    s3 = {
        'hdr-L': {'fill': RED},
        'arr-L': {'stroke': RED},
        'res-L': {'stroke': RED},
        'rest-L': {'fill': RED},
        'hdr-R': {'o': 1, 'fill': YELLOW},
        'sum-s': {'o': 1, 'stroke': YELLOW}, 'sum-st': {'o': 1, 'fill': YELLOW},
        'sum-t': {'o': 1, 'stroke': YELLOW}, 'sum-tt': {'o': 1, 'fill': YELLOW},
    }
    for i in range(s_cnt):
        for j in range(t_cnt):
            s3[f'g-{i}-{j}'] = {'stroke': RED}
            s3[f'gt-{i}-{j}'] = {'fill': WHITE}
    sc.change(bi(f'Summarize each table alone first: one row with sum {true_sum}, and one row with {t_cnt} tickets.',
                 f'改为先把每张表各自汇总成一行：读数总和 {true_sum}，工单数 {t_cnt}。'), s3)

    # Step 4: Join the 1-row summaries 1-to-1 -> 1 row, sum 12
    s4 = {
        'hdr-R': {'fill': TEAL},
        'sum-s': {'stroke': TEAL}, 'sum-st': {'fill': WHITE},
        'sum-t': {'stroke': TEAL}, 'sum-tt': {'fill': WHITE},
        'arr-Rs': {'o': 1, 'stroke': YELLOW},
        'arr-Rt': {'o': 1, 'stroke': YELLOW},
        'res-R': {'o': 1, 'stroke': YELLOW},
        'rest-R': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Joining the two summaries stays one-to-one: 1 prediction row keeps true count {s_cnt} and sum {true_sum}.',
                 f'再把两份单行摘要相连，保持一对一：1 行预测保住真实条数 {s_cnt} 和总和 {true_sum}。'), s4)

    # Step 5: Takeaway
    s5 = {
        'arr-Rs': {'stroke': TEAL},
        'arr-Rt': {'stroke': TEAL},
        'res-R': {'stroke': TEAL},
        'rest-R': {'fill': TEAL},
    }
    sc.change(bi('Decide what one row stands for, and summarize each history table to that level before joining.',
                 '先定好一行代表什么，把各份历史汇总到这一层级后再连接，才不会重复计数。'), s5)

    return sc


dims['summarize-before-joining'] = scene_summarize_before_joining().write(
    OUT, 'summarize-before-joining')
print(json.dumps(dims))
