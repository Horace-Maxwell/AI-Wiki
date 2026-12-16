import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('unification')
EQUATIONS = ns['EQUATIONS']
result = ns['result']
show_substitution = ns['show_substitution']

assert result['status'] == 'unified'
sub_str = show_substitution(result['substitution'])
assert sub_str == {('query', 'X'): 'wrap(a)', ('query', 'Y'): 'a', ('query', 'Z'): 'a'}

n_args = len(EQUATIONS[0][0][2])
n_steps = result['steps']
n_bind = result['bindings']
assert (n_args, n_steps, n_bind) == (3, 5, 3)

OUT = R / 'public' / 'anim' / 'unification'


def scene_parcel_term_unification():
    sc = Scene(bi('Making two descriptions agree',
                  '让两份描述互相一致'), h=246)

    sx = [24, 148, 272]
    cx = [x + 52 for x in sx]

    # Alignment connectors between top and bottom argument slots
    for i in range(n_args):
        sc.line(f'eq-{i}', cx[i], 80, cx[i], 118, stroke=GREY, width=2.0, dash='3 3', o=0)

    # Top and bottom slot boxes + substitution bar (all rects before texts)
    for i in range(n_args):
        sc.rect(f't-{i}', sx[i], 46, 104, 34, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
        sc.rect(f'b-{i}', sx[i], 118, 104, 34, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)

    sc.rect('bar', 20, 182, 360, 38, fill='#172136', stroke=DIM, sw=1.6, rx=7, o=0)

    # Texts
    sc.text('hdr', 200, 26,
            bi('parcel(   slot 1   ,   slot 2   ,   slot 3   )',
               'parcel(   位置 1   ,   位置 2   ,   位置 3   )'),
            size=13, fill=GREY, weight=700, o=0)

    top_init = ('X', 'wrap(Y)', 'Y')
    bot_init = ('wrap(Z)', 'X', 'a')
    for i in range(n_args):
        sc.text(f'tt-{i}', cx[i], 68, top_init[i], size=14, fill=WHITE, weight=700, o=0)
        sc.text(f'bt-{i}', cx[i], 140, bot_init[i], size=14, fill=WHITE, weight=700, o=0)

    sc.text('bar-txt', 200, 206,
            bi('Decided so far: nothing', '目前已确定：无'),
            size=13, fill=GREY, weight=700, o=0)

    # Step 1: Decompose parcel into 3 paired argument equations
    s1 = {'hdr': {'o': 1}, 'bar': {'o': 1}, 'bar-txt': {'o': 1}}
    for i in range(n_args):
        s1[f't-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'b-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'tt-{i}'] = {'o': 1}
        s1[f'bt-{i}'] = {'o': 1}
        s1[f'eq-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Made-up example: two parcel descriptions with unknowns X, Y, Z (a is fixed). Line up their {n_args} slots.',
                 f'虚构例子：两份包裹描述，X、Y、Z 是未知量（a 是确定的）。把 {n_args} 个位置一一对齐。'), s1)

    # Step 2: Slot 1 binds X -> wrap(Z), updating X in bottom slot 2
    sc.change(bi('Slot 1 says X must equal wrap(Z). So the X in slot 2 becomes wrap(Z), and slot 2 compares wrap(Y) with wrap(Z).',
                 '位置 1 要求 X = wrap(Z)，所以位置 2 里的 X 也换成 wrap(Z)，现在比的是 wrap(Y) 和 wrap(Z)。'), {
        't-0': {'stroke': YELLOW}, 'b-0': {'stroke': YELLOW}, 'eq-0': {'stroke': TEAL, 'dash': ''},
        't-1': {'stroke': BLUE}, 'b-1': {'stroke': YELLOW}, 'eq-1': {'stroke': GREY},
        't-2': {'stroke': BLUE}, 'b-2': {'stroke': BLUE}, 'eq-2': {'stroke': GREY},
        'tt-0': {'text': 'wrap(Z)', 'fill': YELLOW},
        'bt-1': {'text': 'wrap(Z)', 'fill': YELLOW},
        'bar': {'stroke': YELLOW},
        'bar-txt': {'text': bi('Decided: X = wrap(Z)', '已确定：X = wrap(Z)'), 'fill': YELLOW},
    })

    # Step 3: Slot 2 peels wrap and binds Y -> Z, updating Y in top slot 3
    sc.change(bi('Slot 2 has wrap on both sides, so it needs Y = Z. The Y in slot 3 becomes Z, and slot 3 compares Z with a.',
                 '位置 2 两边都包着 wrap，剩下要求 Y = Z；于是位置 3 里的 Y 换成 Z，比的是 Z 和 a。'), {
        't-0': {'stroke': TEAL}, 'b-0': {'stroke': TEAL}, 'tt-0': {'fill': WHITE},
        't-1': {'stroke': YELLOW}, 'b-1': {'stroke': YELLOW}, 'eq-1': {'stroke': TEAL, 'dash': ''},
        'tt-1': {'text': 'wrap(Z)', 'fill': YELLOW}, 'bt-1': {'fill': WHITE},
        't-2': {'stroke': YELLOW}, 'tt-2': {'text': 'Z', 'fill': YELLOW},
        'bar': {'stroke': YELLOW},
        'bar-txt': {'text': bi('Decided: X = wrap(Z),  Y = Z',
                               '已确定：X = wrap(Z)，Y = Z'), 'fill': YELLOW},
    })

    # Step 4: Slot 3 binds Z -> a and composes into X and Y -> all slots match wrap(a), wrap(a), a!
    sc.change(bi('Slot 3 needs Z = a. Going back, X becomes wrap(a) and Y becomes a, so every slot matches.',
                 '位置 3 要求 Z = a。回头更新：X 变成 wrap(a)，Y 变成 a，每个位置都对上了。'), {
        't-1': {'stroke': TEAL}, 'b-1': {'stroke': TEAL},
        't-2': {'stroke': YELLOW}, 'b-2': {'stroke': YELLOW}, 'eq-2': {'stroke': TEAL, 'dash': ''},
        'tt-0': {'text': 'wrap(a)', 'fill': YELLOW},
        'bt-0': {'text': 'wrap(a)', 'fill': YELLOW},
        'tt-1': {'text': 'wrap(a)', 'fill': YELLOW},
        'bt-1': {'text': 'wrap(a)', 'fill': YELLOW},
        'tt-2': {'text': 'a', 'fill': YELLOW},
        'bt-2': {'fill': YELLOW},
        'bar': {'stroke': YELLOW},
        'bar-txt': {'text': bi('Decided: X = wrap(a),  Y = a,  Z = a',
                               '已确定：X = wrap(a)，Y = a，Z = a'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    s5 = {'bar': {'stroke': TEAL},
          'bar-txt': {'text': bi('Answer: X = wrap(a), Y = a, Z = a ✓',
                                 '答案：X = wrap(a)，Y = a，Z = a ✓'),
                      'fill': TEAL}}
    for i in range(n_args):
        s5[f't-{i}'] = {'stroke': TEAL}
        s5[f'b-{i}'] = {'stroke': TEAL}
        s5[f'tt-{i}'] = {'fill': TEAL}
        s5[f'bt-{i}'] = {'fill': TEAL}
    sc.change(bi(f'Just {n_bind} choices made the two descriptions identical, fixing only what the match required.',
                 f'只做了 {n_bind} 个决定，两份描述就完全一致，只固定了匹配真正需要的部分。'), s5)

    return sc


dims = {'parcel-term-unification': scene_parcel_term_unification().write(OUT, 'parcel-term-unification')}
print(json.dumps(dims))
