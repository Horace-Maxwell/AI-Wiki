import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('cooperative-agents')
total_cost = ns['total_cost']
contract_net = ns['contract_net']
improve = ns['improve']
optimum = ns['optimum']

bases = [8, 1, 16]
tasks = [15, 11, 13, 1, 4, 5]
owner_cnp, msgs_cnp = contract_net(bases, tasks)
cost_cnp = total_cost(bases, tasks, owner_cnp)
cost_opt = optimum(bases, tasks)
owner_b1, _ = improve(bases, tasks, owner_cnp, 1)
owner_b2, _ = improve(bases, tasks, owner_cnp, 2)
cost_move11 = total_cost(bases, tasks, [2, 2, 0, 1, 1, 1])
cost_move13 = total_cost(bases, tasks, [2, 0, 2, 1, 1, 1])
cost_b2 = total_cost(bases, tasks, owner_b2)
assert cost_b2 == cost_opt

OUT = R / 'public' / 'anim' / 'cooperative-agents'
dims = {}


def scene_contract_net_and_bundles():
    sc = Scene(bi('Sharing tasks by bids and bundle handoffs',
                  '协作投标分任务，成捆转包破僵局'), h=256)

    # Straight road from mile 0 to mile 17
    x0, x1, y_road = 26, 374, 150

    def X(mile):
        return x0 + (mile / 17.0) * (x1 - x0)

    sc.line('road', x0, y_road, x1, y_road, stroke=GREY, width=2.2, o=0)
    for idx, m in enumerate((1, 8, 16)):
        sc.rect(f'dep-{idx}', X(m) - 6, y_road - 6, 12, 12, fill='#172136', stroke=WHITE, sw=1.8, rx=2, o=0)
        sc.text(f'dl-{idx}', X(m), y_road + 24, str(m), size=13, color=GREY, o=0)

    # 6 parcel dots along the road (above road line at y = y_road - 18)
    for idx, m in enumerate(tasks):
        sc.circle(f'pk-{idx}', X(m), y_road - 22, 5.0, fill=BLUE, o=0)
        sc.text(f'pl-{idx}', X(m), y_road - 33, str(m), size=13, color=WHITE, o=0)

    # Three van route span bars above the parcels
    # Van at 1 covers [1..5] (y=86); Van at 8 covers [8..13] (y=60); Van at 16 covers [15..16] -> [11..16] (y=86)
    sc.rect('rt-v1', X(1), 84, X(5) - X(1), 14, fill=BLUE, rx=4, o=0)
    sc.rect('rt-v8', X(8), 56, X(13) - X(8), 14, fill=PURPLE, rx=4, o=0)
    sc.rect('rt-v16', X(15), 84, X(16) - X(15), 14, fill=TEAL, rx=4, o=0)

    # Top header: live total driving distance readout card
    sc.rect('tot-box', 92, 12, 216, 32, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('tot-txt', 200, 33,
            bi(f'Total driving: {cost_cnp}', f'总行车距离：{cost_cnp}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom comparison badges (Single handoff stalls vs Bundle of 2 reaches 18)
    sc.rect('b-sng', 20, 194, 172, 42, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
    sc.text('t-sng', 106, 220,
            bi(f'Move 1 parcel: {cost_move11} or {cost_move13} ✗', f'单件转包：{cost_move11} 或 {cost_move13} ✗'),
            size=13, color=WHITE, weight=600, o=0)

    sc.rect('b-bnd', 208, 194, 172, 42, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
    sc.text('t-bnd', 294, 220,
            bi(f'Bundle of 2: {cost_opt} ✓', f'两件成捆转包：{cost_opt} ✓'),
            size=13, color=WHITE, weight=600, o=0)

    # Step 1: Road, 3 depots (1, 8, 16) and 6 parcels; first parcel at 15 goes to van at 16 (extra cost 2)
    s1 = {'road': {'o': 1}}
    for idx in range(3):
        s1[f'dep-{idx}'] = {'o': 1}
        s1[f'dl-{idx}'] = {'o': 1}
    for idx in range(len(tasks)):
        s1[f'pk-{idx}'] = {'o': 1, 'fill': YELLOW if idx == 0 else BLUE}
        s1[f'pl-{idx}'] = {'o': 1, 'fill': YELLOW if idx == 0 else GREY}
    s1['rt-v16'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('In this made-up example, three vans wait along one road. Parcel 15, announced first, goes to the right van at mile 16 for 2 extra miles.',
                 '在这个虚构的小例子里，三辆货车停在同一条路上。最先公告的包裹 15 交给位于 16 的右车，额外路程仅 2。'), s1)

    # Step 2: Remaining bids give van 8 parcels {11, 13} and van 1 {1, 4, 5} -> total driving 20
    sc.change(bi(f'Bidding parcel by parcel gives the middle van stops 11 and 13 and the left van the rest, for a total drive of {cost_cnp}.',
                 f'逐件按最低边际路程投标后，中车揽下 11 和 13，左车负责左侧三件，总路程为 {cost_cnp}。'), {
        'pk-0': {'fill': TEAL}, 'pl-0': {'fill': GREY},
        'rt-v16': {'fill': TEAL},
        'pk-1': {'fill': YELLOW}, 'pk-2': {'fill': YELLOW},
        'pl-1': {'fill': YELLOW}, 'pl-2': {'fill': YELLOW},
        'rt-v8': {'o': 1, 'fill': YELLOW},
        'rt-v1': {'o': 1, 'fill': BLUE},
        'pk-3': {'fill': BLUE}, 'pk-4': {'fill': BLUE}, 'pk-5': {'fill': BLUE},
        'tot-box': {'o': 1, 'stroke': YELLOW}, 'tot-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Single-parcel transfers stall (moving 11 alone raises cost to 28; moving 13 alone stays 20)
    sc.change(bi(f'Handing off one parcel at a time stalls: moving 11 alone raises total drive to {cost_move11}, and moving 13 keeps it at {cost_move13}.',
                 f'单件转包陷入僵局：只把 11 转给右车会使总路程升至 {cost_move11}，只转 13 仍停在 {cost_move13}。'), {
        'pk-1': {'fill': PURPLE}, 'pk-2': {'fill': PURPLE},
        'pl-1': {'fill': GREY}, 'pl-2': {'fill': GREY},
        'rt-v8': {'fill': PURPLE},
        'tot-box': {'stroke': DIM}, 'tot-txt': {'fill': WHITE},
        'b-sng': {'o': 1, 'stroke': YELLOW}, 't-sng': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Bundle contract moves {11, 13} together to van 16 -> van 8 stays home, total drops to 18!
    sc.change(bi(f'Handing off parcels 11 and 13 together as a bundle lets the middle van stay home, cutting total drive from {cost_cnp} to {cost_opt}.',
                 f'把 11 和 13 两件捆成一单转给右车，中车无需出车，总路程一步从 {cost_cnp} 降至最优的 {cost_opt}。'), {
        'b-sng': {'stroke': RED}, 't-sng': {'fill': RED},
        'rt-v8': {'width': 0, 'o': 0},
        'rt-v16': {'x': X(11), 'width': X(16) - X(11), 'fill': YELLOW},
        'pk-1': {'fill': YELLOW}, 'pk-2': {'fill': YELLOW},
        'tot-box': {'stroke': YELLOW},
        'tot-txt': {'fill': YELLOW, 'text': bi(f'Total driving: {cost_opt} ✓', f'总行车距离：{cost_opt} ✓')},
        'b-bnd': {'o': 1, 'stroke': YELLOW}, 't-bnd': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Marginal-cost bids share work without a central boss, and bundle contracts escape local traps where single swaps stall.',
                 '按边际成本投标无需中央调度即可分担任务，而成捆转包能跳出单件调整的局部僵局。'), {
        'rt-v16': {'fill': TEAL},
        'pk-1': {'fill': TEAL}, 'pk-2': {'fill': TEAL},
        'tot-box': {'stroke': TEAL}, 'tot-txt': {'fill': TEAL},
        'b-bnd': {'stroke': TEAL}, 't-bnd': {'fill': TEAL},
    })

    return sc


dims['contract-net-and-bundles'] = scene_contract_net_and_bundles().write(OUT, 'contract-net-and-bundles')
print(json.dumps(dims))
