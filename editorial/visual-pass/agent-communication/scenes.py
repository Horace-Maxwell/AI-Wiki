import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('agent-communication')
BIDS = ns['BIDS']
contract_net = ns['contract_net']

run = contract_net(BIDS)
deadline = run['close_time']       # 10
win_price = run['price']           # 40
n_msgs = len(run['trace'])         # 12
t_p1 = BIDS['p1'][1]               # 3
t_p2 = BIDS['p2'][1]               # 2
t_p3, late_price = BIDS['p3'][1], BIDS['p3'][2]  # 12, 35
t_p4 = BIDS['p4'][1]               # 4
t_done = deadline + 5              # 15

OUT = R / 'public' / 'anim' / 'agent-communication'
dims = {}


def scene_typed_acts_and_deadline():
    sc = Scene(bi('Message types and deadlines prevent stalls',
                  '消息类型与截止时间让协商不卡死'), h=262)

    # 5 supplier lanes across time t = 0 .. 15
    x0, x1 = 92, 344

    def X(t):
        return x0 + (t / 15.0) * (x1 - x0)

    lanes = [
        ('p1', 42, 'p1'),
        ('p2', 80, 'p2'),
        ('p3', 118, 'p3'),
        ('p4', 156, 'p4'),
        ('p5', 194, 'p5'),
    ]
    for pid, yy, lbl in lanes:
        sc.text(f'lbl-{pid}', x0 - 14, yy + 5, lbl, size=13, color=WHITE, anchor='end', weight=600, o=0)
        sc.line(f'trk-{pid}', x0, yy, x1, yy, stroke=DIM, width=1.2, o=0)

    # Vertical deadline line at t = 10
    xd = X(deadline)
    sc.text('dl-hdr', xd, 20, bi(f'Deadline t={deadline}', f'截止 t={deadline}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.line('dl-ln', xd, 28, xd, 212, stroke=YELLOW, width=1.8, dash='4 3', o=0)

    # Bottom time axis ticks 0, 5, 10, 15
    sc.line('t-ax', x0, 218, x1, 218, stroke=GREY, width=1.4, o=0)
    for tv in (0, 5, 10, 15):
        sc.text(f'tk-{tv}', X(tv), 238, f't={tv}', size=13, color=GREY, o=0)

    # Event dots and labels (labels placed above track lines so no line touches text!)
    sc.circle('d-p2', X(t_p2), 80, 5.0, fill=GREY, o=0)
    sc.text('t-p2', X(t_p2) + 8, 72, bi('refuse', '拒绝'), size=13, color=GREY, anchor='start', o=0)

    sc.circle('d-p1', X(t_p1), 42, 5.5, fill=YELLOW, o=0)
    sc.text('t-p1', X(t_p1) + 8, 34, bi(f'propose {win_price}', f'报价 {win_price}'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)

    sc.circle('d-p4', X(t_p4), 156, 5.0, fill=PURPLE, o=0)
    sc.text('t-p4', X(t_p4) + 8, 148, bi('not understood', '无法解析'), size=13, color=PURPLE, anchor='start', o=0)

    sc.text('t-p5', X(5), 186, bi('(silent)', '（无回复）'), size=13, color=GREY, o=0)

    # Award at t = 10 on lane p1, and completion at t = 15
    sc.circle('d-acc', xd, 42, 5.5, fill=YELLOW, o=0)
    sc.circle('d-done', X(t_done), 42, 5.5, fill=TEAL, o=0)
    sc.text('t-done', X(t_done) + 8, 47, '✓', size=14, color=TEAL, anchor='start', weight=700, o=0)

    # Late cheaper proposal from p3 at t = 12 -> rejected
    sc.circle('d-p3', X(t_p3), 118, 5.5, fill=YELLOW, o=0)
    sc.text('t-p3', X(t_p3) + 8, 110, bi(f'{late_price} late ✗', f'{late_price} 迟到 ✗'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Step 1: Buyer broadcasts 5 calls for proposals with deadline t = 10
    s1 = {'dl-hdr': {'o': 1, 'fill': YELLOW}, 'dl-ln': {'o': 1, 'stroke': YELLOW},
          't-ax': {'o': 1}, 'tk-0': {'o': 1}, 'tk-5': {'o': 1}, 'tk-10': {'o': 1}, 'tk-15': {'o': 1}}
    for pid, *_ in lanes:
        s1[f'lbl-{pid}'] = {'o': 1}
        s1[f'trk-{pid}'] = {'o': 1}
    sc.change(bi(f'In this scripted example, at time 0 a buyer asks 5 suppliers for bids, setting reply deadline {deadline} so talks cannot hang forever.',
                 f'在这个脚本化的例子里，时刻 0 买方向 5 家供应商征求报价，并设截止时刻 {deadline}，防止无限等待。'), s1)

    # Step 2: Early replies arrive with explicit act types (refuse, binding propose 40, not-understood)
    sc.change(bi(f'Message types state obligations: one refuses, one flags unknown terms, and the top supplier offers {win_price} at time {t_p1}.',
                 f'消息类型写明义务：一家拒绝，一家报告术语不懂，首家供应商在时刻 {t_p1} 发出有约束力的报价 {win_price}。'), {
        'dl-hdr': {'fill': GREY}, 'dl-ln': {'stroke': GREY},
        'd-p2': {'o': 1}, 't-p2': {'o': 1},
        'd-p4': {'o': 1}, 't-p4': {'o': 1},
        'd-p1': {'o': 1, 'fill': YELLOW}, 't-p1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Deadline t = 10 closes even though p5 stays silent; buyer accepts p1
    sc.change(bi(f'The bottom supplier never replies, yet at deadline {deadline} the buyer closes cleanly and accepts the offer of {win_price}.',
                 f'尽管最下方供应商始终沉默，买方仍在截止时刻 {deadline} 准时收标，接受报价 {win_price}。'), {
        'd-p1': {'fill': BLUE}, 't-p1': {'fill': BLUE},
        't-p5': {'o': 1, 'fill': YELLOW},
        'dl-hdr': {'fill': YELLOW}, 'dl-ln': {'stroke': YELLOW},
        'd-acc': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Cheaper bid 35 from p3 arrives late at t = 12 -> rejected; p1 reports done at t = 15
    sc.change(bi(f'A cheaper bid of {late_price} arrives late at time {t_p3} and is rejected; the winner finishes at time {t_done}.',
                 f'更便宜的报价 {late_price} 在时刻 {t_p3} 迟到被拒；中标方于时刻 {t_done} 履约完毕。'), {
        't-p5': {'fill': GREY}, 'dl-hdr': {'fill': GREY}, 'dl-ln': {'stroke': GREY},
        'd-acc': {'fill': TEAL},
        'd-p3': {'o': 1, 'fill': YELLOW}, 't-p3': {'o': 1, 'fill': YELLOW},
        'd-done': {'o': 1}, 't-done': {'o': 1},
    })

    # Step 5: Takeaway
    sc.change(bi('Explicit act types, conversation IDs and deadlines make commitments and timeouts checkable, though not sincerity.',
                 '明确的消息类型、会话标识与截止时间让承诺和超时可由机器核验，但仍无法核验真诚。'), {
        'd-p3': {'fill': RED}, 't-p3': {'fill': RED},
        'd-p1': {'fill': TEAL}, 't-p1': {'fill': TEAL},
    })

    return sc


dims['typed-acts-and-deadline'] = scene_typed_acts_and_deadline().write(OUT, 'typed-acts-and-deadline')
print(json.dumps(dims))
