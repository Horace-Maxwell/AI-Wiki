import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('context-windows')
pack = ns['pack']
tokens = ns['tokens']

docs = [('intro', 'project notes for the review'),
        ('answer', 'door code is seven'),
        ('noise', 'unrelated text')]
W_lim, R_out, I_ovh = 14, 4, 2
B_doc = W_lim - R_out - I_ovh  # 8

c_intro = len(tokens(docs[0][1]))   # 5
c_ans = len(tokens(docs[1][1]))     # 4
c_noise = len(tokens(docs[2][1]))   # 2

orig = pack(docs, W_lim, R_out, I_ovh)
rank = pack([docs[1], docs[0], docs[2]], W_lim, R_out, I_ovh)

OUT = R / 'public' / 'anim' / 'context-windows'
dims = {}


def scene_window_budget_and_order():
    sc = Scene(bi('How reserves and order drop a 4-token fact',
                  '预留空间与顺序如何挤掉关键证据'), h=306)

    x0, u_w = 22, 25  # 14 * 25 = 350 px total (x = 22..372)

    def UX(k):
        return x0 + k * u_w

    # Top scale 0..14
    sc.text('hdr', x0, 34, bi(f'Total window: {W_lim} tokens (doc budget {B_doc})',
                              f'总窗口: {W_lim} 词元（文档可用 {B_doc}）'),
            size=13, fill=GREY, anchor='start', weight=700, o=0)

    # Row 1 (y = 52..84): Original order [intro(5), answer(4) skipped, noise(2)]
    sc.rect('r1-bg', x0, 52, W_lim * u_w, 32, fill='#172136', stroke=DIM, sw=1.3, rx=5, o=0)
    sc.rect('r1-ov', UX(0), 52, I_ovh * u_w - 1, 32, fill=GREY, rx=4, o=0)
    sc.text('t1-ov', UX(1), 73, f'+{I_ovh}', size=13, fill=BG, weight=700, o=0)

    sc.rect('r1-rs', UX(10) + 1, 52, R_out * u_w - 1, 32, fill=PURPLE, rx=4, o=0)
    sc.text('t1-rs', UX(12), 73, bi(f'out {R_out}', f'留 {R_out}'), size=13, fill=BG, weight=700, o=0)

    sc.rect('r1-in', UX(2) + 1, 52, c_intro * u_w - 2, 32, fill=BLUE, rx=4, o=0)
    sc.text('t1-in', UX(4.5), 73, bi(f'intro ({c_intro})', f'前言 ({c_intro})'),
            size=13, fill=BG, weight=700, o=0)

    sc.rect('r1-ns', UX(7) + 1, 52, c_noise * u_w - 2, 32, fill=GREY, rx=4, o=0)
    sc.text('t1-ns', UX(8), 73, f'{c_noise}', size=13, fill=BG, weight=700, o=0)

    # Skipped answer badge below Row 1 (y = 94..118)
    sc.rect('skip-ans', UX(5), 94, c_ans * u_w, 24, fill='#172136', stroke=RED, sw=1.4, rx=4, o=0)
    sc.text('tskip-ans', UX(7), 111, bi(f'code ({c_ans}) ✗', f'密码 ({c_ans}) ✗'),
            size=13, fill=RED, weight=700, o=0)

    # Row 2 (y = 148..180): Answer-first order [answer(4), intro(5) skipped, noise(2)]
    sc.text('hdr2', x0, 140, bi('Answer-first order:', '答案优先顺序：'),
            size=13, fill=GREY, anchor='start', weight=700, o=0)
    sc.rect('r2-bg', x0, 148, W_lim * u_w, 32, fill='#172136', stroke=DIM, sw=1.3, rx=5, o=0)
    sc.rect('r2-ov', UX(0), 148, I_ovh * u_w - 1, 32, fill=GREY, rx=4, o=0)
    sc.text('t2-ov', UX(1), 169, f'+{I_ovh}', size=13, fill=BG, weight=700, o=0)

    sc.rect('r2-rs', UX(10) + 1, 148, R_out * u_w - 1, 32, fill=PURPLE, rx=4, o=0)
    sc.text('t2-rs', UX(12), 169, bi(f'out {R_out}', f'留 {R_out}'), size=13, fill=BG, weight=700, o=0)

    sc.rect('r2-an', UX(2) + 1, 148, c_ans * u_w - 2, 32, fill=TEAL, rx=4, o=0)
    sc.text('t2-an', UX(4), 169, bi(f'code ({c_ans}) ✓', f'密码 ({c_ans}) ✓'),
            size=13, fill=BG, weight=700, o=0)

    sc.rect('r2-ns', UX(6) + 1, 148, c_noise * u_w - 2, 32, fill=GREY, rx=4, o=0)
    sc.text('t2-ns', UX(7), 169, f'{c_noise}', size=13, fill=BG, weight=700, o=0)

    # Skipped intro badge below Row 2 (y = 190..214)
    sc.rect('skip-in', UX(4.5), 190, c_intro * u_w, 24, fill='#172136', stroke=GREY, sw=1.3, rx=4, o=0)
    sc.text('tskip-in', UX(7), 207, bi(f'intro ({c_intro}) skipped', f'前言 ({c_intro}) 跳过'),
            size=13, fill=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 18 + 5,
            bi('Reserves shrink space; scan order picks facts',
               '预留会压缩文档额度，扫描顺序决定证据去留'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Reserve overhead (2) and output (4) out of 14 -> 8 left for docs
    sc.change(bi(f'In this {W_lim}-token teaching window, {I_ovh} overhead tokens and {R_out} reserved output tokens leave {B_doc} for documents.',
                 f'在这个 {W_lim} 词元教学窗口里，扣除 {I_ovh} 个开销和 {R_out} 个输出预留后，文档只剩 {B_doc} 个额度。'), {
        'hdr': {'o': 1}, 'r1-bg': {'o': 1},
        'r1-ov': {'o': 1, 'fill': YELLOW}, 't1-ov': {'o': 1},
        'r1-rs': {'o': 1, 'fill': YELLOW}, 't1-rs': {'o': 1},
    })

    # Step 2: Original order packs intro (5), skips answer (4), packs noise (2) -> 7 used, missing answer!
    sc.change(bi(f'Putting the {c_intro}-token intro first leaves 3 slots: the {c_ans}-token code note is skipped while {c_noise}-token noise fits.',
                 f'先放 {c_intro} 词元前言只剩 3 个空位：{c_ans} 词元密码段被跳过，{c_noise} 词元无关段反而装入。'), {
        'r1-ov': {'fill': GREY}, 'r1-rs': {'fill': PURPLE},
        'r1-in': {'o': 1}, 't1-in': {'o': 1},
        'skip-ans': {'o': 1, 'stroke': YELLOW}, 'tskip-ans': {'o': 1, 'fill': YELLOW},
        'r1-ns': {'o': 1}, 't1-ns': {'o': 1},
    })

    # Step 3: Reordering puts answer (4) first -> answer + noise use 6 of 8, intro skipped
    sc.change(bi(f'Ranking the {c_ans}-token code note first packs it plus noise ({rank["used"]} of {B_doc} used) and skips the {c_intro}-token intro.',
                 f'把 {c_ans} 词元密码段排在最前即可装入它与无关段（用去 {rank["used"]}/{B_doc}），跳过 {c_intro} 词元前言。'), {
        'skip-ans': {'stroke': RED}, 'tskip-ans': {'fill': RED},
        'hdr2': {'o': 1}, 'r2-bg': {'o': 1},
        'r2-ov': {'o': 1}, 't2-ov': {'o': 1}, 'r2-rs': {'o': 1}, 't2-rs': {'o': 1},
        'r2-an': {'o': 1, 'fill': YELLOW}, 't2-an': {'o': 1},
        'r2-ns': {'o': 1}, 't2-ns': {'o': 1},
        'skip-in': {'o': 1}, 'tskip-in': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, both requests fit the limit, but only one keeps the needed fact: check what actually went in.',
                 '在这个小例子里，两次请求都没超限，但只有一次装进了关键证据：要检查实际装入了什么。'), {
        'r2-an': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['window-budget-and-order'] = scene_window_budget_and_order().write(OUT, 'window-budget-and-order')
print(json.dumps(dims))
