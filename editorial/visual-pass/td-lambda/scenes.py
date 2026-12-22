import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('td-lambda')
d = ns['demo']()
row = next(r for r in d['rows'] if r['lam'] == 0.8)

init = d['initial']                           # [1, 2, 0]
fwd = row['forward']['values']                # [2.3392, 2.61, 0]
bwd = row['backward']['values']               # [2.3392, 2.61, 0]
onl = row['online']['values']                 # [1.93007168, 2.534544, 0]

d_off1 = row['backward']['history'][1]['delta']   # 0.5
d_onl1 = row['online']['history'][1]['delta']     # 0.86
v0_mid = row['online']['history'][0]['values'][0] # 1.4

OUT = R / 'public' / 'anim' / 'td-lambda'


def scene_offline_match_vs_online_drift():
    sc = Scene(bi('Change values at the end, or right away?',
                  '价值是局末再改，还是当场就改？'), h=304)

    # Bar chart: State 0 (left group) and State 1 (right group), 3 bars each: Fwd-Off, Bwd-Off, Bwd-Onl
    BASE_Y = 166
    MAX_H = 112.0  # value 3.0 -> 112px
    MAX_V = 3.0

    sc.text('hdr', 200, 22,
            bi('Episode 0 → 1 → 0 → end (λ = 0.8)', '回合 0 → 1 → 0 → 终止（λ = 0.8）'),
            size=13, fill=GREY, weight=700, o=0)

    sc.line('base', 24, BASE_Y, 376, BASE_Y, stroke=GREY, sw=1.4, o=0)
    sc.text('s0-lbl', 108, BASE_Y + 18, bi('State 0 value', '状态 0 价值'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('s1-lbl', 292, BASE_Y + 18, bi('State 1 value', '状态 1 价值'), size=13, fill=WHITE, weight=700, o=0)

    # 3 bars per group: width 40, gap 10 -> centers:
    # State 0: 58, 108, 158; State 1: 242, 292, 342
    BW = 40
    XS0 = [58, 108, 158]
    XS1 = [242, 292, 342]
    cols = [BLUE, TEAL, PURPLE]
    names = [bi('Forward', '前向'), bi('Backward', '后向'), bi('Online', '在线')]

    def bh(v):
        return MAX_H * (v / MAX_V)

    for j in range(3):
        h0 = bh(init[0])
        sc.rect(f'b0-{j}', XS0[j] - BW / 2, BASE_Y - h0, BW, h0, fill=cols[j], rx=4, o=0)
        sc.text(f'v0-{j}', XS0[j], BASE_Y - h0 - 6, f'{init[0]:.2f}', size=13, fill=cols[j], weight=700, o=0)
        h1 = bh(init[1])
        sc.rect(f'b1-{j}', XS1[j] - BW / 2, BASE_Y - h1, BW, h1, fill=cols[j], rx=4, o=0)
        sc.text(f'v1-{j}', XS1[j], BASE_Y - h1 - 6, f'{init[1]:.2f}', size=13, fill=cols[j], weight=700, o=0)

    # Compact legend row at y=206
    for j, (cx, col, nm) in enumerate(zip([78, 200, 322], cols, names)):
        sc.rect(f'lg-c{j}', cx - 42, 195, 12, 12, fill=col, rx=2, o=0)
        sc.text(f'lg-t{j}', cx - 25, 206, nm, size=13, fill=col, anchor='start', weight=700, o=0)

    # Delta readout line at y=230
    sc.text('dl-txt', 200, 232,
            bi(f'Step 2 error: waiting {d_off1:.2f} · online {d_onl1:.2f}',
               f'第 2 步误差：局末再改 {d_off1:.2f} · 在线 {d_onl1:.2f}'),
            size=13, fill=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 248, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 271,
            bi('Same run: editing midway breaks the match',
               '同一回合：中途改表，结果就对不上'),
            size=13, fill=YELLOW, weight=700, o=0)

    def set_bar(prefix, j, val, col):
        h = bh(val)
        return {
            f'{prefix}-{j}': {'y': BASE_Y - h, 'height': h, 'fill': col, 'o': 1},
            f'v{prefix[1]}-{j}': {'y': BASE_Y - h - 6, 'text': f'{val:.2f}', 'fill': col, 'o': 1},
        }

    # Step 1: Initial values [1.00, 2.00]
    s1 = {'hdr': {'o': 1}, 'base': {'o': 1}, 's0-lbl': {'o': 1}, 's1-lbl': {'o': 1}}
    for j in range(3):
        s1[f'lg-c{j}'] = {'o': 1}
        s1[f'lg-t{j}'] = {'o': 1}
        s1.update(set_bar('b0', j, init[0], YELLOW))
        s1.update(set_bar('b1', j, init[1], YELLOW))
    sc.change(
        bi('A made-up run visits state 0, then state 1, then state 0 again, and ends. All three methods start from the same values.',
           '虚构的一局：先到状态 0，再到状态 1，又回到状态 0，然后结束。三种方法的初始价值相同。'),
        s1,
    )

    # Step 2: Offline Forward & Offline Backward (frozen table) grow in place to EXACT SAME values!
    s2 = {}
    s2.update(set_bar('b0', 0, fwd[0], YELLOW))
    s2.update(set_bar('b1', 0, fwd[1], YELLOW))
    s2.update(set_bar('b0', 1, bwd[0], YELLOW))
    s2.update(set_bar('b1', 1, bwd[1], YELLOW))
    sc.change(
        bi(f'If values change only after the run, looking ahead (forward) and looking back (backward) both give {fwd[0]:.2f} and {fwd[1]:.2f}.',
           f'如果等一局结束才改价值，向后看结果（前向）和回头分账（后向）都得到 {fwd[0]:.2f} 与 {fwd[1]:.2f}。'),
        s2,
    )

    # Step 3: Online updates edit state 0 mid-episode (1.00 -> 1.40), changing step-2 delta from 0.50 to 0.86!
    s3 = {}
    s3.update(set_bar('b0', 0, fwd[0], BLUE))
    s3.update(set_bar('b1', 0, fwd[1], BLUE))
    s3.update(set_bar('b0', 1, bwd[0], TEAL))
    s3.update(set_bar('b1', 1, bwd[1], TEAL))
    s3.update(set_bar('b0', 2, v0_mid, YELLOW))
    s3['dl-txt'] = {'o': 1, 'fill': YELLOW}
    sc.change(
        bi(f'Online updating edits at once: state 0 rises to {v0_mid:.2f}, so the next error is {d_onl1:.2f} instead of {d_off1:.2f}.',
           f'在线更新当场就改：状态 0 升到 {v0_mid:.2f}，下一步误差于是成了 {d_onl1:.2f}，而不是 {d_off1:.2f}。'),
        s3,
    )

    # Step 4: Online traces finish at [1.93, 2.53], visibly below the offline pair!
    s4 = {'dl-txt': {'fill': GREY}}
    s4.update(set_bar('b0', 2, onl[0], YELLOW))
    s4.update(set_bar('b1', 2, onl[1], YELLOW))
    sc.change(
        bi(f'At the end, online updating gives {onl[0]:.2f} and {onl[1]:.2f}, lower than the waiting result of {fwd[0]:.2f} and {fwd[1]:.2f}.',
           f'结束时，在线更新得到 {onl[0]:.2f} 与 {onl[1]:.2f}，低于等到局末的 {fwd[0]:.2f} 与 {fwd[1]:.2f}。'),
        s4,
    )

    # Step 5: Takeaway
    s5 = {'take-box': {'o': 1}, 'take-txt': {'o': 1}}
    s5.update(set_bar('b0', 2, onl[0], PURPLE))
    s5.update(set_bar('b1', 2, onl[1], PURPLE))
    sc.change(
        bi('In this example, the two views of TD(λ) agree when values wait until the end; editing midway gave other numbers.',
           '在这个例子里，价值等到局末才改时，TD(λ) 的两种算法一致；中途就改，数字便不同。'),
        s5,
    )

    return sc


dims = {'offline-match-vs-online-drift': scene_offline_match_vs_online_drift().write(OUT, 'offline-match-vs-online-drift')}
print(json.dumps(dims))
