import json, sys
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('coding-agents')
REPO = ns['REPO']
CANDIDATES = ns['CANDIDATES']
apply_search_replace = ns['apply_search_replace']
load = ns['load']
REGRESSION = ns['REGRESSION']
REPRODUCTION = ns['REPRODUCTION']
HIDDEN = ns['HIDDEN']
run = ns['run']
normalize = ns['normalize']

target = 'shop/pricing.py'
rows = {}
for cid, (search, replace) in CANDIDATES.items():
    new_src = apply_search_replace(REPO[target], search, replace)
    if new_src is None:
        rows[cid] = dict(stage='missing')
    elif new_src.count('(') != new_src.count(')'):
        rows[cid] = dict(stage='syntax')
    else:
        ns_c = load({**REPO, target: new_src})
        reg = run(REGRESSION, ns_c)
        hid = run(HIDDEN, ns_c)
        rows[cid] = dict(
            stage='ran',
            reg_fail=sum(not v for v in reg.values()),
            repro_ok=bool(REPRODUCTION(ns_c)),
            hid_pass=sum(hid.values()),
            hid_tot=len(HIDDEN),
            norm=normalize(new_src),
        )

ran = [c for c in rows if rows[c]['stage'] == 'ran']
fewest = min(rows[c]['reg_fail'] for c in ran)
plausible = [c for c in ran if rows[c]['reg_fail'] == fewest and rows[c]['repro_ok']]
counts = Counter(rows[c]['norm'] for c in plausible)
top_norm, top_votes = counts.most_common(1)[0]
vote_group = [c for c in plausible if rows[c]['norm'] == top_norm]
chosen = vote_group[0]
first_p = plausible[0]

n_cand = len(CANDIDATES)                        # 9
n_drop = n_cand - len(plausible)                # 3
n_plaus = len(plausible)                        # 6
hid_first = rows[first_p]['hid_pass']           # 3
hid_tot = rows[chosen]['hid_tot']               # 4
hid_chosen = rows[chosen]['hid_pass']           # 4

OUT = R / 'public' / 'anim' / 'coding-agents'
dims = {}


