import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'open-models-history'
dims = {}


def scene_release_artifact_audit():
    sc = Scene(bi('What three "available" releases let you do',
                  '三种“可用”发布实际允许做什么'), h=248)

    cols = [
        bi('call', '调用'),
        bi('run', '本地跑'),
        bi('retrain', '重训练'),
        bi('terms', '自由条款'),
    ]
    rows = [
        ('a', bi('A: API', 'A：仅接口')),
        ('b', bi('B: weights', 'B：含权重')),
        ('c', bi('C: recipe', 'C：含配方')),
    ]
    # Grid matrix: (symbol, final_color)
    grid = {
        ('a', 0): ('✓', TEAL), ('a', 1): ('✗', RED),  ('a', 2): ('✗', RED),  ('a', 3): ('✗', RED),
        ('b', 0): ('✓', TEAL), ('b', 1): ('✓', TEAL), ('b', 2): ('✗', RED),  ('b', 3): ('?', PURPLE),
        ('c', 0): ('✓', TEAL), ('c', 1): ('✓', TEAL), ('c', 2): ('✓', TEAL), ('c', 3): ('?', PURPLE),
    }

    x0, y0 = 112, 52
    cw, ch, gx, gy = 58, 40, 10, 14

    for j, clbl in enumerate(cols):
        sc.text(f'ch-{j}', x0 + j * (cw + gx) + cw / 2, y0 - 14, clbl,
                size=13, color=GREY, weight=700, o=0)

    for i, (rid, rlbl) in enumerate(rows):
        ry = y0 + i * (ch + gy)
        sc.text(f'rh-{rid}', x0 - 12, ry + ch / 2 + 5, rlbl,
                size=13, color=WHITE, anchor='end', weight=700, o=0)
        for j in range(4):
            sym, col = grid[(rid, j)]
            rx = x0 + j * (cw + gx)
            sc.rect(f'cell-{rid}-{j}', rx, ry, cw, ch,
                    fill='#172136', stroke=DIM, sw=1.6, rx=6, o=0)
            sc.text(f'sym-{rid}-{j}', rx + cw / 2, ry + ch / 2 + 5, sym,
                    size=16, color=col, weight=700, o=0)

    # Step 1: Release A (Hosted API) — can call outputs, cannot run locally or inspect training
    s1 = {f'ch-{j}': {'o': 1} for j in range(4)}
    s1['rh-a'] = {'o': 1, 'fill': YELLOW}
    for j in range(4):
        s1[f'cell-a-{j}'] = {'o': 1, 'stroke': YELLOW if j == 0 else DIM}
        s1[f'sym-a-{j}'] = {'o': 1, 'fill': YELLOW if j == 0 else RED}
    sc.change(bi('Invented release A is only a hosted service. You can ask it for answers, but it gives you nothing to run or retrain yourself.',
                 '虚构的发布 A 只是一个托管服务。你能向它要答案，但它没给你任何可以自己运行或重新训练的东西。'), s1)

    # Step 2: Release B (Weights + inference code) — adds local runs, still lacks training code & data info
    s2 = {'rh-a': {'fill': WHITE}, 'cell-a-0': {'stroke': TEAL}, 'sym-a-0': {'fill': TEAL},
          'rh-b': {'o': 1, 'fill': YELLOW}}
    for j in range(4):
        sym, col = grid[('b', j)]
        hi = j in (0, 1)
        s2[f'cell-b-{j}'] = {'o': 1, 'stroke': YELLOW if hi else DIM}
        s2[f'sym-b-{j}'] = {'o': 1, 'fill': YELLOW if hi else col}
    sc.change(bi('Release B shares the weights (the learned numbers) and code to run them, so you can test it. Training code and data details are missing.',
                 '发布 B 公开了权重（学到的数值）和运行它们的代码，你可以自己做实验。训练代码和数据说明仍然缺失。'), s2)

    # Step 3: Release C (Weights + training code + data info) — technical pieces for training study present
    s3 = {'rh-b': {'fill': WHITE},
          'cell-b-0': {'stroke': TEAL}, 'sym-b-0': {'fill': TEAL},
          'cell-b-1': {'stroke': TEAL}, 'sym-b-1': {'fill': TEAL},
          'rh-c': {'o': 1, 'fill': YELLOW}}
    for j in range(4):
        sym, col = grid[('c', j)]
        hi = j in (0, 1, 2)
        s3[f'cell-c-{j}'] = {'o': 1, 'stroke': YELLOW if hi else DIM}
        s3[f'sym-c-{j}'] = {'o': 1, 'fill': YELLOW if hi else col}
    sc.change(bi('Release C adds training code and detailed data information: material to study how it was trained, if you have the computing power.',
                 '发布 C 又补上训练代码和详细的数据说明：有了这些，只要算力够，就能研究它是怎么训练出来的。'), s3)

    # Step 4: Terms column (?) — downloadable files still need license verification
    s4 = {'rh-c': {'fill': WHITE}}
    for j in range(3):
        s4[f'cell-c-{j}'] = {'stroke': TEAL}
        s4[f'sym-c-{j}'] = {'fill': TEAL}
    s4.update({
        'ch-3': {'fill': YELLOW},
        'cell-b-3': {'stroke': YELLOW}, 'sym-b-3': {'fill': YELLOW},
        'cell-c-3': {'stroke': YELLOW}, 'sym-c-3': {'fill': YELLOW},
    })
    sc.change(bi('Files you can download still come with licence terms that need checking. The code and the model can have different terms.',
                 '能下载的文件仍附有需要核对的许可条款。代码和模型的条款可能不一样。'), s4)

    # Step 5: Final takeaway frame
    sc.step(bi('“Open” is not one label. Check which files are shared, and what the terms let you do with them.',
               '“开放”不是一个单一的标签。要看分享了哪些文件，也要看条款允许你拿它们做什么。'),
            ch__3={'fill': GREY},
            cell__b__3={'stroke': PURPLE}, sym__b__3={'fill': PURPLE},
            cell__c__3={'stroke': PURPLE}, sym__c__3={'fill': PURPLE})

    return sc


dims['release-artifact-audit'] = scene_release_artifact_audit().write(OUT, 'release-artifact-audit')
print(json.dumps(dims))
