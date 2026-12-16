import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('browser-agents')
BY_ID = ns['BY_ID']
INSTRUCTIONS = ns['INSTRUCTIONS']
reward = ns['reward']
search = ns['search']
first_result_agent = ns['first_result_agent']
reading_agent = ns['reading_agent']
offline_step_eval = ns['offline_step_eval']

instr0 = INSTRUCTIONS[0]
top3 = search(instr0['query'])                       # ['P2', 'P4', 'P1']
p2_price = int(BY_ID['P2']['price'])                 # 59
p4_price = int(BY_ID['P4']['price'])                 # 72
p1_price = int(BY_ID['P1']['price'])                 # 89
budget0 = int(instr0['budget'])                      # 80

fast_pid, fast_opt, fast_act = first_result_agent(instr0)
r_fast0 = reward(instr0, fast_pid, fast_opt)         # 0.75
read_pid, read_opt, read_act = reading_agent(instr0)
r_read0 = reward(instr0, read_pid, read_opt)         # 1.0

fast_all = [reward(ins, *first_result_agent(ins)[:2]) for ins in INSTRUCTIONS]
read_all = [reward(ins, *reading_agent(ins)[:2]) for ins in INSTRUCTIONS]
read_sr = round(100 * sum(r == 1.0 for r in read_all) / len(read_all))  # 80

ref_traj = [f"search[{instr0['query']}]", 'click[P4]', 'click[white]', 'click[buy]']
alt_traj = [f"search[{instr0['query']}]", 'click[P2]', 'click[white]', 'click[buy]']
off_step, off_task = offline_step_eval(ref_traj, lambda h: alt_traj[len(h)])  # 0.75, False

OUT = R / 'public' / 'anim' / 'browser-agents'
dims = {}


