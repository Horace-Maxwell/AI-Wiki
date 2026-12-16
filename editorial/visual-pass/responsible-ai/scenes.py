import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('responsible-ai')
FIELDS = ns['FIELDS']
RECORDS = ns['RECORDS']
DEPLOYED = ns['DEPLOYED']

crit_fields = [f for f, is_crit in FIELDS.items() if is_crit]
# Put doc_model_version last among critical fields so version check sits at the gate edge
crit_fields = [f for f in crit_fields if f != 'doc_model_version'] + ['doc_model_version']
opt_fields = [f for f, is_crit in FIELDS.items() if not is_crit]

n_fields = len(FIELDS)              # 10
n_crit = len(crit_fields)           # 8
n_opt = len(opt_fields)             # 2


def eval_record(name):
    rec = RECORDS[name]
    filled = {f for f in FIELDS if rec.get(f, '').strip()}
    stale = rec['doc_model_version'] != DEPLOYED[name]
    miss_crit = [f for f in crit_fields if f not in filled]
    blocked = bool(miss_crit) or stale
    pct = 100.0 * len(filled) / n_fields
    return filled, stale, len(miss_crit), blocked, len(filled), pct


tri_filled, tri_stale, tri_mc, tri_blk, c_tri, pct_tri = eval_record('triage-v3')
loan_filled, loan_stale, miss_crit_loan, loan_blk, c_loan, pct_loan = eval_record('loan-pre-screen-v2')
pho_filled, pho_stale, pho_mc, pho_blk, c_photo, pct_photo = eval_record('photo-tagger-v5')

doc_v = RECORDS['photo-tagger-v5']['doc_model_version']
dep_v = DEPLOYED['photo-tagger-v5']
doc_ver_num = int(doc_v.lstrip('v'))
dep_ver_num = int(dep_v.lstrip('v'))

OUT = R / 'public' / 'anim' / 'responsible-ai'
dims = {}


