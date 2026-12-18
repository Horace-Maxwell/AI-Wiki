import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('actor-critic')
res0 = ns['train'](seed=0)
ret_init = 0.265
ret_opt = 0.8
ret_final = res0['return']
v0_f, vL_f, vR_f = res0['critic']
p0_f = ns['sigmoid'](res0['logits'][0])
# Step-0 TD error going right once critic has learned mid-training values (e.g. V=[0.265, 0.2, 0.5])
d0_right = ns['td_error'](-0.1, 0.265, 0.5, False, gamma=0.9)  # +0.085

OUT = R / 'public' / 'anim' / 'actor-critic'
dims = {}


def scene_critic_guides_actor():
    sc = Scene(bi('How the critic guides the actor',
                  '评论家如何用未来价值引导演员'), h=306)

    # Game tree: Start (200, 44) -> Left (105, 134) and Right (295, 134)
    sc.arrow('e-l', 184, 58, 122, 114, stroke=GREY, width=2.2, o=0)
    sc.arrow('e-r', 216, 58, 278, 114, stroke=GREY, width=2.2, o=0)

    # Edge reward labels
    sc.text('er-l', 130, 82, 'r = 0', size=13, color=GREY, anchor='end', o=0)
    sc.text('er-r', 270, 82, 'r = -0.1', size=13, color=RED, anchor='start', o=0)

    # Three state boxes
    sc.rect('b-s0', 146, 22, 108, 38, fill='#172136', stroke=BLUE, sw=1.5, rx=7, o=0)
    sc.text('t-s0', 200, 46, 'S_0: V = 0.00', size=13, color=WHITE, weight=700, o=0)

    sc.rect('b-sl', 46, 118, 118, 38, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)
    sc.text('t-sl', 105, 142, 'S_L: V = 0.00', size=13, color=GREY, weight=700, o=0)

    sc.rect('b-sr', 236, 118, 118, 38, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)
    sc.text('t-sr', 295, 142, 'S_R: V = 0.00', size=13, color=GREY, weight=700, o=0)

    # Terminal reward notes below L and R
    sc.text('end-l', 105, 174, bi('best +0.4', '最高 +0.4'), size=13, color=GREY, o=0)
    sc.text('end-r', 295, 174, bi('best +1.0', '最高 +1.0'), size=13, color=TEAL, o=0)

    # Status strip for Actor p(Right) & Expected Return
    sc.rect('st-box', 24, 192, 352, 36, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    sc.text('st-txt', 200, 192 + 18 + 5,
            bi(f'Actor P(Right) = 0.50   |   Return = {ret_init:.3f}',
               f'演员走右概率 = 0.50  |  回报 = {ret_init:.3f}'),
            size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Critic value turns a −0.1 step into a positive signal',
               '评论家的未来估值把 −0.1 的开局变成正信号'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial state — going right costs -0.1 immediately
    s1 = {
        'e-l': {'o': 1}, 'e-r': {'o': 1, 'stroke': YELLOW},
        'er-l': {'o': 1}, 'er-r': {'o': 1, 'fill': YELLOW},
        'b-s0': {'o': 1}, 't-s0': {'o': 1},
        'b-sl': {'o': 1}, 't-sl': {'o': 1},
        'b-sr': {'o': 1}, 't-sr': {'o': 1},
        'end-l': {'o': 1}, 'end-r': {'o': 1},
        'st-box': {'o': 1}, 'st-txt': {'o': 1},
    }
    sc.change(bi(f'In this two-step game, going right pays −0.1 at once, so immediate reward alone discourages it (return {ret_init:.3f}).',
                 f'在这个两步游戏里，走右路先扣 0.1，只看即时奖励会排斥右路（初始回报 {ret_init:.3f}）。'), s1)

    # Step 2: Critic learns state values V(S_L)=0.20, V(S_R)=0.50, V(S_0)=0.27
    s2 = {
        'e-r': {'stroke': GREY}, 'er-r': {'fill': RED},
        'b-s0': {'stroke': PURPLE}, 't-s0': {'text': 'S_0: V = 0.27', 'fill': PURPLE},
        'b-sl': {'stroke': PURPLE}, 't-sl': {'text': 'S_L: V = 0.20', 'fill': PURPLE},
        'b-sr': {'stroke': YELLOW}, 't-sr': {'text': 'S_R: V = 0.50', 'fill': YELLOW},
    }
    sc.change(bi('The critic estimates each branch’s future value: right reaches 0.50 while left is 0.20 under equal choices.',
                 '评论家先学会估计各状态未来价值：等概率策略下右路值 0.50、左路值 0.20。'), s2)

    # Step 3: TD error delta_0 at Start going right = -0.1 + 0.9*0.5 - 0.265 = +0.085 > 0
    s3 = {
        'b-sr': {'stroke': PURPLE}, 't-sr': {'fill': PURPLE},
        'e-r': {'stroke': YELLOW},
        'st-box': {'stroke': YELLOW},
        'st-txt': {'text': bi(f'TD error going right: δ_0 = +{d0_right:.3f}',
                              f'走右路 TD 误差：δ_0 = +{d0_right:.3f}'), 'fill': YELLOW},
    }
    sc.change(bi(f'Using the critic’s value, the TD error for going right is +{d0_right:.3f}: positive despite the −0.1 cost.',
                 f'引入评论家估值后，走右路的 TD 误差变为 +{d0_right:.3f}：虽然先扣 0.1，信号却是正的。'), s3)

    # Step 4: After 6000 episodes (seed 0), actor shifts to right and return reaches 0.796
    s4 = {
        'e-r': {'stroke': TEAL, 'sw': 3.0},
        'b-s0': {'stroke': TEAL}, 't-s0': {'text': f'S_0: V = {v0_f:.2f}', 'fill': TEAL},
        'b-sl': {'stroke': DIM}, 't-sl': {'text': f'S_L: V = {vL_f:.2f}', 'fill': GREY},
        'b-sr': {'stroke': TEAL}, 't-sr': {'text': f'S_R: V = {vR_f:.2f}', 'fill': TEAL},
        'st-box': {'stroke': YELLOW},
        'st-txt': {'text': bi(f'Actor P(Right) = {p0_f:.2f}   |   Return = {ret_final:.3f}',
                              f'演员走右概率 = {p0_f:.2f}  |  回报 = {ret_final:.3f}'), 'fill': YELLOW},
    }
    sc.change(bi(f'Updating both tables over 6000 episodes pushes right probability to {p0_f:.2f} and return to {ret_final:.3f} (best {ret_opt:.1f}).',
                 f'两张表经 6000 回合更新后，走右概率升至 {p0_f:.2f}，回报达 {ret_final:.3f}（最优 {ret_opt:.1f}）。'), s4)

    # Step 5: Takeaway
    s5 = {
        'st-box': {'stroke': TEAL}, 'st-txt': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    }
    sc.change(bi('In this small game, the critic supplies future-value feedback so the actor can reinforce a costly first step.',
                 '在这个小游戏里，评论家提供未来价值反馈，让演员敢于强化先扣分的起步动作。'), s5)

    return sc


for name, fn in [('critic-guides-actor', scene_critic_guides_actor)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
