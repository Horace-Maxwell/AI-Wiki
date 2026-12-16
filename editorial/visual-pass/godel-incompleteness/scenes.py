import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'godel-incompleteness'
dims = {}


def scene_relative_incompleteness_f_to_fplus():
    sc = Scene(bi('Why "unprovable" depends on your rule set',
                  '为什么“不可证”取决于选了哪套规则'), h=274)

    # All rects created first
    sc.rect('b-lang', 16, 26, 368, 170, fill='#131d31', stroke=DIM, sw=1.4, rx=10, o=0)
    sc.rect('b-prov', 28, 60, 130, 122, fill='#172642', stroke=BLUE, sw=1.6, rx=8, o=0)
    sc.rect('bar', 16, 214, 368, 42, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)

    # Ghost boundary marking original F after expansion to F + G
    sc.line('ln-old-f', 158, 62, 158, 180, color=BLUE, sw=1.3, dash='3 3', o=0)

    # Sentence dots: G, not-G, and new G* for F + G
    sc.circle('d-g', 180, 118, 5, fill=YELLOW, o=0)
    sc.circle('d-ng', 276, 154, 5, fill=RED, o=0)
    sc.circle('d-g2', 276, 102, 5, fill=PURPLE, o=0)

    # Labels (7 short labels total)
    sc.text('h-lang', 200, 47,
            bi('Statements about numbers', '关于自然数的算术陈述'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('t-prov', 93, 82,
            bi('Proved in F', '规则集 F 可证'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('t-out', 316, 74,
            bi('Unproved', '尚未证明'),
            size=13, color=GREY, weight=700, o=0)

    sc.text('t-g', 192, 122, 'G', size=13, color=YELLOW, anchor='start', weight=700, o=0)
    sc.text('t-ng', 288, 158, bi('not-G', '非 G'),
            size=13, color=RED, anchor='start', weight=700, o=0)
    sc.text('t-g2', 288, 106, bi('new G*', '新陈述 G*'),
            size=13, color=PURPLE, anchor='start', weight=700, o=0)

    sc.text('bt', 200, 214 + 21 + 5,
            bi('"Unprovable" is always relative to a chosen rule set',
               '“不可证”总是相对于所选的那套规则与假设'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Rule set F and sentence G saying F has no proof of G
    sc.change(bi('Take an arithmetic rule set F. Coding proofs as numbers lets us build a statement G that says, via numbers, "F has no proof of G."',
                 '先选一套算术规则集 F。把证明过程编码成自然数后，可以构造出一句用数表达“F 里没有 G 的证明”的陈述 G。'), {
        'b-lang': {'o': 1}, 'h-lang': {'o': 1},
        'b-prov': {'o': 1}, 't-prov': {'o': 1}, 't-out': {'o': 1},
        'd-g': {'o': 1, 'fill': YELLOW}, 't-g': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Neither G nor not-G lies inside Proved in F under Gödel's assumptions
    sc.change(bi('If F meets Gödel’s 1931 consistency assumptions (stronger than just no direct clash), F can prove neither G nor not-G.',
                 '只要 F 满足哥德尔 1931 年原证的一致性假设（比单纯无矛盾稍强），F 就既证不出 G，也证不出“非 G”。'), {
        'd-g': {'fill': YELLOW}, 't-g': {'fill': YELLOW},
        'd-ng': {'o': 1, 'fill': YELLOW}, 't-ng': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Add G as a new starting rule -> F expands into F + G, proving G
    sc.change(bi('What if we add G as a new starting rule, making F + G? Now G is proved right away! That breaks nothing—we changed which rule set we mean.',
                 '要是直接把 G 加成新公理，组成扩展系统 F + G 呢？G 立刻就能获证！这不违背定理，因为“在哪套规则里”已经变了。'), {
        'd-ng': {'fill': GREY}, 't-ng': {'fill': GREY},
        'ln-old-f': {'o': 1},
        'b-prov': {'width': 222, 'stroke': YELLOW},
        't-prov': {'fill': YELLOW, 'text': bi('Proved: F + G', 'F + G 中可证')},
        'd-g': {'fill': YELLOW},
        't-g': {'fill': YELLOW, 'text': '✓ G'},
    })

    # Step 4: If F + G still meets the conditions, a new unproved statement G* appears outside F + G
    sc.change(bi('And if the enlarged system F + G still meets the theorem’s conditions, the same method builds a brand-new statement G* outside its reach.',
                 '而只要扩展后的 F + G 依然满足定理条件，用同样办法又能造出一句它证不出的新陈述 G*。'), {
        'b-prov': {'stroke': TEAL}, 't-prov': {'fill': TEAL},
        'd-g': {'fill': TEAL}, 't-g': {'fill': TEAL},
        'd-g2': {'o': 1, 'fill': YELLOW}, 't-g2': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Incompleteness never bans proving a sentence forever; it says any rich enough rule set leaves questions open relative to those rules.',
                 '不完备定理不是说某句话永远不许证明，而是说任何足够强的规则集，都会留下相对于这套规则答不出的问题。'), {
        'd-g2': {'fill': PURPLE}, 't-g2': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['relative-incompleteness-f-to-fplus'] = scene_relative_incompleteness_f_to_fplus().write(
    OUT, 'relative-incompleteness-f-to-fplus')
print(json.dumps(dims))
