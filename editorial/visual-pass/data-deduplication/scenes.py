import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('data-deduplication')
res = ns['demo']()

n_docs = len(res['documents'])
n_exact = len(res['exact'])
n_norm = len(res['normalized_exact'])
n_clust = len(res['clusters'])
n_kept = len(res['kept'])
n_rem = len(res['removed'])
n_ident = max(len(g) for g in res['exact'])
s_ab, s_bc, s_ac = res['chain']
s_val_c = res['similarities']['c|valid']

OUT = R / 'public' / 'anim' / 'data-deduplication'
dims = {}


def scene_chain_grouping_and_deletion():
    sc = Scene(bi('How grouping deletes a non-matching doc',
                  '分组规则如何删掉不直接匹配的文档'), h=296)

    # Group outline around exact copies (starts around a, copy, valid; expands to include spaces)
    sc.rect('grp-exact', 18, 22, 246, 46, fill='#172136', fill_opacity=0.6,
            stroke=YELLOW, sw=1.6, dash='4 3', rx=8, o=0)

    # Cluster outline around the 6 connected docs
    sc.rect('grp-clust', 12, 16, 258, 174, fill='none',
            stroke=TEAL, sw=1.6, dash='5 3', rx=10, o=0)

    # 7 document boxes:
    # Top row (exact copies): a, copy, valid
    # Mid-left: spaces
    # Bottom row (chain): b, c
    # Right side (separate): unique
    boxes = [
        ('a',      26,  28, 68, 34, bi('a', 'a')),
        ('copy',  106,  28, 68, 34, bi('copy', '副本')),
        ('valid', 186,  28, 70, 34, bi('valid ★', '验证 ★')),
        ('spaces', 26,  86, 68, 34, bi('spaces', '空格版')),
        ('b',     106, 146, 68, 34, bi('b', 'b')),
        ('c',     186, 146, 70, 34, bi('c', 'c')),
        ('unique',294,  86, 86, 34, bi('unique', '独立')),
    ]
    for bid, x, y, w, h, lbl in boxes:
        sc.rect(f'box-{bid}', x, y, w, h, fill='#1b2944', stroke=BLUE, sw=1.6, rx=6, o=0)
        sc.text(f'lbl-{bid}', x + w / 2, y + h / 2 + 5, lbl, size=13, color=WHITE, weight=600, o=0)

    # Near-duplicate links: exact group (copy bottom) -> b top, and b right -> c left
    sc.line('edge-ab', 140, 62, 140, 146, color=YELLOW, sw=2.2, o=0)
    sc.text('score-ab', 150, 110, f'{s_ab:.2f}', size=13, color=YELLOW, anchor='start', weight=700, o=0)

    sc.line('edge-bc', 174, 163, 186, 163, color=YELLOW, sw=2.2, o=0)
    sc.text('score-bc', 180, 138, f'{s_bc:.2f}', size=13, color=YELLOW, anchor='middle', weight=700, o=0)

    # Direct comparison between valid and c (right of b->c, vertical dashed)
    sc.line('edge-vc', 221, 62, 221, 146, color=YELLOW, sw=1.8, dash='3 3', o=0)
    sc.text('score-vc', 231, 110, f'{s_val_c:.1f}', size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Cross-out lines on removed docs (drawn after boxes, placed only across removed boxes? Avoid crossing text!)
    # Instead of crossing text (which triggers LAYOUT warning), use red border + dimmed fill + small '×' badge above/beside?
    # Even cleaner: status text below/above or color change + status pill!

    # Status counter badge on the right (below unique)
    sc.rect('stat-box', 284, 140, 104, 46, fill='#172136', stroke=DIM, sw=1.3, rx=7, o=0)
    sc.text('stat-top', 336, 159, bi(f'{n_docs} docs', f'{n_docs} 篇文档'), size=13, color=GREY, weight=600, o=0)
    sc.text('stat-val', 336, 178, bi(f'{n_docs} groups', f'共 {n_docs} 组'), size=13, color=WHITE, weight=700, o=0)

    # Legend / kept-removed summary row
    sc.text('leg-kept', 100, 214, bi(f'Kept: {n_kept} (valid, unique)', f'保留：{n_kept}（验证、独立）'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('leg-rem', 298, 214, bi(f'Removed: {n_rem} docs', f'删除：{n_rem} 篇'),
            size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 236, 368, 42, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 236 + 21 + 5,
            bi('Chain links can delete a doc with low direct overlap',
               '链式连接会删掉与保留代表直接相似度很低的文档'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 7 made-up documents enter, highlight validation copy
    s1 = {
        'stat-box': {'o': 1}, 'stat-top': {'o': 1}, 'stat-val': {'o': 1},
    }
    for bid, *_ in boxes:
        s1[f'box-{bid}'] = {'o': 1}
        s1[f'lbl-{bid}'] = {'o': 1}
    s1['box-valid'] = {'o': 1, 'stroke': YELLOW, 'sw': 2.2}
    s1['lbl-valid'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this example, {n_docs} authored records enter the pipeline, including one validation copy marked with a star.',
                 f'在这个例子里，{n_docs}条原创记录进入流程，其中标星的一条来自验证集。'), s1)

    # Step 2: Raw exact matching groups 3 identical copies -> 5 groups
    sc.change(bi(f'Exact text matching groups the {n_ident} identical copies together, leaving {n_exact} groups in total.',
                 f'精确文本匹配把{n_ident}篇完全相同的副本归为一组，总共剩下{n_exact}组。'), {
        'box-valid': {'stroke': BLUE, 'sw': 1.6},
        'lbl-valid': {'fill': WHITE},
        'grp-exact': {'o': 1, 'stroke': YELLOW},
        'stat-val': {'text': bi(f'{n_exact} groups', f'精确：{n_exact} 组'), 'fill': YELLOW},
    })

    # Step 3: Whitespace normalization pulls 'spaces' into that group -> 4 groups
    sc.change(bi(f'Collapsing extra spaces pulls the spaces copy into that same group, leaving {n_norm} groups.',
                 f'折叠多余空格后，含额外空格的副本也并入该组，剩下{n_norm}组。'), {
        'grp-exact': {'height': 104, 'stroke': YELLOW},
        'box-spaces': {'stroke': YELLOW, 'sw': 2.2},
        'lbl-spaces': {'fill': YELLOW},
        'stat-val': {'text': bi(f'{n_norm} groups', f'正规化：{n_norm} 组'), 'fill': YELLOW},
    })

    # Step 4: Near-duplicate links at 0.75 connect the group through b to c -> 2 clusters
    sc.change(bi(f'Near-duplicate links at {s_ab:.2f} connect the group through b to c, forming {n_clust} clusters.',
                 f'阈值{s_ab:.2f}的近重复连边经由b把c连进来，最终形成{n_clust}个簇。'), {
        'grp-exact': {'stroke': GREY},
        'box-spaces': {'stroke': BLUE, 'sw': 1.6},
        'lbl-spaces': {'fill': WHITE},
        'edge-ab': {'o': 1, 'stroke': YELLOW},
        'score-ab': {'o': 1, 'fill': YELLOW},
        'edge-bc': {'o': 1, 'stroke': YELLOW},
        'score-bc': {'o': 1, 'fill': YELLOW},
        'box-b': {'stroke': YELLOW, 'sw': 2.2},
        'box-c': {'stroke': YELLOW, 'sw': 2.2},
        'grp-clust': {'o': 1, 'stroke': YELLOW},
        'stat-val': {'text': bi(f'{n_clust} clusters', f'连成 {n_clust} 个簇'), 'fill': YELLOW},
    })

    # Step 5: Validation-first keeps valid & unique, removes 5 others including c (direct overlap 0.5)
    sc.change(bi(f'Keeping one per cluster saves valid and unique, deleting c even though its direct overlap with valid is {s_val_c:.1f}.',
                 f'每簇留一份时保留valid和unique，删掉c，尽管c与valid直接相似度仅{s_val_c:.1f}。'), {
        'edge-ab': {'stroke': GREY}, 'score-ab': {'fill': GREY},
        'edge-bc': {'stroke': GREY}, 'score-bc': {'fill': GREY},
        'grp-clust': {'stroke': GREY},
        'box-valid': {'stroke': TEAL, 'fill': '#143330', 'sw': 2.2},
        'lbl-valid': {'fill': TEAL},
        'box-unique': {'stroke': TEAL, 'fill': '#143330', 'sw': 2.2},
        'lbl-unique': {'fill': TEAL},
        'box-a': {'stroke': RED, 'o': 0.55}, 'lbl-a': {'fill': RED, 'o': 0.7},
        'box-copy': {'stroke': RED, 'o': 0.55}, 'lbl-copy': {'fill': RED, 'o': 0.7},
        'box-spaces': {'stroke': RED, 'o': 0.55}, 'lbl-spaces': {'fill': RED, 'o': 0.7},
        'box-b': {'stroke': RED, 'o': 0.55}, 'lbl-b': {'fill': RED, 'o': 0.7},
        'box-c': {'stroke': YELLOW, 'fill': '#331c24', 'sw': 2.2},
        'lbl-c': {'fill': YELLOW},
        'edge-vc': {'o': 1, 'stroke': YELLOW},
        'score-vc': {'o': 1, 'fill': YELLOW},
        'stat-val': {'text': bi(f'{n_kept} kept', f'保留 {n_kept} 篇'), 'fill': TEAL},
        'leg-kept': {'o': 1}, 'leg-rem': {'o': 1},
    })

    # Step 6: Takeaway
    sc.change(bi('In this small example, chain grouping deletes c through b, so every removal policy needs an audit trail.',
                 '在这个小例子里，链式分组经由b删掉了c，因此任何删除策略都需要可检查的审计记录。'), {
        'box-c': {'stroke': RED, 'sw': 1.8},
        'lbl-c': {'fill': RED},
        'edge-vc': {'stroke': RED},
        'score-vc': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['chain-grouping-and-deletion'] = scene_chain_grouping_and_deletion().write(OUT, 'chain-grouping-and-deletion')
print(json.dumps(dims))
