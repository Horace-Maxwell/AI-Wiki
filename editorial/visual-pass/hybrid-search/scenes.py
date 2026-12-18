import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('hybrid-search')
res = ns['demo']()
rrf_scores = ns['rrf']([res['a'], res['b']], constant=60.0)

pa, pb, pf = res['precision_at4']
s_doc3 = rrf_scores[3]   # 2/63
s_doc4 = rrf_scores[4]   # 1/61
s_doc0 = rrf_scores[0]   # 1/61 + 1/65
s_doc7 = rrf_scores[7]   # 1/65 + 1/62

OUT = R / 'public' / 'anim' / 'hybrid-search'
dims = {}


def scene_rrf_two_lists():
    sc = Scene(bi('How rank fusion merges two search lists',
                  '倒数排名如何合并两张检索列表'), h=308)

    # Left: List A, Middle: List B, Right: Fused top-4
    sc.text('ha', 66, 36, bi('List A (P@4 0.5)', '列表 A (0.5)'), size=13, color=BLUE, weight=700, o=0)
    sc.text('hb', 184, 36, bi('List B (P@4 0.5)', '列表 B (0.5)'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('hf', 316, 36, bi('RRF (P@4 0.75)', '融合 (0.75)'), size=13, color=TEAL, weight=700, o=0)

    rel = ns['RELEVANT']
    list_a = res['a'][:4]   # [0, 5, 3, 1]
    list_b = res['b'][:4]   # [4, 7, 3, 2]
    fused = res['rrf'][:4]  # [0, 3, 7, 4]

    ys = [56, 94, 132, 170]
    for i, y in enumerate(ys):
        da, db, df = list_a[i], list_b[i], fused[i]
        # List A box
        ca = TEAL if da in rel else RED
        sc.rect(f'a-{i}', 22, y, 88, 28, fill='#172136', stroke=ca, sw=1.5, rx=5, o=0)
        mk_a = ' ✓' if da in rel else ' ✗'
        sc.text(f'at-{i}', 66, y + 19, bi(f'#{i+1} Doc {da}{mk_a}', f'#{i+1} 文档{da}{mk_a}'),
                size=13, color=ca, weight=700, o=0)

        # List B box
        cb = TEAL if db in rel else RED
        sc.rect(f'b-{i}', 140, y, 88, 28, fill='#172136', stroke=cb, sw=1.5, rx=5, o=0)
        mk_b = ' ✓' if db in rel else ' ✗'
        sc.text(f'bt-{i}', 184, y + 19, bi(f'#{i+1} Doc {db}{mk_b}', f'#{i+1} 文档{db}{mk_b}'),
                size=13, color=cb, weight=700, o=0)

        # Fused box
        cf = TEAL if df in rel else RED
        sc.rect(f'f-{i}', 258, y, 122, 28, fill='#172136', stroke=cf, sw=1.5, rx=5, o=0)
        mk_f = ' ✓' if df in rel else ' ✗'
        sc.text(f'ft-{i}', 319, y + 19, bi(f'#{i+1} Doc {df}{mk_f}', f'#{i+1} 文档{df}{mk_f}'),
                size=13, color=cf, weight=700, o=0)

    # Vote score note below fused list
    sc.text('note', 200, 222, bi('', ''), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 240, 364, 42, fill='#172136', stroke=YELLOW, sw=1.4, rx=8, o=0)
    sc.text('bar-t', 200, 240 + 21 + 5,
            bi('RRF ignores scale, but shared errors get two votes',
               '倒数排名不受分数尺度影响，却会给共同错误计两票'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show List A and List B (each has P@4 = 0.50)
    s1 = {'ha': {'o': 1, 'fill': YELLOW}, 'hb': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s1[f'a-{i}'] = {'o': 1}; s1[f'at-{i}'] = {'o': 1}
        s1[f'b-{i}'] = {'o': 1}; s1[f'bt-{i}'] = {'o': 1}
    sc.change(bi(f'In this authored example, lists A and B each find two relevant docs in their top four (precision {pa:.2f}), on different score scales.',
                 f'在这个虚构例子里，列表 A 与 B 的前四名各有两篇相关文档（精确率 {pa:.2f}），但分数尺度完全不同。'), s1)

    # Step 2: RRF uses ranks (1/(60+rank)), lifting P@4 to 0.75
    s2 = {'ha': {'fill': BLUE}, 'hb': {'fill': PURPLE}, 'hf': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f'f-{i}'] = {'o': 1, 'stroke': YELLOW if fused[i] in rel else RED}
        s2[f'ft-{i}'] = {'o': 1}
    sc.change(bi(f'Reciprocal rank fusion adds rank votes instead of raw scores, lifting top-four precision from {pa:.2f} to {pf:.2f}.',
                 f'倒数排名融合把名次换成票数相加，不再依赖原始分数，把前四精确率从 {pa:.2f} 提到 {pf:.2f}。'), s2)

    # Step 3: Highlight shared error Doc 3 (two votes: 0.032) beating Doc 4 (one vote: 0.016)
    s3 = {
        'hf': {'fill': TEAL},
        'a-2': {'stroke': YELLOW, 'fill': '#2b2412'}, 'b-2': {'stroke': YELLOW, 'fill': '#2b2412'},
        'f-1': {'stroke': YELLOW, 'fill': '#2b2412'}, 'ft-1': {'fill': YELLOW},
        'f-0': {'stroke': TEAL}, 'f-2': {'stroke': TEAL}, 'f-3': {'stroke': TEAL},
        'note': {'o': 1, 'fill': YELLOW,
                 'text': bi(f'Doc 3 (2 votes): {s_doc3:.3f}  >  Doc 4 (1 vote): {s_doc4:.3f}',
                            f'文档3（两票）：{s_doc3:.3f}  >  文档4（一票）：{s_doc4:.3f}')},
    }
    sc.change(bi(f'Yet irrelevant doc 3 ranks third in both lists ({s_doc3:.3f}), beating relevant doc 4 ({s_doc4:.3f}) that only B ranked first.',
                 f'但无关文档 3 在两表都排第三（{s_doc3:.3f}），反超了仅在 B 排第一的相关文档 4（{s_doc4:.3f}）。'), s3)

    # Step 4: Takeaway
    sc.change(bi('In this small example, rank fusion stays immune to score scaling, yet agreement between two rankers does not prove relevance.',
                 '在这个小例子里，倒数排名不受分数缩放干扰，但两个检索器达成一致并不证明文档相关。'), {
        'a-2': {'stroke': RED, 'fill': '#172136'}, 'b-2': {'stroke': RED, 'fill': '#172136'},
        'f-1': {'stroke': RED, 'fill': '#172136'}, 'ft-1': {'fill': RED},
        'note': {'fill': RED},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


name = 'rrf-two-list-fusion'
dims[name] = scene_rrf_two_lists().write(OUT, name)
print(json.dumps(dims))
