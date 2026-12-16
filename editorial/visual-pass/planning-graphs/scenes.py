import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('planning-graphs')
planning_graph = ns['planning_graph']
goal_test = ns['goal_test']
resource_example = ns['resource_example']

res_actions = resource_example()
res_graph = planning_graph(['token1', 'token2'], res_actions)
res_goal = goal_test(res_graph, ['A', 'B', 'C'])

p0_cnt = len(res_graph['facts'][0])
m0_cnt = len(res_graph['fact_mutex'][0])
a0_real = len(res_actions)
a0_total = len(res_graph['actions'][0])
am0_cnt = len(res_graph['action_mutex'][0])
p1_cnt = len(res_graph['facts'][1])
m1_cnt = len(res_graph['fact_mutex'][1])
first_layer = res_goal['first_layer']

assert res_graph['stop'] == 'level-off'
assert (p0_cnt, m0_cnt, a0_real, a0_total, am0_cnt, p1_cnt, m1_cnt, first_layer) == (2, 0, 6, 8, 12, 5, 0, 1)
assert res_goal['status'] == 'not-ruled-out'

OUT = R / 'public' / 'anim' / 'planning-graphs'


def scene_pairwise_mutex_vs_joint_tokens():
    sc = Scene(bi('Checking pairs can miss a shortage of three',
                  '只查两两组合，会漏掉三项的资源不足'), h=272)

    # All lines and arrows first
    sc.arrow('e-t1a1', 106, 68, 136, 53, stroke=BLUE, width=1.9, o=0)
    sc.arrow('e-t1a2', 106, 78, 136, 105, stroke=BLUE, width=1.9, o=0)
    sc.arrow('e-t2a3', 106, 140, 136, 157, stroke=PURPLE, width=1.9, o=0)

    sc.line('l-mtx', 196, 70, 196, 88, stroke=RED, width=2.4, dash='3 3', o=0)

    sc.arrow('e-a1gA', 256, 53, 288, 50, stroke=TEAL, width=1.9, o=0)
    sc.arrow('e-a2gC', 256, 105, 288, 152, stroke=TEAL, width=1.9, o=0)
    sc.arrow('e-a3gB', 256, 152, 288, 104, stroke=TEAL, width=1.9, o=0)
    sc.arrow('e-a3gC', 256, 162, 288, 160, stroke=TEAL, width=1.9, o=0)

    # All rects second
    sc.rect('b-t1', 14, 54, 92, 36, fill='#172136', stroke=BLUE, sw=1.8, rx=6, o=0)
    sc.rect('b-t2', 14, 122, 92, 36, fill='#172136', stroke=PURPLE, sw=1.8, rx=6, o=0)

    sc.rect('b-act1', 136, 36, 120, 34, fill='#172136', stroke=BLUE, sw=1.7, rx=6, o=0)
    sc.rect('b-act2', 136, 88, 120, 34, fill='#172136', stroke=BLUE, sw=1.7, rx=6, o=0)
    sc.rect('b-act3', 136, 140, 120, 34, fill='#172136', stroke=PURPLE, sw=1.7, rx=6, o=0)

    sc.rect('b-gA', 288, 34, 98, 32, fill='#172136', stroke=TEAL, sw=1.7, rx=6, o=0)
    sc.rect('b-gB', 288, 88, 98, 32, fill='#172136', stroke=TEAL, sw=1.7, rx=6, o=0)
    sc.rect('b-gC', 288, 142, 98, 32, fill='#172136', stroke=TEAL, sw=1.7, rx=6, o=0)

    sc.rect('b-pair', 14, 196, 180, 58, fill='#172136', stroke=TEAL, sw=1.7, rx=7, o=0)
    sc.rect('b-tri', 206, 196, 180, 58, fill='#172136', stroke=RED, sw=1.7, rx=7, o=0)

    # All texts third
    sc.text('t-h0', 60, 22, bi('Facts P₀', '事实层 P₀'), size=13, fill=GREY, weight=700, o=0)
    sc.text('t-ha', 196, 22, bi('Actions A₀', '动作层 A₀'), size=13, fill=GREY, weight=700, o=0)
    sc.text('t-h1', 337, 22, bi('Facts P₁', '事实层 P₁'), size=13, fill=GREY, weight=700, o=0)

    sc.text('t-t1', 60, 77, bi('token 1', '令牌 1'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-t2', 60, 145, bi('token 2', '令牌 2'), size=13, fill=WHITE, weight=700, o=0)

    sc.text('t-act1', 196, 58, bi('token 1 → A', '令牌 1 → A'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-act2', 196, 110, bi('token 1 → C', '令牌 1 → C'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-act3', 196, 162, bi('token 2 → B, C', '令牌 2 → B, C'), size=13, fill=WHITE, weight=700, o=0)

    sc.text('t-gA', 337, 55, bi('task A ✓', '任务 A ✓'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-gB', 337, 109, bi('task B ✓', '任务 B ✓'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-gC', 337, 163, bi('task C ✓', '任务 C ✓'), size=13, fill=WHITE, weight=700, o=0)

    sc.text('t-pr1', 104, 218,
            bi(f'P₁: {p1_cnt} facts, {m1_cnt} clashes ✓', f'P₁：{p1_cnt} 项事实，{m1_cnt} 个冲突 ✓'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('t-pr2', 104, 240,
            bi('every pair feasible ✓', '任一对任务均可共存 ✓'),
            size=13, fill=WHITE, weight=600, o=0)

    sc.text('t-tr1', 296, 218,
            bi('All 3 tasks {A,B,C} !', '三元目标 {A,B,C} !'),
            size=13, fill=RED, weight=700, o=0)
    sc.text('t-tr2', 296, 240,
            bi(f'needs 3 > {p0_cnt} tokens ✗', f'需 3 枚 > 仅 {p0_cnt} 枚令牌 ✗'),
            size=13, fill=WHITE, weight=600, o=0)

    # Step 1: P0 holds 2 tokens, 0 mutexes
    sc.change(bi(
        f'In this made-up example, a workshop has {p0_cnt} tokens. Each of the 3 tasks, A, B and C, uses up 1 token.',
        f'在这个虚构例子里，工坊有 {p0_cnt} 枚令牌。A、B、C 三项任务各要用掉 1 枚。',
    ), {
        't-h0': {'o': 1}, 't-ha': {'o': 1}, 't-h1': {'o': 1},
        'b-t1': {'o': 1, 'stroke': YELLOW}, 't-t1': {'o': 1, 'fill': YELLOW},
        'b-t2': {'o': 1, 'stroke': YELLOW}, 't-t2': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Action layer A0 and competing-token mutexes
    sc.change(bi(
        f'Each action takes a token. Two actions that need the same token cannot happen together, so they clash.',
        f'每个动作要用一枚令牌。需要同一枚令牌的两个动作不能同时做，它们互相冲突。',
    ), {
        'b-t1': {'stroke': BLUE}, 't-t1': {'fill': WHITE},
        'b-t2': {'stroke': PURPLE}, 't-t2': {'fill': WHITE},
        'e-t1a1': {'o': 1, 'stroke': YELLOW},
        'e-t1a2': {'o': 1, 'stroke': YELLOW},
        'e-t2a3': {'o': 1, 'stroke': YELLOW},
        'b-act1': {'o': 1, 'stroke': YELLOW}, 't-act1': {'o': 1},
        'b-act2': {'o': 1, 'stroke': YELLOW}, 't-act2': {'o': 1},
        'b-act3': {'o': 1, 'stroke': YELLOW}, 't-act3': {'o': 1},
        'l-mtx': {'o': 1, 'stroke': YELLOW},
    })

    # Step 3: Fact layer P1 has 5 facts and 0 fact mutexes
    sc.change(bi(
        f'Any two tasks can be done together with different tokens, so no pair of results clashes.',
        f'任意两项任务都可以用不同的令牌一起完成，所以没有哪两个结果互相冲突。',
    ), {
        'e-t1a1': {'stroke': BLUE}, 'e-t1a2': {'stroke': BLUE}, 'e-t2a3': {'stroke': PURPLE},
        'b-act1': {'stroke': BLUE}, 'b-act2': {'stroke': BLUE}, 'b-act3': {'stroke': PURPLE},
        'l-mtx': {'stroke': RED},
        'e-a1gA': {'o': 1, 'stroke': YELLOW},
        'e-a2gC': {'o': 1, 'stroke': YELLOW},
        'e-a3gB': {'o': 1, 'stroke': YELLOW},
        'e-a3gC': {'o': 1, 'stroke': YELLOW},
        'b-gA': {'o': 1, 'stroke': YELLOW}, 't-gA': {'o': 1, 'fill': YELLOW},
        'b-gB': {'o': 1, 'stroke': YELLOW}, 't-gB': {'o': 1, 'fill': YELLOW},
        'b-gC': {'o': 1, 'stroke': YELLOW}, 't-gC': {'o': 1, 'fill': YELLOW},
        'b-pair': {'o': 1, 'stroke': YELLOW}, 't-pr1': {'o': 1, 'fill': YELLOW}, 't-pr2': {'o': 1},
    })

    # Step 4: Level-off reports not-ruled-out, yet joint triple {A, B, C} is impossible
    sc.change(bi(
        f'The graph says all three are not ruled out. But 3 tasks need 3 tokens and only {p0_cnt} exist.',
        f'这张图没有排除三项一起完成。可是 3 项任务需要 3 枚令牌，只有 {p0_cnt} 枚。',
    ), {
        'e-a1gA': {'stroke': TEAL}, 'e-a2gC': {'stroke': TEAL},
        'e-a3gB': {'stroke': TEAL}, 'e-a3gC': {'stroke': TEAL},
        'b-gA': {'stroke': TEAL}, 't-gA': {'fill': WHITE},
        'b-gB': {'stroke': TEAL}, 't-gB': {'fill': WHITE},
        'b-gC': {'stroke': TEAL}, 't-gC': {'fill': WHITE},
        'b-pair': {'stroke': TEAL}, 't-pr1': {'fill': TEAL},
        'b-tri': {'o': 1, 'stroke': YELLOW, 'dash': '4 3'},
        't-tr1': {'o': 1, 'fill': YELLOW}, 't-tr2': {'o': 1},
    })

    # Step 5: Takeaway
    sc.change(bi(
        f'In this example, checking pairs is not enough: no pair clashes, yet all three together are impossible.',
        f'在这个例子里，只检查两两组合不够：没有哪两项冲突，三项一起却做不到。',
    ), {
        'b-tri': {'stroke': RED}, 't-tr1': {'fill': RED},
    })

    return sc


dims = {'pairwise-mutex-vs-joint-tokens': scene_pairwise_mutex_vs_joint_tokens().write(OUT, 'pairwise-mutex-vs-joint-tokens')}
print(json.dumps(dims))
