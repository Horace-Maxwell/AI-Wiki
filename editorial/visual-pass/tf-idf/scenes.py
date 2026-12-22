import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('tf-idf')
d = ns['demo']()

vocab = d['reference_shift']['vocabulary']                 # ['guide','ocean','orbit','satellite','tide']
idf_ir = d['variants']['ir-book']['model']['idf_weights']  # [0.00, 0.69, 0.69, 1.39, 0.29]
idf_sk = d['variants']['sklearn-smooth']['model']['idf_weights']  # [1.00, 1.51, 1.51, 1.92, 1.22]
idf_sh = d['reference_shift']['new_idf']                   # [0.69, 1.39, 1.39, 0.47, 0.98]

OUT = R / 'public' / 'anim' / 'tf-idf'


def scene_idf_formula_and_corpus_shift():
    sc = Scene(bi('A word’s weight depends on other pages too',
                  '一个词有多重，不只看这一篇'), h=304)

    sc.text('hdr', 200, 22,
            bi('Rarity weight (IDF) · 4 documents', '稀有度权重（IDF）· 4 篇文档'),
            size=13, fill=WHITE, weight=700, o=0)

    BASE_Y = 194
    MAX_H = 128.0  # IDF 2.0 -> 128px
    XS = [52, 126, 200, 274, 348]
    BW = 46
    t_lbls = [bi('guide', 'guide'), bi('ocean', 'ocean'), bi('orbit', 'orbit'),
              bi('satellite', 'satellite'), bi('tide', 'tide')]
    # Ensure distinct zh labels for checker
    t_lbls = [bi('guide', '指南'), bi('ocean', '海洋'), bi('orbit', '轨道'),
              bi('satellite', '卫星'), bi('tide', '潮汐')]

    sc.line('base', 20, BASE_Y, 380, BASE_Y, stroke=GREY, sw=1.4, o=0)
    for i, cx in enumerate(XS):
        h = max(2.0, MAX_H * (idf_ir[i] / 2.1))
        sc.rect(f'ib-{i}', cx - BW / 2, BASE_Y - h, BW, h, fill=BLUE, rx=4, o=0)
        sc.text(f'iv-{i}', cx, BASE_Y - h - 7, f'{idf_ir[i]:.2f}', size=13, fill=BLUE, weight=700, o=0)
        sc.text(f'il-{i}', cx, BASE_Y + 18, t_lbls[i], size=13, fill=WHITE, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 246, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 269,
            bi('Weights depend on formula and documents',
               '权重取决于公式和文档集合'),
            size=13, fill=YELLOW, weight=700, o=0)

    def set_idf(vals, cols):
        u = {}
        for i in range(5):
            h = max(2.0, MAX_H * (vals[i] / 2.1))
            u[f'ib-{i}'] = {'o': 1, 'y': BASE_Y - h, 'height': h, 'fill': cols[i]}
            u[f'iv-{i}'] = {'o': 1, 'y': BASE_Y - h - 7, 'text': f'{vals[i]:.2f}', 'fill': cols[i]}
        return u

    # Step 1: Pure-log IDF on 4 docs -> guide = 0.00 (vanishes!), satellite = 1.39
    s1 = {'hdr': {'o': 1, 'fill': YELLOW}, 'base': {'o': 1}}
    for i in range(5):
        s1[f'il-{i}'] = {'o': 1}
    s1.update(set_idf(idf_ir, [RED, BLUE, BLUE, YELLOW, BLUE]))
    sc.change(
        bi(f'4 made-up documents. Rare words weigh more: “guide” is in all and gets {idf_ir[0]:.2f}; “satellite” gets {idf_ir[3]:.2f}.',
           f'4 篇虚构文档。越少见的词越重：“指南”篇篇都有，得 {idf_ir[0]:.2f}；“卫星”得 {idf_ir[3]:.2f}。'),
        s1,
    )

    # Step 2: Switch to smoothed +1 IDF -> all bars lift; "guide" rises 0.00 -> 1.00!
    s2 = {'hdr': {'text': bi('A formula that adds 1 · same documents', '加 1 的公式 · 同样的文档'), 'fill': YELLOW}}
    s2.update(set_idf(idf_sk, [YELLOW, TEAL, TEAL, TEAL, TEAL]))
    sc.change(
        bi(f'Use a formula that adds 1, on the same documents: “guide” rises from {idf_ir[0]:.2f} to {idf_sk[0]:.2f} and counts again.',
           f'同样的文档换一个加 1 的公式：“指南”从 {idf_ir[0]:.2f} 升到 {idf_sk[0]:.2f}，又算数了。'),
        s2,
    )

    # Step 3: Return to pure-log, then add 4 "satellite" docs and refit (N=8) -> satellite plunges 1.39 -> 0.47, orbit jumps 0.69 -> 1.39!
    s3 = {'hdr': {'text': bi('First formula · 4 more satellite documents',
                             '第一个公式 · 多了 4 篇卫星文档'), 'fill': YELLOW}}
    s3.update(set_idf(idf_sh, [BLUE, PURPLE, YELLOW, RED, PURPLE]))
    sc.change(
        bi(f'First formula again, plus 4 satellite documents: “satellite” is common now, {idf_sh[3]:.2f}; “orbit” rises to {idf_sh[2]:.2f}.',
           f'回到第一个公式，再加 4 篇卫星文档：“卫星”变常见了，只剩 {idf_sh[3]:.2f}；“轨道”升到 {idf_sh[2]:.2f}。'),
        s3,
    )

    # Step 4: Even "guide" rises from 0.00 to 0.69 though the original 4 docs never changed!
    s4 = {'hdr': {'text': bi('Old documents unchanged, every weight moved',
                             '旧文档没改，权重全变了'), 'fill': YELLOW}}
    s4.update(set_idf(idf_sh, [YELLOW, PURPLE, TEAL, RED, PURPLE]))
    sc.change(
        bi(f'Even “guide” moves from {idf_ir[0]:.2f} to {idf_sh[0]:.2f}: the first 4 documents did not change, but the collection did.',
           f'连“指南”也从 {idf_ir[0]:.2f} 变成 {idf_sh[0]:.2f}：原来的文档没改，但文档集合变了。'),
        s4,
    )

    # Step 5: Takeaway
    s5 = {'hdr': {'fill': WHITE}, 'take-box': {'o': 1}, 'take-txt': {'o': 1}}
    s5.update(set_idf(idf_sh, [BLUE, PURPLE, TEAL, RED, PURPLE]))
    sc.change(
        bi('So write down which formula and which documents set the weights, and do not mix old weights with new ones.',
           '所以要记下权重用的是哪个公式、哪批文档，新旧权重不要混着用。'),
        s5,
    )

    return sc


dims = {'idf-formula-and-corpus-shift': scene_idf_formula_and_corpus_shift().write(OUT, 'idf-formula-and-corpus-shift')}
print(json.dumps(dims))
