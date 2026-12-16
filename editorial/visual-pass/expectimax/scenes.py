import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('expectimax')
tree = ns['tree']
expectimax = ns['expectimax']
result = ns['result']
risk_averse = ns['risk_averse']

val_safe_raw = tree['four'][1]                             # 4
u_zero_raw = tree['zero'][1]                               # 0
u_nine_raw = tree['nine'][1]                               # 9
p_half = tree['coin'][1][0][0]                             # Fraction(1, 2)
val_draw_raw = float(result['value'])                      # 4.5

res_ra = expectimax(risk_averse, 'root', 2)
val_safe_ra = risk_averse['four'][1]                       # 2
u_nine_ra = risk_averse['nine'][1]                         # 3
val_draw_ra = float(expectimax(risk_averse, 'coin', 1)['value'])  # 1.5

OUT = R / 'public' / 'anim' / 'expectimax'
dims = {}


def scene_chance_average_and_utility():
    sc = Scene(bi('Averaging chance vs assuming the worst',
                  '按概率求平均，而非假设最坏结果'), h=302)

    # Tree arrows (drawn before boxes)
    sc.arrow('e-safe', 174, 52, 102, 96, color=BLUE, width=2.2, o=0)
    sc.arrow('e-draw', 226, 52, 286, 96, color=BLUE, width=2.2, o=0)
    sc.arrow('e-c0', 272, 132, 240, 178, color=GREY, width=1.9, o=0)
    sc.arrow('e-c9', 308, 132, 340, 178, color=GREY, width=1.9, o=0)

    # Root decision box
    sc.rect('root-b', 120, 18, 160, 34, fill='#172136', stroke=BLUE, sw=1.7, rx=7, o=0)
    sc.text('root-t', 200, 18 + 17 + 5,
            bi('your choice', '你的选择'),
            size=13, color=BLUE, weight=700, o=0)

    # Left safe terminal box
    sc.rect('safe-b', 38, 96, 124, 36, fill='#172136', stroke=BLUE, sw=1.6, rx=7, o=0)
    sc.text('safe-t', 100, 96 + 18 + 5,
            bi(f'safe: {val_safe_raw}', f'稳拿：{val_safe_raw}'),
            size=13, color=BLUE, weight=700, o=0)

    # Right chance pill
    sc.rect('ch-b', 220, 96, 140, 36, fill='#172136', stroke=PURPLE, sw=1.6, rx=18, o=0)
    sc.text('ch-t', 290, 96 + 18 + 5,
            bi('ticket draw', '随机抽票'),
            size=13, color=PURPLE, weight=700, o=0)

    # Two chance outcome boxes
    sc.rect('o0-b', 196, 178, 86, 34, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
    sc.text('o0-t', 239, 178 + 17 + 5, f'{p_half} → {u_zero_raw}',
            size=13, color=GREY, weight=700, o=0)

    sc.rect('o9-b', 298, 178, 86, 34, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
    sc.text('o9-t', 341, 178 + 17 + 5, f'{p_half} → {u_nine_raw}',
            size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 248, 372, 36, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bar-txt', 200, 248 + 18 + 5,
            bi('Chance averages payoffs; utility scale shapes risk choice',
               '机会节点按概率求平均；效用尺度决定是否值得冒险'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Present safe 4 vs ticket draw (1/2 -> 0, 1/2 -> 9)
    sc.change(bi(f'Choose between taking a sure {val_safe_raw} points or drawing a ticket with {p_half} chance of {u_zero_raw} and {u_nine_raw}.',
                 f'在稳拿 {val_safe_raw} 分，与各有 {p_half} 概率得 {u_zero_raw} 分或 {u_nine_raw} 分的抽票之间做选择。'), {
        'root-b': {'o': 1}, 'root-t': {'o': 1},
        'e-safe': {'o': 1}, 'e-draw': {'o': 1},
        'safe-b': {'o': 1, 'stroke': YELLOW}, 'safe-t': {'o': 1, 'fill': YELLOW},
        'ch-b': {'o': 1, 'stroke': YELLOW}, 'ch-t': {'o': 1, 'fill': YELLOW},
        'e-c0': {'o': 1}, 'e-c9': {'o': 1},
        'o0-b': {'o': 1, 'stroke': YELLOW}, 'o0-t': {'o': 1, 'fill': YELLOW},
        'o9-b': {'o': 1, 'stroke': YELLOW}, 'o9-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Chance node takes probability-weighted average = 4.5 (not worst-case 0)
    sc.change(bi(f'Assuming the worst gives {u_zero_raw}, whereas chance averages both: half of {u_zero_raw} plus half of {u_nine_raw} gives {val_draw_raw}.',
                 f'只看最坏情况就是 {u_zero_raw}，而随机节点按概率求平均：{u_zero_raw} 与 {u_nine_raw} 各占一半，得 {val_draw_raw}。'), {
        'safe-b': {'stroke': BLUE}, 'safe-t': {'fill': BLUE},
        'o0-b': {'stroke': DIM}, 'o0-t': {'fill': GREY},
        'o9-b': {'stroke': DIM}, 'o9-t': {'fill': GREY},
        'e-c0': {'stroke': YELLOW}, 'e-c9': {'stroke': YELLOW},
        'ch-b': {'stroke': YELLOW},
        'ch-t': {'fill': YELLOW, 'text': bi(f'avg: {val_draw_raw}', f'期望：{val_draw_raw}')},
    })

    # Step 3: Decision root picks draw (4.5 > 4)
    sc.change(bi(f'Comparing expected score {val_draw_raw} against sure {val_safe_raw}, the decision node picks the ticket draw.',
                 f'根节点对比期望分 {val_draw_raw} 与稳拿的 {val_safe_raw}，选择抽票。'), {
        'e-c0': {'stroke': GREY}, 'e-c9': {'stroke': GREY},
        'ch-b': {'stroke': TEAL}, 'ch-t': {'fill': TEAL},
        'e-draw': {'stroke': YELLOW, 'width': 2.8},
        'root-b': {'stroke': YELLOW},
        'root-t': {'fill': YELLOW, 'text': bi(f'✓ draw ({val_draw_raw})', f'✓ 选抽票 ({val_draw_raw})')},
    })

    # Step 4: Nonlinear (square-root) utility transforms leaves: 4->2, 9->3
    sc.change(bi(f'Now measure diminishing utility with square roots: {val_safe_raw} points carry utility {val_safe_ra}, and {u_nine_raw} points carry {u_nine_ra}.',
                 f'改用边际递减的平方根效用：{val_safe_raw} 分的效用为 {val_safe_ra}，{u_nine_raw} 分的效用为 {u_nine_ra}。'), {
        'root-b': {'stroke': BLUE}, 'root-t': {'fill': BLUE},
        'e-draw': {'stroke': BLUE, 'width': 2.2},
        'ch-b': {'stroke': GREY}, 'ch-t': {'fill': GREY},
        'safe-b': {'stroke': YELLOW},
        'safe-t': {'fill': YELLOW, 'text': bi(f'safe util: {val_safe_ra}', f'稳拿效用：{val_safe_ra}')},
        'o9-b': {'stroke': YELLOW},
        'o9-t': {'fill': YELLOW, 'text': f'{p_half} → {u_nine_ra}'},
    })

    # Step 5: Expected utility drops to 1.5 < 2 -> safe wins!
    sc.change(bi(f'Averaging {u_zero_raw} and {u_nine_ra} gives expected utility {val_draw_ra}, below sure utility {val_safe_ra}, so the safe choice now wins.',
                 f'此时抽票对 {u_zero_raw} 与 {u_nine_ra} 求平均得 {val_draw_ra}，低于稳拿的 {val_safe_ra}，稳拿反超胜出。'), {
        'o9-b': {'stroke': DIM}, 'o9-t': {'fill': GREY},
        'ch-b': {'stroke': RED},
        'ch-t': {'fill': RED, 'text': bi(f'✕ avg: {val_draw_ra}', f'✕ 期望：{val_draw_ra}')},
        'e-draw': {'stroke': RED, 'dash': '4 3'},
        'e-safe': {'stroke': YELLOW, 'width': 2.8},
        'safe-b': {'stroke': YELLOW},
        'safe-t': {'fill': YELLOW, 'text': bi(f'✓ safe: {val_safe_ra}', f'✓ 稳拿：{val_safe_ra}')},
        'root-b': {'stroke': YELLOW},
        'root-t': {'fill': YELLOW, 'text': bi(f'✓ safe ({val_safe_ra})', f'✓ 选稳拿 ({val_safe_ra})')},
    })

    # Step 6: Takeaway
    sc.change(bi('Expectimax averages random branches by probability, while your utility scale decides whether a gamble beats certainty.',
                 'Expectimax 按概率平均随机分支，而效用尺度决定了冒险是否优于确定收益。'), {
        'e-safe': {'stroke': TEAL},
        'safe-b': {'stroke': TEAL}, 'safe-t': {'fill': TEAL},
        'root-b': {'stroke': TEAL}, 'root-t': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims['chance-average-and-utility'] = scene_chance_average_and_utility().write(
    OUT, 'chance-average-and-utility')
print(json.dumps(dims))
