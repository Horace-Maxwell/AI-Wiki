import itertools, json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('horn-clauses')
CNF = ns['CNF']
out = ns['out']
ask_literal = ns['ask_literal']

assert out['status'] == 'SAT'
assert out['model'] == (True, True, True, False, False, False)

q_nr = ask_literal(6, CNF, -4)
q_nt = ask_literal(6, CNF, -5)
assert q_nr['entailed'] is True and q_nr['consistent'] is True
assert q_nt['entailed'] is False and q_nt['countermodel'] == (True, True, True, False, True, True)

n_vars = len(out['model'])
n_forced = len(out['closure'])
n_models = sum(
    1 for vals in itertools.product((False, True), repeat=n_vars)
    if all(any(vals[abs(lit) - 1] == (lit > 0) for lit in cl) for cl in CNF)
)
assert (n_vars, n_forced, n_models) == (6, 3, 3)

OUT = R / 'public' / 'anim' / 'horn-clauses'


def scene_least_model_vs_forbidden():
    sc = Scene(bi('Off in the least model vs. truly forbidden',
                  '最小模型里为假与真正被规则禁止'), h=268)

    # Arrows / links (drawn before boxes and texts)
    sc.arrow('e-sm', 96, 56, 118, 56, stroke=GREY, width=2.0, o=0)
    sc.arrow('e-mc', 190, 52, 212, 52, stroke=GREY, width=2.0, o=0)
    sc.arrow('e-cm', 212, 62, 190, 62, stroke=DIM, width=1.5, dash='3 3', o=0)
    sc.line('e-cr', 284, 56, 306, 56, stroke=RED, width=2.2, dash='4 3', o=0)
    sc.arrow('e-tl', 190, 144, 212, 144, stroke=GREY, width=2.0, o=0)

    # 6 indicator boxes + bottom takeaway bar (all rects before texts)
    sc.rect('b-s', 24, 40, 72, 32, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-m', 118, 40, 72, 32, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-c', 212, 40, 72, 32, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-r', 306, 40, 72, 32, fill='#141c2c', stroke=DIM, sw=1.8, rx=7, o=0)

    sc.rect('b-t', 118, 128, 72, 32, fill='#141c2c', stroke=DIM, sw=1.8, rx=7, o=0)
    sc.rect('b-l', 212, 128, 72, 32, fill='#141c2c', stroke=DIM, sw=1.8, rx=7, o=0)

    sc.rect('bar', 20, 212, 360, 36, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)

    # Texts
    sc.text('c-tag', 295, 26, '¬(c ∧ r)', size=13, fill=RED, weight=700, o=0)

    sc.text('t-s', 60, 61, 's: 1 ✓', size=14, fill=WHITE, weight=700, o=0)
    sc.text('t-m', 154, 61, 'm: 1 ✓', size=14, fill=WHITE, weight=700, o=0)
    sc.text('t-c', 248, 61, 'c: 1 ✓', size=14, fill=WHITE, weight=700, o=0)
    sc.text('t-r', 342, 61, 'r: 0', size=14, fill=GREY, weight=700, o=0)

    sc.text('t-t', 154, 149, 't: 0', size=14, fill=GREY, weight=700, o=0)
    sc.text('t-l', 248, 149, 'l: 0', size=14, fill=GREY, weight=700, o=0)

    sc.text('bar-txt', 200, 235,
            bi(f'{n_models} models: s,m,c forced 1; r forbidden 0; t,l optional',
               f'共 {n_models} 个模型：s,m,c 必真，r 必假，t,l 可选'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Positive closure forces s, m, c = 1
    sc.change(bi(f'Start s forces motor m, which forces coolant c: those {n_forced} of {n_vars} indicators must be on in every model.',
                 f'启动 s 迫使电机 m 运行，进而迫使冷却 c 开启：{n_vars} 个指示量中这 {n_forced} 个必为真。'), {
        'b-s': {'o': 1, 'stroke': YELLOW}, 't-s': {'o': 1, 'fill': YELLOW},
        'b-m': {'o': 1, 'stroke': YELLOW}, 't-m': {'o': 1, 'fill': YELLOW},
        'b-c': {'o': 1, 'stroke': YELLOW}, 't-c': {'o': 1, 'fill': YELLOW},
        'e-sm': {'o': 1, 'stroke': YELLOW},
        'e-mc': {'o': 1, 'stroke': YELLOW},
        'e-cm': {'o': 1},
    })

    # Step 2: Leaving r, t, l at 0 gives the unique least model
    sc.change(bi('Leaving maintenance r, lamp test t, and lamp l off satisfies ¬(c ∧ r), giving the unique least model.',
                 '让维护 r、测灯 t 和灯 l 保持关闭也满足 ¬(c ∧ r)，得到唯一的最小模型。'), {
        'b-s': {'stroke': TEAL}, 't-s': {'fill': TEAL},
        'b-m': {'stroke': TEAL}, 't-m': {'fill': TEAL},
        'b-c': {'stroke': TEAL}, 't-c': {'fill': TEAL},
        'e-sm': {'stroke': TEAL}, 'e-mc': {'stroke': TEAL},
        'e-cr': {'o': 1}, 'c-tag': {'o': 1}, 'e-tl': {'o': 1},
        'b-r': {'o': 1, 'stroke': YELLOW}, 't-r': {'o': 1, 'fill': YELLOW},
        'b-t': {'o': 1, 'stroke': YELLOW}, 't-t': {'o': 1, 'fill': YELLOW},
        'b-l': {'o': 1, 'stroke': YELLOW}, 't-l': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Probe r = 1 -> violates ~(c ^ r) -> ~r is entailed (truly forbidden!)
    sc.change(bi('To test if r is forbidden, probe r on: c and r are now both on, breaking ¬(c ∧ r), so ¬r truly follows.',
                 '为检验 r 是否被禁止，试把 r 打开：c 与 r 同时为真违反 ¬(c ∧ r)，故 ¬r 必成立。'), {
        'b-t': {'stroke': DIM}, 't-t': {'fill': GREY},
        'b-l': {'stroke': DIM}, 't-l': {'fill': GREY},
        'b-c': {'stroke': YELLOW},
        'e-cr': {'stroke': YELLOW}, 'c-tag': {'fill': YELLOW},
        'b-r': {'fill': '#2a1a22', 'stroke': YELLOW},
        't-r': {'text': 'r: 1 ✗', 'fill': YELLOW},
    })

    # Step 4: Reset r = 0 (forbidden), probe t = 1 -> t -> l = 1 works (valid countermodel to ~t!)
    sc.change(bi('Now probe lamp test t on: t turns lamp l on without breaking any rule, giving a valid model where both are on.',
                 '再试把测灯 t 打开：t 带动灯 l 开启且不违反任何约束，构成两者同开的合法模型。'), {
        'b-c': {'stroke': TEAL},
        'e-cr': {'stroke': RED}, 'c-tag': {'fill': RED},
        'b-r': {'stroke': RED}, 't-r': {'text': 'r: 0 ✗', 'fill': RED},
        'e-tl': {'stroke': YELLOW},
        'b-t': {'fill': '#172136', 'stroke': YELLOW},
        't-t': {'text': 't: 1 ✓', 'fill': YELLOW},
        'b-l': {'fill': '#172136', 'stroke': YELLOW},
        't-l': {'text': 'l: 1 ✓', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'Across all {n_models} models, r is always off while t and l are optional: off in the least model does not mean forbidden.',
                 f'在全部 {n_models} 个模型中，r 始终必假，而 t 和 l 可选：最小模型里为假不等于被规则禁止。'), {
        'e-tl': {'stroke': BLUE},
        'b-t': {'stroke': BLUE}, 't-t': {'text': 't: 0/1', 'fill': BLUE},
        'b-l': {'stroke': BLUE}, 't-l': {'text': 'l: 0/1', 'fill': BLUE},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims = {'least-model-vs-forbidden': scene_least_model_vs_forbidden().write(OUT, 'least-model-vs-forbidden')}
print(json.dumps(dims))
