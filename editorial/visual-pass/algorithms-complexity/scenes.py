import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('algorithms-complexity')
SortedIndex = ns['SortedIndex']
report = ns['report']

vals = [-3, -1, -1, 2, 5, 8, 8, 13]
idx = SortedIndex(vals)
n = report['n']
setup = report['validation_comparisons']
worst_b = report['binary_worst_bound']
row8 = next(r for r in report['rows'] if r[0] == 8)
target, pos8, lin8, bin8 = row8
bin_tot = report['binary_total']
lin_tot = report['linear_total']
bin_q = bin_tot - setup
lin_q = lin_tot - setup
q_cnt = len(report['rows'])

mid1 = (0 + n) // 2
v_mid1 = idx.values[mid1]
mid2 = (mid1 + 1 + n) // 2
v_mid2 = idx.values[mid2]

OUT = R / 'public' / 'anim' / 'algorithms-complexity'
dims = {}


def scene_lower_bound_and_setup_cost():
    sc = Scene(bi('Why a sorted list is faster to search',
                  '为什么有序列表查找更快'), h=292)

    x0, slot_w, y_base = 24, 24, 126

    # Background cards and bars first
    sc.rect('q-card', 224, 42, 160, 84, fill='#172136', stroke=DIM, sw=1.3, rx=7, o=0)
    sc.rect('w-card', 18, 146, 366, 76, fill='#172136', stroke=DIM, sw=1.3, rx=7, o=0)

    # 8 sorted value bars (heights shifted above baseline so negative values remain visible bars)
    vmin = min(idx.values)
    for i, v in enumerate(idx.values):
        bh = 14 + (v - vmin) * 4.0
        sc.rect(f'vb-{i}', x0 + i * slot_w + 3, y_base - bh, slot_w - 6, bh,
                fill=BLUE, rx=3, o=0)

    # Remaining search range bracket (translucent fill_opacity <= 0.2)
    sc.rect('iv-box', x0, 40, n * slot_w, 90,
            fill=YELLOW, fill_opacity=0.14, stroke=YELLOW, sw=1.8, rx=4, o=0)

    # Stacked workload bars (setup + 5 queries)
    px = 5.2
    bx = 30
    w_prep = setup * px
    w_bin = bin_q * px
    w_lin = lin_q * px
    sc.rect('b-prep1', bx, 160, w_prep, 14, fill=PURPLE, rx=2, o=0)
    sc.rect('b-bin', bx + w_prep + 1, 160, 0.1, 14, fill=TEAL, rx=2, o=0)
    sc.rect('b-prep2', bx, 192, w_prep, 14, fill=PURPLE, rx=2, o=0)
    sc.rect('b-lin', bx + w_prep + 1, 192, 0.1, 14, fill=RED, rx=2, o=0)

    # Takeaway bar
    sc.rect('bar', 18, 238, 366, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)

    # Labels (at most 6 short labels visible)
    sc.text('iv-lbl', x0 + (n * slot_w) / 2, 28,
            bi(f'order check: {setup} looks', f'检查顺序: {setup} 次比较'),
            size=13, color=YELLOW, weight=700, o=0)

    sc.text('q-r1', 304, 73,
            bi(f'find {target}: right half', f'找 {target}：只看右半边'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('q-r2', 304, 104,
            bi(f'one by one: {lin8} looks', f'逐个查看: {lin8} 次'),
            size=13, color=RED, weight=700, o=0)

    sc.text('lbl-bin', 188, 160 + 7 + 5,
            bi(f'✓ halving: {setup}+{bin_q} = {bin_tot}', f'✓ 折半: {setup}+{bin_q} = {bin_tot}'),
            size=13, anchor='start', color=TEAL, weight=700, o=0)
    sc.text('lbl-lin', 188, 192 + 7 + 5,
            bi(f'one by one: {setup}+{lin_q} = {lin_tot}', f'逐个看: {setup}+{lin_q} = {lin_tot}'),
            size=13, anchor='start', color=RED, weight=700, o=0)

    sc.text('bt', 201, 238 + 18 + 5,
            bi('Check order once; halve the list on every search',
               '只检查一次顺序，之后每次查找都折半缩小'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: One-time validation checks 7 adjacent pairs on n = 8 readings
    st1 = {
        'iv-lbl': {'o': 1, 'fill': YELLOW},
        'w-card': {'o': 1},
        'b-prep1': {'o': 1, 'fill': YELLOW},
        'b-prep2': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n):
        st1[f'vb-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Before searching {n} sorted readings, check once that each pair is in order. That one-time check takes {setup} looks.',
                 f'在查找 {n} 个有序读数之前，先花 {setup} 次相邻比较确认顺序无误。这笔准备成本只付一次。'), st1)

    # Step 2: Query 8 checks middle bar (value 5 < 8) -> keep right half
    st2 = {
        'b-prep1': {'fill': PURPLE},
        'b-prep2': {'fill': PURPLE},
        'iv-box': {'o': 1, 'x': x0 + (mid1 + 1) * slot_w, 'width': (n - (mid1 + 1)) * slot_w,
                   'stroke': YELLOW, 'fill': YELLOW},
        'iv-lbl': {'text': bi(f'{v_mid1} < {target}, keep right half',
                              f'{v_mid1} < {target}，只留右半边'), 'fill': YELLOW},
        'q-card': {'o': 1},
        'q-r1': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n):
        st2[f'vb-{i}'] = {'fill': DIM if i <= mid1 else BLUE}
    sc.change(bi(f'To find the first {target}, check the middle bar ({v_mid1}). Since {v_mid1} is below {target}, throw away the whole left half at once.',
                 f'要找首个 {target}，先看中间的 {v_mid1}。因为 {v_mid1} 比 {target} 小，左半边可以整块排除。'), st2)

    # Step 3: Duplicate 8 at slot 6 keeps going left to find first 8 at slot 5 in 3 looks vs 6 one by one
    st3 = {
        'iv-box': {'x': x0 + pos8 * slot_w - 1.5, 'width': 3.0, 'stroke': YELLOW, 'fill': YELLOW},
        'iv-lbl': {'text': bi(f'first {target} at slot {pos8}', f'首个 {target} 在位置 {pos8}'), 'fill': YELLOW},
        'vb-5': {'fill': YELLOW},
        'vb-6': {'fill': TEAL},
        'vb-7': {'fill': TEAL},
        'q-r1': {'text': bi(f'halving: {bin8} looks', f'折半查找: {bin8} 次'), 'fill': YELLOW},
        'q-r2': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Keep checking left past a duplicate to find the first {target} at slot {pos8}: halving takes {bin8} looks, versus {lin8} one by one.',
                 f'遇到重复值仍继续往左确认，在位置 {pos8} 找到首个 {target}：折半只需看 {bin8} 次，逐个看要 {lin8} 次。'), st3)

    # Step 4: Across all 5 queries, add 17 halving vs 21 one-by-one looks onto the 7 one-time setup checks
    st4 = {
        'iv-box': {'stroke': TEAL, 'fill': TEAL},
        'iv-lbl': {'fill': TEAL},
        'vb-5': {'fill': TEAL},
        'q-r1': {'fill': TEAL},
        'q-r2': {'fill': RED},
        'b-bin': {'o': 1, 'width': w_bin, 'fill': YELLOW},
        'b-lin': {'o': 1, 'width': w_lin, 'fill': YELLOW},
        'lbl-bin': {'o': 1, 'fill': YELLOW},
        'lbl-lin': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Over {q_cnt} searches, adding the one-time {setup} order checks gives {bin_tot} looks in total by halving, versus {lin_tot} one by one.',
                 f'做完 {q_cnt} 次查找后，加上只付一次的 {setup} 次顺序检查，折半共看 {bin_tot} 次，逐个看则要 {lin_tot} 次。'), st4)

    # Step 5: Takeaway
    st5 = {
        'b-bin': {'fill': TEAL},
        'b-lin': {'fill': RED},
        'lbl-bin': {'fill': TEAL},
        'lbl-lin': {'fill': RED},
        'bar': {'o': 1},
        'bt': {'o': 1},
    }
    sc.change(bi(f'Halving finds any spot in {n} sorted items in at most {worst_b} looks—as long as you check the list order once, not on every search.',
                 f'在 {n} 个有序元素里折半查找至多只需看 {worst_b} 次——前提是顺序只在一开始检查一次，而不是每次都重查。'), st5)

    return sc


dims['lower-bound-and-setup-cost'] = scene_lower_bound_and_setup_cost().write(OUT, 'lower-bound-and-setup-cost')
print(json.dumps(dims))