def scene_patch_filtering_and_voting():
    sc = Scene(bi('Filtering nine candidate patches down to one',
                  '九个候选补丁：过滤与归一化投票'), h=252)

    # Left 3x3 grid of 9 candidate patch badges (x=18..194)
    cids = list(CANDIDATES.keys())
    gx0, gy0, bw, bh, dx, dy = 18, 44, 52, 42, 60, 56
    sc.text('gh', 104, 26, bi('9 sampled patches', '9 个采样补丁'),
            size=13, color=GREY, weight=600, o=0)

    for idx, cid in enumerate(cids):
        col, row = idx % 3, idx // 3
        bx = gx0 + col * dx
        by = gy0 + row * dy
        sc.rect(f'b-{cid}', bx, by, bw, bh, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
        sc.text(f't-{cid}', bx + bw / 2, by + 26, cid.upper(), size=13, color=WHITE, weight=700, o=0)

    # Right column: 3 pipeline stage outcome cards (x=212..384, w=172)
    rx, rw = 212, 172
    cards = [
        ('s1', 'st1', 44, bi(f'Checks keep {n_plaus} of {n_cand}', f'检查与测试留下 {n_plaus}/{n_cand}')),
        ('s2', 'st2', 100, bi(f'First pass (C1): {hid_first}/{hid_tot} ✗', f'首项 C1：隐藏测试 {hid_first}/{hid_tot} ✗')),
        ('s3', 'st3', 156, bi(f'Vote ({top_votes}x C2): {hid_chosen}/{hid_tot} ✓', f'投票（{top_votes}票 C2）：{hid_chosen}/{hid_tot} ✓')),
    ]
    for bid, tid, yy, label in cards:
        sc.rect(bid, rx, yy, rw, 42, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
        sc.text(tid, rx + rw / 2, yy + 26, label, size=13, color=WHITE, weight=600, o=0)

    # Step 1: 9 sampled Search/Replace patches for pricing.py
    step1 = {'gh': {'o': 1}}
    for cid in cids:
        step1[f'b-{cid}'] = {'o': 1, 'stroke': YELLOW}
        step1[f't-{cid}'] = {'o': 1, 'fill': WHITE}
    sc.change(bi(f'In a made-up three-file codebase, localization picks the pricing file and {n_cand} candidate patches are sampled.',
                 f'在含三个文件的虚构代码库中，定位到计价文件，并采样出 {n_cand} 个候选替换补丁。'), step1)

    # Step 2: Stale search block (c9), syntax check (c5) and regression tests (c7) drop 3 patches -> 6 remain
    dropped = [c for c in cids if c not in plausible]
    step2 = {'s1': {'o': 1, 'stroke': YELLOW}, 'st1': {'o': 1, 'fill': YELLOW}}
    for cid in cids:
        if cid in dropped:
            step2[f'b-{cid}'] = {'stroke': RED, 'o': 0.45}
            step2[f't-{cid}'] = {'fill': RED, 'o': 0.65}
        else:
            step2[f'b-{cid}'] = {'stroke': BLUE}
    sc.change(bi(f'Syntax checks, stale-snippet rejection and existing tests eliminate {n_drop} broken edits, leaving {n_plaus} plausible patches.',
                 f'片段匹配、语法检查与原有回归测试筛掉 {n_drop} 个错误修改，留下 {n_plaus} 个可行补丁。'), step2)

    # Step 3: Proxy trap — taking the first test-passing patch (C1) misses negative discounts on hidden tests (3/4)
    sc.change(bi(f'Every survivor passes the generated bug test, yet picking the first one misses negative inputs and passes only {hid_first} of {hid_tot} hidden tests.',
                 f'留下的补丁都通过了自动复现测试，但若直接选第一个，会漏掉负数边界，在 {hid_tot} 项隐藏测试中只过 {hid_first} 项。'), {
        's1': {'stroke': BLUE}, 'st1': {'fill': WHITE},
        'b-c1': {'stroke': YELLOW}, 't-c1': {'fill': YELLOW},
        's2': {'o': 1, 'stroke': YELLOW}, 'st2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Stripping comments/spacing groups C2, C3, C8 into a 3-vote winner -> passes all 4/4 hidden tests
    step4 = {
        'b-c1': {'stroke': PURPLE}, 't-c1': {'fill': PURPLE},
        's2': {'stroke': RED}, 'st2': {'fill': RED},
        's3': {'o': 1, 'stroke': YELLOW}, 'st3': {'o': 1, 'fill': YELLOW},
    }
    for cid in vote_group:
        step4[f'b-{cid}'] = {'stroke': YELLOW}
        step4[f't-{cid}'] = {'fill': YELLOW}
    sc.change(bi(f'Stripping formatting and comments merges three equivalent fixes into a {top_votes}-vote majority that passes all {hid_tot} hidden tests.',
                 f'去除空白与注释差异后，三个等价修复合并成 {top_votes} 票多数派，顺利通过全部 {hid_tot} 项隐藏测试。'), step4)

    # Step 5: Takeaway
    step5 = {'s3': {'stroke': TEAL}, 'st3': {'fill': TEAL}}
    for cid in vote_group:
        step5[f'b-{cid}'] = {'stroke': TEAL}
        step5[f't-{cid}'] = {'fill': TEAL}
    sc.change(bi('In this toy pipeline, generated tests only filter candidates; voting over normalized patches helps avoid one-off shortcuts.',
                 '在这个玩具流程里，自动测试只能做初筛；对规范化后的补丁投票，能减少特判捷径中选的风险。'), step5)

    return sc


dims['patch-filtering-and-voting'] = scene_patch_filtering_and_voting().write(OUT, 'patch-filtering-and-voting')
print(json.dumps(dims))
