import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('document-intelligence')
docs = ns['docs']
golds = ns['golds']
styles = ns['styles']
results = ns['results']
score_fn = ns['score']
FIELDS = ns['FIELDS']

PANEL = '#172136'
OUT = R / 'public' / 'anim' / 'document-intelligence'


def scene_layout_and_review_on_invoices():
    n_docs = len(docs)                                   # 600
    idx_hdr = np.where(styles == 1)[0]
    n_hdr = int(len(idx_hdr))                            # 193

    f1_all_txt = float(score_fn(results['text only'], golds)[2])
    f1_all_lay = float(score_fn(results['with layout'], golds)[2])
    doc_0 = float(score_fn(results['with layout'], golds)[3]) * 100.0   # 52.5%

    f1_hdr_txt = float(score_fn([results['text only'][i] for i in idx_hdr],
                                [golds[i] for i in idx_hdr])[2])        # 0.036
    f1_hdr_lay = float(score_fn([results['with layout'][i] for i in idx_hdr],
                                [golds[i] for i in idx_hdr])[2])        # 0.952

    # Compute review stats at theta = 0.7 directly from ns['results']['with layout']
    th_mid = 0.7
    preds_lay = results['with layout']
    n_fields = n_docs * len(FIELDS)
    rev_cnt = 0
    docs_ok_70 = 0
    for p, g in zip(preds_lay, golds):
        ok_all = True
        for f in FIELDS:
            v, c = p[f]
            if v is None or c < th_mid:
                rev_cnt += 1
            elif v != g[f]:
                ok_all = False
        docs_ok_70 += ok_all
    rev_70 = rev_cnt / n_fields * 100.0          # 18.2%
    doc_70 = docs_ok_70 / n_docs * 100.0         # 94.0%

    # Pick a concrete header-row invoice from docs for the sample values shown on the card
    sample_gold = golds[int(idx_hdr[0])]
    v_inv = sample_gold['invoice_no']
    v_dt = sample_gold['date']
    v_tot = sample_gold['total']

    sc = Scene(bi('Page positions rescue invoice extraction',
                  '页面坐标拯救表单字段抽取'), h=256)

    cxs = [86.0, 200.0, 314.0]
    pw = 96.0
    yk_box = 46.0
    yv_box = 104.0
    ph = 23.0

    # Bottom score bars
    bx0 = 152.0
    bspan = 176.0
    yb1 = 166.0
    yb2 = 202.0
    bh = 18.0

    def Wf(val):
        return max(4.0, float(val) * bspan)

    # Declare ALL rect elements first
    sc.rect('inv-bg', 26, 38, 348, 98, fill=PANEL, stroke=DIM, rx=6, o=0)
    for i, cx in enumerate(cxs):
        sc.rect(f'kb-{i}', cx - pw / 2, yk_box, pw, ph, fill=BG, stroke=BLUE, rx=4, o=0)
        sc.rect(f'vb-{i}', cx - pw / 2, yv_box, pw, ph, fill=BG, stroke=GREY, rx=4, o=0)

    sc.rect('trk-1', bx0, yb1, bspan, bh, fill=PANEL, rx=3, o=0)
    sc.rect('bar-1', bx0, yb1, Wf(f1_hdr_txt), bh, fill=RED, rx=3, o=0)
    sc.rect('trk-2', bx0, yb2, bspan, bh, fill=PANEL, rx=3, o=0)
    sc.rect('bar-2', bx0, yb2, Wf(doc_0 / 100.0), bh, fill=PURPLE, rx=3, o=0)

    # Connector paths strictly inside the empty corridor y in [71, 102] (zero text overlap!)
    # Step 2 reading-order curves: key 0 -> key 1, key 1 -> key 2, key 2 -> val 0
    d_read_0 = 'M 86 71 Q 140 93 194 71'
    d_read_1 = 'M 206 71 Q 260 93 314 71'
    d_read_2 = 'M 314 71 Q 200 98 86 102'

    # Step 3 2-D layout vertical curves: key i -> val i (same M..Q.. command structure for smooth tween!)
    d_lay_0 = 'M 86 71 Q 86 86 86 102'
    d_lay_1 = 'M 200 71 Q 200 86 200 102'
    d_lay_2 = 'M 314 71 Q 314 86 314 102'

    sc.path('lnk-0', d_read_0, color=RED, sw=2.2, o=0)
    sc.path('lnk-1', d_read_1, color=RED, sw=2.2, o=0)
    sc.path('lnk-2', d_read_2, color=RED, sw=2.2, o=0)

    # Declare ALL text elements after ALL rects
    sc.text('badge', 200, 22,
            bi('header-row invoice: keys on top, values below',
               '表头行发票版式：字段名在上，数值在下'),
            size=13, color=WHITE, weight=700, o=0)

    k_texts = [bi('Invoice No:', '发票号:'), bi('Date:', '日期:'), bi('Total:', '总额:')]
    v_texts = [v_inv, v_dt, v_tot]
    for i, (cx, kt, vt) in enumerate(zip(cxs, k_texts, v_texts)):
        sc.text(f'kt-{i}', cx, yk_box + 16, kt, size=13, color=BLUE, weight=700, o=0)
        sc.text(f'vt-{i}', cx, yv_box + 16, vt, size=13, color=WHITE, weight=600, o=0)

    sc.text('rl-1', bx0 - 8, yb1 + 14,
            bi('header-row F1', '表头行 F1'),
            size=13, color=WHITE, anchor='end', o=0)
    sc.text('rv-1', bx0 + bspan + 8, yb1 + 14,
            f'{f1_hdr_txt:.3f}', size=13, color=RED, weight=700, anchor='start', o=0)

    sc.text('rl-2', bx0 - 8, yb2 + 14,
            bi('full-doc exact', '整单全对率'),
            size=13, color=WHITE, anchor='end', o=0)
    sc.text('rv-2', bx0 + bspan + 8, yb2 + 14,
            f'{doc_0:.1f}%', size=13, color=PURPLE, weight=700, anchor='start', o=0)

    # Step 1: Show header-row invoice layout
    s1 = {'inv-bg': {'o': 1}, 'badge': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s1[f'kb-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'vb-{i}'] = {'o': 1}
        s1[f'kt-{i}'] = {'o': 1, 'fill': YELLOW}
        s1[f'vt-{i}'] = {'o': 1}
    sc.change(bi(f'In this synthetic example, {n_hdr} of {n_docs} invoices put the labels in a top row, with the values below.',
                 f'在这个合成例子里，{n_docs} 张发票中有 {n_hdr} 张把字段名排在最上一行，数值印在正下方。'), s1)

    # Step 2: Line-by-line reading order pairs each header with the next header -> F1 = 0.036
    s2 = {
        'badge': {'fill': YELLOW,
                  'text': bi('✗ line-by-line text order pairs header → next header',
                             '✗ 按行顺序读词：把表头误配给下一个表头')},
        'lnk-0': {'o': 1, 'stroke': YELLOW},
        'lnk-1': {'o': 1, 'stroke': YELLOW},
        'lnk-2': {'o': 1, 'stroke': YELLOW},
        'trk-1': {'o': 1}, 'bar-1': {'o': 1, 'fill': YELLOW},
        'rl-1': {'o': 1}, 'rv-1': {'o': 1, 'fill': YELLOW},
    }
    for i in range(3):
        s2[f'kb-{i}'] = {'stroke': BLUE}
        s2[f'kt-{i}'] = {'fill': BLUE}
    sc.change(bi(f'Reading the words line by line pairs each label with the next label, so the score on these invoices drops to {f1_hdr_txt:.3f}.',
                 f'如果只按一行一行读字，每个标签会和旁边的下一个标签配成对，这类发票的得分降到 {f1_hdr_txt:.3f}。'), s2)

    # Step 3: 2-D page coordinates swing connectors vertically key -> value below! F1 -> 0.952
    sc.change(bi(f'Using where each word sits on the page, each label finds the value below it, and the score rises to {f1_hdr_lay:.3f}.',
                 f'再用上每个字在页面上的位置，标签就能找到正下方的值，得分升到 {f1_hdr_lay:.3f}。'), {
        'lnk-0': {'d': d_lay_0, 'stroke': YELLOW},
        'lnk-1': {'d': d_lay_1, 'stroke': YELLOW},
        'lnk-2': {'d': d_lay_2, 'stroke': YELLOW},
        'vb-0': {'stroke': TEAL}, 'vb-1': {'stroke': TEAL}, 'vb-2': {'stroke': TEAL},
        'bar-1': {'width': Wf(f1_hdr_lay), 'fill': YELLOW},
        'rv-1': {'fill': YELLOW, 'text': f'{f1_hdr_lay:.3f}'},
        'trk-2': {'o': 1}, 'bar-2': {'o': 1}, 'rl-2': {'o': 1}, 'rv-2': {'o': 1},
        'badge': {'fill': YELLOW,
                  'text': bi(f'✓ 2-D layout positions → header-row F1 {f1_hdr_lay:.3f}',
                             f'✓ 加入二维页面坐标 → 表头行 F1 升至 {f1_hdr_lay:.3f}')},
    })

    # Step 4: Low-confidence human review gate (theta = 0.7 -> 18.2% reviewed, doc exact 52.5% -> 94.0%)
    sc.change(bi(f'Sending missing or doubtful fields ({rev_70:.1f}% of all) to a person lifts fully correct invoices from {doc_0:.1f}% to {doc_70:.1f}%.',
                 f'把缺失或没把握的字段（占 {rev_70:.1f}%）交给人来核对，整张都对的发票从 {doc_0:.1f}% 升到 {doc_70:.1f}%。'), {
        'lnk-0': {'stroke': TEAL}, 'lnk-1': {'stroke': TEAL}, 'lnk-2': {'stroke': TEAL},
        'bar-1': {'fill': TEAL}, 'rv-1': {'fill': TEAL},
        'vb-1': {'stroke': YELLOW}, 'vt-1': {'fill': YELLOW},
        'bar-2': {'width': Wf(doc_70 / 100.0), 'fill': YELLOW},
        'rv-2': {'fill': YELLOW, 'text': f'{doc_70:.1f}%'},
        'badge': {'fill': YELLOW,
                  'text': bi(f'review < {th_mid:.1f} ({rev_70:.1f}% of fields) → {doc_70:.1f}% exact docs',
                             f'复核 < {th_mid:.1f}（占 {rev_70:.1f}% 字段）→ 整单全对 {doc_70:.1f}%')},
    })

    # Step 5: Settle takeaway
    sc.change(bi('In this example, knowing where words sit on the page, plus a person checking doubtful fields, got most invoices fully right.',
                 '在这个例子里，知道字在页面上的位置，再让人核对没把握的字段，就让大多数发票整张都对。'), {
        'vb-1': {'stroke': TEAL}, 'vt-1': {'fill': WHITE},
        'bar-2': {'fill': TEAL}, 'rv-2': {'fill': TEAL},
        'badge': {'fill': TEAL,
                  'text': bi(f'✓ 2-D layout + review: {doc_70:.1f}% invoices exact',
                             f'✓ 二维版面 + 复核：{doc_70:.1f}% 发票整单全对')},
    })

    return sc


dims = {'layout-and-review-on-invoices': scene_layout_and_review_on_invoices().write(OUT, 'layout-and-review-on-invoices')}
print(json.dumps(dims))
