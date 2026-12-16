import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('automated-theorem-proving')
prove_unsat = ns['prove_unsat']
verify = ns['verify']

clauses = [{1}, {-1, 2}, {-2}]
unsat, proof = prove_unsat(clauses)
assert unsat is True and len(proof) == 3
assert verify(clauses, proof) is True

forged = [(0, 1, 1, ())]
assert verify([{1, 2}, {-1, -2}], forged) is False

n_clauses = len(clauses)
n_steps = len(proof)

OUT = R / 'public' / 'anim' / 'automated-theorem-proving'
dims = {}


def scene_resolution_and_certificate():
    sc = Scene(bi('Proving by contradiction and checking steps',
                  '反证归结与独立证书检查'), h=244)

    # Top 3 input clauses: [0] rain, [1] ~rain v wet, [2] ~wet (negated goal)
    sc.rect('c0-box', 14, 18, 76, 36, fill='#182b49', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('c0-txt', 52, 18 + 18 + 5, bi('rain', '下雨'), size=13, color=BLUE, weight=700, o=0)

    sc.rect('c1-box', 100, 18, 120, 36, fill='#182b49', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('c1-txt', 160, 18 + 18 + 5, bi('¬rain ∨ wet', '¬下雨 ∨ 地湿'), size=13, color=BLUE, weight=700, o=0)

    sc.rect('c2-box', 230, 18, 86, 36, fill='#231b36', stroke=PURPLE, sw=1.5, rx=6, o=0)
    sc.text('c2-txt', 273, 18 + 18 + 5, bi('¬wet', '反设：¬地湿'), size=13, color=PURPLE, weight=700, o=0)

    # First resolution: c0 + c1 -> wet
    sc.arrow('a-03', 56, 56, 102, 96, stroke=GREY, width=1.8, o=0)
    sc.arrow('a-13', 154, 56, 122, 96, stroke=GREY, width=1.8, o=0)
    sc.rect('c3-box', 72, 98, 84, 36, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
    sc.text('c3-txt', 114, 98 + 18 + 5, bi('wet', '推出：地湿'), size=13, color=WHITE, weight=700, o=0)

    # Final resolution: c3 + c2 -> empty clause (contradiction!)
    sc.arrow('a-3e', 120, 136, 168, 176, stroke=GREY, width=1.8, o=0)
    sc.arrow('a-2e', 266, 56, 198, 176, stroke=GREY, width=1.8, o=0)
    sc.rect('ce-box', 122, 178, 132, 38, fill='#142c2e', stroke=TEAL, sw=1.6, rx=7, o=0)
    sc.text('ce-txt', 188, 178 + 19 + 5, bi('✓ empty ⊥', '✓ 空子句 ⊥'), size=13, color=TEAL, weight=700, o=0)

    # Right side: independent checker catching a forged 2-pair jump
    sc.rect('fg-box', 284, 102, 102, 74, fill='#2b1922', stroke=RED, sw=1.5, rx=7, o=0)
    sc.text('fg-txt', 335, 102 + 37 + 5, bi('✗ 2 pairs', '✗ 消两对'), size=13, color=RED, weight=700, o=0)

    # Step 1: Two assumptions + negated goal
    sc.change(bi(f'Start with 2 assumptions (rain; rain implies wet) and flip the goal to not-wet ({n_clauses} clauses).',
                 f'放入 2 条假设（下雨；下雨则地湿），并把目标反设为“地不湿”（共 {n_clauses} 条子句）。'), {
        'c0-box': {'o': 1}, 'c0-txt': {'o': 1},
        'c1-box': {'o': 1}, 'c1-txt': {'o': 1},
        'c2-box': {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'},
        'c2-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Resolve rain with ~rain v wet -> wet
    sc.change(bi('Resolution cancels 1 opposite pair (rain and not-rain), leaving the new clause wet.',
                 '归结消去 1 对互补文字（“下雨”与“¬下雨”），推出新子句“地湿”。'), {
        'c2-box': {'stroke': PURPLE, 'fill': '#231b36'}, 'c2-txt': {'fill': PURPLE},
        'a-03': {'o': 1, 'stroke': YELLOW}, 'a-13': {'o': 1, 'stroke': YELLOW},
        'c3-box': {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'},
        'c3-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Resolve wet with ~wet -> empty clause contradiction
    sc.change(bi('Next, wet cancels against not-wet to leave an empty clause: a contradiction that proves wet.',
                 '再把“地湿”与“¬地湿”归结得到空子句 ⊥：矛盾出现，证明“地湿”必然成立。'), {
        'a-03': {'stroke': GREY}, 'a-13': {'stroke': GREY},
        'c3-box': {'stroke': BLUE, 'fill': '#172136'}, 'c3-txt': {'fill': WHITE},
        'a-3e': {'o': 1, 'stroke': YELLOW}, 'a-2e': {'o': 1, 'stroke': YELLOW},
        'ce-box': {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'},
        'ce-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Independent checker rejects forged step that cancels 2 pairs at once
    sc.change(bi('A separate checker replays each step and rejects any shortcut that cancels 2 pairs at once.',
                 '独立检查器逐条重算证书：试图一次消去 2 对互补文字的伪证会被直接拒绝。'), {
        'a-3e': {'stroke': TEAL}, 'a-2e': {'stroke': TEAL},
        'ce-box': {'stroke': TEAL, 'fill': '#142c2e'}, 'ce-txt': {'fill': TEAL},
        'fg-box': {'o': 1, 'stroke': YELLOW},
        'fg-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'Search can explore freely, because a tiny checker verifies the proof without trusting the search.',
                 f'搜索过程可以自由尝试，因为小巧的检查器无需信任搜索即可独立核验证书。'), {
        'fg-box': {'stroke': RED}, 'fg-txt': {'fill': RED},
        'a-03': {'stroke': TEAL}, 'a-13': {'stroke': TEAL},
        'c3-box': {'stroke': TEAL},
    })

    return sc


dims['resolution-and-certificate'] = scene_resolution_and_certificate().write(OUT, 'resolution-and-certificate')
print(json.dumps(dims))
