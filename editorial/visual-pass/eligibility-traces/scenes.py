import json, sys

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *

ns = article_ns('eligibility-traces')
d = ns['demo']()

acc_h = d['results']['accumulating']['history']
rep_h = d['results']['replacing']['history']
acc_v = d['results']['accumulating']['values']
rep_v = d['results']['replacing']['values']
final_delta = acc_h[2]['delta']

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'eligibility-traces'
dims = {}


def scene_trace_revisit_split():
    sc = Scene(bi('How revisiting a state splits two trace rules',
                  '重复访问同一状态如何让两种资格迹分叉'), h=290)

    # Top banner
    sc.rect('hdr', 18, 10, 364, 28, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('htxt', 200, 29, bi('step 0: at state 0 (fade 0.72 a step)',
                                '第 0 步：到状态 0（每步衰减为 0.72 倍）'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Two side-by-side panels: Accumulating (left) vs Replacing (right)
    base_y = 190.0
    max_h = 104.0   # 1.6 -> 104 px -> scale = 65 px per 1.0
    sc_y = 65.0
    bw = 34.0

    sc.line('base', 24, base_y, 376, base_y, stroke=GREY, width=1.4, o=0)
    sc.line('one-ln', 24, base_y - 1.0 * sc_y, 376, base_y - 1.0 * sc_y,
            stroke=DIM, width=1.2, dash='3 3', o=0)
    sc.text('one-t', 26, base_y - 1.0 * sc_y - 4, '1.0', size=13, fill=GREY, anchor='start', o=0)
    sc.line('div', 200, 50, 200, 224, stroke=DIM, width=1.2, dash='3 3', o=0)

    sc.text('lh', 112, 58, bi('accumulating', '累积迹'), size=13, fill=BLUE, weight=700, o=0)
    sc.text('rh', 288, 58, bi('replacing', '替换迹'), size=13, fill=TEAL, weight=700, o=0)

    lx = [66, 128]
    rx = [242, 304]

    for i in range(2):
        # Accumulating bars
        h_a = max(3.0, acc_h[0]['trace'][i] * sc_y)
        sc.rect(f'ab-{i}', lx[i], base_y - h_a, bw, h_a, fill=BLUE, rx=3, o=0)
        sc.text(f'av-{i}', lx[i] + bw / 2, base_y - h_a - 6, f'{acc_h[0]["trace"][i]:.2f}',
                size=13, fill=WHITE, weight=700, o=0)
        sc.text(f'al-{i}', lx[i] + bw / 2, base_y + 18, f'S{i}', size=13, fill=GREY, o=0)

        # Replacing bars
        h_r = max(3.0, rep_h[0]['trace'][i] * sc_y)
        sc.rect(f'rb-{i}', rx[i], base_y - h_r, bw, h_r, fill=TEAL, rx=3, o=0)
        sc.text(f'rv-{i}', rx[i] + bw / 2, base_y - h_r - 6, f'{rep_h[0]["trace"][i]:.2f}',
                size=13, fill=WHITE, weight=700, o=0)
        sc.text(f'rl-{i}', rx[i] + bw / 2, base_y + 18, f'S{i}', size=13, fill=GREY, o=0)

    # Bottom value readout bar
    sc.rect('tbar', 18, 232, 364, 42, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    sc.text('ttxt', 200, 258, bi('both rules match until a state is revisited',
                                 '在重复访问同一状态之前，两种迹完全一致'),
            size=13, fill=GREY, weight=700, o=0)

    def set_step(t_idx, hl_state, diff=False):
        ea = acc_h[t_idx]['trace']
        er = rep_h[t_idx]['trace']
        ch = {}
        for i in range(2):
            ha = max(3.0, ea[i] * sc_y)
            hr = max(3.0, er[i] * sc_y)
            ca = YELLOW if (i == hl_state) else BLUE
            cr = YELLOW if (i == hl_state) else TEAL
            ch[f'ab-{i}'] = {'y': base_y - ha, 'height': ha, 'fill': ca}
            ch[f'av-{i}'] = {'y': base_y - ha - 6, 'text': f'{ea[i]:.2f}', 'fill': ca if i == hl_state else WHITE}
            ch[f'rb-{i}'] = {'y': base_y - hr, 'height': hr, 'fill': cr}
            ch[f'rv-{i}'] = {'y': base_y - hr - 6, 'text': f'{er[i]:.2f}', 'fill': cr if i == hl_state else WHITE}
        return ch

    # Step 1: t = 0 visit State 0 -> [1.00, 0.00] on both sides
    s1 = {'hdr': {'o': 1, 'stroke': YELLOW}, 'htxt': {'o': 1},
          'base': {'o': 1}, 'one-ln': {'o': 1}, 'one-t': {'o': 1}, 'div': {'o': 1},
          'lh': {'o': 1}, 'rh': {'o': 1}, 'tbar': {'o': 1}, 'ttxt': {'o': 1}}
    for i in range(2):
        s1[f'ab-{i}'] = {'o': 1, 'fill': YELLOW if i == 0 else BLUE}
        s1[f'av-{i}'] = {'o': 1, 'fill': YELLOW if i == 0 else WHITE}
        s1[f'al-{i}'] = {'o': 1}
        s1[f'rb-{i}'] = {'o': 1, 'fill': YELLOW if i == 0 else TEAL}
        s1[f'rv-{i}'] = {'o': 1, 'fill': YELLOW if i == 0 else WHITE}
        s1[f'rl-{i}'] = {'o': 1}
    sc.change(bi('Each state keeps a “trace”: its share of credit for later news. The first visit sets that trace to 1.',
                 '每个状态有一个“资格迹”：以后来了新消息它能分到多少功劳。第一次到访时记为 1。'), s1)

    # Step 2: t = 1 visit State 1 -> State 0 decays to 0.72, State 1 becomes 1.00 (still equal!)
    s2 = {'htxt': {'text': bi('step 1: at state 1, S0 fades to 0.72', '第 1 步：到状态 1，S0 衰减到 0.72'), 'fill': YELLOW}}
    s2.update(set_step(1, hl_state=1))
    sc.change(bi('Move to the other state. The first trace fades to 0.72 and the new state gets 1. Both rules still agree.',
                 '走到另一个状态。前一个迹衰减到 0.72，新状态记 1。两种规则仍一样。'), s2)

    # Step 3: t = 2 revisit State 0 -> Accumulating jumps to 1.52 (> 1!), Replacing caps at 1.00!
    s3 = {'htxt': {'text': bi('step 2: back at state 0: 1.52 vs 1.00', '第 2 步：回到状态 0：1.52 对比 1.00'), 'fill': YELLOW},
          'tbar': {'stroke': YELLOW},
          'ttxt': {'text': bi('adding can pass 1; replacing goes back to 1',
                              '累积迹可超过 1；替换迹回到 1'), 'fill': YELLOW}}
    s3.update(set_step(2, hl_state=0, diff=True))
    sc.change(bi('Return to the first state. The adding rule puts 1 on top of the faded trace: 1.52. The replacing rule sets 1.',
                 '回到第一个状态。累积规则在衰减后的旧迹上再加 1，得 1.52；替换规则直接记 1。'), s3)

    # Step 4: Final TD error (0.29) updates V(0) differently: 1.93 vs 1.85
    sc.change(bi('One final error of 0.29 then lifts state 0 to 1.93 with adding, 1.85 with replacing: bigger trace, bigger share.',
                 '最后一个 0.29 的误差，让状态 0 的价值在累积规则下到 1.93，替换规则下到 1.85：迹越大分得越多。'), {
        'hdr': {'stroke': TEAL}, 'htxt': {'fill': WHITE},
        'ab-0': {'fill': BLUE}, 'av-0': {'fill': WHITE},
        'rb-0': {'fill': TEAL}, 'rv-0': {'fill': WHITE},
        'tbar': {'stroke': TEAL},
        'ttxt': {'text': bi(f'value of S0: adding {acc_v[0]:.2f}, replacing {rep_v[0]:.2f}',
                            f'S0 的价值：累积 {acc_v[0]:.2f}，替换 {rep_v[0]:.2f}'), 'fill': TEAL},
    })

    return sc


dims['trace-revisit-split'] = scene_trace_revisit_split().write(OUT, 'trace-revisit-split')
print(json.dumps(dims))
