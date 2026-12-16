import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('dataframes')
pd = ns['pd']
summarize_scans = ns['summarize_scans']
records = ns['records']

scans = pd.DataFrame({
    'scan_id': pd.array(['s1', 's2', 's3', 's4', 's5', 's6', 's7'], dtype='string'),
    'station': pd.array(['n', 'n', 's', 's', 'e', 'gone', None], dtype='string'),
    'pages': pd.array([10, None, 0, 6, None, 8, 4], dtype='Int64'),
})
stations = pd.DataFrame({
    'station': pd.array(['n', 's', 'e'], dtype='string'),
    'zone': pd.array(['A', 'B', 'C'], dtype='string'),
})
res = summarize_scans(scans, stations)
acc = res['accepted']
rej = res['rejected']
summ = records(res['summary'])

n_in = len(scans)
n_na = int(scans['pages'].isna().sum())
n_acc = len(acc)
n_rej = len(rej)

za, ja, ma, ta, mua = summ[0]
zb, jb, mb, tb, mub = summ[1]
zc, jc, mc, tc, muc = summ[2]
p_b0 = int(scans['pages'][2])
p_b1 = int(scans['pages'][3])

OUT = R / 'public' / 'anim' / 'dataframes'
dims = {}


def scene_validated_join_missing_pages():
    sc = Scene(bi('Track every row; keep missing distinct from 0',
                  '核对每行去向，把缺失值与零区分开'), h=292)

    # Background containers first (so no text or token is drawn under a rect)
    sc.rect('in-box', 22, 38, 48, 184, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)

    bkt_ys = {'A': 38, 'B': 86, 'C': 134, 'R': 182}
    for k, by in bkt_ys.items():
        sc.rect(f'bkt-{k}', 100, by, 284, 38, fill='#172136', stroke=DIM, sw=1.3, rx=7, o=0)

    # Mean bars inside Zone A, B, and dashed unknown slot in Zone C
    bar_max_w = 58.0
    w_a = bar_max_w * (float(mua) / float(mua))
    w_b = bar_max_w * (float(mub) / float(mua))
    sc.rect('bar-A', 162, bkt_ys['A'] + 13, 0.1, 12, fill=TEAL, rx=3, o=0)
    sc.rect('bar-B', 162, bkt_ys['B'] + 13, 0.1, 12, fill=TEAL, rx=3, o=0)
    sc.rect('bar-C', 162, bkt_ys['C'] + 13, bar_max_w, 12,
            fill='none', stroke=PURPLE, sw=1.4, dash='3 3', rx=3, o=0)

    # Takeaway bar background
    sc.rect('bar', 18, 238, 366, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)

    # Routing arrows from input column to buckets
    for k, by in bkt_ys.items():
        sc.arrow(f'arr-{k}', 74, 130, 96, by + 19, color=GREY, width=1.5, o=0)

    # 7 scan tokens: solid circles for known Int64 pages, hollow dashed rings for missing pages
    # Destinations: A gets s1, s2; B gets s3, s4; C gets s5; R gets s6, s7
    dest_slots = [
        ('A', 0), ('A', 1),
        ('B', 0), ('B', 1),
        ('C', 0),
        ('R', 0), ('R', 1),
    ]
    is_missing_page = [bool(pd.isna(v)) for v in scans['pages']]
    for i in range(n_in):
        cy0 = 53 + i * 24
        if is_missing_page[i]:
            sc.circle(f'tok-{i}', 46, cy0, 6.2,
                      fill='none', stroke=BLUE, sw=2.0, dash='3 2', o=0)
        else:
            sc.circle(f'tok-{i}', 46, cy0, 6.2, fill=BLUE, o=0)

    # Labels (6 short labels total on stage)
    sc.text('h-in', 46, 27,
            bi(f'{n_in} scans', f'{n_in} 条扫描'),
            size=13, color=BLUE, weight=700, o=0)

    sc.text('lbl-A', 228, bkt_ys['A'] + 19 + 5,
            bi(f'Zone A: {ma}/{ja}, mean {mua:.0f}',
               f'区域 A: 已测 {ma}/{ja}, 均值 {mua:.0f}'),
            size=13, anchor='start', color=TEAL, weight=700, o=0)
    sc.text('lbl-B', 228, bkt_ys['B'] + 19 + 5,
            bi(f'Zone B: {mb}/{jb}, mean {mub:.0f}',
               f'区域 B: 已测 {mb}/{jb}, 均值 {mub:.0f}'),
            size=13, anchor='start', color=TEAL, weight=700, o=0)
    sc.text('lbl-C', 228, bkt_ys['C'] + 19 + 5,
            bi(f'Zone C: {mc}/{jc}, unknown',
               f'区域 C: 已测 {mc}/{jc}, 缺失'),
            size=13, anchor='start', color=PURPLE, weight=700, o=0)
    sc.text('lbl-R', 162, bkt_ys['R'] + 19 + 5,
            bi(f'✗ rejected: {n_rej} of {n_in}', f'✗ 拒绝表: {n_rej}/{n_in} 条'),
            size=13, anchor='start', color=RED, weight=700, o=0)

    sc.text('bt', 201, 238 + 18 + 5,
            bi('Account for every row; unknown is not 0',
               '每行都要查明去向；未知页数不能当成 0'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 7 input scans (5 measured, 2 unknown)
    st1 = {'in-box': {'o': 1}, 'h-in': {'o': 1, 'fill': YELLOW}}
    for i in range(n_in):
        key = 'stroke' if is_missing_page[i] else 'fill'
        st1[f'tok-{i}'] = {'o': 1, key: YELLOW}
    sc.change(bi(f'Start with {n_in} scan jobs: {n_in - n_na} solid dots have known page counts (including a real {p_b0}), and {n_na} dashed rings are unknown.',
                 f'先看 {n_in} 条扫描记录：{n_in - n_na} 个实心点有实测页数（含真实的 {p_b0} 页），{n_na} 个虚线圆环页数未知。'), st1)

    # Step 2: Join partitions all 7 rows into Zones A, B, C (5) and Rejected (2)
    st2 = {'h-in': {'fill': BLUE}, 'lbl-R': {'o': 1, 'fill': YELLOW}}
    for k in bkt_ys:
        st2[f'bkt-{k}'] = {'o': 1, 'stroke': YELLOW if k == 'R' else DIM}
        st2[f'arr-{k}'] = {'o': 1, 'stroke': YELLOW if k == 'R' else GREY}
    for i, (bk, slot) in enumerate(dest_slots):
        tx = 122 + slot * 22
        ty = bkt_ys[bk] + 19
        col = YELLOW if bk == 'R' else BLUE
        key = 'stroke' if is_missing_page[i] else 'fill'
        st2[f'tok-{i}'] = {'cx': tx, 'cy': ty, key: col}
    sc.change(bi(f'Match each scan to its station zone: {n_acc} jobs land in Zones A to C, while {n_rej} without a valid station go to a separate rejected list.',
                 f'按站点把记录匹配到区域：{n_acc} 条进入区域 A 至 C，{n_rej} 条站点未知或缺失的单独放进拒绝表。'), st2)

    # Step 3: Zone A ([10, unknown] -> 1/2, mean 10) vs Zone B ([0, 6] -> 2/2, mean 3)
    st3 = {
        'bkt-R': {'stroke': DIM}, 'arr-R': {'stroke': GREY}, 'lbl-R': {'fill': RED},
        'tok-5': {'fill': RED}, 'tok-6': {'fill': RED},
        'bkt-A': {'stroke': YELLOW}, 'bkt-B': {'stroke': YELLOW},
        'bar-A': {'o': 1, 'width': w_a, 'fill': YELLOW},
        'bar-B': {'o': 1, 'width': w_b, 'fill': YELLOW},
        'lbl-A': {'o': 1, 'fill': YELLOW},
        'lbl-B': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Zone A ignores its unknown job so its known average stays {mua:.0f}; Zone B counts its real {p_b0} alongside {p_b1}, giving average {mub:.0f}.',
                 f'区域 A 不把未知当零，已测均值仍为 {mua:.0f}；区域 B 把真实的 {p_b0} 与 {p_b1} 一起算，均值为 {mub:.0f}。'), st3)

    # Step 4: Zone C ([unknown] -> 0/1 measured, stays unknown instead of 0)
    st4 = {
        'bkt-A': {'stroke': DIM}, 'bkt-B': {'stroke': DIM},
        'bar-A': {'fill': TEAL}, 'bar-B': {'fill': TEAL},
        'lbl-A': {'fill': TEAL}, 'lbl-B': {'fill': TEAL},
        'bkt-C': {'stroke': YELLOW},
        'tok-4': {'stroke': YELLOW},
        'bar-C': {'o': 1, 'stroke': YELLOW},
        'lbl-C': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Zone C has {jc} job and {mc} known page counts, so its total and average stay marked unknown rather than pretending the answer is 0.',
                 f'区域 C 有 {jc} 条记录、{mc} 条实测页数，因此总计和均值都保持缺失，不会凭空编出一个 0。'), st4)

    # Step 5: Takeaway
    st5 = {
        'bkt-C': {'stroke': DIM},
        'tok-4': {'stroke': PURPLE},
        'bar-C': {'stroke': PURPLE},
        'lbl-C': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    }
    sc.change(bi('Check that no row disappears in a join, show how many rows were actually measured, and never confuse missing data with zero.',
                 '合并表格时别让记录悄悄消失，汇总时写清实测条数，也别把缺失值当成零。'), st5)

    return sc


dims['validated-join-missing-pages'] = scene_validated_join_missing_pages().write(OUT, 'validated-join-missing-pages')
print(json.dumps(dims))
