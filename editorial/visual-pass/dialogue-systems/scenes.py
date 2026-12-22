import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('dialogue-systems')
m = ns['model']()
update = ns['update']
plan = ns['plan']

b0 = [0.5, 0.5]
p0 = plan(m, b0, 1)

b1 = update(m, b0, 0)['posterior']         # [0.9, 0.1]
p1 = plan(m, b1, 1)

b_conflict = update(m, b1, 1)['posterior'] # [0.5, 0.5]
p_conflict0 = plan(m, b_conflict, 0)       # no query left -> handoff

b_confirm = update(m, b1, 0)['posterior']  # [81/82, 1/82]
p_confirm = plan(m, b_confirm, 1)          # offer:0 wins!

OUT = R / 'public' / 'anim' / 'dialogue-systems'
dims = {}


def scene_belief_and_action():
    sc = Scene(bi('How new replies shift belief and next action',
                  '新回答如何改变信念与下一步动作'), h=294)

    # Top belief bar: P(North) from 0 to 1 (x=96..356, width=260)
    bx0, bw = 96.0, 240.0
    sc.text('lbl-b', 88, 34, bi('North odds', '北入口概率'), size=13, fill=WHITE, anchor='end', weight=700, o=0)
    sc.rect('b-bg', bx0, 18, bw, 24, fill='#121928', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.rect('b-fill', bx0, 18, b0[0] * bw, 24, fill=BLUE, rx=4, o=0)
    sc.text('b-val', 344, 35, f'{b0[0]:.2f}', size=13, fill=YELLOW, anchor='start', weight=700, o=0)

    # Event banner (y=54..82)
    sc.rect('ev-bg', 18, 54, 364, 28, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('ev-txt', 200, 73, bi('start: no reply yet', '初始：尚未听到回答'),
            size=13, fill=WHITE, weight=700, o=0)

    # Action utility bars centered around zero line (value in [-1.1, +1.1])
    # Zero line at zx = 228; scale = 100 px per 1.0 utility
    zx = 228.0
    us = 95.0
    sc.line('zln', zx, 98, zx, 224, stroke=GREY, width=1.4, dash='3 3', o=0)
    sc.text('zlbl', zx, 240, '0', size=13, fill=GREY, o=0)

    rows = [
        ('offer', bi('offer North', '直接指北'), 106),
        ('ask', bi('ask again', '再问确认'), 148),
        ('hand', bi('handoff', '转人工'), 190),
    ]

    def bar_geom(v):
        w = max(3.0, abs(v) * us)
        x = zx if v >= 0 else zx - w
        return x, w

    init_vals = {
        'offer': p0['action_values']['offer:0'],
        'ask': p0['action_values']['ask'],
        'hand': p0['action_values']['handoff'],
    }
    for key, lbl, y in rows:
        v = init_vals[key]
        x, w = bar_geom(v)
        sc.text(f'al-{key}', 108, y + 19, lbl, size=13, fill=WHITE, anchor='end', o=0)
        sc.rect(f'ab-{key}', x, y, w, 26, fill=TEAL if v >= 0 else RED, rx=4, o=0)
        tx = (zx + w + 8) if v >= 0 else (zx + 8)
        sc.text(f'av-{key}', tx, y + 19, f'{v:+.2f}', size=13, fill=WHITE, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 18, 254, 364, 28, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('ttxt', 200, 273, bi('Best action depends on belief, costs & fallback',
                                 '最佳动作同时取决于信念、代价与回退选项'),
            size=13, fill=TEAL, weight=700, o=0)

    def set_bars(vals, winner):
        ch = {}
        for key, _, _ in rows:
            v = vals.get(key)
            if v is None:
                ch[f'ab-{key}'] = {'o': 0.2}
                ch[f'av-{key}'] = {'o': 0.2, 'text': bi('n/a', '不可用')}
            else:
                x, w = bar_geom(v)
                is_win = (key == winner)
                col = YELLOW if is_win else (TEAL if v >= 0 else RED)
                tx = (zx + w + 8) if v >= 0 else (zx + 8)
                ch[f'ab-{key}'] = {'o': 1, 'x': x, 'width': w, 'fill': col}
                ch[f'av-{key}'] = {'o': 1, 'x': tx, 'text': f'{v:+.2f}' + (' ★' if is_win else ''),
                                   'fill': YELLOW if is_win else WHITE}
        return ch

    # Step 1: Prior [0.5, 0.5] -> Ask (+0.50) beats handoff (-0.20) and offer (-1.00)
    s1 = {'lbl-b': {'o': 1}, 'b-bg': {'o': 1}, 'b-fill': {'o': 1}, 'b-val': {'o': 1},
          'ev-bg': {'o': 1, 'stroke': YELLOW}, 'ev-txt': {'o': 1, 'fill': YELLOW},
          'zln': {'o': 1}, 'zlbl': {'o': 1}}
    for key, _, _ in rows:
        s1[f'al-{key}'] = {'o': 1}
    s1.update(set_bars(init_vals, 'ask'))
    sc.change(bi(f'A made-up help desk: North or South is 50/50. Asking scores best ({init_vals["ask"]:+.2f}), above calling a person or guessing.',
                 f'虚构咨询台：南北入口各一半可能。先问一句得分最高（{init_vals["ask"]:+.2f}），胜过转人工或乱猜。'), s1)

    # Step 2: Hear "north" -> belief jumps to 0.90, yet Ask (+0.64) still beats Offer (+0.60)
    v1 = {'offer': p1['action_values']['offer:0'], 'ask': p1['action_values']['ask'], 'hand': p1['action_values']['handoff']}
    s2 = {
        'b-fill': {'width': b1[0] * bw, 'fill': YELLOW},
        'b-val': {'text': f'{b1[0]:.2f}', 'fill': YELLOW},
        'ev-txt': {'text': bi('hear "north" → belief 0.90', '听到“北入口” → 信念 0.90'), 'fill': YELLOW},
    }
    s2.update(set_bars(v1, 'ask'))
    sc.change(bi(f'Hearing "north" makes it {b1[0]:.2f}. Asking again ({v1["ask"]:+.2f}) still beats answering ({v1["offer"]:+.2f}): a clash can go to a person.',
                 f'听到“北”后概率升到 {b1[0]:.2f}，但再问（{v1["ask"]:+.2f}）仍胜过直接指路（{v1["offer"]:+.2f}），因为答案矛盾时可转人工。'), s2)

    # Step 3: Conflicting reply "south" -> belief drops back to 0.50, handoff (-0.20) saves us
    vc = {'offer': p_conflict0['action_values']['offer:0'], 'ask': None, 'hand': p_conflict0['action_values']['handoff']}
    s3 = {
        'b-fill': {'width': b_conflict[0] * bw, 'fill': RED},
        'b-val': {'text': f'{b_conflict[0]:.2f}', 'fill': RED},
        'ev-bg': {'stroke': RED},
        'ev-txt': {'text': bi('if next reply conflicts ("south") → 0.50', '若追问后回答冲突（“南”）→ 0.50'), 'fill': YELLOW},
    }
    s3.update(set_bars(vc, 'hand'))
    sc.change(bi(f'If the next answer says "south", it is {b_conflict[0]:.2f} again. With no questions left, a person ({vc["hand"]:+.2f}) beats guessing.',
                 f'如果第二次回答是“南”，概率回到 {b_conflict[0]:.2f}。不能再问时，转人工（{vc["hand"]:+.2f}）胜过乱猜。'), s3)

    # Step 4: Confirming reply "north" instead -> belief 0.99, Offer (+0.95) wins!
    vk = {'offer': p_confirm['action_values']['offer:0'], 'ask': p_confirm['action_values']['ask'], 'hand': p_confirm['action_values']['handoff']}
    s4 = {
        'b-fill': {'width': b_confirm[0] * bw, 'fill': YELLOW},
        'b-val': {'text': f'{b_confirm[0]:.2f}', 'fill': YELLOW},
        'ev-bg': {'stroke': TEAL},
        'ev-txt': {'text': bi('if next reply confirms ("north") → 0.99', '若追问得到确认（“北”）→ 0.99'), 'fill': YELLOW},
    }
    s4.update(set_bars(vk, 'offer'))
    sc.change(bi(f'If it says "north" again, it is {b_confirm[0]:.2f}. Now answering ({vk["offer"]:+.2f}) wins, even if another question were allowed.',
                 f'如果第二次仍是“北”，概率到 {b_confirm[0]:.2f}。即使还能再问，直接指路（{vk["offer"]:+.2f}）也更划算。'), s4)

    # Step 5: Takeaway
    sc.change(bi('In this small model, a question is worth it when its answer can change what you do by enough to repay the cost.',
                 '在这个小模型里，只有回答能改变下一步做法、且好处超过提问代价时，才值得再问。'), {
        'b-fill': {'fill': TEAL}, 'b-val': {'fill': TEAL},
        'ev-txt': {'fill': WHITE},
        'ab-offer': {'fill': TEAL}, 'av-offer': {'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['belief-and-action'] = scene_belief_and_action().write(OUT, 'belief-and-action')
print(json.dumps(dims))
