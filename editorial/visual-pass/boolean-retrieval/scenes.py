import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('boolean-retrieval')
index = ns['build']()
intersect = ns['intersect']

list_a = sorted(index['bicycle'])   # [0, 1, 2, 5, 7]
list_b = sorted(index['cable'])     # [0, 3, 5, 7]
out_ids, total_cmp = intersect(list_a, list_b)
assert list_a == [0, 1, 2, 5, 7] and list_b == [0, 3, 5, 7]
assert out_ids == [0, 5, 7] and total_cmp == 6

OUT = R / 'public' / 'anim' / 'boolean-retrieval'
dims = {}


def scene_two_pointer_merge():
    sc = Scene(bi('Walking two sorted lists with two pointers',
                  '两个指针走完两张有序编号表'), h=278)

    # Row A: bicycle [0, 1, 2, 5, 7]
    # Row B: cable   [0, 3, 5, 7]
    x0 = 112
    bw, bh, gap = 42, 32, 10
    ya, yb = 52, 126

    sc.text('lbl-a', 100, ya + 21, bi('bicycle', '词 bicycle'), size=13, fill=BLUE, anchor='end', weight=700, o=0)
    sc.text('lbl-b', 100, yb + 21, bi('cable', '词 cable'), size=13, fill=PURPLE, anchor='end', weight=700, o=0)

    def bx(i):
        return x0 + i * (bw + gap)

    for i, v in enumerate(list_a):
        sc.rect(f'a-{i}', bx(i), ya, bw, bh, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
        sc.text(f'ta-{i}', bx(i) + bw / 2, ya + 21, str(v), size=14, fill=WHITE, weight=700, o=0)

    for j, v in enumerate(list_b):
        sc.rect(f'b-{j}', bx(j), yb, bw, bh, fill='#172136', stroke=PURPLE, sw=1.6, rx=6, o=0)
        sc.text(f'tb-{j}', bx(j) + bw / 2, yb + 21, str(v), size=14, fill=WHITE, weight=700, o=0)

    # Moving pointers (small yellow triangles / indicators above A and below B)
    sc.text('ptr-a', bx(0) + bw / 2, ya - 10, '▼', size=14, fill=YELLOW, weight=700, o=0)
    sc.text('ptr-b', bx(0) + bw / 2, yb + bh + 18, '▲', size=14, fill=YELLOW, weight=700, o=0)

    # Comparison counter badge (top right, clear of boxes)
    sc.rect('cmp-box', 250, 198, 134, 34, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('cmp-txt', 317, 220, bi('checks: 1', '比较：1 次'), size=13, fill=WHITE, weight=700, o=0)

    # Output row (bottom left)
    sc.text('lbl-out', 100, 220, bi('matches', '交集结果'), size=13, fill=TEAL, anchor='end', weight=700, o=0)
    for k, v in enumerate(out_ids):
        sc.rect(f'o-{k}', x0 + k * 42, 198, 34, 34, fill='#14332d', stroke=TEAL, sw=1.6, rx=6, o=0)
        sc.text(f'to-{k}', x0 + k * 42 + 17, 220, str(v), size=14, fill=TEAL, weight=700, o=0)

    # Step 1: Compare 0 and 0 -> match!
    s1 = {'lbl-a': {'o': 1}, 'lbl-b': {'o': 1}, 'lbl-out': {'o': 1},
          'ptr-a': {'o': 1}, 'ptr-b': {'o': 1}, 'cmp-box': {'o': 1}, 'cmp-txt': {'o': 1}}
    for i in range(len(list_a)):
        s1[f'a-{i}'] = {'o': 1}; s1[f'ta-{i}'] = {'o': 1}
    for j in range(len(list_b)):
        s1[f'b-{j}'] = {'o': 1}; s1[f'tb-{j}'] = {'o': 1}
    s1['a-0'] = {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'}
    s1['b-0'] = {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'}
    s1['o-0'] = {'o': 1, 'stroke': YELLOW}
    s1['to-0'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Made-up example: each list holds the documents with a word. Both pointers start on 0, a match, so keep it.',
                 '虚构例子：每张表列出含某个词的文档编号。两个指针从表头开始，都是 0，记下它。'), s1)

    # Step 2: Advance both -> compare 1 vs 3 -> 1 < 3, skip 1
    sc.change(bi('Advance both pointers to 1 and 3. Since 1 is smaller, skip 1 and move the top pointer.',
                 '两指针同时右移到 1 和 3。因为 1 更小，跳过 1 并移动上方指针。'), {
        'a-0': {'stroke': TEAL, 'fill': '#14332d'},
        'b-0': {'stroke': TEAL, 'fill': '#14332d'},
        'o-0': {'stroke': TEAL}, 'to-0': {'fill': TEAL},
        'ptr-a': {'x': bx(1) + bw / 2},
        'ptr-b': {'x': bx(1) + bw / 2},
        'a-1': {'stroke': YELLOW, 'fill': '#2b2818'},
        'b-1': {'stroke': YELLOW, 'fill': '#2b2818'},
        'cmp-txt': {'text': bi('checks: 2', '比较：2 次')},
    })

    # Step 3: Compare 2 vs 3 -> 2 < 3, skip 2
    sc.change(bi('Compare 2 against 3. Again the top ID is smaller, so skip 2 and advance the top pointer.',
                 '接着比较 2 和 3。上方编号仍更小，跳过 2，继续右移上方指针。'), {
        'a-1': {'stroke': DIM, 'fill': '#121928'}, 'ta-1': {'fill': GREY},
        'ptr-a': {'x': bx(2) + bw / 2},
        'a-2': {'stroke': YELLOW, 'fill': '#2b2818'},
        'cmp-txt': {'text': bi('checks: 3', '比较：3 次')},
    })

    # Step 4: Compare 5 vs 3 -> 3 < 5, skip 3
    sc.change(bi('Now 5 meets 3. The bottom ID is smaller, so skip 3 and advance the bottom pointer.',
                 '现在比较 5 和 3。下方编号更小，跳过 3 并右移下方指针。'), {
        'a-2': {'stroke': DIM, 'fill': '#121928'}, 'ta-2': {'fill': GREY},
        'ptr-a': {'x': bx(3) + bw / 2},
        'a-3': {'stroke': YELLOW, 'fill': '#2b2818'},
        'cmp-txt': {'text': bi('checks: 4', '比较：4 次')},
    })

    # Step 5: Match 5=5, then 7=7 -> total 6 checks
    sc.change(bi(f'Both 5 and 7 match in turn, finishing the merge in {total_cmp} checks total.',
                 f'接着 5 和 7 依次匹配，总共比较 {total_cmp} 次完成归并。'), {
        'b-1': {'stroke': DIM, 'fill': '#121928'}, 'tb-1': {'fill': GREY},
        'ptr-a': {'x': bx(4) + bw / 2},
        'ptr-b': {'x': bx(3) + bw / 2},
        'a-3': {'stroke': TEAL, 'fill': '#14332d'},
        'b-2': {'stroke': TEAL, 'fill': '#14332d'},
        'a-4': {'stroke': YELLOW, 'fill': '#2b2818'},
        'b-3': {'stroke': YELLOW, 'fill': '#2b2818'},
        'o-1': {'o': 1, 'stroke': YELLOW}, 'to-1': {'o': 1, 'fill': YELLOW},
        'o-2': {'o': 1, 'stroke': YELLOW}, 'to-2': {'o': 1, 'fill': YELLOW},
        'cmp-txt': {'text': bi(f'checks: {total_cmp}', f'比较：{total_cmp} 次'), 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi(f'Because both lists are sorted, the pointers never go back: all {len(out_ids)} shared documents in {total_cmp} checks.',
                 f'两张表都排好了序，指针不用回头，比较 {total_cmp} 次就找出全部 {len(out_ids)} 篇共同文档。'), {
        'a-4': {'stroke': TEAL, 'fill': '#14332d'},
        'b-3': {'stroke': TEAL, 'fill': '#14332d'},
        'o-1': {'stroke': TEAL}, 'to-1': {'fill': TEAL},
        'o-2': {'stroke': TEAL}, 'to-2': {'fill': TEAL},
        'cmp-txt': {'fill': TEAL}, 'cmp-box': {'stroke': TEAL},
        'ptr-a': {'o': 0}, 'ptr-b': {'o': 0},
    })

    return sc


dims['two-pointer-merge'] = scene_two_pointer_merge().write(OUT, 'two-pointer-merge')
print(json.dumps(dims))
