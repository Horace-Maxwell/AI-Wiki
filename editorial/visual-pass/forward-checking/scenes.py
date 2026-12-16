import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('forward-checking')
DOMAINS = ns['DOMAINS']
found = ns['found']

events = found['events']
sol = found['solutions'][0]
assert sol == {'A': 1, 'B': 0, 'C': 1}

# Extract exact trace values from article code execution
try_a0 = next(e[3] for e in events if e[0] == 'assign' and e[2] == 'A')
prune_b0 = next(e[3] for e in events if e[0] == 'prune' and e[2] == 'B')
try_b1 = next(e[3] for e in events if e[0] == 'assign' and e[2] == 'B')
prune_c1 = next(e[3] for e in events if e[0] == 'prune' and e[2] == 'C')
c_only = DOMAINS['C'][0]
assert (try_a0, prune_b0, try_b1, prune_c1, c_only) == (0, 0, 1, 1, 1)

OUT = R / 'public' / 'anim' / 'forward-checking'


def scene_forward_check_and_trail():
    sc = Scene(bi('Pruning neighbors and undoing the trail',
                  '过滤邻居并用记录栈恢复删值'), h=268)

    cx = {'A': 52, 'B': 138, 'C': 224}
    ry = {0: 70, 1: 120}

    # Chain links between headers
    sc.line('chn-ab', cx['A'] + 16, 21, cx['B'] - 16, 21, stroke=GREY, width=1.8, o=0)
    sc.line('chn-bc', cx['B'] + 16, 21, cx['C'] - 16, 21, stroke=GREY, width=1.8, o=0)

    # Forward-check arrows in open lane y = 48
    sc.arrow('fc-ab', cx['A'] + 14, 48, cx['B'] - 14, 48, stroke=YELLOW, width=2.2, o=0)
    sc.arrow('fc-bc', cx['B'] + 14, 48, cx['C'] - 14, 48, stroke=YELLOW, width=2.2, o=0)

    # Domain chip boxes (drawn before all text)
    for var in ('A', 'B', 'C'):
        for val in DOMAINS[var]:
            sc.rect(f'box-{var}-{val}', cx[var] - 24, ry[val], 48, 34,
                    fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)

    # Undo trail stack on the right
    sc.rect('tr-frame', 270, 54, 110, 114, fill='#141d30', stroke=DIM, sw=1.5, rx=8, o=0)
    sc.rect('tr-2', 280, 68, 90, 34, fill='#2a1a22', stroke=RED, sw=1.6, rx=6, o=0)
    sc.rect('tr-1', 280, 118, 90, 34, fill='#2a1a22', stroke=RED, sw=1.6, rx=6, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 214, 360, 34, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)

    # Headers and chip labels
    for var in ('A', 'B', 'C'):
        sc.text(f'hdr-{var}', cx[var], 26, var, size=15, fill=WHITE, weight=700, o=0)
        for val in DOMAINS[var]:
            sc.text(f'txt-{var}-{val}', cx[var], ry[val] + 22, f'{val}',
                    size=14, fill=WHITE, weight=700, o=0)

    sc.text('wipe', cx['C'], 184, bi('C empty ✗', 'C 为空 ✗'),
            size=13, fill=RED, weight=700, o=0)

    sc.text('tr-hdr', 325, 38, bi('Undo trail', '恢复记录栈'),
            size=13, fill=GREY, weight=700, o=0)
    sc.text('tr-2-txt', 325, 90, f'C: {prune_c1}', size=13, fill=WHITE, weight=700, o=0)
    sc.text('tr-1-txt', 325, 140, f'B: {prune_b0}', size=13, fill=WHITE, weight=700, o=0)

    sc.text('bar-txt', 200, 236,
            bi(f'Solution: A={sol["A"]}, B={sol["B"]}, C={sol["C"]} ✓',
               f'可行信道解：A={sol["A"]}，B={sol["B"]}，C={sol["C"]} ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Chain A-B-C, try A = 0
    s1 = {'chn-ab': {'o': 1}, 'chn-bc': {'o': 1}, 'tr-frame': {'o': 1}, 'tr-hdr': {'o': 1}}
    for var in ('A', 'B', 'C'):
        s1[f'hdr-{var}'] = {'o': 1}
        for val in DOMAINS[var]:
            s1[f'box-{var}-{val}'] = {'o': 1}
            s1[f'txt-{var}-{val}'] = {'o': 1}
    s1[f'box-A-{try_a0}'] = {'o': 1, 'stroke': YELLOW, 'fill': '#28261a'}
    s1[f'txt-A-{try_a0}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Adjacent radios A, B, and C cannot share a channel. Try A on channel {try_a0}; C only has channel {c_only}.',
                 f'相邻发射器 A、B、C 不能同信道；C 只能用信道 {c_only}。先试 A 用信道 {try_a0}。'), s1)

    # Step 2: Filter neighbor B -> prune B=0 onto trail; C untouched
    sc.change(bi(f"Forward checking filters A's neighbor B: remove channel {prune_b0} and push it onto the undo trail.",
                 f'前向检查过滤 A 的邻居 B：删去信道 {prune_b0} 并压入恢复栈，非邻居 C 暂不检查。'), {
        f'box-A-{try_a0}': {'stroke': BLUE, 'fill': '#1b2944'},
        f'txt-A-{try_a0}': {'fill': WHITE},
        'fc-ab': {'o': 1},
        f'box-B-{prune_b0}': {'fill': '#2a1a22', 'stroke': YELLOW, 'dash': '4 3'},
        f'txt-B-{prune_b0}': {'text': f'{prune_b0} ✗', 'fill': YELLOW},
        'tr-1': {'o': 1, 'stroke': YELLOW},
        'tr-1-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Try B=1 -> filter neighbor C -> prune C=1 -> wipeout!
    sc.change(bi(f"Next try B on channel {try_b1}: filtering neighbor C removes its last channel {prune_c1}, wiping out C's domain.",
                 f'接着试 B 用信道 {try_b1}：过滤邻居 C 会删掉其唯一信道 {prune_c1}，C 的取值域变空。'), {
        'fc-ab': {'o': 0},
        f'box-B-{prune_b0}': {'stroke': RED, 'o': 0.45},
        f'txt-B-{prune_b0}': {'fill': RED, 'o': 0.45},
        'tr-1': {'stroke': RED}, 'tr-1-txt': {'fill': RED},
        f'box-B-{try_b1}': {'stroke': YELLOW, 'fill': '#28261a'},
        f'txt-B-{try_b1}': {'fill': YELLOW},
        'fc-bc': {'o': 1},
        f'box-C-{prune_c1}': {'fill': '#2a1a22', 'stroke': YELLOW, 'dash': '4 3'},
        f'txt-C-{prune_c1}': {'text': f'{prune_c1} ✗', 'fill': YELLOW},
        'wipe': {'o': 1},
        'tr-2': {'o': 1, 'stroke': YELLOW},
        'tr-2-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Pop undo trail in reverse (C:1, then B:0) before trying A=1
    sc.change(bi(f"Pop the undo trail in reverse—restoring C's {prune_c1} and B's {prune_b0}—so the failed branch leaves no damage.",
                 f'按后进先出弹出恢复栈，依次恢复 C 的 {prune_c1} 和 B 的 {prune_b0}，不污染下一条分支。'), {
        'fc-bc': {'o': 0}, 'wipe': {'o': 0},
        'tr-2': {'o': 0}, 'tr-2-txt': {'o': 0},
        'tr-1': {'o': 0}, 'tr-1-txt': {'o': 0},
        f'box-A-{try_a0}': {'fill': '#172136', 'stroke': DIM},
        f'txt-A-{try_a0}': {'fill': GREY},
        f'box-B-{try_b1}': {'fill': '#172136', 'stroke': BLUE},
        f'txt-B-{try_b1}': {'fill': WHITE},
        f'box-C-{prune_c1}': {'fill': '#172136', 'stroke': YELLOW, 'dash': '', 'o': 1},
        f'txt-C-{prune_c1}': {'text': f'{prune_c1}', 'fill': YELLOW, 'o': 1},
        f'box-B-{prune_b0}': {'fill': '#172136', 'stroke': YELLOW, 'dash': '', 'o': 1},
        f'txt-B-{prune_b0}': {'text': f'{prune_b0}', 'fill': YELLOW, 'o': 1},
    })

    # Step 5: Try A = 1 -> prunes B = 1 -> B = 0, C = 1 works!
    sc.change(bi(f"Now try A on channel {sol['A']}: filtering removes B's {sol['A']}, leaving B on {sol['B']} and C on {sol['C']} with no clash.",
                 f'改试 A 用信道 {sol["A"]}：过滤删去 B 的 {sol["A"]}，留下 B 用 {sol["B"]}、C 用 {sol["C"]}，无冲突。'), {
        f'box-C-{prune_c1}': {'stroke': TEAL}, f'txt-C-{prune_c1}': {'fill': TEAL},
        f'box-B-{prune_b0}': {'stroke': TEAL}, f'txt-B-{prune_b0}': {'fill': TEAL},
        f'box-A-{sol["A"]}': {'stroke': YELLOW, 'fill': '#28261a'},
        f'txt-A-{sol["A"]}': {'fill': YELLOW},
        'fc-ab': {'o': 1},
        f'box-B-{sol["A"]}': {'fill': '#2a1a22', 'stroke': YELLOW, 'dash': '4 3'},
        f'txt-B-{sol["A"]}': {'text': f'{sol["A"]} ✗', 'fill': YELLOW},
        'tr-1': {'o': 1, 'stroke': YELLOW},
        'tr-1-txt': {'o': 1, 'text': f'B: {sol["A"]}', 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi('Forward checking prunes direct neighbors early; restoring every trailed deletion keeps sibling branches clean.',
                 '前向检查提前过滤直接邻居；按记录栈完整恢复删值，才能保证兄弟分支不被破坏。'), {
        'fc-ab': {'o': 0},
        f'box-B-{sol["A"]}': {'stroke': RED, 'o': 0.45},
        f'txt-B-{sol["A"]}': {'fill': RED, 'o': 0.45},
        'tr-1': {'stroke': RED, 'o': 0.65}, 'tr-1-txt': {'fill': RED, 'o': 0.65},
        f'box-A-{sol["A"]}': {'fill': '#172136', 'stroke': TEAL},
        f'txt-A-{sol["A"]}': {'text': f'{sol["A"]} ✓', 'fill': TEAL},
        f'box-B-{sol["B"]}': {'stroke': TEAL},
        f'txt-B-{sol["B"]}': {'text': f'{sol["B"]} ✓', 'fill': TEAL},
        f'box-C-{sol["C"]}': {'stroke': TEAL},
        f'txt-C-{sol["C"]}': {'text': f'{sol["C"]} ✓', 'fill': TEAL},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims = {'forward-check-and-trail': scene_forward_check_and_trail().write(OUT, 'forward-check-and-trail')}
print(json.dumps(dims))
