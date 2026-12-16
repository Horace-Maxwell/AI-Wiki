import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'ai-funding-history'
dims = {}


def scene_funding_stages():
    req = 140
    budget = 100
    committed = 60
    paid = 40
    wrong_total = req + budget + committed + paid  # 340

    sc = Scene(bi('Why funding stages do not add up',
                  '为什么不同阶段的经费不能相加'), h=252)

    x0 = 28
    scale = 0.78
    w_req = req * scale
    w_bud = budget * scale
    w_com = committed * scale
    w_paid = paid * scale
    w_sum = wrong_total * scale

    # Shared start guide at 0
    sc.line('v0', x0, 22, x0, 206, color=GREY, sw=1.5, o=0)

    # Four aligned stage bars (grow from width 0)
    sc.rect('b-req', x0, 28, 0, 20, fill=YELLOW, rx=4, o=0)
    sc.text('t-req', x0 + w_req + 8, 43,
            bi(f'Request: {req}', f'申请：{req}'),
            size=13, color=YELLOW, anchor='start', weight=600, o=0)

    sc.rect('b-bud', x0, 60, 0, 20, fill=YELLOW, rx=4, o=0)
    sc.text('t-bud', x0 + w_bud + 8, 75,
            bi(f'Announced: {budget}', f'公布额度：{budget}'),
            size=13, color=YELLOW, anchor='start', weight=600, o=0)

    sc.rect('b-com', x0, 92, 0, 20, fill=YELLOW, rx=4, o=0)
    sc.text('t-com', x0 + w_com + 8, 107,
            bi(f'Committed: {committed}', f'签约承诺：{committed}'),
            size=13, color=YELLOW, anchor='start', weight=600, o=0)

    sc.rect('b-paid', x0, 124, 0, 20, fill=YELLOW, rx=4, o=0)
    sc.text('t-paid', x0 + w_paid + 8, 139,
            bi(f'Paid: {paid}', f'已支付：{paid}'),
            size=13, color=YELLOW, anchor='start', weight=600, o=0)

    # Four segments that start aligned at x0 and slide end-to-end into the false 340 sum
    sc.rect('s1', x0, 178, w_req, 20, fill=YELLOW, rx=3, fill_opacity=0.85, o=0)
    sc.rect('s2', x0, 178, w_bud, 20, fill=YELLOW, rx=3, fill_opacity=0.85, o=0)
    sc.rect('s3', x0, 178, w_com, 20, fill=YELLOW, rx=3, fill_opacity=0.85, o=0)
    sc.rect('s4', x0, 178, w_paid, 20, fill=YELLOW, rx=3, fill_opacity=0.85, o=0)
    sc.line('strike', x0 - 3, 188, x0 - 3, 188, color=RED, sw=2.6, o=0)
    sc.text('t-sum', x0 + w_sum + 8, 193,
            bi(f'✕ Sum: {wrong_total}', f'✕ 相加：{wrong_total}'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Bottom takeaway label
    sc.text('t-ok', 200, 234,
            bi('✓ Four stages of the same work, not one total',
               '✓ 同一批工作的四个阶段，不是一笔总额'),
            size=13, color=TEAL, anchor='middle', weight=700, o=0)

    # Step 1: Request 140
    sc.step(bi(f'In a made-up project ledger, a team asks for {req} units of funding.',
               f'在一个虚构项目账本里，团队先申请 {req} 个单位的经费。'),
            v0={'o': 1},
            b__req={'o': 1, 'width': w_req, 'fill': YELLOW},
            t__req={'o': 1, 'fill': YELLOW})

    # Step 2: Announced envelope 100
    sc.step(bi(f'The sponsor announces a program budget of {budget}, smaller than the {req} request.',
               f'资助方公布的计划额度为 {budget}，数额比 {req} 的申请小。'),
            b__req={'fill': GREY}, t__req={'fill': GREY},
            b__bud={'o': 1, 'width': w_bud, 'fill': YELLOW},
            t__bud={'o': 1, 'fill': YELLOW})

    # Step 3: Signed commitments 60
    sc.step(bi(f'Signed awards commit {committed} to specific projects.',
               f'签约授出的项目承诺了 {committed}。'),
            b__bud={'fill': BLUE}, t__bud={'fill': BLUE},
            b__com={'o': 1, 'width': w_com, 'fill': YELLOW},
            t__com={'o': 1, 'fill': YELLOW})

    # Step 4: Payments to date 40
    sc.step(bi(f'By the reporting date, {paid} has actually been paid out.',
               f'截至报告日，实际支付到账的金额是 {paid}。'),
            b__com={'fill': PURPLE}, t__com={'fill': PURPLE},
            b__paid={'o': 1, 'width': w_paid, 'fill': YELLOW},
            t__paid={'o': 1, 'fill': YELLOW})

    # Step 5: Stacking them end-to-end produces false 340
    sc.step(bi(f'Stacking all four numbers end to end gives {wrong_total}—counting overlapping work again and again.',
               f'把四个数字首尾相加会得到 {wrong_total}——把重叠的工作反复计算。'),
            b__paid={'fill': TEAL}, t__paid={'fill': TEAL},
            s1={'o': 1, 'x': x0, 'fill': YELLOW},
            s2={'o': 1, 'x': x0 + w_req + 1, 'fill': YELLOW},
            s3={'o': 1, 'x': x0 + w_req + w_bud + 2, 'fill': YELLOW},
            s4={'o': 1, 'x': x0 + w_req + w_bud + w_com + 3, 'fill': YELLOW},
            t__sum={'o': 1, 'fill': YELLOW})

    # Step 6: Cross out 340 and state the lesson
    sc.step(bi('Keep requests, budgets, commitments and payments separate instead of adding them into one total.',
               '申请、额度、承诺和付款是不同阶段的记录，不能拼成一个总额。'),
            s1={'fill': RED, 'fill_opacity': 0.35},
            s2={'fill': RED, 'fill_opacity': 0.35},
            s3={'fill': RED, 'fill_opacity': 0.35},
            s4={'fill': RED, 'fill_opacity': 0.35},
            strike={'o': 1, 'x2': x0 + w_sum + 4},
            t__sum={'fill': RED},
            t__ok={'o': 1})

    return sc


dims['funding-stages'] = scene_funding_stages().write(OUT, 'funding-stages')
print(json.dumps(dims))
