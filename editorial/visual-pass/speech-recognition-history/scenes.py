import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

frames = ['a', 'a', '-', 'a', 'b', 'b']
n_frames = len(frames)

OUT = R / 'public' / 'anim' / 'speech-recognition-history'
dims = {}


def scene_ctc_path_collapse():
    sc = Scene(bi('Collapsing frame guesses into letters',
                  '把逐帧预测折叠成字母序列'), h=252)

    tw, th = 38, 34
    xs = [36 + i * 56 for i in range(n_frames)]
    y_top, y_mid = 44, 122

    sc.text('hdr-top', 200, 28,
            bi(f'{n_frames} guesses, one per sound slice (- = blank)', f'{n_frames} 段声音，各猜一个符号（- 为空白）'),
            size=13, fill=GREY, weight=700, o=0)

    for i, (x, sym) in enumerate(zip(xs, frames)):
        col = GREY if sym == '-' else BLUE
        sc.rect(f'ft-{i}', x, y_top, tw, th, fill='#17243d', stroke=col, sw=1.6, rx=5, o=0)
        sc.text(f'fl-{i}', x + tw / 2, y_top + th / 2 + 5, sym, size=15, fill=WHITE, weight=700, o=0)
        sc.rect(f'mt-{i}', x, y_top, tw, th, fill='#17243d', stroke=col, sw=1.6, rx=5, o=0)
        sc.text(f'ml-{i}', x + tw / 2, y_top + th / 2 + 5, sym, size=15, fill=WHITE, weight=700, o=0)

    sc.text('hdr-mid', 200, 108,
            bi('1. Merge repeats → a, -, a, b', '1. 先合并相邻重复 → a, -, a, b'),
            size=13, fill=YELLOW, weight=700, o=0)

    sc.rect('wrong-box', 20, 186, 360, 42, fill='#172136', stroke=RED, sw=1.5, rx=7, o=0)
    sc.text('wrong-txt', 200, 212,
            bi('Drop - first: a a a b b → a b ✗', '若先删 -：a a a b b → a b ✗'),
            size=13, fill=RED, weight=700, o=0)

    # Step 1: Show 6 raw frame predictions
    s1 = {'hdr-top': {'o': 1}}
    for i in range(n_frames):
        s1[f'ft-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'fl-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('A speech program guesses one symbol per short slice of sound. In this hand-worked example: a, a, -, a, b, b. The dash is a blank.',
                 '语音程序对每一小段声音猜一个符号。在这个手算的例子里是：a, a, -, a, b, b。短横线是空白符号。'), s1)

    # Step 2: Clone down and merge adjacent duplicates (1->0, 5->4)
    x_m4 = [64, 64, 140, 216, 292, 292]
    s2 = {'hdr-mid': {'o': 1, 'fill': YELLOW}}
    for i, sym in enumerate(frames):
        s2[f'ft-{i}'] = {'stroke': GREY if sym == '-' else BLUE}
        s2[f'fl-{i}'] = {'fill': GREY if sym == '-' else WHITE}
        keep = i not in (1, 5)
        col = YELLOW if i in (0, 4) else (GREY if sym == '-' else BLUE)
        s2[f'mt-{i}'] = {'o': 1 if keep else 0, 'x': x_m4[i], 'y': y_mid, 'stroke': col}
        s2[f'ml-{i}'] = {'o': 1 if keep else 0, 'x': x_m4[i] + tw / 2, 'y': y_mid + th / 2 + 5,
                         'fill': YELLOW if i in (0, 4) else WHITE}
    sc.change(bi('Step 1: merge repeats that sit side by side. a, a becomes one a, and b, b becomes one b. That leaves a, -, a, b.',
                 '第一步：合并紧挨着的重复。a, a 变成一个 a，b, b 变成一个 b，剩下 a, -, a, b。'), s2)

    # Step 3: Drop blank (index 2) and slide kept letters (0, 3, 4) into aab
    x_fin = {0: 125, 3: 181, 4: 237}
    s3 = {
        'hdr-mid': {'text': bi('2. Drop blank → a a b ✓', '2. 再删空白 → a a b ✓'), 'fill': YELLOW},
        'mt-2': {'o': 0},
        'ml-2': {'o': 0},
    }
    for i, xf in x_fin.items():
        s3[f'mt-{i}'] = {'x': xf, 'stroke': YELLOW}
        s3[f'ml-{i}'] = {'x': xf + tw / 2, 'fill': YELLOW}
    sc.change(bi("Step 2: delete the blank. What is left is a a b. The blank is what kept the two a's apart.",
                 '第二步：删掉空白，剩下 a a b。正是空白把两个 a 隔开了。'), s3)

    # Step 4: Contrast wrong order (dropping blank first merges all a's into ab)
    s4 = {
        'hdr-mid': {'fill': TEAL},
        'wrong-box': {'o': 1, 'stroke': YELLOW},
        'wrong-txt': {'o': 1, 'fill': YELLOW},
    }
    for i in x_fin:
        s4[f'mt-{i}'] = {'stroke': TEAL}
        s4[f'ml-{i}'] = {'fill': TEAL}
    sc.change(bi("Delete the blank first, and the three a's run together and shrink to one a. The result, ab, is wrong.",
                 '如果先删空白，三个 a 就连在一起缩成一个 a，结果是 ab，这是错的。'), s4)

    # Step 5: Takeaway
    sc.change(bi('In this small example, merging first and deleting blanks second gives aab, without marking where each letter starts.',
                 '在这个小例子里，先合并、后删空白，得到 aab，而且不用事先标出每个字母从哪里开始。'), {
        'wrong-box': {'stroke': RED},
        'wrong-txt': {'fill': RED},
    })

    return sc


dims['ctc-path-collapse'] = scene_ctc_path_collapse().write(OUT, 'ctc-path-collapse')
print(json.dumps(dims))
