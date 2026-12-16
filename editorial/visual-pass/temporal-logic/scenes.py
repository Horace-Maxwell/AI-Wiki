import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('temporal-logic')
GRAPH = ns['GRAPH']
model = ns['model']
EF, AF, AG, EG, EU, Not = ns['EF'], ns['AF'], ns['AG'], ns['EG'], ns['EU'], ns['Not']
done, safe = ns['done'], ns['safe']

n_states = len(GRAPH)
n_edges = sum(len(v) for v in GRAPH.values())
ef_done = model.check(EF(done))['states']
af_done = model.check(AF(done))['states']
ag_ef_done = model.check(AG(EF(done)))['states']
eg_not_done_res = model.check(EG(Not(done)))
eu_safe_done_res = model.check(EU(safe, done))

n_ef = len(ef_done)
n_af = len(af_done)
n_eg = len(eg_not_done_res['states'])
n_eu = len(eu_safe_done_res['states'])
eu_tests = eu_safe_done_res['edge_tests']

assert (n_states, n_edges, n_ef, n_af, n_eg, n_eu, eu_tests) == (5, 7, 4, 1, 4, 3, 28)
assert ag_ef_done == ef_done

OUT = R / 'public' / 'anim' / 'temporal-logic'


def scene_ctl_possible_vs_inevitable():
    sc = Scene(bi('A way to finish is not a promise to finish',
                  '有办法完成，不等于一定完成'), h=272)

    # All lines and arrows first (7 transitions including 3 explicit self-loops)
    sc.line('l-qq1', 50, 56, 50, 34, stroke=GREY, width=1.8, o=0)
    sc.line('l-qq2', 50, 34, 82, 34, stroke=GREY, width=1.8, o=0)
    sc.arrow('e-qq', 82, 34, 82, 56, stroke=GREY, width=1.8, o=0)

    sc.line('l-dd1', 318, 56, 318, 34, stroke=TEAL, width=1.8, o=0)
    sc.line('l-dd2', 318, 34, 350, 34, stroke=TEAL, width=1.8, o=0)
    sc.arrow('e-dd', 350, 34, 350, 56, stroke=TEAL, width=1.8, o=0)

    sc.line('l-ii1', 318, 138, 318, 118, stroke=DIM, width=1.8, o=0)
    sc.line('l-ii2', 318, 118, 350, 118, stroke=DIM, width=1.8, o=0)
    sc.arrow('e-ii', 350, 118, 350, 138, stroke=DIM, width=1.8, o=0)

    sc.arrow('e-qr', 114, 78, 152, 78, stroke=BLUE, width=2.0, o=0)
    sc.arrow('e-rd', 248, 78, 286, 78, stroke=TEAL, width=2.0, o=0)
    sc.arrow('e-rr', 180, 100, 154, 138, stroke=GREY, width=1.9, o=0)
    sc.arrow('e-rq', 112, 138, 86, 100, stroke=GREY, width=1.9, o=0)

    # All rects second
    sc.rect('b-que', 18, 56, 96, 44, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-run', 152, 56, 96, 44, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-don', 286, 56, 96, 44, fill='#172136', stroke=TEAL, sw=1.8, rx=7, o=0)

    sc.rect('b-ret', 85, 138, 96, 42, fill='#172136', stroke=PURPLE, sw=1.7, rx=7, o=0)
    sc.rect('b-iso', 286, 138, 96, 42, fill='#172136', stroke=DIM, sw=1.7, rx=7, o=0)

    sc.rect('b-ef', 18, 198, 176, 58, fill='#172136', stroke=TEAL, sw=1.7, rx=7, o=0)
    sc.rect('b-af', 206, 198, 176, 58, fill='#172136', stroke=RED, sw=1.7, rx=7, o=0)

    # All texts third
    sc.text('t-que1', 66, 75, bi('queued', '排队'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-que2', 66, 93, bi('safe ✓', '安全 ✓'), size=13, fill=BLUE, weight=600, o=0)

    sc.text('t-run1', 200, 75, bi('running', '运行中'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-run2', 200, 93, bi('safe ✓', '安全 ✓'), size=13, fill=BLUE, weight=600, o=0)

    sc.text('t-don1', 334, 75, bi('done ✓', '完成 ✓'), size=13, fill=TEAL, weight=700, o=0)
    sc.text('t-don2', 334, 93, bi('safe, done', '安全, 完成'), size=13, fill=WHITE, weight=600, o=0)

    sc.text('t-ret1', 133, 156, bi('retry', '重试'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-ret2', 133, 173, bi('not safe !', '非安全 !'), size=13, fill=PURPLE, weight=600, o=0)

    sc.text('t-iso1', 334, 156, bi('isolated', '隔离态'), size=13, fill=GREY, weight=700, o=0)
    sc.text('t-iso2', 334, 173, bi('no route ✗', '不可达 ✗'), size=13, fill=GREY, weight=600, o=0)

    sc.text('t-ef1', 106, 220,
            bi(f'{n_ef} states can reach done ✓', f'{n_ef} 个状态能走到完成 ✓'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('t-ef2', 106, 242,
            bi('a way to finish ✓', '有完成的路 ✓'),
            size=13, fill=WHITE, weight=600, o=0)

    sc.text('t-af1', 294, 220,
            bi(f'{n_af} state surely finishes !', f'仅 {n_af} 个状态一定完成 !'),
            size=13, fill=RED, weight=700, o=0)
    sc.text('t-af2', 294, 242,
            bi('may never finish ✗', '可能永远完不成 ✗'),
            size=13, fill=WHITE, weight=600, o=0)

    # Step 1: Total 5-state, 7-edge transition graph
    sc.change(bi(
        f'A hypothetical job controller has {n_states} states. Jobs move between them along {n_edges} arrows, and every state has a next step.',
        f'一个假设的任务控制器有 {n_states} 个状态。任务沿 {n_edges} 条箭头在状态间移动，每个状态都有下一步。',
    ), {
        'l-qq1': {'o': 1}, 'l-qq2': {'o': 1}, 'e-qq': {'o': 1},
        'l-dd1': {'o': 1}, 'l-dd2': {'o': 1}, 'e-dd': {'o': 1},
        'l-ii1': {'o': 1}, 'l-ii2': {'o': 1}, 'e-ii': {'o': 1},
        'e-qr': {'o': 1}, 'e-rd': {'o': 1}, 'e-rr': {'o': 1}, 'e-rq': {'o': 1},
        'b-que': {'o': 1, 'stroke': YELLOW}, 't-que1': {'o': 1, 'fill': YELLOW}, 't-que2': {'o': 1},
        'b-run': {'o': 1}, 't-run1': {'o': 1}, 't-run2': {'o': 1},
        'b-don': {'o': 1}, 't-don1': {'o': 1}, 't-don2': {'o': 1},
        'b-ret': {'o': 1}, 't-ret1': {'o': 1}, 't-ret2': {'o': 1},
        'b-iso': {'o': 1}, 't-iso1': {'o': 1}, 't-iso2': {'o': 1},
    })

    # Step 2: EF done holds at 4 states (witness queued -> running -> done -> done...)
    sc.change(bi(
        f'From these states, some path can reach done: {n_ef} of them. Only isolated never can.',
        f'从这些状态出发，有某条路能到达完成：共 {n_ef} 个。只有隔离态永远不行。',
    ), {
        'b-que': {'stroke': YELLOW}, 't-que1': {'fill': WHITE},
        'e-qr': {'stroke': YELLOW},
        'b-run': {'stroke': YELLOW},
        'e-rd': {'stroke': YELLOW},
        'b-don': {'stroke': YELLOW},
        'l-dd1': {'stroke': YELLOW}, 'l-dd2': {'stroke': YELLOW}, 'e-dd': {'stroke': YELLOW},
        'b-ret': {'stroke': TEAL},
        'b-iso': {'o': 0.4}, 't-iso1': {'o': 0.4}, 't-iso2': {'o': 0.4},
        'l-ii1': {'o': 0.4}, 'l-ii2': {'o': 0.4}, 'e-ii': {'o': 0.4},
        'b-ef': {'o': 1, 'stroke': YELLOW}, 't-ef1': {'o': 1, 'fill': YELLOW}, 't-ef2': {'o': 1},
    })

    # Step 3: EG not-done keeps 4 states -> AF done fails at queued
    sc.change(bi(
        f'But a job could also wait or retry forever and never finish. Only {n_af} state is certain to finish.',
        f'但任务也可能一直等待或重试而永远完不成。只有 {n_af} 个状态一定会完成。',
    ), {
        'b-ef': {'stroke': TEAL}, 't-ef1': {'fill': TEAL},
        'e-rd': {'stroke': TEAL}, 'b-don': {'stroke': TEAL},
        'l-dd1': {'stroke': TEAL}, 'l-dd2': {'stroke': TEAL}, 'e-dd': {'stroke': TEAL},
        'l-qq1': {'stroke': YELLOW}, 'l-qq2': {'stroke': YELLOW}, 'e-qq': {'stroke': YELLOW},
        'e-qr': {'stroke': YELLOW}, 'e-rr': {'stroke': YELLOW}, 'e-rq': {'stroke': YELLOW},
        'b-ret': {'stroke': YELLOW},
        'b-af': {'o': 1, 'stroke': YELLOW}, 't-af1': {'o': 1, 'fill': YELLOW}, 't-af2': {'o': 1},
    })

    # Step 4: Strong until E[safe U done] excludes retry where safe is false
    sc.change(bi(
        f'Next: reach done while staying safe the whole way. Retry is not safe, so it is left out. {n_eu} states work.',
        f'再看：一路保持安全并到达完成。重试状态不安全，所以排除在外。有 {n_eu} 个状态可以。',
    ), {
        'b-af': {'stroke': RED}, 't-af1': {'fill': RED},
        'l-qq1': {'stroke': RED}, 'l-qq2': {'stroke': RED}, 'e-qq': {'stroke': RED},
        'e-rr': {'stroke': RED, 'dash': '4 3'}, 'e-rq': {'stroke': RED, 'dash': '4 3'},
        'b-ret': {'stroke': RED, 'dash': '4 3'}, 't-ret2': {'fill': RED},
        'b-que': {'stroke': YELLOW}, 'e-qr': {'stroke': YELLOW},
        'b-run': {'stroke': YELLOW}, 'e-rd': {'stroke': YELLOW}, 'b-don': {'stroke': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(
        'In this hypothetical controller, a way to finish stays open at every step, but that does not force every run to take it.',
        f'在这个假设的控制器里，每一步都留着一条能完成的路，但这并不会强迫每次运行都走这条路。',
    ), {
        'b-que': {'stroke': TEAL}, 'e-qr': {'stroke': TEAL},
        'b-run': {'stroke': TEAL}, 'e-rd': {'stroke': TEAL}, 'b-don': {'stroke': TEAL},
    })

    return sc


dims = {'ctl-possible-vs-inevitable': scene_ctl_possible_vs_inevitable().write(OUT, 'ctl-possible-vs-inevitable')}
print(json.dumps(dims))
