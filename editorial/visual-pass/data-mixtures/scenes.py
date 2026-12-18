import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('data-mixtures')
doc_w = [0.5, 0.5]
lengths = [1.0, 8.0]
t_shares = ns['token_shares'](doc_w, lengths)
exp_tok = [w * l for w, l in zip(doc_w, lengths)]
total_tok = sum(exp_tok)
f1 = F(t_shares[0]).limit_denominator(16)   # 1/9
f2 = F(t_shares[1]).limit_denominator(16)   # 8/9
pct1 = t_shares[0] * 100
pct2 = t_shares[1] * 100

OUT = R / 'public' / 'anim' / 'data-mixtures'
dims = {}


def scene_document_vs_token_share():
    sc = Scene(bi('Why 50-50 documents is not 50-50 tokens',
                  '为什么一半文档不等于一半词元'), h=290)

    # Row 1: Document sampling share (50% / 50%)
    sc.text('h-doc', 20, 28, bi('Document draw (50% each)', '文档抽样比例（各占 50%）'),
            size=13, color=GREY, anchor='start', weight=600, o=0)
    bar_x, bar_w = 20, 360
    sc.rect('doc-1', bar_x, 38, bar_w * doc_w[0] - 2, 26, fill=BLUE, rx=5, o=0)
    sc.rect('doc-2', bar_x + bar_w * doc_w[0] + 2, 38, bar_w * doc_w[1] - 2, 26, fill=PURPLE, rx=5, o=0)
    sc.text('doc-1t', bar_x + bar_w * 0.25, 56, bi('Domain 1: 50%', '域 1：50%'),
            size=13, color=BG, weight=700, o=0)
    sc.text('doc-2t', bar_x + bar_w * 0.75, 56, bi('Domain 2: 50%', '域 2：50%'),
            size=13, color=BG, weight=700, o=0)

    # Row 2: Average document length (1 token vs 8 tokens -> expected 0.5 vs 4.0)
    sc.text('h-len', 20, 96, bi('Tokens per drawn document', '每次抽样带来的平均词元'),
            size=13, color=GREY, anchor='start', weight=600, o=0)
    # Unit block = 26px wide
    sc.text('l1-lbl', 20, 124, bi('Domain 1', '域 1'), size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.rect('len-1', 96, 108, 28, 22, fill=BLUE, rx=4, o=0)
    sc.text('l1-val', 134, 124, bi(f'{int(lengths[0])} token', f'{int(lengths[0])} 词元'),
            size=13, color=WHITE, anchor='start', o=0)

    sc.text('l2-lbl', 20, 156, bi('Domain 2', '域 2'), size=13, color=PURPLE, anchor='start', weight=700, o=0)
    # Animated bar that grows from 28 (1 token) to 224 (8 tokens)
    sc.rect('len-2', 96, 140, 28, 22, fill=PURPLE, rx=4, o=0)
    sc.text('l2-val', 328, 156, bi(f'{int(lengths[1])} tokens', f'{int(lengths[1])} 词元'),
            size=13, color=WHITE, anchor='start', o=0)

    # Row 3: Resulting token share (1/9 vs 8/9)
    sc.text('h-tok', 20, 192, bi('Resulting token share', '最终词元份额'),
            size=13, color=GREY, anchor='start', weight=600, o=0)
    w1_tok = bar_w * t_shares[0]
    w2_tok = bar_w * t_shares[1]
    sc.rect('tok-1', bar_x, 202, bar_w * 0.5 - 2, 28, fill=BLUE, rx=5, o=0)
    sc.rect('tok-2', bar_x + bar_w * 0.5 + 2, 202, bar_w * 0.5 - 2, 28, fill=TEAL, rx=5, o=0)
    sc.text('tok-1t', bar_x + w1_tok / 2, 221, f'{f1}', size=13, color=BG, weight=700, o=0)
    sc.text('tok-2t', bar_x + w1_tok + 2 + w2_tok / 2, 221,
            bi(f'Domain 2: {f2} ({pct2:.1f}%)', f'域 2：{f2}（{pct2:.1f}%）'),
            size=13, color=BG, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 244, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 18 + 5,
            bi('Longer documents dominate the token stream',
               '更长的文档会在最终词元流中占主导'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Equal document sampling (50% / 50%)
    sc.change(bi('In this example, we draw documents equally: 50% from Domain 1 and 50% from Domain 2.',
                 '在这个例子里，两个域按文档各抽一半，各占 50%。'), {
        'h-doc': {'o': 1, 'fill': YELLOW},
        'doc-1': {'o': 1, 'fill': YELLOW}, 'doc-2': {'o': 1, 'fill': YELLOW},
        'doc-1t': {'o': 1}, 'doc-2t': {'o': 1},
    })

    # Step 2: Domain 1 has 1 token per doc, Domain 2 has 8 tokens per doc (bar grows!)
    sc.change(bi(f'Documents differ in length: Domain 1 averages {int(lengths[0])} token, while Domain 2 averages {int(lengths[1])} tokens.',
                 f'但文档长度不同：域 1 平均 {int(lengths[0])} 个词元，域 2 平均 {int(lengths[1])} 个词元。'), {
        'h-doc': {'fill': GREY},
        'doc-1': {'fill': BLUE}, 'doc-2': {'fill': PURPLE},
        'h-len': {'o': 1, 'fill': YELLOW},
        'l1-lbl': {'o': 1}, 'len-1': {'o': 1}, 'l1-val': {'o': 1},
        'l2-lbl': {'o': 1, 'fill': YELLOW}, 'len-2': {'o': 1, 'width': 224, 'fill': YELLOW},
        'l2-val': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Expected token mass converts to 1/9 vs 8/9 token share (bars morph from 50-50 to 1/9 - 8/9)
    sc.change(bi(f'Counting tokens instead of documents shifts the mix: the short domain drops to {f1} and the long one takes {f2}.',
                 f'改按词元计数后，比例大幅偏移：短文档域只剩 {f1}，长文档域占到 {f2}。'), {
        'h-len': {'fill': GREY}, 'l2-lbl': {'fill': PURPLE},
        'len-2': {'fill': PURPLE}, 'l2-val': {'fill': WHITE},
        'h-tok': {'o': 1, 'fill': YELLOW},
        'tok-1': {'o': 1, 'width': w1_tok - 2},
        'tok-2': {'o': 1, 'x': bar_x + w1_tok + 2, 'width': w2_tok - 2, 'fill': YELLOW},
        'tok-1t': {'o': 1}, 'tok-2t': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, a 50-50 document mix becomes an 8-to-1 token mix; always state what unit is being counted.',
                 '在这个小例子里，50-50 的文档混合变成了 8 比 1 的词元混合，因此必须说明计数单位。'), {
        'h-tok': {'fill': GREY},
        'tok-2': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['document-vs-token-share'] = scene_document_vs_token_share().write(OUT, 'document-vs-token-share')
print(json.dumps(dims))
