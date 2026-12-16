import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('cdcl')
result = ns['result']

assert result['verdict'] == 'SAT'
assert result['learned'] == ((-4, -1),)

bj_ev = next(e for e in result['events'] if e[0] == 'backjump')
src_lvl, tgt_lvl = bj_ev[1], bj_ev[2]
assert (src_lvl, tgt_lvl) == (3, 1)

n_dec = result['decisions']
n_conf = result['conflicts']
n_res = result['resolutions']

OUT = R / 'public' / 'anim' / 'cdcl'


def scene_uip_learn_and_backjump():
    sc = Scene(bi('Explain the conflict, then jump back',
                  '找出冲突瓶颈，学子句并跨层回跳'), h=266)

    # Columns: L1=45, L2=103, L3=161, UIP=225, Split=291, Conflict=355 (box w=50)
    # Implication arrows (drawn before boxes and texts)
    sc.arrow('e-14', 70, 56, 200, 72, stroke=GREY, width=1.9, o=0)
    sc.arrow('e-34', 186, 94, 200, 82, stroke=GREY, width=1.9, o=0)
    sc.arrow('e-45', 250, 70, 266, 46, stroke=GREY, width=1.9, o=0)
    sc.arrow('e-46', 250, 82, 266, 106, stroke=GREY, width=1.9, o=0)
    sc.arrow('e-5c', 316, 46, 330, 70, stroke=GREY, width=1.9, o=0)
    sc.arrow('e-6c', 316, 106, 330, 82, stroke=GREY, width=1.9, o=0)
    sc.arrow('e-1c', 70, 48, 330, 66, stroke=GREY, width=1.4, dash='3 3', o=0)

    # Backjump arc jumping from L3 over L2 (x2) back to L1 (x4=0)
    sc.path('bj-arc', 'M 161 116 Q 115 178 72 142', stroke=YELLOW, width=2.3, dash='4 3', o=0)

    # Node boxes (all rects before texts)
    sc.rect('x1-box', 20, 42, 50, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=6, o=0)
    sc.rect('nx4-box', 20, 124, 52, 28, fill='#172136', stroke=TEAL, sw=2.0, rx=6, o=0)
    sc.rect('x2-box', 78, 124, 50, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=6, o=0)
    sc.rect('x3-box', 136, 86, 50, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=6, o=0)
    sc.rect('x4-box', 200, 62, 50, 28, fill='#172136', stroke=BLUE, sw=2.0, rx=6, o=0)
    sc.rect('x5-box', 266, 26, 50, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=6, o=0)
    sc.rect('x6-box', 266, 98, 50, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=6, o=0)
    sc.rect('cf-box', 330, 62, 50, 28, fill='#2a1a22', stroke=RED, sw=1.9, rx=6, o=0)

    # Learned clause pill & bottom takeaway bar
    sc.rect('lrn-box', 150, 170, 230, 30, fill='#172136', stroke=TEAL, sw=1.7, rx=7, o=0)
    sc.rect('bar', 20, 214, 360, 34, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)

    # Level headers
    sc.text('lv-1', 45, 24, 'L1', size=13, fill=GREY, weight=700, o=0)
    sc.text('lv-2', 103, 24, 'L2', size=13, fill=GREY, weight=700, o=0)
    sc.text('lv-3', 161, 24, 'L3', size=13, fill=GREY, weight=700, o=0)

    # Node texts
    sc.text('x1-txt', 45, 61, 'x₁=1', size=13, fill=WHITE, weight=700, o=0)
    sc.text('nx4-txt', 46, 143, 'x₄=0 ✓', size=13, fill=TEAL, weight=700, o=0)
    sc.text('x2-txt', 103, 143, 'x₂=1', size=13, fill=WHITE, weight=700, o=0)
    sc.text('x3-txt', 161, 105, 'x₃=1', size=13, fill=WHITE, weight=700, o=0)
    sc.text('x4-txt', 225, 81, 'x₄=1', size=13, fill=WHITE, weight=700, o=0)
    sc.text('x5-txt', 291, 45, 'x₅=1', size=13, fill=WHITE, weight=700, o=0)
    sc.text('x6-txt', 291, 117, 'x₆=1', size=13, fill=WHITE, weight=700, o=0)
    sc.text('cf-txt', 355, 81, 'C₃ ✗', size=13, fill=RED, weight=700, o=0)

    sc.text('lrn-txt', 265, 190,
            bi('Learned: ¬x₄ ∨ ¬x₁', '学习子句：¬x₄ ∨ ¬x₁'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('bar-txt', 200, 236,
            bi(f'Solved in {n_dec} decisions, {n_conf} conflict ✓',
               f'共 {n_dec} 次决策、{n_conf} 次冲突找到满足解 ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Three decisions at L1, L2, L3
    sc.change(bi('In this small example, the solver tentatively chooses x₁, x₂, and x₃ true at decision levels 1, 2, and 3.',
                 '在这个小例子里，求解器在第 1、2、3 决策层依次试选 x₁、x₂、x₃ 为真。'), {
        'lv-1': {'o': 1}, 'lv-2': {'o': 1}, 'lv-3': {'o': 1},
        'x1-box': {'o': 1, 'stroke': YELLOW}, 'x1-txt': {'o': 1, 'fill': YELLOW},
        'x2-box': {'o': 1, 'stroke': YELLOW}, 'x2-txt': {'o': 1, 'fill': YELLOW},
        'x3-box': {'o': 1, 'stroke': YELLOW}, 'x3-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Implication chain from x1, x3 -> x4 -> (x5, x6) -> conflict C3; x2 unconnected
    sc.change(bi('Together x₁ and x₃ force x₄, which forces x₅ and x₆ and breaks clause C₃—while x₂ plays no part.',
                 'x₁ 与 x₃ 共同迫使 x₄ 为真，进而推出 x₅ 和 x₆ 使 C₃ 冲突；x₂ 完全未参与。'), {
        'x1-box': {'stroke': BLUE}, 'x1-txt': {'fill': WHITE},
        'x2-box': {'stroke': DIM}, 'x2-txt': {'fill': GREY},
        'x3-box': {'stroke': BLUE}, 'x3-txt': {'fill': WHITE},
        'e-14': {'o': 1}, 'e-34': {'o': 1}, 'e-45': {'o': 1}, 'e-46': {'o': 1},
        'e-5c': {'o': 1, 'stroke': YELLOW}, 'e-6c': {'o': 1, 'stroke': YELLOW}, 'e-1c': {'o': 1},
        'x4-box': {'o': 1}, 'x4-txt': {'o': 1},
        'x5-box': {'o': 1}, 'x5-txt': {'o': 1},
        'x6-box': {'o': 1}, 'x6-txt': {'o': 1},
        'cf-box': {'o': 1, 'stroke': YELLOW}, 'cf-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Reverse resolution meets at first UIP x4, learning ~x4 v ~x1
    sc.change(bi(f'Tracing {n_res} resolution steps back meets at bottleneck x₄, deriving permanent rule ¬x₄ ∨ ¬x₁.',
                 f'从冲突逆向归结 {n_res} 步汇合于瓶颈 x₄，导出永久有效的新子句 ¬x₄ ∨ ¬x₁。'), {
        'e-5c': {'stroke': RED}, 'e-6c': {'stroke': RED},
        'cf-box': {'stroke': RED}, 'cf-txt': {'fill': RED},
        'x4-box': {'stroke': YELLOW, 'fill': '#28261a'},
        'x4-txt': {'fill': YELLOW},
        'lrn-box': {'o': 1, 'stroke': YELLOW},
        'lrn-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Backjump from level 3 straight to level 1 (skipping x2) and force x4 = 0
    dim_l3 = {k: {'o': 0.25} for k in (
        'x2-box', 'x2-txt', 'x3-box', 'x3-txt', 'x4-box', 'x4-txt',
        'x5-box', 'x5-txt', 'x6-box', 'x6-txt', 'cf-box', 'cf-txt',
        'e-14', 'e-34', 'e-45', 'e-46', 'e-5c', 'e-6c', 'e-1c',
    )}
    dim_l3.update({
        'x4-box': {'stroke': GREY, 'fill': '#172136', 'o': 0.25},
        'x4-txt': {'fill': GREY, 'o': 0.25},
        'lrn-box': {'stroke': TEAL}, 'lrn-txt': {'fill': TEAL},
        'bj-arc': {'o': 1},
        'nx4-box': {'o': 1, 'stroke': YELLOW},
        'nx4-txt': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Backjump from level {src_lvl} straight to level {tgt_lvl}—skipping x₂—where the new rule forces x₄ false.',
                 f'从第 {src_lvl} 层直接跨过 x₂ 回跳到第 {tgt_lvl} 层，新子句当场迫使 x₄ 取假。'), dim_l3)

    # Step 5: Takeaway
    sc.change(bi(f'In {n_dec} decisions and {n_conf} conflict, CDCL finds a model: learning why a branch failed skips wasted retries.',
                 f'共经 {n_dec} 次决策和 {n_conf} 次冲突便找到解：学出冲突原因能跨过无关分支。'), {
        'bj-arc': {'stroke': TEAL},
        'x1-box': {'stroke': TEAL}, 'x1-txt': {'fill': TEAL},
        'nx4-box': {'stroke': TEAL}, 'nx4-txt': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims = {'uip-learn-and-backjump': scene_uip_learn_and_backjump().write(OUT, 'uip-learn-and-backjump')}
print(json.dumps(dims))
