import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('structured-output')
d = ns['demo']()

N_ALL = int(d['total_cases'])          # 14
c_parse = int(d['counts']['parse'])    # 11
c_schema = int(d['counts']['schema'])  # 6
c_arith = int(d['counts']['arithmetic']) # 5
c_evid = int(d['counts']['evidence'])  # 2

OUT = R / 'public' / 'anim' / 'structured-output'


def scene_four_validation_gates():
    sc = Scene(bi('Four gates narrow 14 invoices down to 2',
                  '四道验证关卡如何把 14 份发票筛成 2 份'), h=304)

    # Top: 4 gate boxes in a row (y=18..54)
    GX = [22, 114, 206, 298]
    GW = 80
    gnames = [bi('1. Read', '1. 读取'), bi('2. Fields', '2. 字段'),
              bi('3. Math', '3. 算术'), bi('4. Source', '4. 证据')]
    for i, x in enumerate(GX):
        sc.rect(f'g-{i}', x, 18, GW, 36, fill='#172136', stroke=DIM, sw=1.4, rx=6, o=0)
        sc.text(f'gt-{i}', x + GW / 2, 41, gnames[i], size=13, fill=GREY, weight=700, o=0)
        if i < 3:
            sc.arrow(f'ga-{i}', x + GW + 2, 36, GX[i + 1] - 2, 36, color=GREY, sw=1.4, o=0)

    # Middle: Live surviving-candidates bar (shrinks in place 14 -> 11 -> 6 -> 5 -> 2!)
    BX, BW = 114, 212
    sc.text('s-lbl', 18, 98, bi('Still passing', '仍通过'), size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.rect('s-tr', BX, 82, BW, 26, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('s-bar', BX, 82, BW, 26, fill=BLUE, rx=4, o=0)
    sc.text('s-val', BX + BW + 10, 100, f'{N_ALL}/{N_ALL}', size=13, fill=BLUE, anchor='start', weight=700, o=0)

    # Live rejected-here readout card
    sc.rect('rej-b', 18, 128, 364, 88, fill='#172136', stroke=DIM, sw=1.3, rx=7, o=0)
    sc.text('rej-1', 200, 154,
            bi('Stopped by check 1 (3 records):', '第 1 关拦下（3 份）：'),
            size=13, fill=RED, weight=700, o=0)
    sc.text('rej-2', 200, 178,
            bi('broken text, repeated field, "not a number"', '文本损坏、字段重复、“非数字”'),
            size=13, fill=WHITE, o=0)
    sc.text('rej-3', 200, 202,
            bi('Watch "2 × $4.00 = $8.00" (source is $3.50)',
               '跟踪“2 × 4.00 = 8.00”（来源单价 3.50）'),
            size=13, fill=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 244, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 267,
            bi('Correct sums still need a source check',
               '算对了，还得对照来源'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Gate 1 (Parse) 14 -> 11
    s1 = {
        'g-0': {'o': 1, 'stroke': YELLOW}, 'gt-0': {'o': 1, 'fill': YELLOW}, 'ga-0': {'o': 1},
        'g-1': {'o': 1}, 'gt-1': {'o': 1}, 'ga-1': {'o': 1},
        'g-2': {'o': 1}, 'gt-2': {'o': 1}, 'ga-2': {'o': 1},
        'g-3': {'o': 1}, 'gt-3': {'o': 1},
        's-lbl': {'o': 1}, 's-tr': {'o': 1},
        's-bar': {'o': 1, 'width': BW * (c_parse / N_ALL), 'fill': YELLOW},
        's-val': {'o': 1, 'text': f'{c_parse}/{N_ALL}', 'fill': YELLOW},
        'rej-b': {'o': 1, 'stroke': YELLOW}, 'rej-1': {'o': 1}, 'rej-2': {'o': 1}, 'rej-3': {'o': 1},
    }
    sc.change(
        bi(f"Made-up test with {N_ALL} invoice records. Check 1 asks if each can even be read as data. {c_parse} of them can.",
           f"虚构测试：{N_ALL} 条发票记录。第 1 关看能否当作数据读出来，通过 {c_parse} 条。"),
        s1,
    )

    # Step 2: Gate 2 (Schema) 11 -> 6
    sc.change(
        bi(f"Check 2 asks if the fields are right: none missing or extra, and sensible values. Only {c_schema} still pass.",
           f"第 2 关看字段是否合格：不缺不多，取值合理。只剩 {c_schema} 条通过。"),
        {
            'g-0': {'stroke': TEAL}, 'gt-0': {'fill': TEAL},
            'g-1': {'stroke': YELLOW}, 'gt-1': {'fill': YELLOW},
            's-bar': {'width': BW * (c_schema / N_ALL), 'fill': YELLOW},
            's-val': {'text': f'{c_schema}/{N_ALL}', 'fill': YELLOW},
            'rej-1': {'text': bi('Stopped by check 2 (5 records):', '第 2 关拦下（5 份）：')},
            'rej-2': {'text': bi('field missing or extra, odd amount, pounds',
                                 '缺字段或多字段、数量异常、英镑')},
            'rej-3': {'text': bi('"2 × $4.00 = $8.00" passes fields ✓',
                                 '“2 × 4.00 = 8.00”通过字段检查 ✓'), 'fill': PURPLE},
        },
    )

    # Step 3: Gate 3 (Arithmetic) 6 -> 5
    sc.change(
        bi(f"Check 3 redoes the sums and stops one wrong total, leaving {c_arith}. The made-up price still passes: its sum adds up.",
           f"第 3 关重算账目，拦下一个算错的总价，剩 {c_arith} 条。编造的单价仍能通过，因为算得对。"),
        {
            'g-1': {'stroke': TEAL}, 'gt-1': {'fill': TEAL},
            'g-2': {'stroke': YELLOW}, 'gt-2': {'fill': YELLOW},
            's-bar': {'width': BW * (c_arith / N_ALL), 'fill': YELLOW},
            's-val': {'text': f'{c_arith}/{N_ALL}', 'fill': YELLOW},
            'rej-1': {'text': bi('Stopped by check 3 (1 record):', '第 3 关拦下（1 份）：')},
            'rej-2': {'text': bi('2 × 3.50 is not 7.01',
                                 '2 × 3.50 不等于 7.01')},
            'rej-3': {'text': bi('"2 × $4.00 = $8.00" passes math too ✓',
                                 '“2 × 4.00 = 8.00”连算术也通过 ✓'), 'fill': YELLOW},
        },
    )

    # Step 4: Gate 4 (Source evidence) 5 -> 2!
    sc.change(
        bi(f"Check 4 compares with the source price list. It stops the wrong price, an unknown item and euros: {c_evid} remain.",
           f"第 4 关对照来源价目表，拦下错误单价、未知商品和欧元记录，最后剩 {c_evid} 条。"),
        {
            'g-2': {'stroke': TEAL}, 'gt-2': {'fill': TEAL},
            'g-3': {'stroke': YELLOW}, 'gt-3': {'fill': YELLOW},
            's-bar': {'width': BW * (c_evid / N_ALL), 'fill': YELLOW},
            's-val': {'text': f'{c_evid}/{N_ALL}', 'fill': YELLOW},
            'rej-b': {'stroke': RED},
            'rej-1': {'text': bi('Stopped by check 4 (3 records):', '第 4 关拦下（3 份）：')},
            'rej-2': {'text': bi('price $4 not $3.50, unknown item, euros',
                                 '单价 4.00 而非 3.50、未知商品、欧元')},
            'rej-3': {'text': bi('"2 × $4.00 = $8.00" rejected here ✗',
                                 '“2 × 4.00 = 8.00”在此被拦下 ✗'), 'fill': RED},
        },
    )

    # Step 5: Takeaway
    sc.change(
        bi("In this test, a record can read well and add up and still be wrong. Checking the source is what caught that.",
           "在这个测试里，读得出、算得对的记录仍可能是错的，靠对照来源才发现。"),
        {
            'g-3': {'stroke': TEAL}, 'gt-3': {'fill': TEAL},
            's-bar': {'fill': TEAL}, 's-val': {'fill': TEAL},
            'rej-b': {'stroke': DIM},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'four-validation-gates': scene_four_validation_gates().write(OUT, 'four-validation-gates')}
print(json.dumps(dims))
