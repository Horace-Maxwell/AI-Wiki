import json, sys
sys.path.insert(0, '/Users/horacedong/Desktop/Github/AI-Wiki-interactive/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('relation-extraction')
example = ns['example']
fit = ns['fit']
predict = ns['predict']
LABELS = ns['LABELS']

train = [
    example('Ava', 'Birch', ['works', 'for']),
    example('Cora', 'Delta', ['works', 'for'], True),
    example('Elm', 'Fjord', ['is', 'in']),
    example('Grove', 'Harbor', ['is', 'in'], True),
    example('Ivy', 'Juniper', ['met']),
    example('Kite', 'Larch', ['met']),
]
labels = list(LABELS[:4]) + ['other', 'other']
model = fit(train, labels)

# Same sentence "Mora works for Nova", forward vs reversed argument order!
ex_fwd = example('Mora', 'Nova', ['works', 'for'], reverse=False)
ex_rev = example('Mora', 'Nova', ['works', 'for'], reverse=True)
pred_fwd, prob_fwd = predict(model, [ex_fwd])
pred_rev, prob_rev = predict(model, [ex_rev])
pf = prob_fwd[0]   # 5 probs
pr = prob_rev[0]

OUT = R / 'public' / 'anim' / 'relation-extraction'
dims = {}


def scene_argument_swap():
    sc = Scene(bi('Swap who is “first” and the label changes',
                  '谁算第一个实体，标签就跟着变'), h=298)

    # Top fixed sentence box with moving e1/e2 role badges!
    sc.rect('sbox', 24, 14, 352, 46, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    sc.text('n-1', 112, 34, bi('Mora', '人物 Mora'), size=14, color=WHITE, weight=700, o=0)
    sc.text('stxt', 200, 34, bi('works for', '受雇于'), size=14, color=WHITE, weight=700, o=0)
    sc.text('n-2', 288, 34, bi('Nova', '公司 Nova'), size=14, color=WHITE, weight=700, o=0)
    # e1 badge and e2 badge that physically swap x positions!
    sc.text('b-e1', 112, 53, 'e1', size=13, color=YELLOW, weight=700, o=0)
    sc.text('b-e2', 288, 53, 'e2', size=13, color=BLUE, weight=700, o=0)

    # Middle feature tag showing what changed in the representation
    sc.text('feat', 200, 82, bi('Clue used: e1 comes first', '用到的线索：e1 在前'),
            size=13, color=YELLOW, weight=700, o=0)

    # 3 key probability bars (employment e1->e2, employment e2->e1, other)
    bx, bw, bh = 152, 174, 24
    ys = [104, 144, 184]
    bar_lbls = [
        bi('e1 works for e2', 'e1 受雇于 e2'), bi('e2 works for e1', 'e2 受雇于 e1'),
        bi('other', '其他'),
    ]
    idxs = [0, 1, 4]
    for row_i in range(3):
        sc.text(f'bl-{row_i}', bx - 10, ys[row_i] + 17, bar_lbls[row_i], size=13, color=WHITE, anchor='end', o=0)
        sc.rect(f'bg-{row_i}', bx, ys[row_i], bw, bh, fill='#172136', stroke=DIM, sw=1.0, rx=4, o=0)
        sc.rect(f'bar-{row_i}', bx, ys[row_i], 3, bh, fill=BLUE, rx=4, o=0)
        sc.text(f'bv-{row_i}', bx + bw + 8, ys[row_i] + 17, '0.00', size=13, color=WHITE, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 244, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 244 + 19 + 5,
            bi('Tags swap, label flips, fact stays',
               '标记互换，标签翻转，事实不变'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Forward order (e1 = Mora, e2 = Nova)
    s1 = {
        'sbox': {'o': 1}, 'stxt': {'o': 1}, 'n-1': {'o': 1}, 'n-2': {'o': 1},
        'b-e1': {'o': 1, 'x': 112, 'fill': YELLOW},
        'b-e2': {'o': 1, 'x': 288, 'fill': BLUE},
        'feat': {'o': 1, 'text': bi('Clue used: e1 comes first', '用到的线索：e1 在前'), 'fill': YELLOW},
    }
    for r_i, cls_i in enumerate(idxs):
        p = pf[cls_i]
        s1[f'bl-{r_i}'] = {'o': 1}
        s1[f'bg-{r_i}'] = {'o': 1}
        s1[f'bar-{r_i}'] = {'o': 1, 'width': max(3, bw * p), 'fill': YELLOW if r_i == 0 else BLUE}
        s1[f'bv-{r_i}'] = {'o': 1, 'text': f'{p:.2f}', 'fill': YELLOW if r_i == 0 else WHITE}
    sc.change(bi(f'Made-up sentence: Mora is tagged e1 (first) and Nova e2. A small model gives “Mora works for Nova” {pf[0]:.2f}.',
                 f'虚构句子：Mora 标为第一个实体 e1，Nova 标为 e2。小模型给“Mora 受雇于 Nova”打 {pf[0]:.2f}。'), s1)

    # Step 2: Swap e1 and e2 badges in place (sentence stays identical!)
    sc.change(bi('Keep the sentence but swap the tags: Nova is now first (e1), Mora second. The bars still show the old scores.',
                 '句子不变，只交换标记：现在 Nova 是第一个（e1），Mora 第二。下面还是旧分数。'), {
        'b-e1': {'x': 288, 'fill': YELLOW},
        'b-e2': {'x': 112, 'fill': YELLOW},
        'feat': {'text': bi('Clue used: e1 comes second', '用到的线索：e1 在后'), 'fill': YELLOW},
        'bar-0': {'fill': TEAL}, 'bv-0': {'fill': WHITE},
    })

    # Step 3: Classifier probabilities flip from e1->e2 to e2->e1!
    s3 = {'b-e2': {'fill': BLUE}}
    for r_i, cls_i in enumerate(idxs):
        p = pr[cls_i]
        s3[f'bar-{r_i}'] = {'width': max(3, bw * p), 'fill': YELLOW if r_i == 1 else BLUE}
        s3[f'bv-{r_i}'] = {'text': f'{p:.2f}', 'fill': YELLOW if r_i == 1 else WHITE}
    sc.change(bi(f'Now “second works for first” gets {pr[1]:.2f}, the old label {pr[0]:.2f}. In words, Mora still works for Nova.',
                 f'现在“第二个受雇于第一个”得 {pr[1]:.2f}，原标签只剩 {pr[0]:.2f}。意思仍是 Mora 受雇于 Nova。'), s3)

    # Step 4: Takeaway
    sc.change(bi('The label says which way the relation runs between first and second. Swap the tags and it flips; the fact does not.',
                 '标签记录的是关系从哪一个指向哪一个。标记一换，标签翻转，事实并没有变。'), {
        'b-e1': {'fill': TEAL},
        'feat': {'fill': TEAL},
        'bar-1': {'fill': TEAL}, 'bv-1': {'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['argument-swap'] = scene_argument_swap().write(OUT, 'argument-swap')
print(json.dumps(dims))
