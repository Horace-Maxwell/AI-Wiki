import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

src = [2, 8, 4]
w1 = [0.1, 0.7, 0.2]
w2 = [0.6, 0.1, 0.3]
c1 = [round(s * w, 2) for s, w in zip(src, w1)]
c2 = [round(s * w, 2) for s, w in zip(src, w2)]
ctx1 = round(sum(c1), 2)
ctx2 = round(sum(c2), 2)

OUT = R / 'public' / 'anim' / 'neural-translation-history'
dims = {}


def scene_attention_context_remix():
    sc = Scene(bi('How attention remixes the same source',
                  '注意力如何重新组合同一源句'), h=256)

    yb = 210
    scale = 17.0
    cxs = [56, 120, 184]
    bw = 34

    sc.text('hdr-l', 120, 32, bi('Source numbers × weights', '源句数值 × 权重'),
            size=13, fill=GREY, weight=700, o=0)
    sc.text('hdr-r', 313, 32, bi('Mixed total', '加权总和'),
            size=13, fill=GREY, weight=700, o=0)
    sc.line('base', 24, yb, 376, yb, stroke=GREY, width=1.4, o=0)

    for i, (cx, s) in enumerate(zip(cxs, src)):
        sh = s * scale
        sc.rect(f'sbar-{i}', cx - bw / 2, yb - sh, bw, sh,
                fill='#16233a', stroke=BLUE, sw=1.6, rx=3, o=0)
        sc.rect(f'cbar-{i}', cx - bw / 2, yb, bw, 0,
                fill=TEAL, rx=3, o=0)
        sc.text(f'slbl-{i}', cx, yb - sh - 10, f'{s}',
                size=13, fill=WHITE, weight=700, o=0)

    sc.rect('ctx1-bar', 262, yb, 38, 0, fill=BLUE, rx=3, o=0)
    sc.text('ctx1-val', 281, yb - ctx1 * scale - 10, f'{ctx1}',
            size=13, fill=BLUE, weight=700, o=0)
    sc.text('ctx1-lbl', 281, yb + 22, bi('Word 1', '第1个词'),
            size=13, fill=GREY, o=0)

    sc.rect('ctx2-bar', 326, yb, 38, 0, fill=TEAL, rx=3, o=0)
    sc.text('ctx2-val', 345, yb - ctx2 * scale - 10, f'{ctx2}',
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('ctx2-lbl', 345, yb + 22, bi('Word 2', '第2个词'),
            size=13, fill=GREY, o=0)

    # Step 1: Fixed source positions 2, 8, 4
    s1 = {'hdr-l': {'o': 1}, 'base': {'o': 1}}
    for i in range(3):
        s1[f'sbar-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'slbl-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('In this small example, three places in the source sentence each hold one number: 2, 8 and 4. They never change.',
                 '在这个小例子里，源句的三个位置各有一个数：2、8 和 4。它们始终不变。'), s1)

    # Step 2: Apply weights 0.1, 0.7, 0.2 -> contributions 0.2, 5.6, 0.8
    s2 = {}
    for i in range(3):
        ch = c1[i] * scale
        s2[f'sbar-{i}'] = {'stroke': BLUE}
        s2[f'cbar-{i}'] = {'o': 1, 'y': yb - ch, 'height': ch, 'fill': YELLOW}
        s2[f'slbl-{i}'] = {'text': f'{src[i]}×{w1[i]}', 'fill': YELLOW}
    sc.change(bi('For the first translated word, each number gets a weight, showing how much to rely on it. The middle number, 8, gets most.',
                 '写译文第一个词时，每个数都有一个权重，表示多依赖它。中间的 8 权重最大。'), s2)

    # Step 3: Sum to context 6.6
    h1 = ctx1 * scale
    s3 = {
        'hdr-r': {'o': 1},
        'ctx1-bar': {'o': 1, 'y': yb - h1, 'height': h1, 'fill': YELLOW},
        'ctx1-val': {'o': 1, 'fill': YELLOW},
        'ctx1-lbl': {'o': 1},
    }
    for i in range(3):
        s3[f'cbar-{i}'] = {'fill': TEAL}
        s3[f'slbl-{i}'] = {'fill': WHITE}
    sc.change(bi('Multiply each number by its weight and add them up: 0.2 + 5.6 + 0.8 = 6.6. That total is used for this word.',
                 '每个数乘以自己的权重再相加：0.2 + 5.6 + 0.8 = 6.6。这个总和用来生成这个词。'), s3)

    # Step 4: Next output step shifts weights to 0.6, 0.1, 0.3 -> context 3.2
    h2 = ctx2 * scale
    s4 = {
        'ctx1-bar': {'fill': BLUE},
        'ctx1-val': {'fill': BLUE},
        'ctx2-bar': {'o': 1, 'y': yb - h2, 'height': h2, 'fill': YELLOW},
        'ctx2-val': {'o': 1, 'fill': YELLOW},
        'ctx2-lbl': {'o': 1},
    }
    for i in range(3):
        ch = c2[i] * scale
        s4[f'cbar-{i}'] = {'y': yb - ch, 'height': ch, 'fill': YELLOW}
        s4[f'slbl-{i}'] = {'text': f'{src[i]}×{w2[i]}', 'fill': YELLOW}
    sc.change(bi('For the next word the weights change to 0.6, 0.1 and 0.3. The same three numbers now add up to 3.2.',
                 '写下一个词时，权重换成 0.6、0.1 和 0.3。同样三个数，这次加起来是 3.2。'), s4)

    # Step 5: Takeaway
    s5 = {'ctx2-bar': {'fill': TEAL}, 'ctx2-val': {'fill': TEAL}}
    for i in range(3):
        s5[f'cbar-{i}'] = {'fill': TEAL}
        s5[f'slbl-{i}'] = {'fill': WHITE}
    sc.change(bi('In this small example, the source stays the same, but each new word uses a different mix of it.',
                 '在这个小例子里，源句不变，但每个新词用的是它的不同组合。'), s5)

    return sc


dims['attention-context-remix'] = scene_attention_context_remix().write(OUT, 'attention-context-remix')
print(json.dumps(dims))
