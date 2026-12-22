import json, sys
sys.path.insert(0, '/Users/horacedong/Desktop/Github/AI-Wiki-interactive/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('query-expansion')
terms = ns['terms']
pseudo = ns['pseudo']
rank = ns['rank']
recall = ns['recall']
cosine = ns['cosine']
DOCS = ns['DOCS']

q0 = terms('jaguar')
weights = [0.0, 1.0, 2.0, 4.0]
states = []
for lam in weights:
    q = pseudo(q0, depth=1, weight=lam)
    scores = [cosine(q, terms(d)) for d in DOCS]
    top2 = [i for _, i in rank(q)[:2]]
    rec = recall(q)
    states.append((lam, scores, top2, rec))

doc_labels = [
    bi('Doc 0: engine manual', '文档0：发动机手册'),
    bi('Doc 1: Latin-name page', '文档1：美洲豹学名'),
    bi('Doc 2: jaguar habitat', '文档2：美洲豹栖息地'),
    bi('Doc 3: engine parts', '文档3：发动机零件'),
]

OUT = R / 'public' / 'anim' / 'query-expansion'
dims = {}


def scene_pseudo_drift():
    sc = Scene(bi('When search trusts its own wrong first hit',
                  '搜索误信自己的第一名，会怎样'), h=298)

    sc.text('lam-lbl', 24, 24, bi('Added-word weight λ = 0', '扩展词权重 λ = 0'),
            size=14, color=YELLOW, anchor='start', weight=700, o=0)
    sc.text('rec-lbl', 376, 24, bi('found in top 2: 0.50', '前两名找回 0.50'),
            size=13, color=TEAL, anchor='end', weight=700, o=0)

    bx, bw, bh = 166, 160, 22
    ys = [56, 98, 140, 182]
    for i in range(4):
        sc.text(f'dl-{i}', bx - 8, ys[i] + 15, doc_labels[i], size=13,
                color=TEAL if i in (1, 2) else GREY, anchor='end', o=0)
        sc.rect(f'bg-{i}', bx, ys[i], bw, bh, fill='#172136', stroke=DIM, sw=1.0, rx=4, o=0)
        sc.rect(f'bar-{i}', bx, ys[i], 2, bh, fill=BLUE, rx=4, o=0)
        sc.text(f'sv-{i}', bx + bw + 8, ys[i] + 15, '0.00', size=13, color=WHITE, anchor='start', weight=700, o=0)

    sc.rect('tbar', 16, 244, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 244 + 19 + 5,
            bi('Trusting a wrong first hit lifts car pages',
               '相信了错的第一名，汽车页面被抬高'),
            size=13, color=YELLOW, weight=700, o=0)

    def frame_for(idx, hl_doc, final=False):
        lam, scores, top2, rec = states[idx]
        ch = {
            'lam-lbl': {'o': 1, 'text': bi(f'Added-word weight λ = {lam:.0f}', f'扩展词权重 λ = {lam:.0f}'),
                        'fill': WHITE if final else YELLOW},
            'rec-lbl': {'o': 1, 'text': bi(f'found in top 2: {rec:.2f}', f'前两名找回 {rec:.2f}'),
                        'fill': RED if rec == 0 else TEAL},
        }
        for i, s in enumerate(scores):
            is_rel = i in (1, 2)
            col = YELLOW if (not final and i == hl_doc) else (TEAL if is_rel else RED if i in top2 else BLUE)
            ch[f'bar-{i}'] = {'o': 1, 'width': max(3, bw * s), 'fill': col}
            ch[f'sv-{i}'] = {'o': 1, 'text': f'{s:.2f}', 'fill': col if col == YELLOW else WHITE}
        return ch

    s1 = {}
    for i in range(4):
        s1[f'dl-{i}'] = {'o': 1}
        s1[f'bg-{i}'] = {'o': 1}
    s1.update(frame_for(0, 0))
    sc.change(bi(f'You mean the animal and search “jaguar”. A car manual and a habitat page tie at {states[0][1][0]:.2f}; only one animal page is in the top two.',
                 f'你想找动物，搜了“jaguar”。汽车手册和栖息地页面并列 {states[0][1][0]:.2f}，前两名里只有一个动物页面。'), s1)

    sc.change(bi(f'Blind feedback trusts the top result, the manual, and adds its words. At weight λ = 1 the engine parts page rises to {states[1][1][3]:.2f}.',
                 f'盲目反馈相信第一名（手册），把它的词加进查询。扩展词权重 λ = 1 时，发动机零件页升到 {states[1][1][3]:.2f}。'),
              frame_for(1, 3))

    sc.change(bi(f'At λ = 2 the parts page ties the habitat page at {states[2][1][3]:.2f}. The tie goes to the earlier page, so the habitat page stays second.',
                 f'λ = 2 时，零件页与栖息地页同为 {states[2][1][3]:.2f}。并列时编号靠前者优先，栖息地页仍排第二。'),
              frame_for(2, 3))

    sc.change(bi(f'At λ = 4 parts scores {states[3][1][3]:.2f} and habitat {states[3][1][2]:.2f}. Both top places are now about cars.',
                 f'λ = 4 时，零件页 {states[3][1][3]:.2f}，栖息地页 {states[3][1][2]:.2f}。前两名现在全是汽车内容。'),
              frame_for(3, 3))

    s5 = frame_for(3, None, final=True)
    s5.update({'tbar': {'o': 1}, 'ttxt': {'o': 1}})
    sc.change(bi('In this example, trusting a wrong first result pulled the search toward cars and pushed the animal page out of the top two.',
                 '在这个例子里，误信错误的第一名，让搜索偏向汽车，把动物页面挤出了前两名。'), s5)

    return sc


dims['pseudo-drift'] = scene_pseudo_drift().write(OUT, 'pseudo-drift')
print(json.dumps(dims))
