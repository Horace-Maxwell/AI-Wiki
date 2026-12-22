import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('td3')

a_raw = 0.95
eps_raw = 0.80
eps_cap = 0.20
a_unclipped = a_raw + eps_raw                              # 1.75
eps_clipped = ns['clip'](eps_raw, -eps_cap, eps_cap)       # 0.20
a_after_noise_clip = a_raw + eps_clipped                   # 1.15
a_final = ns['smooth_action'](a_raw, eps_raw, eps_cap)     # 1.00

r_ex = 1.0
q1_ex, q2_ex = 3.0, 2.0
y_single = ns['bootstrap'](r_ex, q1_ex, False)             # 3.70
y_twin = ns['bootstrap'](r_ex, min(q1_ex, q2_ex), False)   # 2.80

OUT = R / 'public' / 'anim' / 'td3'


def scene_two_clips_and_twin_min():
    sc = Scene(bi('Three cautions in one TD3 update',
                  'TD3 一次更新里的三道谨慎措施'), h=304)

    # Top: Action number line [0.0 .. 1.8] showing inner noise clip then outer action bound clip
    sc.text('nl-hdr', 200, 22,
            bi('Next action used for learning (limit: 1)', '用于学习的下一步动作（上限 1）'),
            size=13, fill=GREY, weight=700, o=0)

    NL_X0, NL_X1, NL_Y = 36, 364, 72
    def nx(v):
        return NL_X0 + (v / 1.8) * (NL_X1 - NL_X0)

    # Shaded valid region <= 1.0
    sc.rect('valid-bg', NL_X0, NL_Y - 16, nx(1.0) - NL_X0, 32,
            fill=TEAL, fill_opacity=0.14, rx=3, o=0)
    sc.line('nl-axis', NL_X0, NL_Y, NL_X1, NL_Y, stroke=GREY, sw=1.6, o=0)
    sc.line('bnd-1', nx(1.0), NL_Y - 18, nx(1.0), NL_Y + 18, stroke=TEAL, sw=1.8, dash='3 2', o=0)

    for i, tv in enumerate([0.0, 0.5, 1.0, 1.5]):
        sc.text(f'nt-{i}', nx(tv), NL_Y + 32, f'{tv:.1f}', size=13, fill=GREY, o=0)

    # Sliding action marker + value label
    sc.circle('a-dot', nx(a_raw), NL_Y, 6.5, fill=BLUE, o=0)
    sc.text('a-val', nx(a_raw), NL_Y - 22, f'{a_raw:.2f}', size=13, fill=BLUE, weight=700, o=0)

    # Bottom: Twin-critic target bar (shrinks from 3.70 to 2.80 when min(Q1, Q2) is taken!)
    BX, BW, BY = 112, 168, 152
    sc.text('q-hdr', 200, 136,
            bi('Reward 1 + 0.9 × score (two scores: 3 and 2)',
               '奖励 1 + 0.9 × 打分（两个打分：3 和 2）'),
            size=13, fill=GREY, weight=700, o=0)
    sc.text('q-lbl', 18, BY + 17, bi('Target', '学习目标'),
            size=13, fill=PURPLE, anchor='start', weight=700, o=0)
    sc.rect('q-tr', BX, BY, BW, 24, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('q-bar', BX, BY, BW * (y_single / 4.0), 24, fill=PURPLE, rx=4, o=0)
    sc.text('q-val', BX + BW + 10, BY + 17, f'{y_single:.2f}',
            size=13, fill=PURPLE, anchor='start', weight=700, o=0)

    # Delay clock line at y=214
    sc.rect('clk-b', 18, 194, 364, 36, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('clk-t', 200, 217,
            bi('Scorers: every update · action picker: every 2nd',
               '评分网络：每次更新 · 动作网络：每 2 次一次'),
            size=13, fill=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 246, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 269,
            bi('Clip twice, keep the lower score, delay the picker',
               '裁剪两次，取较低分，动作网络慢一拍'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Target action 0.95 + unclipped raw noise 0.80 -> jumps to 1.75 (way out of bounds!)
    s1 = {
        'nl-hdr': {'o': 1}, 'valid-bg': {'o': 1}, 'nl-axis': {'o': 1}, 'bnd-1': {'o': 1},
        'a-dot': {'o': 1, 'cx': nx(a_unclipped), 'fill': YELLOW},
        'a-val': {'o': 1, 'x': nx(a_unclipped), 'text': f'{a_unclipped:.2f}', 'fill': YELLOW},
    }
    for i in range(4):
        s1[f'nt-{i}'] = {'o': 1}
    sc.change(
        bi(f'Made-up example: random noise of {eps_raw:.1f} is added to a next action of {a_raw:.2f}, giving {a_unclipped:.2f}.',
           f'虚构例子：给下一步动作 {a_raw:.2f} 加上 {eps_raw:.1f} 的随机噪声，得到 {a_unclipped:.2f}。'),
        s1,
    )

    # Step 2: Inner clip caps noise to 0.20 -> marker slides left to 1.15 (still past 1.0!)
    sc.change(
        bi(f'First the noise is capped at {eps_cap:.1f}. The action is now {a_after_noise_clip:.2f}, still above the limit of 1.',
           f'先把噪声限制在 {eps_cap:.1f}。动作变为 {a_after_noise_clip:.2f}，仍超过上限 1。'),
        {
            'a-dot': {'cx': nx(a_after_noise_clip), 'fill': YELLOW},
            'a-val': {'x': nx(a_after_noise_clip), 'text': f'{a_after_noise_clip:.2f}', 'fill': YELLOW},
        },
    )

    # Step 3: Outer clip enforces action bound -> marker slides to 1.00 (valid!)
    sc.change(
        bi(f'Then the action itself is cut back to the allowed limit: {a_final:.2f}.',
           f'再把动作本身裁到允许的上限：{a_final:.2f}。'),
        {
            'a-dot': {'cx': nx(a_final), 'fill': YELLOW},
            'a-val': {'x': nx(a_final), 'text': f'{a_final:.2f}', 'fill': YELLOW},
        },
    )

    # Step 4: Twin critics min(Q1=3, Q2=2) shrinks backup target from 3.70 to 2.80 + delayed actor clock
    sc.change(
        bi(f'Two scoring networks rate it 3 and 2. Using the lower one cuts the learning target from {y_single:.2f} to {y_twin:.2f}.',
           f'两个评分网络分别打 3 和 2 分。取较低者，学习目标从 {y_single:.2f} 降到 {y_twin:.2f}。'),
        {
            'a-dot': {'fill': TEAL}, 'a-val': {'fill': TEAL},
            'q-hdr': {'o': 1}, 'q-lbl': {'o': 1}, 'q-tr': {'o': 1},
            'q-bar': {'o': 1, 'width': BW * (y_twin / 4.0), 'fill': YELLOW},
            'q-val': {'o': 1, 'text': f'{y_single:.2f} → {y_twin:.2f}', 'fill': YELLOW},
        },
    )

    # Step 5: delayed actor
    sc.change(
        bi('Also, the network that picks actions is updated only every second time the scoring networks are.',
           '另外，评分网络每更新两次，挑动作的网络才更新一次。'),
        {
            'q-bar': {'fill': TEAL}, 'q-val': {'fill': TEAL},
            'clk-b': {'o': 1, 'stroke': YELLOW}, 'clk-t': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 6: Takeaway
    sc.change(
        bi('TD3 limits the noisy action, trusts the lower score, and changes its action picker less often.',
           'TD3 限住带噪声的动作，采用较低的打分，也让挑动作的网络改得少一些。'),
        {
            'q-bar': {'fill': TEAL}, 'q-val': {'fill': TEAL},
            'clk-b': {'stroke': DIM}, 'clk-t': {'fill': WHITE},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'two-clips-and-twin-min': scene_two_clips_and_twin_min().write(OUT, 'two-clips-and-twin-min')}
print(json.dumps(dims))
