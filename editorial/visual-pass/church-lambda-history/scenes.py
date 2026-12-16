import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'church-lambda-history'
dims = {}


def scene_confluence_vs_nontermination():
    sc = Scene(bi('One unique answer, yet one path never stops',
                  '结果唯一，但选错路径会永不停止'), h=260)

    # Top starting expression box
    sc.rect('top-box', 120, 18, 160, 36, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.text('top-txt', 200, 18 + 18 + 5, '(λz.a) Ω', size=16, color=WHITE, weight=700, o=0)

    # Left branch: outer reduction -> normal form a
    sc.arrow('arr-l', 155, 56, 98, 134, color=TEAL, width=2.2, o=0)
    sc.text('lbl-l', 82, 96, bi('outer first', '先算外层'), size=13, color=TEAL, weight=600, o=0)
    sc.rect('left-box', 32, 138, 132, 42, fill='#172136', stroke=TEAL, sw=1.8, rx=7, o=0)
    sc.text('left-txt', 98, 138 + 21 + 5, bi('answer: a ✓', '结果：a ✓'), size=15, color=TEAL, weight=700, o=0)

    # Right branch: inner reduction on Omega reproduces (λz.a) Ω
    sc.arrow('arr-r', 245, 56, 302, 134, color=RED, width=2.2, o=0)
    sc.text('lbl-r', 318, 96, bi('inner Ω first', '先算内层 Ω'), size=13, color=RED, weight=600, o=0)
    sc.rect('right-box', 228, 138, 148, 42, fill='#172136', stroke=RED, sw=1.8, rx=7, o=0)
    sc.text('right-txt', 302, 138 + 21 + 5, bi('(λz.a) Ω ✗', '(λz.a) Ω ✗'), size=15, color=RED, weight=700, o=0)

    # Self-loop arc below right box showing Ω -> Ω repeats forever
    sc.path('loop-arc', 'M 274 182 C 274 222, 330 222, 330 182', stroke=RED, width=2.0, o=0)
    sc.text('loop-lbl', 302, 234, bi('repeats Ω forever', 'Ω 原样重复'), size=13, color=RED, weight=600, o=0)

    # Confluence join arrow from right box across to left box
    sc.arrow('arr-join', 224, 159, 168, 159, color=TEAL, width=2.2, dash='4 3', o=0)
    sc.text('lbl-join', 196, 204, bi('outer rule joins', '改算外层即汇合'), size=13, color=TEAL, weight=600, o=0)

    # Step 1: Show starting expression (λz.a) Ω
    sc.step(bi('Small example: (λz.a) Ω. The outer rule λz.a ignores its input and gives a. Ω is a piece that rewrites into itself.',
               '小例子：(λz.a) Ω。外层规则 λz.a 不理会输入，直接给出 a。Ω 是一个化简后又变回自己的式子。'),
            top__box={'o': 1, 'stroke': YELLOW},
            top__txt={'o': 1, 'fill': YELLOW})

    # Step 2: Outer reduction drops Ω and immediately yields normal form a
    sc.step(bi('Applying the outer rule first throws Ω away unused and reaches the final answer a in 1 step.',
               '先用外层规则，Ω 会被原封不动地丢掉，只要 1 步就得到最终结果 a。'),
            top__box={'stroke': BLUE},
            top__txt={'fill': WHITE},
            arr__l={'o': 1, 'stroke': YELLOW},
            lbl__l={'o': 1, 'fill': YELLOW},
            left__box={'o': 1, 'stroke': YELLOW},
            left__txt={'o': 1, 'fill': YELLOW})

    # Step 3: Inner reduction on Ω reproduces the exact same expression forever
    sc.step(bi('Rewriting Ω first gives back the same expression, so a path that keeps choosing this step never stops.',
               '先化简里面的 Ω，一步之后得到的还是 (λz.a) Ω。一直这样选下去，就永远停不下来。'),
            arr__l={'stroke': TEAL},
            lbl__l={'fill': TEAL},
            left__box={'stroke': TEAL},
            left__txt={'fill': TEAL},
            arr__r={'o': 1, 'stroke': YELLOW},
            lbl__r={'o': 1, 'fill': YELLOW},
            right__box={'o': 1, 'stroke': YELLOW},
            right__txt={'o': 1, 'fill': YELLOW},
            loop__arc={'o': 1, 'stroke': YELLOW},
            loop__lbl={'o': 1, 'fill': YELLOW})

    # Step 4: Confluence — from any finite detour on the right, outer reduction joins at a
    sc.step(bi('Even after any finite number of Ω steps, switching to the outer rule still ends at the same answer a.',
               '就算先对 Ω 走了有限的若干步，只要改用外层规则，还是会得到同一个结果 a。'),
            arr__r={'stroke': RED},
            lbl__r={'fill': RED},
            right__box={'stroke': RED},
            right__txt={'fill': RED},
            loop__arc={'stroke': RED},
            loop__lbl={'fill': RED},
            arr__join={'o': 1, 'stroke': YELLOW},
            lbl__join={'o': 1, 'fill': YELLOW},
            left__box={'stroke': YELLOW})

    # Step 5: Takeaway
    sc.step(bi('In this example, every finite path can still reach the one answer a, yet a path that keeps choosing Ω never stops.',
               '在这个例子里，每条有限的路径都还能走到唯一的结果 a，但一直选 Ω 的那条路永远不会停。'),
            arr__join={'stroke': TEAL},
            lbl__join={'fill': TEAL},
            left__box={'stroke': TEAL})

    return sc


dims['confluence-vs-nontermination'] = scene_confluence_vs_nontermination().write(OUT, 'confluence-vs-nontermination')
print(json.dumps(dims))
