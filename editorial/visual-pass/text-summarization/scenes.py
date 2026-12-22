import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('text-summarization')
d = ns['demo']()

scores = d['scores']
max_sc = max(scores)
rel = [s / max_sc for s in scores]
costs = [len(ns['tokens'](s)) for s in d['sentences']]  # [6, 8, 6, 7, 9]
BUDGET = 18
steps = d['summary']['steps']
sel0 = steps[0]['sentence']       # 0
sel1 = steps[1]['sentence']       # 2
rem1 = BUDGET - costs[sel0]       # 12
rem2 = rem1 - costs[sel1]         # 6
neg_f1 = d['negation_example']['rouge1']['f1']  # 12/13 ≈ 0.923

OUT = R / 'public' / 'anim' / 'text-summarization'


def scene_greedy_budget_vs_negation_rouge():
    sc = Scene(bi('A short summary can drop the key line',
                  '短摘要可能丢掉最要紧的一句'), h=304)

    # Top: Remaining token budget bar (18 -> 12 -> 6)
    BX, BW = 128, 194
    sc.text('bg-lbl', 18, 30, bi('Words left', '剩余词数'), size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.rect('bg-tr', BX, 14, BW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('bg-bar', BX, 14, BW, 22, fill=BLUE, rx=4, o=0)
    sc.text('bg-val', BX + BW + 10, 30, f'{BUDGET} / {BUDGET}',
            size=13, fill=BLUE, anchor='start', weight=700, o=0)

    # Middle: 5 sentence relevance bars (S0..S4) with token costs
    s_lbls = [bi('opening', '开放'), bi('again', '重提开放'), bi('repair', '维修'),
              bi('delay', '延误'), bi('no visits', '不开放')]
    sc.text('score-hdr', 200, 57, bi('How central each sentence is', '每句话有多“居中”'),
            size=13, fill=GREY, o=0)
    BASE_Y = 148
    MAX_H = 66.0
    XS = [52, 126, 200, 274, 348]
    CW = 48

    sc.line('base', 20, BASE_Y, 380, BASE_Y, stroke=GREY, sw=1.4, o=0)
    for i, cx in enumerate(XS):
        h = MAX_H * rel[i]
        sc.rect(f'sb-{i}', cx - CW / 2, BASE_Y - h, CW, h, fill=PURPLE, rx=4, o=0)
        sc.text(f'sv-{i}', cx, BASE_Y - h - 6, f'{rel[i]:.2f}', size=13, fill=PURPLE, weight=700, o=0)
        sc.text(f'sl-{i}', cx, BASE_Y + 16, s_lbls[i], size=13, fill=WHITE, o=0)
        sc.text(f'sw-{i}', cx, BASE_Y + 32, bi(f'{costs[i]} words', f'{costs[i]} 词'), size=13, fill=GREY, o=0)

    # ROUGE-1 negation trap box (y=186..234)
    sc.rect('rg-box', 18, 186, 364, 46, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('rg-top', 200, 206,
            bi('Delete “No”: overlap score still 0.92',
               '删掉“No”：词重合分仍有 0.92'),
            size=13, fill=RED, weight=700, o=0)
    sc.text('rg-sub', 200, 224,
            bi('“No public visits” line (9 words) cannot fit 6',
               '“不开放参观”那句（9 词）装不进 6 词'),
            size=13, fill=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 246, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 269,
            bi('A good score does not prove a good summary',
               '分数好看，不代表摘要可靠'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Show all 5 ranked sentences and full 18-word budget
    s1 = {'bg-lbl': {'o': 1}, 'bg-tr': {'o': 1}, 'bg-bar': {'o': 1}, 'bg-val': {'o': 1}, 'base': {'o': 1}}
    for i in range(5):
        s1[f'sb-{i}'] = {'o': 1, 'fill': YELLOW if i == sel0 else PURPLE}
        s1[f'sv-{i}'] = {'o': 1, 'fill': YELLOW if i == sel0 else PURPLE}
        s1[f'sl-{i}'] = {'o': 1}
        s1[f'sw-{i}'] = {'o': 1}
    s1['score-hdr'] = {'o': 1}
    sc.change(
        bi(f'A made-up notice has 5 sentences, scored by how much they share with the rest. The summary gets {BUDGET} words.',
           f'虚构通知有 5 句话，按与其他句子的用词重合打分。摘要最多 {BUDGET} 个词。'),
        s1,
    )

    # Step 2: Pick S0 (6 words) -> remaining budget shrinks 18 -> 12!
    sc.change(
        bi(f'It takes the top one, about the opening. {rem1} words are left, and the near repeat is now marked down.',
           f'先选分最高的开放消息。还剩 {rem1} 个词，内容相近的那句被扣分。'),
        {
            f'sb-{sel0}': {'fill': TEAL}, f'sv-{sel0}': {'fill': TEAL},
            'sb-1': {'fill': GREY}, 'sv-1': {'fill': GREY},
            'bg-bar': {'width': BW * (rem1 / BUDGET), 'fill': YELLOW},
            'bg-val': {'text': f'{rem1} / {BUDGET}', 'fill': YELLOW},
        },
    )

    # Step 3: Pick S2 (6 words) -> remaining budget shrinks 12 -> 6; S4 (9 words, visit ban) cannot fit!
    sc.change(
        bi(f'Then it takes the repair. Only {rem2} words are left, too few for the 9-word line saying no visits.',
           f'再选维修消息。只剩 {rem2} 个词，装不下 9 个词的“不开放参观”。'),
        {
            f'sb-{sel1}': {'fill': YELLOW}, f'sv-{sel1}': {'fill': YELLOW},
            'sb-4': {'fill': RED}, 'sv-4': {'fill': RED},
            'bg-bar': {'width': BW * (rem2 / BUDGET), 'fill': YELLOW},
            'bg-val': {'text': f'{rem2} / {BUDGET}', 'fill': YELLOW},
            'rg-box': {'o': 1, 'stroke': RED}, 'rg-sub': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 4: Reveal ROUGE-1 negation counterexample (F1 = 12/13 ≈ 0.92 despite flipping meaning!)
    sc.change(
        bi(f'Another trap: delete “No” and the meaning flips, yet a shared-word score (ROUGE) stays at {neg_f1:.2f}.',
           f'另一个陷阱：删掉“No”意思就反了，按词重合打分（ROUGE）仍有 {neg_f1:.2f}。'),
        {
            f'sb-{sel1}': {'fill': TEAL}, f'sv-{sel1}': {'fill': TEAL},
            'bg-bar': {'fill': BLUE}, 'bg-val': {'fill': BLUE},
            'rg-box': {'stroke': YELLOW},
            'rg-top': {'o': 1, 'fill': YELLOW}, 'rg-sub': {'fill': GREY},
        },
    )

    # Step 5: Takeaway
    sc.change(
        bi('In this small example the summary drops a key limit, and counting shared words barely notices a lost “no”.',
           '在这个小例子里，摘要漏掉了关键限制，而数共同词的分数几乎看不出少了一个“不”。'),
        {
            'rg-box': {'stroke': DIM}, 'rg-top': {'fill': RED},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'greedy-budget-vs-negation-rouge': scene_greedy_budget_vs_negation_rouge().write(OUT, 'greedy-budget-vs-negation-rouge')}
print(json.dumps(dims))
