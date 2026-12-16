import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'sutton-barto'
dims = {}


def scene_return_and_feedback():
    r_now = 4
    r_wait = 10
    g_hi = 0.9
    g_lo = 0.5
    ret_hi = round(r_wait * g_hi * g_hi, 2)   # 8.1
    ret_lo = round(r_wait * g_lo * g_lo, 2)   # 2.5

    sc = Scene(bi('Delayed rewards, discounting and exploration',
                  '延迟奖励、折扣回报与未选动作探索'), h=244)

    y0 = 166
    scale = 10.4
    h_now = r_now * scale
    h_raw = r_wait * scale
    h_hi = ret_hi * scale
    h_lo = ret_lo * scale

    # Baselines for both 3-step choices
    sc.line('base-l', 36, y0, 164, y0, color=GREY, sw=1.6, o=0)
    sc.line('base-r', 232, y0, 360, y0, color=GREY, sw=1.6, o=0)

    # Small zero-step tick marks (steps 2,3 on left; steps 1,2 on right)
    for tid, tx in (('tl2', 100), ('tl3', 140), ('tr1', 252), ('tr2', 292)):
        sc.line(tid, tx, y0 - 4, tx, y0 + 4, color=GREY, sw=1.6, o=0)

    # Dashed reference line across y = 4
    sc.line('h-four', 36, y0 - h_now, 360, y0 - h_now,
            color=BLUE, sw=1.3, dash='4 3', o=0)

    # Left choice: Take now -> 4 at step 1
    sc.rect('b-now', 48, y0 - h_now, 24, h_now, fill=YELLOW, rx=3, o=0)
    sc.text('l-now', 100, 188,
            bi(f'Take now: {r_now}', f'立即领取：{r_now}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Right choice: Wait -> 10 at step 3 (with ghost outline + shrinking discounted bar)
    sc.rect('g-wait', 320, y0 - h_raw, 24, h_raw,
            fill='none', stroke=DIM, sw=1.3, dash='3 3', rx=3, o=0)
    sc.rect('b-wait', 320, y0 - h_raw, 24, h_raw, fill=YELLOW, rx=3, o=0)
    sc.text('v-wait', 318, 46,
            bi(f'Raw total: {r_wait}', f'未折扣：{r_wait}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('l-wait', 296, 188,
            bi('Wait (step 3)', '等待（第 3 步）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Top-left discount indicator
    sc.text('t-disc', 112, 34,
            bi('No discount yet', '未计时间折扣'),
            size=13, color=GREY, weight=700, o=0)

    # Takeaway
    sc.text('t-end', 200, 226,
            bi('Return depends on discount; unchosen paths stay hidden',
               '长期回报取决于折扣率；未尝试动作的后果不会自动揭晓'),
            size=13, color=WHITE, anchor='middle', weight=700, o=0)

    # Step 1: Raw three-step sequences (4,0,0) vs (0,0,10)
    sc.step(bi(f'In a invented episode, taking now pays {r_now} at step 1; waiting pays nothing until {r_wait} arrives at step 3.',
               f'在一个虚构三步回合里，立即领取在第 1 步得 {r_now}；等待则直到第 3 步才得 {r_wait}。'),
            t__disc={'o': 1},
            base__l={'o': 1}, base__r={'o': 1},
            tl2={'o': 1}, tl3={'o': 1}, tr1={'o': 1}, tr2={'o': 1},
            h__four={'o': 1},
            b__now={'o': 1, 'fill': YELLOW}, l__now={'o': 1, 'fill': YELLOW},
            g__wait={'o': 1},
            b__wait={'o': 1, 'fill': YELLOW},
            v__wait={'o': 1, 'fill': YELLOW}, l__wait={'o': 1, 'fill': YELLOW})

    # Step 2: Discount 0.9 -> 10 * 0.9^2 = 8.1 > 4 (Wait wins)
    sc.step(bi(f'With discount {g_hi} per step, the delayed {r_wait} counts as {ret_hi}—still above {r_now}, so waiting wins.',
               f'按每步 {g_hi} 折扣计算，延迟的 {r_wait} 折算为 {ret_hi}——仍高于 {r_now}，等待更优。'),
            b__now={'fill': BLUE}, l__now={'fill': BLUE},
            t__disc={'fill': YELLOW, 'text': bi(f'Discount = {g_hi}', f'折扣因子 = {g_hi}')},
            b__wait={'y': y0 - h_hi, 'height': h_hi, 'fill': YELLOW},
            v__wait={'fill': YELLOW, 'text': bi(f'✓ Return: {ret_hi}', f'✓ 回报：{ret_hi}')},
            l__wait={'fill': TEAL})

    # Step 3: Discount 0.5 -> 10 * 0.5^2 = 2.5 < 4 (Take now wins)
    sc.step(bi(f'Lower the discount to {g_lo} and that same {r_wait} shrinks to {ret_lo}—below {r_now}, so taking now wins.',
               f'若折扣降到 {g_lo}，同一个 {r_wait} 缩成 {ret_lo}——低于 {r_now}，变成立即领取更优。'),
            t__disc={'fill': YELLOW, 'text': bi(f'Discount = {g_lo}', f'折扣因子 = {g_lo}')},
            b__now={'fill': YELLOW},
            l__now={'fill': YELLOW, 'text': bi(f'✓ Take now: {r_now}', f'✓ 立即领取：{r_now}')},
            b__wait={'y': y0 - h_lo, 'height': h_lo, 'fill': PURPLE},
            v__wait={'fill': PURPLE, 'text': bi(f'Return: {ret_lo}', f'回报：{ret_lo}')},
            l__wait={'fill': PURPLE})

    # Step 4: Evaluative feedback hides the unchosen branch without exploration
    sc.step(bi(f'For a real learner, collecting {r_now} does not reveal what waiting would pay: feedback scores only the tried action.',
               f'对真实学习器而言，拿到 {r_now} 并不会透露等待能得多少：反馈只评价实际试过的动作。'),
            t__disc={'fill': GREY},
            b__now={'fill': TEAL}, l__now={'fill': TEAL},
            b__wait={'o': 0.3},
            v__wait={'fill': YELLOW, 'text': bi('? Unseen path', '？未试则未知')},
            l__wait={'fill': YELLOW})

    # Step 5: Takeaway
    sc.step(bi('Reinforcement learning separates immediate reward from long-term return—and must explore unchosen actions.',
               '强化学习区分即时奖励与长期折扣回报——并需要通过探索去了解未选动作的后果。'),
            v__wait={'fill': GREY},
            l__wait={'fill': GREY},
            t__end={'o': 1})

    return sc


dims['return-and-feedback'] = scene_return_and_feedback().write(OUT, 'return-and-feedback')
print(json.dumps(dims))