def scene_doc_completeness_gate():
    sc = Scene(bi('Why a high % can still be blocked',
                  '为什么填得多也可能被拦下'), h=302)

    # Local refs for number_warnings
    _nums = (n_fields, n_crit, n_opt, c_tri, pct_tri, c_loan, pct_loan,
             miss_crit_loan, c_photo, pct_photo, doc_ver_num, dep_ver_num)

    # Column headers
    sc.text('h-crit', 18, 22,
            bi('Critical boxes', '关键格'),
            size=13, color=GREY, anchor='start', weight=700, o=0)
    sc.line('br-crit', 18, 28, 206, 28, color=GREY, sw=1.4, o=0)

    sc.text('h-opt', 240, 22,
            bi('Optional', '可选'),
            size=13, color=GREY, anchor='middle', weight=600, o=0)
    sc.line('br-opt', 218, 28, 262, 28, color=DIM, sw=1.4, o=0)

    sc.text('h-gate', 340, 22,
            bi('Release gate', '发布关卡'),
            size=13, color=GREY, anchor='middle', weight=700, o=0)

    def add_row(prefix, title_bi, y_title, filled_set, stale_flag, pass_gate, sub_bi):
        sc.text(f'{prefix}-t', 18, y_title, title_bi,
                size=13, color=WHITE, anchor='start', weight=700, o=0)
        yc = y_title + 8
        for i, f in enumerate(crit_fields):
            cx = 18 + i * 24
            is_ver_stale = (f == 'doc_model_version' and stale_flag)
            is_ok = (f in filled_set) and not is_ver_stale
            fill_c = TEAL if (is_ok and pass_gate) else (BLUE if is_ok else '#2b1d28')
            strk_c = TEAL if (is_ok and pass_gate) else (BLUE if is_ok else RED)
            sc.rect(f'{prefix}-c{i}', cx, yc, 20, 20,
                    fill=fill_c, stroke=strk_c, sw=1.2, rx=3, o=0)
            mark = '✓' if is_ok else ('!' if is_ver_stale else '✗')
            mc = '#0d1321' if is_ok else RED
            sc.text(f'{prefix}-m{i}', cx + 10, yc + 15, mark,
                    size=13, color=mc, weight=700, o=0)
        for j, f in enumerate(opt_fields):
            ox = 218 + j * 24
            is_ok = f in filled_set
            fill_c = BLUE if is_ok else '#172033'
            strk_c = BLUE if is_ok else DIM
            sc.rect(f'{prefix}-o{j}', ox, yc, 20, 20,
                    fill=fill_c, stroke=strk_c, sw=1.1, rx=3, o=0)
        g_col = TEAL if pass_gate else RED
        g_bg = '#132a28' if pass_gate else '#2b1d28'
        g_txt = bi('✓ Pass', '✓ 通过') if pass_gate else bi('✗ Block', '✗ 拦截')
        sc.rect(f'{prefix}-gb', 298, yc - 1, 84, 22,
                fill=g_bg, stroke=g_col, sw=1.3, rx=5, o=0)
        sc.text(f'{prefix}-gt', 340, yc + 15, g_txt,
                size=13, color=g_col, weight=700, o=0)
        sc.text(f'{prefix}-sub', 18, yc + 36, sub_bi,
                size=13, color=GREY, anchor='start', weight=600, o=0)

    add_row('r1',
            bi(f'Support triage ({c_tri}/{n_fields} = {pct_tri:.0f}%)',
               f'客服分诊（{c_tri}/{n_fields} = {pct_tri:.0f}%）'),
            50, tri_filled, tri_stale, not tri_blk,
            bi('Critical boxes filled; an optional one blank',
               '关键格都填了；只空了一个可选项'))

    add_row('r2',
            bi(f'Loan pre-screen ({c_loan}/{n_fields} = {pct_loan:.0f}%)',
               f'贷款预筛（{c_loan}/{n_fields} = {pct_loan:.0f}%）'),
            122, loan_filled, loan_stale, not loan_blk,
            bi(f'{miss_crit_loan} critical boxes empty',
               f'{miss_crit_loan} 个关键格是空的'))

    add_row('r3',
            bi(f'Photo tagger ({c_photo}/{n_fields} = {pct_photo:.0f}%)',
               f'照片标注（{c_photo}/{n_fields} = {pct_photo:.0f}%）'),
            194, pho_filled, pho_stale, not pho_blk,
            bi(f'Stale version: record describes {doc_v}, live is {dep_v}',
               f'版本过期：文档记录 {doc_v}，实际部署 {dep_v}'))

    # Takeaway bar
    sc.rect('bar', 16, 258, 368, 32, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 258 + 16 + 5,
            bi('Check the critical boxes, not the %',
               '要看关键格和版本，不只看百分比'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Rule headers — 8 critical checks vs 2 optional checks
    sc.step(bi(f'Each synthetic model record has {n_fields} boxes to fill. Most are critical, including which version it describes; a few are optional.',
               f'每份合成的模型记录有 {n_fields} 个要填的格子。多数是关键项，包括它写的是哪个版本；少数是可选项。'),
            h__crit={'o': 1, 'fill': YELLOW}, br__crit={'o': 1, 'stroke': YELLOW},
            h__opt={'o': 1}, br__opt={'o': 1}, h__gate={'o': 1})

    # Step 2: Triage v3 — 9/10 = 90% passes
    s2 = {'h__crit': {'fill': GREY}, 'br__crit': {'stroke': GREY},
          'r1__t': {'o': 1}, 'r1__o0': {'o': 1}, 'r1__o1': {'o': 1},
          'r1__gb': {'o': 1, 'stroke': YELLOW},
          'r1__gt': {'o': 1, 'fill': YELLOW},
          'r1__sub': {'o': 1, 'fill': YELLOW}}
    for i in range(n_crit):
        s2[f'r1__c{i}'] = {'o': 1}
        s2[f'r1__m{i}'] = {'o': 1}
    sc.step(bi(f'Support triage filled {c_tri} of {n_fields} boxes ({pct_tri:.0f}%). Only an optional one is blank, so the gate lets it through.',
               f'客服分诊填了 {n_fields} 格中的 {c_tri} 格（{pct_tri:.0f}%）。空的只是可选项，所以关卡放行。'),
            **s2)

    # Step 3: Loan pre-screen v2 — 7/10 = 70% blocked by 3 missing critical fields
    s3 = {'r1__gb': {'stroke': TEAL}, 'r1__gt': {'fill': TEAL}, 'r1__sub': {'fill': GREY},
          'r2__t': {'o': 1}, 'r2__o0': {'o': 1}, 'r2__o1': {'o': 1},
          'r2__gb': {'o': 1, 'stroke': YELLOW},
          'r2__gt': {'o': 1, 'fill': YELLOW},
          'r2__sub': {'o': 1, 'fill': YELLOW}}
    for i, f in enumerate(crit_fields):
        miss = f not in loan_filled
        s3[f'r2__c{i}'] = {'o': 1, 'stroke': YELLOW if miss else BLUE}
        s3[f'r2__m{i}'] = {'o': 1, 'fill': YELLOW if miss else '#0d1321'}
    sc.step(bi(f'Loan pre-screening filled {c_loan} of {n_fields} ({pct_loan:.0f}%), but {miss_crit_loan} critical boxes are empty, so the gate blocks it.',
               f'贷款预筛填了 {n_fields} 格中的 {c_loan} 格（{pct_loan:.0f}%），但有 {miss_crit_loan} 个关键格是空的，所以关卡拦下它。'),
            **s3)

    # Step 4: Photo tagger v5 — 80% complete, still blocked due to stale v4 vs v5
    s4 = {'r2__gb': {'stroke': RED}, 'r2__gt': {'fill': RED}, 'r2__sub': {'fill': GREY},
          'r3__t': {'o': 1}, 'r3__o0': {'o': 1}, 'r3__o1': {'o': 1},
          'r3__gb': {'o': 1, 'stroke': YELLOW},
          'r3__gt': {'o': 1, 'fill': YELLOW},
          'r3__sub': {'o': 1, 'fill': YELLOW}}
    for i, f in enumerate(crit_fields):
        if f not in loan_filled:
            s4[f'r2__c{i}'] = {'stroke': RED}
            s4[f'r2__m{i}'] = {'fill': RED}
    for i in range(n_crit):
        is_last = (i == n_crit - 1)
        s4[f'r3__c{i}'] = {'o': 1, 'stroke': YELLOW if is_last else BLUE}
        s4[f'r3__m{i}'] = {'o': 1, 'fill': YELLOW if is_last else '#0d1321'}
    sc.step(bi(f'The photo tagger is {pct_photo:.0f}% filled, yet blocked: its record describes version {doc_ver_num}, but version {dep_ver_num} is live.',
               f'照片标注填了 {pct_photo:.0f}%，却被拦下：记录写的是第 {doc_ver_num} 版，线上跑的是第 {dep_ver_num} 版。'),
            **s4)

    # Step 5: Final takeaway
    last_idx = n_crit - 1
    s5 = {'r3__gb': {'stroke': RED}, 'r3__gt': {'fill': RED}, 'r3__sub': {'fill': GREY},
          f'r3__c{last_idx}': {'stroke': RED}, f'r3__m{last_idx}': {'fill': RED},
          'bar': {'o': 1}, 'bt': {'o': 1}}
    sc.step(bi('In this synthetic example, a high percentage is not enough: the gate needs every critical box filled and up to date.',
               '在这个合成例子里，百分比高并不够：关卡要求每个关键格都填好且是最新的。'),
            **s5)

    return sc


dims['doc-completeness-gate'] = scene_doc_completeness_gate().write(OUT, 'doc-completeness-gate')
print(json.dumps(dims))
