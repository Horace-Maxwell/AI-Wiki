import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('function-calling')
Server = ns['Server']
experiment = ns['experiment']

init_book = Server().stock['BOOK']
exp = experiment()
after_commit = next(x for x in exp['log'] if x['case'] == 'lost response after commit')['stock']['BOOK']
after_retry = next(x for x in exp['log'] if x['case'] == 'retry with same key, new id')['result']['remaining']
qty_reserved = init_book - after_commit

OUT = R / 'public' / 'anim' / 'function-calling'
dims = {}


def scene_five_gates_and_retry():
    sc = Scene(bi('Five checks before a model changes the world',
                  '模型请求落地前的五道软件关卡'), h=256)

    # Left column: 5 sequential software gates (x=18..214, w=196)
    gates = [
        ('g1', 't1', 20, bi('1. Parse JSON', '1. 严格解析 JSON')),
        ('g2', 't2', 64, bi('2. Argument schema', '2. 参数模式校验')),
        ('g3', 't3', 108, bi('3. User permission', '3. 用户角色权限')),
        ('g4', 't4', 152, bi('4. User confirmation', '4. 用户显式确认')),
        ('g5', 't5', 196, bi('5. Stock & key ledger', '5. 库存与幂等账本')),
    ]
    for gid, tid, yy, label in gates:
        sc.rect(gid, 18, yy, 196, 34, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
        sc.text(tid, 116, yy + 22, label, size=13, color=WHITE, weight=600, o=0)

    # Right column top: BOOK inventory visual blocks (5 books)
    rx, rw = 234, 150
    sc.rect('stock-box', rx, 20, rw, 102, fill='#172136', stroke=DIM, sw=1.5, rx=8, o=0)
    sc.text('stock-lbl', rx + rw / 2, 44,
            bi(f'Books left: {init_book}', f'剩余图书：{init_book}'),
            size=13, color=BLUE, weight=700, o=0)
    for b in range(init_book):
        bx_i = rx + 15 + b * 25
        sc.rect(f'bk-{b}', bx_i, 62, 20, 42, fill=BLUE, stroke=BLUE, sw=1.2, rx=3, o=0)

    # Arrow from Gate 5 to Stock/Ledger
    sc.arrow('a-commit', 216, 213, 232, 185, color=YELLOW, width=1.8, o=0)

    # Right column bottom: Idempotency receipt ledger
    sc.rect('led-box', rx, 140, rw, 90, fill='#172136', stroke=DIM, sw=1.5, rx=8, o=0)
    sc.text('led-hdr', rx + rw / 2, 166,
            bi('Receipt ledger', '幂等收据账本'),
            size=13, color=GREY, weight=600, o=0)
    sc.text('led-val', rx + rw / 2, 202,
            bi(f'k2: held {qty_reserved} ✓', f'k2：已留 {qty_reserved} 本 ✓'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial stock of 5 books; Gates 1 & 2 block broken JSON and extra fields
    s1 = {'stock-box': {'o': 1}, 'stock-lbl': {'o': 1},
          'g1': {'o': 1, 'stroke': YELLOW}, 't1': {'o': 1, 'fill': YELLOW,
                'text': bi('1. Parse JSON ✗', '1. 严格解析 JSON ✗')},
          'g2': {'o': 1, 'stroke': YELLOW}, 't2': {'o': 1, 'fill': YELLOW,
                'text': bi('2. Argument schema ✗', '2. 参数模式校验 ✗')}}
    for b in range(init_book):
        s1[f'bk-{b}'] = {'o': 1}
    sc.change(bi(f'A made-up shop starts with {init_book} books. Gates 1 and 2 block broken text and sneaky extra fields before anything runs.',
                 f'虚构的商店初始有 {init_book} 本书。第 1、2 关先拦下损坏的文本和夹带的额外字段。'), s1)

    # Step 2: Gates 3 & 4 block read-only callers and unconfirmed side effects
    sc.change(bi('Even well-formed requests stop at gates 3 and 4 if a read-only user asks to reserve or the buyer has not confirmed.',
                 '即使格式完全合法，只读用户越权预订或买家尚未确认，也会在第 3、4 关被拦下。'), {
        'g1': {'stroke': RED}, 't1': {'fill': RED},
        'g2': {'stroke': RED}, 't2': {'fill': RED},
        'g3': {'o': 1, 'stroke': YELLOW}, 't3': {'o': 1, 'fill': YELLOW,
              'text': bi('3. User permission ✗', '3. 用户角色权限 ✗')},
        'g4': {'o': 1, 'stroke': YELLOW}, 't4': {'o': 1, 'fill': YELLOW,
              'text': bi('4. User confirmation ✗', '4. 用户显式确认 ✗')},
    })

    # Step 3: Authorized, confirmed buyer passes all 5 gates; 2 books reserved (3 left) + receipt k2 stored
    sc.change(bi(f'A confirmed buyer request passes all 5 gates, holds {qty_reserved} books ({after_commit} left), and saves receipt k2 in a ledger.',
                 f'已确认的买家请求通过全部 5 关，扣留 {qty_reserved} 本（余 {after_commit} 本），并在账本记下收据 k2。'), {
        'g1': {'stroke': TEAL}, 't1': {'fill': TEAL, 'text': bi('1. Parse JSON ✓', '1. 严格解析 JSON ✓')},
        'g2': {'stroke': TEAL}, 't2': {'fill': TEAL, 'text': bi('2. Argument schema ✓', '2. 参数模式校验 ✓')},
        'g3': {'stroke': TEAL}, 't3': {'fill': TEAL, 'text': bi('3. User permission ✓', '3. 用户角色权限 ✓')},
        'g4': {'stroke': TEAL}, 't4': {'fill': TEAL, 'text': bi('4. User confirmation ✓', '4. 用户显式确认 ✓')},
        'g5': {'o': 1, 'stroke': YELLOW}, 't5': {'o': 1, 'fill': YELLOW,
              'text': bi('5. Stock & key ledger ✓', '5. 库存与幂等账本 ✓')},
        'a-commit': {'o': 1, 'stroke': YELLOW},
        'bk-3': {'fill': '#172136', 'stroke': DIM},
        'bk-4': {'fill': '#172136', 'stroke': DIM},
        'stock-box': {'stroke': YELLOW},
        'stock-lbl': {'fill': YELLOW, 'text': bi(f'Books left: {after_commit}', f'剩余图书：{after_commit}')},
        'led-box': {'o': 1, 'stroke': YELLOW},
        'led-hdr': {'o': 1},
        'led-val': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Lost reply -> retry with same key k2 replays stored receipt; stock stays at 3
    sc.change(bi(f'When a lost reply causes a retry with key k2, the ledger replays the saved receipt so stock stays at {after_retry}.',
                 f'若回复丢失触发带键 k2 的重试，账本直接重放旧收据，库存保持 {after_retry} 本不重复扣减。'), {
        'g5': {'stroke': TEAL}, 't5': {'fill': TEAL},
        'a-commit': {'stroke': YELLOW},
        'led-box': {'stroke': YELLOW},
        'led-val': {'fill': YELLOW, 'text': bi('k2 replayed ✓', '重放 k2 ✓')},
        'stock-box': {'stroke': TEAL},
        'stock-lbl': {'fill': TEAL, 'text': bi(f'Books left: {after_retry}', f'剩余图书：{after_retry}')},
    })

    # Step 5: Takeaway
    sc.change(bi('A model only proposes a request; the program enforces format, permissions, consent and safe retries.',
                 '模型只负责提出请求；格式、权限、用户确认与防重扣都必须由应用程序把关。'), {
        'a-commit': {'stroke': TEAL},
        'led-box': {'stroke': TEAL},
        'led-val': {'fill': TEAL},
    })

    return sc


dims['five-gates-and-retry'] = scene_five_gates_and_retry().write(OUT, 'five-gates-and-retry')
print(json.dumps(dims))