def scene_shop_grounding_and_eval():
    sc = Scene(bi('Pick the right option, judge the outcome',
                  '选对网页元素与评判任务成败'), h=252)

    # Top task bar
    sc.rect('goal-b', 18, 12, 364, 32, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('goal-t', 200, 33,
            bi(f'Task: white portable folding desk ≤ ${budget0}',
               f'任务：{budget0}美元内、白色便携折叠桌'),
            size=13, color=WHITE, weight=600, o=0)

    # Left column: 3 search results on page (x=18..186, w=168)
    lx, lw = 18, 168
    items = [
        ('p2', 'pt2', 58, bi(f'P2 (${p2_price}): black, white', f'P2 (${p2_price})：默认黑/可选白')),
        ('p4', 'pt4', 114, bi(f'P4 (${p4_price}): white, grey', f'P4 (${p4_price})：可选白/灰')),
        ('p1', 'pt1', 170, bi(f'P1 (${p1_price}): walnut, >${budget0}', f'P1 (${p1_price})：胡桃色 超预算')),
    ]
    for bid, tid, yy, label in items:
        sc.rect(bid, lx, yy, lw, 44, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
        sc.text(tid, lx + lw / 2, yy + 27, label, size=13, color=WHITE, weight=600, o=0)

    # Right column: agent actions & evaluation verdicts (x=212..384, w=172)
    rx, rw = 212, 172
    verdicts = [
        ('v1', 'vt1', 58, bi(f'Default buy: {r_fast0:.2f} ✗', f'直接买默认黑：{r_fast0:.2f} ✗')),
        ('v2', 'vt2', 114, bi(f'Click white + buy: {r_read0:.1f} ✓', f'读页选白购买：{r_read0:.1f} ✓')),
        ('v3', 'vt3', 170, bi('Step match vs P4: fail ✗', '按P4标准步比对：判败 ✗')),
    ]
    for bid, tid, yy, label in verdicts:
        sc.rect(bid, rx, yy, rw, 44, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
        sc.text(tid, rx + rw / 2, yy + 27, label, size=13, color=WHITE, weight=600, o=0)

    # Connecting arrows between products and outcomes
    sc.arrow('a1', lx + lw + 2, 80, rx - 2, 80, color=YELLOW, sw=2.0, o=0)
    sc.arrow('a2', lx + lw + 2, 92, rx - 2, 136, color=YELLOW, sw=2.0, o=0)
    sc.arrow('a3', lx + lw + 2, 142, rx - 2, 192, color=YELLOW, sw=2.0, o=0)

    # Step 1: Search results appear
    sc.change(bi(f'In a made-up ten-item shop, searching for a white portable desk under ${budget0} returns three items; two offer white.',
                 f'在含十件商品的虚构商店中，搜索 {budget0} 美元内的白色便携折叠桌返回三项，前两项可选白色。'), {
        'goal-b': {'o': 1, 'stroke': YELLOW}, 'goal-t': {'o': 1, 'fill': YELLOW},
        'p2': {'o': 1, 'stroke': BLUE}, 'pt2': {'o': 1},
        'p4': {'o': 1, 'stroke': BLUE}, 'pt4': {'o': 1},
        'p1': {'o': 1}, 'pt1': {'o': 0.75},
    })

    # Step 2: First-result baseline buys P2 with default option black -> 0.75
    sc.change(bi(f'A hasty rule clicks the top result and buys right away, leaving the default black color for {r_fast0:.2f} reward (not a pass).',
                 f'只点首项的规则直接下单，漏选白色而保留了默认黑色，仅得 {r_fast0:.2f} 分（未达满分通过）。'), {
        'goal-b': {'stroke': BLUE}, 'goal-t': {'fill': WHITE},
        'p2': {'stroke': YELLOW}, 'a1': {'o': 1, 'stroke': YELLOW},
        'v1': {'o': 1, 'stroke': YELLOW}, 'vt1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Reading agent checks pages, clicks white option on P2 -> 1.0 (80% across 5 tasks)
    sc.change(bi(f'A reading rule opens all three items, picks the ${p2_price} desk, clicks white, and scores {r_read0:.1f} ({read_sr}% full success across five tasks).',
                 f'读页规则逐一打开三项，挑中 {p2_price} 美元折叠桌并点选白色，得满分 {r_read0:.1f}（五任务成功率 {read_sr}%）。'), {
        'a1': {'stroke': RED}, 'v1': {'stroke': RED}, 'vt1': {'fill': RED},
        'a2': {'o': 1, 'stroke': YELLOW},
        'v2': {'o': 1, 'stroke': YELLOW}, 'vt2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Offline step-matching vs P4 reference falsely marks P2 white as task failure
    sc.change(bi(f'Yet if the recorded reference bought the ${p4_price} desk instead, strict step-matching scores {int(100 * off_step)}% of steps and marks this valid buy a failure.',
                 f'但若标准记录买的是 {p4_price} 美元那款，逐步比对会因点击商品不同（仅 {int(100 * off_step)}% 步骤一致）把正确购买判为失败。'), {
        'p2': {'stroke': TEAL}, 'a2': {'stroke': TEAL},
        'v2': {'stroke': TEAL}, 'vt2': {'fill': TEAL},
        'p4': {'stroke': YELLOW}, 'a3': {'o': 1, 'stroke': YELLOW},
        'v3': {'o': 1, 'stroke': YELLOW}, 'vt3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Lesson
    sc.change(bi('In this toy shop, success takes clicking the exact option element, and judging outcomes beats matching one recorded click path.',
                 '在这个玩具商店里，成败系于点中具体选项元素；而按最终结果评判比死扣唯一点击路径更合理。'), {
        'p4': {'stroke': BLUE}, 'a3': {'stroke': RED},
        'v3': {'stroke': RED}, 'vt3': {'fill': RED},
    })

    return sc


dims['shop-grounding-and-eval'] = scene_shop_grounding_and_eval().write(OUT, 'shop-grounding-and-eval')
print(json.dumps(dims))
