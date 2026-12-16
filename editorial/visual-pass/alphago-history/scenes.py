import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

# Worked two-move search target calculation from the article
prior_a, prior_b = 0.7, 0.3
vis_a, vis_b = 20, 80
vis_tot = vis_a + vis_b
targ_a = round(vis_a / vis_tot, 2)   # 0.2
targ_b = round(vis_b / vis_tot, 2)   # 0.8
assert (targ_a, targ_b) == (0.2, 0.8)

OUT = R / 'public' / 'anim' / 'alphago-history'
dims = {}


def scene_policy_prior_to_search_target():
    sc = Scene(bi('How tree search teaches the next policy',
                  '树搜索如何反过来训练策略网络'), h=256)

    bx, bw = 88, 190
    bh = 22

    # Move A rows (prior 0.7 -> 20 visits -> target 0.2)
    sc.text('a-lbl', 22, 66, bi('Move A', '落子 A'), size=14, color=WHITE, anchor='start', weight=700, o=0)
    sc.rect('a-p-bg', bx, 36, bw, bh, fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.rect('a-p-bar', bx, 36, bw * prior_a, bh, fill=PURPLE, rx=4, o=0)
    sc.text('a-p-txt', bx + bw + 8, 36 + 16, bi(f'initial {prior_a}', f'初始 {prior_a}'),
            size=13, color=PURPLE, anchor='start', weight=600, o=0)

    sc.rect('a-s-bg', bx, 66, bw, bh, fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.rect('a-s-bar', bx, 66, 2, bh, fill=GREY, rx=4, o=0)
    sc.text('a-s-txt', bx + bw + 8, 66 + 16, bi(f'{vis_a} visits', f'{vis_a} 次访问'),
            size=13, color=GREY, anchor='start', weight=600, o=0)

    # Move B rows (prior 0.3 -> 80 visits -> target 0.8)
    sc.text('b-lbl', 22, 162, bi('Move B', '落子 B'), size=14, color=WHITE, anchor='start', weight=700, o=0)
    sc.rect('b-p-bg', bx, 132, bw, bh, fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.rect('b-p-bar', bx, 132, bw * prior_b, bh, fill=PURPLE, rx=4, o=0)
    sc.text('b-p-txt', bx + bw + 8, 132 + 16, bi(f'initial {prior_b}', f'初始 {prior_b}'),
            size=13, color=PURPLE, anchor='start', weight=600, o=0)

    sc.rect('b-s-bg', bx, 162, bw, bh, fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.rect('b-s-bar', bx, 162, 2, bh, fill=TEAL, rx=4, o=0)
    sc.text('b-s-txt', bx + bw + 8, 162 + 16, bi(f'{vis_b} visits', f'{vis_b} 次访问'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Bottom training-signal banner
    sc.rect('loop-box', 28, 208, 344, 32, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)
    sc.text('loop-txt', W / 2, 208 + 16 + 5,
            bi('search targets (0.2, 0.8) train the policy ✓', '搜索目标 (0.2, 0.8) 成为新训练信号 ✓'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Initial policy favors Move A (0.7) over Move B (0.3)
    sc.step(bi(f'Made-up example: before looking ahead, the program\'s first guess favors move A ({prior_a}) over move B ({prior_b}).',
               f'虚构例子：还没往后推演时，程序的第一直觉更看好落子 A（{prior_a}），落子 B 只有 {prior_b}。'),
            a__lbl={'o': 1}, b__lbl={'o': 1},
            a__p__bg={'o': 1}, a__p__bar={'o': 1, 'fill': YELLOW}, a__p__txt={'o': 1, 'fill': YELLOW},
            b__p__bg={'o': 1}, b__p__bar={'o': 1, 'fill': YELLOW}, b__p__txt={'o': 1, 'fill': YELLOW})

    # Step 2: Search visits A 20 times and B 80 times
    sc.step(bi(f'Then it tests each move by trying out replies. It tries A {vis_a} times and B {vis_b} times, so B looks more promising.',
               f'然后它通过试走对方的回应来检验每步棋：A 试了 {vis_a} 次，B 试了 {vis_b} 次，所以 B 看起来更有希望。'),
            a__p__bar={'fill': PURPLE}, a__p__txt={'fill': PURPLE},
            b__p__bar={'fill': PURPLE}, b__p__txt={'fill': PURPLE},
            a__s__bg={'o': 1}, a__s__bar={'o': 1, 'width': bw * targ_a, 'fill': YELLOW},
            a__s__txt={'o': 1, 'fill': YELLOW},
            b__s__bg={'o': 1}, b__s__bar={'o': 1, 'width': bw * targ_b, 'fill': YELLOW},
            b__s__txt={'o': 1, 'fill': YELLOW})

    # Step 3: Normalize visit counts to 0.2 and 0.8
    sc.step(bi(f'Turning the counts into shares of one whole gives new targets: {targ_a} for move A and {targ_b} for move B.',
               f'把试走次数换算成占整体的比例，得到新目标：A 是 {targ_a}，B 是 {targ_b}。'),
            a__s__txt={'text': bi(f'{vis_a} → {targ_a}', f'{vis_a}次 → {targ_a}'), 'fill': YELLOW},
            b__s__txt={'text': bi(f'{vis_b} → {targ_b} ✓', f'{vis_b}次 → {targ_b} ✓'), 'fill': YELLOW})

    # Step 4: Disagreement becomes a training signal for self-play
    sc.step(bi('The first guess and the search result now disagree. That gap is a useful training signal from the program\'s own search.',
               '第一直觉与搜索结果现在不一致。这个差距是有用的训练信号，来自程序自己的搜索。'),
            a__s__bar={'fill': GREY}, a__s__txt={'fill': GREY},
            b__s__bar={'fill': TEAL}, b__s__txt={'fill': TEAL},
            loop__box={'o': 1, 'stroke': YELLOW},
            loop__txt={'o': 1, 'fill': YELLOW})

    # Step 5: Final takeaway frame
    sc.step(bi('In this small example, search improves the first guess, and training then teaches the improved guess back to the program.',
               '在这个小例子里，搜索改进了第一直觉，然后训练再把改进后的判断教回给程序。'),
            loop__box={'stroke': TEAL},
            loop__txt={'fill': TEAL})

    return sc


dims['policy-prior-to-search-target'] = scene_policy_prior_to_search_target().write(
    OUT, 'policy-prior-to-search-target')
print(json.dumps(dims))
