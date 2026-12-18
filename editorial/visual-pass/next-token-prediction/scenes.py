import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('next-token-prediction')
demo_out = ns['demo']()

test_docs = [[0], [1, 1, 0]]
n_docs = len(test_docs)
n_content = sum(len(d) for d in test_docs)
n_preds = int(demo_out['evaluation']['tokens'])
cross_n = int(demo_out['cross_document_edges'])
tok_mean = float(demo_out['evaluation']['token_mean'])
doc_mean = float(demo_out['evaluation']['document_mean'])

OUT = R / 'public' / 'anim' / 'next-token-prediction'
dims = {}


def scene_boundaries_and_packing():
    sc = Scene(bi('How start, end and walls shape token targets',
                  '起止标记与隔断如何决定预测目标'), h=256)

    xs = [60, 112, 180, 232, 284, 336]
    bw, bh = 46, 28
    cxs = [x + bw / 2 for x in xs]

    in_syms = [bi('S', '起'), '0', bi('S', '起'), '1', '1', '0']
    tg_syms = ['0', bi('E', '终'), '1', '1', '0', bi('E', '终')]

    # Row labels
    sc.text('r-in', 52, 51, bi('in', '输入'), size=13, color=GREY, anchor='end', weight=700, o=0)
    sc.text('r-tg', 52, 115, bi('goal', '目标'), size=13, color=GREY, anchor='end', weight=700, o=0)

    # Initial unshifted x-positions for content slots (indices 1, 3, 4, 5 start one slot left)
    init_x = {0: xs[0], 1: xs[0], 2: xs[2], 3: xs[2], 4: xs[3], 5: xs[4]}

    for i in range(n_preds):
        ix = init_x[i]
        sc.rect(f'in{i}', ix, 32, bw, bh, fill='#182338', stroke=BLUE, sw=1.5, rx=5, o=0)
        sc.text(f'it{i}', ix + bw / 2, 51, in_syms[i], size=14, color=WHITE, weight=700, o=0)
        sc.arrow(f'pa{i}', cxs[i], 63, cxs[i], 92, color=GREY, width=1.6, o=0)
        sc.rect(f'tg{i}', xs[i], 96, bw, bh, fill='#162536', stroke=TEAL, sw=1.5, rx=5, o=0)
        sc.text(f'tt{i}', cxs[i], 115, tg_syms[i], size=14, color=WHITE, weight=700, o=0)

    # Cross-document peek arc and document boundary wall
    sc.path('peek-arc', f'M {cxs[1]:.1f} 29 Q 169 7 {cxs[2]:.1f} 29',
            stroke=RED, width=2, dash='3 3', o=0)
    sc.line('wall', 169, 12, 169, 128, stroke=TEAL, width=2.6, dash='4 3', o=0)
    sc.text('wall-lbl', 200, 147,
            bi(f'{cross_n} cross-doc links blocked', f'阻断 {cross_n} 条跨篇可见连线'),
            size=13, color=TEAL, weight=700, o=0)

    # Two averaging cards
    sc.rect('c-tok', 20, 162, 174, 36, fill='#172136', stroke=BLUE, sw=1.4, rx=6, o=0)
    sc.text('txt-tok', 107, 185,
            bi(f'by token ({n_preds}): {tok_mean:.2f}', f'按词均 ({n_preds} 个)：{tok_mean:.2f}'),
            size=13, color=BLUE, weight=700, o=0)

    sc.rect('c-doc', 206, 162, 174, 36, fill='#172136', stroke=PURPLE, sw=1.4, rx=6, o=0)
    sc.text('txt-doc', 293, 185,
            bi(f'by doc ({n_docs}): {doc_mean:.2f}', f'按篇均 ({n_docs} 篇)：{doc_mean:.2f}'),
            size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 210, 364, 34, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('bt', 200, 232,
            bi('Boundaries, walls and averages all change the score',
               '起止标记、文档隔断和平均方式都会改变得分'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Raw 4 content tokens ([0] and [1, 1, 0])
    s1 = {'r-in': {'o': 1}}
    for i in (1, 3, 4, 5):
        s1[f'in{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'it{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this artificial test, two short documents hold 1 and 3 content tokens—{n_content} content tokens in total.',
                 f'在这个人工测试里，两篇短文档各有 1 个和 3 个内容词，合计 {n_content} 个内容词。'), s1)

    # Step 2: Slide content right for start (S), reveal 6 targets with end (E)
    s2 = {'r-tg': {'o': 1}}
    for i in (1, 3, 4, 5):
        s2[f'in{i}'] = {'x': xs[i], 'stroke': BLUE}
        s2[f'it{i}'] = {'x': cxs[i], 'fill': WHITE}
    for i in (0, 2):
        s2[f'in{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'it{i}'] = {'o': 1, 'fill': YELLOW}
    for i in range(n_preds):
        s2[f'pa{i}'] = {'o': 1}
        is_end = i in (1, 5)
        s2[f'tg{i}'] = {'o': 1, 'stroke': YELLOW if is_end else TEAL}
        s2[f'tt{i}'] = {'o': 1, 'fill': YELLOW if is_end else WHITE}
    sc.change(bi(f'Shift inputs right for a start marker (S) and add an end target (E): {n_content} tokens become {n_preds} next-token predictions.',
                 f'输入右移补起始符（起），目标末尾补结束符（终）：{n_content} 个词变成 {n_preds} 次预测。'), s2)

    # Step 3: Block 8 cross-document attention links
    s3 = {
        'in0': {'stroke': BLUE}, 'it0': {'fill': BLUE},
        'in2': {'stroke': BLUE}, 'it2': {'fill': BLUE},
        'tg1': {'stroke': TEAL}, 'tt1': {'fill': TEAL},
        'tg5': {'stroke': TEAL}, 'tt5': {'fill': TEAL},
        'peek-arc': {'o': 1, 'stroke': RED},
        'wall': {'o': 1, 'stroke': YELLOW},
        'wall-lbl': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'When both documents share one row, a boundary wall blocks {cross_n} cross-document links so the second cannot peek at the first.',
                 f'两篇文档拼成同一行时，边界隔断会挡住 {cross_n} 条跨篇连线，防止后篇偷看前篇。'), s3)

    # Step 4: Token-weighted mean (1.46) vs document-weighted mean (1.42)
    sc.change(bi(f'Averaging equally across all {n_preds} predictions gives loss {tok_mean:.2f}, while weighting both documents equally ({n_docs}) gives {doc_mean:.2f}.',
                 f'按 {n_preds} 次预测等权平均得损失 {tok_mean:.2f}；按 {n_docs} 篇文档等权平均则得 {doc_mean:.2f}。'), {
        'wall': {'stroke': TEAL}, 'wall-lbl': {'fill': TEAL},
        'c-tok': {'o': 1, 'stroke': YELLOW}, 'txt-tok': {'o': 1, 'fill': YELLOW},
        'c-doc': {'o': 1, 'stroke': YELLOW}, 'txt-doc': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small artificial baseline, start and end markers, packing walls and averaging rules all change what a score means.',
                 '在这个人工小基线里，起止标记、打包隔断和平均口径都会改变分数的实际含义。'), {
        'c-tok': {'stroke': BLUE}, 'txt-tok': {'fill': BLUE},
        'c-doc': {'stroke': PURPLE}, 'txt-doc': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('boundaries-and-packing', scene_boundaries_and_packing)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
