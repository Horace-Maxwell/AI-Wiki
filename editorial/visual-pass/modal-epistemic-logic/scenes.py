import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('modal-epistemic-logic')
Kripke = ns['Kripke']

worlds = ('w0', 'w1', 'w2')
blocks = {'Ada': (('w0', 'w1'), ('w2',)), 'Bo': (('w0',), ('w1', 'w2'))}
relations = {
    a: tuple((u, v) for block in parts for u in block for v in block)
    for a, parts in blocks.items()
}
model = Kripke(worlds, relations, {'sealed': ('w0', 'w1')})
p = ('p', 'sealed')
group = ('Ada', 'Bo')

n_worlds = len(model.worlds)
n_edges_before = sum(len(vs) for r in model.R.values() for vs in r.values())
ev_holds = model.holds(('e', group, p), 'w0')
aba_holds = model.holds(('k', 'Ada', ('k', 'Bo', p)), 'w0')
ck_before = model.holds(('c', group, p), 'w0')

updated = model.announce(p, 'w0')
n_worlds_after = len(updated.worlds)
n_edges_after = sum(len(vs) for r in updated.R.values() for vs in r.values())
ck_after = updated.holds(('c', group, p), 'w0')

assert (n_worlds, n_edges_before, n_worlds_after, n_edges_after) == (3, 10, 2, 6)
assert ev_holds is True and aba_holds is False and ck_before is False and ck_after is True

OUT = R / 'public' / 'anim' / 'modal-epistemic-logic'


