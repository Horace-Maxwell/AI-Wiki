import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('chunking')
res = ns['demo']()
TEXT = ns['TEXT']
tok_spans = ns['spans'](TEXT)
N = len(tok_spans)  # 16


def char_to_tok_interval(a, b):
    t0 = next(i for i, (s, _) in enumerate(tok_spans) if s >= a)
    t1 = next(i + 1 for i, (_, e) in enumerate(tok_spans) if e >= b)
    return t0, t1


ev_toks = [char_to_tok_interval(a, b) for a, b in res['evidence']]   # [(1, 6), (9, 14)]
m_fixed, m_over, m_sent = res['methods']

fixed_cs = [char_to_tok_interval(c['start'], c['end']) for c in ns['fixed'](TEXT, 5)]
over_all = ns['fixed'](TEXT, 5, 4)
over_packed, over_used = ns['packed'](over_all, 16)
over_cs = [char_to_tok_interval(c['start'], c['end']) for c in over_packed]
sent_cs = [char_to_tok_interval(c['start'], c['end']) for c in ns['sentences'](TEXT)]

OUT = R / 'public' / 'anim' / 'chunking'
dims = {}


def scene_timeline_budget_packing():
    sc = Scene(bi('Cuts and overlap under a 16-word budget',
                  '切分与重叠如何消耗 16 词预算'), h=308)

    x0, x1 = 78, 334
    span_w = x1 - x0  # 256 px -> 16 px per whitespace unit!

    def X(u):
        return x0 + (u / N) * span_w

    # Top ruler 0..16 and two target evidence spans [1, 6) and [9, 14)
    sc.line('rul', x0, 44, x1, 44, stroke=GREY, width=1.4, o=0)
    for idx, tk in enumerate([0, 8, 16]):
        sc.text(f'rt-{idx}', X(tk), 34, str(tk), size=13, fill=GREY, o=0)

    sc.text('rl-ev', 16, 67, bi('facts', '证据'), size=13, fill=GREY, anchor='start', weight=700, o=0)
    for i, (a, b) in enumerate(ev_toks):
        sc.rect(f'ev-{i}', X(a), 52, X(b) - X(a), 22, fill='#172136', stroke=TEAL, sw=1.8, rx=4, o=0)
    sc.text('ev-t0', (X(ev_toks[0][0]) + X(ev_toks[0][1])) / 2, 68,
            bi('Orion→Tue', '展览1→周二'), size=13, fill=TEAL, weight=700, o=0)
    sc.text('ev-t1', (X(ev_toks[1][0]) + X(ev_toks[1][1])) / 2, 68,
            bi('Lyra→Fri', '展览2→周五'), size=13, fill=TEAL, weight=700, o=0)

    # Row 1: Fixed 5-unit windows (y = 94..116), coverage = 0
    sc.text('rl-fx', 16, 110, bi('fixed 5', '定长 5'), size=13, fill=RED, anchor='start', weight=700, o=0)
    for i, (a, b) in enumerate(fixed_cs):
        sc.rect(f'fx-{i}', X(a) + 1, 94, X(b) - X(a) - 2, 22, fill='#172136', stroke=RED, sw=1.5, rx=3, o=0)
    sc.text('sc-fx', 364, 110, f"{fmt(m_fixed['budget_coverage'])} ✗", size=13, fill=RED, weight=700, o=0)

    # Row 2: Overlap-4 packed under budget 16 -> 3 staggered mini-bars (y = 132..172), coverage = 0.5
    sc.text('rl-ov', 16, 156, bi('overlap', '重叠 4'), size=13, fill=BLUE, anchor='start', weight=700, o=0)
    for i, (a, b) in enumerate(over_cs):
        yy = 134 + i * 13
        sc.rect(f'ov-{i}', X(a), yy, X(b) - X(a), 10, fill=BLUE, rx=2, o=0)
    sc.text('sc-ov', 364, 156, fmt(m_over['budget_coverage']), size=13, fill=BLUE, weight=700, o=0)

    # Row 3: Sentence chunks [0, 8) and [8, 16) (y = 192..214), coverage = 1
    sc.text('rl-st', 16, 208, bi('sentence', '按句切'), size=13, fill=TEAL, anchor='start', weight=700, o=0)
    for i, (a, b) in enumerate(sent_cs):
        sc.rect(f'st-{i}', X(a) + 1, 192, X(b) - X(a) - 2, 22, fill='#172136', stroke=TEAL, sw=1.6, rx=4, o=0)
    sc.text('sc-st', 364, 208, f"{fmt(m_sent['budget_coverage'])} ✓", size=13, fill=TEAL, weight=700, o=0)

    # Right header for coverage column
    sc.text('ch-cov', 364, 68, bi('cov', '覆盖'), size=13, fill=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 252, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 252 + 18 + 5,
            bi('Bad cuts split facts; overlap fills the budget',
               '生硬切分截断证据，高重叠则会挤占后续文本预算'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 16-unit strip and the two target evidence spans
    sc.change(bi(f'In this made-up {N}-word museum text, two exhibit-to-day facts must each stay whole inside one chunk to count as covered.',
                 f'在这段 {N} 词虚构博物馆文本里，两条“展览到日期”证据必须完整落在同一块内才算覆盖。'), {
        'rul': {'o': 1}, 'rt-0': {'o': 1}, 'rt-1': {'o': 1}, 'rt-2': {'o': 1},
        'rl-ev': {'o': 1}, 'ch-cov': {'o': 1},
        'ev-0': {'o': 1, 'stroke': YELLOW}, 'ev-1': {'o': 1, 'stroke': YELLOW},
        'ev-t0': {'o': 1, 'fill': YELLOW}, 'ev-t1': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Fixed 5-word windows slice right through both spans -> coverage 0
    s2 = {'ev-0': {'stroke': TEAL}, 'ev-1': {'stroke': TEAL},
          'ev-t0': {'fill': TEAL}, 'ev-t1': {'fill': TEAL},
          'rl-fx': {'o': 1, 'fill': YELLOW}, 'sc-fx': {'o': 1, 'fill': YELLOW}}
    for i in range(len(fixed_cs)):
        s2[f'fx-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f"Non-overlapping 5-word chunks cut through both facts at positions 5 and 10, giving {fmt(m_fixed['budget_coverage'])} coverage.",
                 f"不重叠的 5 词窗口在位置 5 和 10 处把两条证据都切断，覆盖率为 {fmt(m_fixed['budget_coverage'])}。"), s2)

    # Step 3: Overlap-4 windows fit only 3 early windows (15 of 16 budget), crowding out the second exhibit -> 0.5
    s3 = {'rl-fx': {'fill': RED}, 'sc-fx': {'fill': RED},
          'rl-ov': {'o': 1, 'fill': YELLOW}, 'sc-ov': {'o': 1, 'fill': YELLOW}}
    for i in range(len(fixed_cs)):
        s3[f'fx-{i}'] = {'stroke': RED}
    for i in range(len(over_cs)):
        s3[f'ov-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f"Sliding overlap spends {over_used} of the {N}-word budget on {len(over_cs)} early windows, missing the second fact (coverage {fmt(m_over['budget_coverage'])}).",
                 f"高重叠滑动窗口把 {N} 词预算中的 {over_used} 词花在前 {len(over_cs)} 块上，漏掉后一条证据（覆盖率 {fmt(m_over['budget_coverage'])}）。"), s3)

    # Step 4: Two 8-word sentences keep both spans intact inside budget 16 -> coverage 1
    s4 = {'rl-ov': {'fill': BLUE}, 'sc-ov': {'fill': BLUE},
          'rl-st': {'o': 1, 'fill': YELLOW}, 'sc-st': {'o': 1, 'fill': YELLOW}}
    for i in range(len(over_cs)):
        s4[f'ov-{i}'] = {'fill': BLUE}
    for i in range(len(sent_cs)):
        s4[f'st-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f"Splitting at the {len(sent_cs)} sentence boundaries keeps both facts whole inside the {N}-word budget (coverage {fmt(m_sent['budget_coverage'])}).",
                 f"按 {len(sent_cs)} 个句子边界切分，能在 {N} 词预算内完整保留两条证据（覆盖率 {fmt(m_sent['budget_coverage'])}）。"), s4)

    # Step 5: Takeaway
    s5 = {'rl-st': {'fill': TEAL}, 'sc-st': {'fill': TEAL},
          'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in range(len(sent_cs)):
        s5[f'st-{i}'] = {'stroke': TEAL}
    sc.change(bi('In this small example, measure coverage after packing into the context budget—not just across the stored index.',
                 '在这个小例子里，评估分块不仅要看索引里有没有，还要看装进上下文预算后剩多少证据。'), s5)

    return sc


dims['timeline-budget-packing'] = scene_timeline_budget_packing().write(OUT, 'timeline-budget-packing')
print(json.dumps(dims))
