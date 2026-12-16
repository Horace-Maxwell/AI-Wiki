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
    sc = Scene(bi('Matching two terms without extra guesses',
                  '不作多余猜测，让两份符号项合一'), h=246)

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
               'parcel(   参数 1   ,   参数 2   ,   参数 3   )'),
            size=13, fill=GREY, weight=700, o=0)

    top_init = ('X', 'wrap(Y)', 'Y')
    bot_init = ('wrap(Z)', 'X', 'a')
    for i in range(n_args):
        sc.text(f'tt-{i}', cx[i], 68, top_init[i], size=14, fill=WHITE, weight=700, o=0)
        sc.text(f'bt-{i}', cx[i], 140, bot_init[i], size=14, fill=WHITE, weight=700, o=0)

    sc.text('bar-txt', 200, 206,
            bi('Substitution σ: (empty)', '当前替换 σ：（空）'),
            size=13, fill=GREY, weight=700, o=0)

    # Step 1: Decompose parcel into 3 paired argument equations
    s1 = {'hdr': {'o': 1}, 'bar': {'o': 1}, 'bar-txt': {'o': 1}}
    for i in range(n_args):
        s1[f't-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'b-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'tt-{i}'] = {'o': 1}
        s1[f'bt-{i}'] = {'o': 1}
        s1[f'eq-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Both descriptions start with parcel, so decomposing aligns their {n_args} argument slots into paired equations.',
                 f'两份描述的外层构造符都是 parcel，拆开后 {n_args} 个对应参数槽对齐成方程组。'), s1)

    # Step 2: Slot 1 binds X -> wrap(Z), updating X in bottom slot 2
    sc.change(bi('Slot 1 binds X to wrap(Z), replacing X in slot 2 so slot 2 now compares wrap(Y) with wrap(Z).',
                 '参数 1 把 X 绑定为 wrap(Z)，参数 2 下方的 X 同步变为 wrap(Z)，与 wrap(Y) 对齐。'), {
        't-0': {'stroke': YELLOW}, 'b-0': {'stroke': YELLOW}, 'eq-0': {'stroke': TEAL, 'dash': ''},
        't-1': {'stroke': BLUE}, 'b-1': {'stroke': YELLOW}, 'eq-1': {'stroke': GREY},
        't-2': {'stroke': BLUE}, 'b-2': {'stroke': BLUE}, 'eq-2': {'stroke': GREY},
        'tt-0': {'text': 'wrap(Z)', 'fill': YELLOW},
        'bt-1': {'text': 'wrap(Z)', 'fill': YELLOW},
        'bar': {'stroke': YELLOW},
        'bar-txt': {'text': bi('σ:  X ↦ wrap(Z)', '当前替换 σ：X ↦ wrap(Z)'), 'fill': YELLOW},
    })

    # Step 3: Slot 2 peels wrap and binds Y -> Z, updating Y in top slot 3
    sc.change(bi('Slot 2 peels off wrap to bind Y to Z, turning Y in slot 3 into Z so slot 3 compares Z with a.',
                 '参数 2 拆开 wrap 把 Y 绑定为 Z，参数 3 上方的 Y 同步变为 Z，与常量 a 对齐。'), {
        't-0': {'stroke': TEAL}, 'b-0': {'stroke': TEAL}, 'tt-0': {'fill': WHITE},
        't-1': {'stroke': YELLOW}, 'b-1': {'stroke': YELLOW}, 'eq-1': {'stroke': TEAL, 'dash': ''},
        'tt-1': {'text': 'wrap(Z)', 'fill': YELLOW}, 'bt-1': {'fill': WHITE},
        't-2': {'stroke': YELLOW}, 'tt-2': {'text': 'Z', 'fill': YELLOW},
        'bar': {'stroke': YELLOW},
        'bar-txt': {'text': bi('σ:  X ↦ wrap(Z),  Y ↦ Z',
                               '当前替换 σ：X ↦ wrap(Z)，Y ↦ Z'), 'fill': YELLOW},
    })

    # Step 4: Slot 3 binds Z -> a and composes into X and Y -> all slots match wrap(a), wrap(a), a!
    sc.change(bi('Slot 3 binds Z to a and composes backward: X becomes wrap(a) and Y becomes a, making all slots match.',
                 '参数 3 绑定 Z ↦ a 并合成更新旧绑定：X 变为 wrap(a)、Y 变为 a，上下完全一致。'), {
        't-1': {'stroke': TEAL}, 'b-1': {'stroke': TEAL},
        't-2': {'stroke': YELLOW}, 'b-2': {'stroke': YELLOW}, 'eq-2': {'stroke': TEAL, 'dash': ''},
        'tt-0': {'text': 'wrap(a)', 'fill': YELLOW},
        'bt-0': {'text': 'wrap(a)', 'fill': YELLOW},
        'tt-1': {'text': 'wrap(a)', 'fill': YELLOW},
        'bt-1': {'text': 'wrap(a)', 'fill': YELLOW},
        'tt-2': {'text': 'a', 'fill': YELLOW},
        'bt-2': {'fill': YELLOW},
        'bar': {'stroke': YELLOW},
        'bar-txt': {'text': bi('Composed σ:  X ↦ wrap(a),  Y ↦ a,  Z ↦ a',
                               '合成替换 σ：X ↦ wrap(a)，Y ↦ a，Z ↦ a'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    s5 = {'bar': {'stroke': TEAL},
          'bar-txt': {'text': bi(f'MGU ({n_bind} bindings): X↦wrap(a), Y↦a, Z↦a ✓',
                                 f'最一般合一子（{n_bind} 次绑定）：X↦wrap(a)，Y↦a，Z↦a ✓'),
                      'fill': TEAL}}
    for i in range(n_args):
        s5[f't-{i}'] = {'stroke': TEAL}
        s5[f'b-{i}'] = {'stroke': TEAL}
        s5[f'tt-{i}'] = {'fill': TEAL}
        s5[f'bt-{i}'] = {'fill': TEAL}
    sc.change(bi(f'In {n_steps} equation steps and {n_bind} bindings, unification aligns both sides while fixing only what equality requires.',
                 f'经 {n_steps} 步方程处理与 {n_bind} 次绑定，合一让两侧一致，且只固定等式真正要求的部分。'), s5)

    return sc


dims = {'parcel-term-unification': scene_parcel_term_unification().write(OUT, 'parcel-term-unification')}
print(json.dumps(dims))