def scene_epistemic_alternatives_chain():
    sc = Scene(bi('Everyone knows is not common knowledge',
                  '人人都知道不等于共同知识'), h=272)

    # Indistinguishability bridges first (Ada above w0-w1, Bo below w1-w2)
    sc.line('l-ada1', 68, 68, 68, 46, stroke=BLUE, width=2.0, o=0)
    sc.line('l-ada2', 68, 46, 200, 46, stroke=BLUE, width=2.0, o=0)
    sc.line('l-ada3', 200, 46, 200, 68, stroke=BLUE, width=2.0, o=0)

    sc.line('l-bo1', 200, 132, 200, 154, stroke=PURPLE, width=2.0, o=0)
    sc.line('l-bo2', 200, 154, 332, 154, stroke=PURPLE, width=2.0, o=0)
    sc.line('l-bo3', 332, 154, 332, 132, stroke=PURPLE, width=2.0, o=0)

    # World and verdict boxes second
    sc.rect('b-w0', 16, 68, 104, 64, fill='#172136', stroke=TEAL, sw=1.8, rx=7, o=0)
    sc.rect('b-w1', 148, 68, 104, 64, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-w2', 280, 68, 104, 64, fill='#172136', stroke=RED, sw=1.8, rx=7, o=0)

    sc.rect('b-ev', 16, 194, 178, 62, fill='#172136', stroke=TEAL, sw=1.7, rx=7, o=0)
    sc.rect('b-ck', 206, 194, 178, 62, fill='#172136', stroke=RED, sw=1.7, rx=7, o=0)

    # All texts third
    sc.text('t-ada', 134, 33,
            bi('Ada: w₀ ↔ w₁ (green)', 'Ada：w₀ ↔ w₁（均绿灯）'),
            size=13, fill=BLUE, weight=700, o=0)
    sc.text('t-bo', 266, 175,
            bi('Bo: w₁ ↔ w₂ (unsigned)', 'Bo：w₁ ↔ w₂（均未签字）'),
            size=13, fill=PURPLE, weight=700, o=0)

    sc.text('t-w0a', 68, 88, bi('w₀ (actual)', 'w₀（实际）'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-w0b', 68, 107, bi('sealed ✓', '已封好 ✓'), size=13, fill=TEAL, weight=700, o=0)
    sc.text('t-w0c', 68, 124, bi('green / sign', '绿灯 / 已签'), size=13, fill=GREY, weight=600, o=0)

    sc.text('t-w1a', 200, 88, 'w₁', size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-w1b', 200, 107, bi('sealed ✓', '已封好 ✓'), size=13, fill=TEAL, weight=700, o=0)
    sc.text('t-w1c', 200, 124, bi('green / none', '绿灯 / 未签'), size=13, fill=GREY, weight=600, o=0)

    sc.text('t-w2a', 332, 88, 'w₂', size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-w2b', 332, 107, bi('unsealed ✗', '未封好 ✗'), size=13, fill=RED, weight=700, o=0)
    sc.text('t-w2c', 332, 124, bi('red / none', '红灯 / 未签'), size=13, fill=GREY, weight=600, o=0)

    sc.text('t-ev1', 105, 217,
            bi('Everyone knows at w₀ ✓', '在 w₀ 人人都知道 ✓'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('t-ev2', 105, 240,
            bi('Ada & Bo each know ✓', 'Ada 与 Bo 各自确知 ✓'),
            size=13, fill=WHITE, weight=600, o=0)

    sc.text('t-ck1', 295, 217,
            bi('Ada knows Bo: False ✗', 'Ada 知 Bo 知：假 ✗'),
            size=13, fill=RED, weight=700, o=0)
    sc.text('t-ck2', 295, 240,
            bi('w₀ → w₁ → w₂ open !', '链 w₀ → w₁ → w₂ 可达 !'),
            size=13, fill=WHITE, weight=600, o=0)

    # Step 1: 3 worlds and 10 agent edges
    sc.change(bi(
        f'Ada and Bo check a display case, and {n_worlds} worlds are possible. Ada cannot tell w₀ from w₁; Bo cannot tell w₁ from w₂.',
        f'Ada 和 Bo 检查一个展柜，有 {n_worlds} 种可能的世界。Ada 分不清 w₀ 和 w₁；Bo 分不清 w₁ 和 w₂。',
    ), {
        'l-ada1': {'o': 1}, 'l-ada2': {'o': 1}, 'l-ada3': {'o': 1}, 't-ada': {'o': 1},
        'l-bo1': {'o': 1}, 'l-bo2': {'o': 1}, 'l-bo3': {'o': 1}, 't-bo': {'o': 1},
        'b-w0': {'o': 1, 'stroke': YELLOW}, 't-w0a': {'o': 1, 'fill': YELLOW},
        't-w0b': {'o': 1}, 't-w0c': {'o': 1},
        'b-w1': {'o': 1}, 't-w1a': {'o': 1}, 't-w1b': {'o': 1}, 't-w1c': {'o': 1},
        'b-w2': {'o': 1}, 't-w2a': {'o': 1}, 't-w2b': {'o': 1}, 't-w2c': {'o': 1},
    })

    # Step 2: At w0, both Ada and Bo individually know sealed
    sc.change(bi(
        'At actual world w₀, Ada allows only sealed worlds {w₀, w₁} and Bo allows only {w₀}, so everyone knows the case is sealed.',
        '在实际世界 w₀，Ada 允许的 {w₀, w₁} 均已封好，Bo 只允许 {w₀}，因此两人都知道展柜已封好。',
    ), {
        't-w0a': {'fill': WHITE},
        'b-w0': {'stroke': YELLOW}, 'b-w1': {'stroke': YELLOW},
        'l-ada1': {'stroke': YELLOW}, 'l-ada2': {'stroke': YELLOW}, 'l-ada3': {'stroke': YELLOW},
        'b-w2': {'o': 0.55}, 't-w2a': {'o': 0.55}, 't-w2b': {'o': 0.55}, 't-w2c': {'o': 0.55},
        'b-ev': {'o': 1, 'stroke': YELLOW}, 't-ev1': {'o': 1, 'fill': YELLOW}, 't-ev2': {'o': 1},
    })

    # Step 3: Two-hop chain w0 -> w1 -> w2 breaks nested and common knowledge
    sc.change(bi(
        'Follow Ada from w₀ to w₁, then Bo from w₁ to w₂, where the case is unsealed: Ada still allows that Bo does not know.',
        '从 w₀ 沿 Ada 走到 w₁，再沿 Bo 走到展柜未封好的 w₂：Ada 仍然觉得 Bo 可能不知道。',
    ), {
        'b-ev': {'stroke': TEAL}, 't-ev1': {'fill': TEAL},
        'b-w0': {'stroke': TEAL},
        'b-w2': {'o': 1, 'stroke': YELLOW},
        't-w2a': {'o': 1}, 't-w2b': {'o': 1, 'fill': YELLOW}, 't-w2c': {'o': 1},
        'l-bo1': {'stroke': YELLOW}, 'l-bo2': {'stroke': YELLOW}, 'l-bo3': {'stroke': YELLOW},
        't-bo': {'fill': YELLOW},
        'b-ck': {'o': 1, 'stroke': YELLOW}, 't-ck1': {'o': 1, 'fill': YELLOW}, 't-ck2': {'o': 1},
    })

    # Step 4: Public announcement of sealed deletes w2 -> 2 worlds, 6 edges, common knowledge holds
    sc.change(bi(
        f'Announcing publicly that the case is sealed removes w₂. Only {n_worlds_after} worlds remain, and common knowledge holds.',
        f'公开宣布展柜已封好，会去掉 w₂。只剩 {n_worlds_after} 个世界，共同知识成立。',
    ), {
        'l-ada1': {'stroke': BLUE}, 'l-ada2': {'stroke': BLUE}, 'l-ada3': {'stroke': BLUE},
        'b-w1': {'stroke': TEAL},
        'b-w2': {'stroke': RED, 'dash': '4 3', 'o': 0.25},
        't-w2a': {'o': 0.25}, 't-w2b': {'fill': RED, 'o': 0.25}, 't-w2c': {'o': 0.25},
        'l-bo1': {'stroke': RED, 'dash': '3 3', 'o': 0.25},
        'l-bo2': {'stroke': RED, 'dash': '3 3', 'o': 0.25},
        'l-bo3': {'stroke': RED, 'dash': '3 3', 'o': 0.25},
        't-bo': {'fill': GREY, 'o': 0.35},
        'b-ck': {'stroke': YELLOW},
        't-ck1': {'text': bi('After announce: 2 worlds', '公开公告后：剩 2 世界'), 'fill': YELLOW},
        't-ck2': {'text': bi('Common knowledge ✓', '共同知识成立 ✓')},
    })

    # Step 5: Takeaway
    sc.change(bi(
        'Everyone knowing is a one-step check. Common knowledge needs every longer chain of “she knows he knows…” to hold too.',
        '人人都知道只需检查一步。共同知识还要求更长的“她知道他知道……”链条都成立。',
    ), {
        'b-ck': {'stroke': TEAL}, 't-ck1': {'fill': TEAL},
    })

    return sc


dims = {'epistemic-alternatives-chain': scene_epistemic_alternatives_chain().write(OUT, 'epistemic-alternatives-chain')}
print(json.dumps(dims))
