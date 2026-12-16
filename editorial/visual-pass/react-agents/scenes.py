import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('react-agents')
QUESTIONS = ns['QUESTIONS']
BUDGET = ns['BUDGET']
fixed_script = ns['fixed_script']
react = ns['react']
evaluate = ns['evaluate']

q3 = QUESTIONS[2]
fixed_ans, _, fixed_acts = fixed_script(q3)
react_ans, react_trace, react_acts = react(q3)
rows, totals = evaluate()
n_q = len(QUESTIONS)

OUT = R / 'public' / 'anim' / 'react-agents'
dims = {}


def scene_thought_steers_action():
    sc = Scene(bi('How an inner thought steers the next action',
                  '内部想法如何改变下一步动作'), h=268)

    # Top action-budget meter (7 environment actions max)
    bx, by, bw, bh = 130, 14, 182, 14
    unit = bw / BUDGET
    sc.text('bar-lbl', 122, 26, bi('World actions', '环境动作'), size=13, color=GREY, anchor='end', o=0)
    sc.rect('bar-bg', bx, by, bw, bh, fill='#1a2540', stroke=DIM, sw=1.2, rx=7, o=0)
    sc.rect('bar-fill', bx, by, unit, bh, fill=YELLOW, rx=7, o=0)
    sc.text('bar-cnt', bx + bw + 10, 26, f'1 / {BUDGET}', size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Shared step 1: search building -> Oda Kell
    sc.rect('b-s1', 20, 44, 360, 34, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('t-s1', 200, 66,
            bi('Search Observatory → founder: Oda Kell', '搜天文台 → 创办者：Oda Kell'),
            size=13, color=YELLOW, weight=600, o=0)

    # Shared step 2: search Oda Kell -> miss + hint Oda Kell-Marsh
    sc.arrow('a-12', 200, 80, 200, 96, color=YELLOW, width=1.8, o=0)
    sc.rect('b-s2', 20, 98, 360, 34, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('t-s2', 200, 120,
            bi('Search Oda Kell → miss (hint: Oda Kell-Marsh)', '搜 Oda Kell → 落空（提示：Oda Kell-Marsh）'),
            size=13, color=YELLOW, weight=600, o=0)

    # Left branch: Act-only fixed script ignores suggestion
    sc.arrow('a-2l', 135, 134, 103, 154, color=YELLOW, width=1.8, o=0)
    sc.rect('b-l1', 20, 156, 166, 38, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('t-l1', 103, 180,
            bi('Act only: skips hint', '只行动：忽略提示'),
            size=13, color=YELLOW, weight=600, o=0)
    sc.arrow('a-l2', 103, 196, 103, 214, color=YELLOW, width=1.8, o=0)
    sc.rect('b-l2', 20, 216, 166, 36, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('t-l2', 103, 239,
            bi(f'Answer: {fixed_ans} ✗', f'回答：{fixed_ans} ✗'),
            size=13, color=YELLOW, weight=700, o=0)

    # Right branch: ReAct thought (dashed, +0 world actions) -> search alias -> Sorr
    sc.arrow('a-2r', 265, 134, 297, 154, color=YELLOW, width=1.8, o=0)
    sc.rect('b-r1', 214, 156, 166, 38, fill='#172136', stroke=YELLOW, sw=1.5, dash='4 3', rx=10, o=0)
    sc.text('t-r1', 297, 180,
            bi('Thought: try alias', '想法：改试相似标题'),
            size=13, color=YELLOW, weight=600, o=0)
    sc.arrow('a-r2', 297, 196, 297, 214, color=YELLOW, width=1.8, o=0)
    sc.rect('b-r2', 214, 216, 166, 36, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('t-r2', 297, 239,
            bi(f'Search alias → {react_ans} ✓', f'搜新标题 → {react_ans} ✓'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: First search finds founder Oda Kell (1/7 world actions)
    sc.change(bi(f'To find where an observatory founder was born, action 1 of {BUDGET} searches the building and finds {fixed_ans}.',
                 f'为查天文台创办者的出生地，第 1/{BUDGET} 次动作先搜天文台，读到创办者 {fixed_ans}。'), {
        'bar-lbl': {'o': 1}, 'bar-bg': {'o': 1},
        'bar-fill': {'o': 1, 'width': unit, 'fill': YELLOW},
        'bar-cnt': {'o': 1, 'text': f'1 / {BUDGET}', 'fill': YELLOW},
        'b-s1': {'o': 1, 'stroke': YELLOW}, 't-s1': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Second search misses, returns similar title suggestion (2/7 world actions)
    sc.change(bi(f'Action 2 of {BUDGET} searches for {fixed_ans}, which misses and suggests a similar page title: Oda Kell-Marsh.',
                 f'第 2/{BUDGET} 次动作搜索 {fixed_ans} 落空，环境返回相似标题提示：Oda Kell-Marsh。'), {
        'b-s1': {'stroke': BLUE}, 't-s1': {'fill': BLUE},
        'bar-fill': {'width': 2 * unit, 'fill': YELLOW},
        'bar-cnt': {'text': f'2 / {BUDGET}', 'fill': YELLOW},
        'a-12': {'o': 1, 'stroke': YELLOW},
        'b-s2': {'o': 1, 'stroke': YELLOW}, 't-s2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Act-only fixed script ignores the suggestion and outputs Oda Kell
    sc.change(bi(f'An act-only script cannot adapt to the miss, so it stops with {fixed_ans}—a person, not a birthplace.',
                 f'只行动的固定脚本无法根据落空结果调整计划，只能把人名 {fixed_ans} 当作出生地返回。'), {
        'bar-fill': {'fill': BLUE}, 'bar-cnt': {'fill': BLUE},
        'a-12': {'stroke': GREY}, 'b-s2': {'stroke': BLUE}, 't-s2': {'fill': WHITE},
        'a-2l': {'o': 1, 'stroke': YELLOW},
        'b-l1': {'o': 1, 'stroke': YELLOW}, 't-l1': {'o': 1, 'fill': YELLOW},
        'a-l2': {'o': 1, 'stroke': YELLOW},
        'b-l2': {'o': 1, 'stroke': YELLOW}, 't-l2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: ReAct writes an inner thought (+0 world actions, meter stays at 2/7)
    sc.change(bi(f'In ReAct (reasoning and acting), a thought notes the alias without spending an action (still 2 of {BUDGET}).',
                 f'在推理与行动交替（ReAct）中，一条内部想法记下相似标题，不消耗环境动作（仍为 2/{BUDGET}）。'), {
        'a-2l': {'stroke': RED}, 'b-l1': {'stroke': RED}, 't-l1': {'fill': RED},
        'a-l2': {'stroke': RED}, 'b-l2': {'stroke': RED}, 't-l2': {'fill': RED},
        'a-2r': {'o': 1, 'stroke': YELLOW},
        'b-r1': {'o': 1, 'stroke': YELLOW}, 't-r1': {'o': 1, 'fill': YELLOW},
        'bar-cnt': {'fill': YELLOW},
    })

    # Step 5: Redirected search + finish reaches Sorr in 4/7 world actions
    sc.change(bi(f'That thought redirects the next search to Oda Kell-Marsh, finding birthplace {react_ans} in {react_acts} of {BUDGET} actions.',
                 f'这条想法把下一次搜索改向新标题，用 {react_acts}/{BUDGET} 次环境动作找到出生地 {react_ans}。'), {
        'a-2r': {'stroke': PURPLE}, 'b-r1': {'stroke': PURPLE}, 't-r1': {'fill': PURPLE},
        'a-r2': {'o': 1, 'stroke': YELLOW},
        'b-r2': {'o': 1, 'stroke': YELLOW}, 't-r2': {'o': 1, 'fill': YELLOW},
        'bar-fill': {'width': react_acts * unit, 'fill': YELLOW},
        'bar-cnt': {'text': f'{react_acts} / {BUDGET}', 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi(f'Thoughts never touch the world, yet steering actions raises score from {totals["fixed_script"]} to {totals["react"]} of {n_q} in this toy test.',
                 f'想法本身不改变外部世界，却能引导后续动作，在该虚构测试中把答对数从 {totals["fixed_script"]}/{n_q} 提到 {totals["react"]}/{n_q}。'), {
        'a-r2': {'stroke': TEAL}, 'b-r2': {'stroke': TEAL}, 't-r2': {'fill': TEAL},
        'bar-fill': {'fill': TEAL}, 'bar-cnt': {'fill': TEAL},
    })

    return sc


dims['thought-steers-action'] = scene_thought_steers_action().write(OUT, 'thought-steers-action')
print(json.dumps(dims))
