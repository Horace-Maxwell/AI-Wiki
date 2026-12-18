import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('hierarchical-rl')
exp = ns['experiment']()
ex = exp['exact']

p_val, p_stp, p_dec = ex['primitive']['value'], ex['primitive']['expected_steps'], ex['primitive']['expected_decisions']
s_val, s_stp, s_dec = ex['segments']['value'], ex['segments']['expected_steps'], ex['segments']['expected_decisions']
r_val, r_stp, r_dec = ex['restricted']['value'], ex['restricted']['expected_steps'], ex['restricted']['expected_decisions']

OUT = R / 'public' / 'anim' / 'hierarchical-rl'
dims = {}


def scene_decisions_vs_steps():
    sc = Scene(bi('Fewer decisions do not mean fewer real steps',
                  '少做几次决策不等于少走几步路'), h=308)

    # 7-cell corridor: 0..6
    cx0, cw, cy = 34, 48, 52
    for i in range(7):
        x = cx0 + i * cw
        sc.rect(f'c-{i}', x, cy, cw - 6, 30, fill='#172136', stroke=TEAL if i == 6 else BLUE, sw=1.6, rx=5, o=0)
        sc.text(f'ct-{i}', x + (cw - 6) / 2, cy + 20, str(i), size=13, color=TEAL if i == 6 else WHITE, weight=700, o=0)

    # Top label for current scheme
    sc.text('scheme', 200, 28, bi('Primitive step-by-step', '原始动作：一步一决策'), size=14, color=YELLOW, weight=700, o=0)

    # Arches above/below corridor for segments and detour
    sc.path('arch-1', f'M {cx0 + 21} {cy} Q {cx0 + 93} {cy - 18} {cx0 + 3 * cw + 21} {cy}', color=YELLOW, sw=2.2, o=0)
    sc.path('arch-2', f'M {cx0 + 3 * cw + 21} {cy} Q {cx0 + 4.5 * cw + 21} {cy - 18} {cx0 + 6 * cw + 21} {cy}', color=YELLOW, sw=2.2, o=0)
    sc.path('det-arc', f'M {cx0 + 2 * cw + 21} {cy + 30} Q {cx0 + 1.5 * cw + 21} {cy + 48} {cx0 + cw + 21} {cy + 30}', color=RED, sw=2.2, o=0)
    sc.text('det-lbl', cx0 + 1.5 * cw + 21, cy + 54, bi('detour at 2', '在 2 处绕路'), size=13, color=RED, weight=700, o=0)

    # Three meters: Decisions (max 8), Real steps (max 16), Start value (max 0.5)
    bx, bw = 126, 200
    rows = [
        ('dec', 118, bi('Decisions', '高层决策'), BLUE),
        ('stp', 154, bi('Real steps', '环境步数'), PURPLE),
        ('val', 190, bi('Start value', '起点价值'), TEAL),
    ]
    for k, y, lbl, col in rows:
        sc.text(f'{k}-l', 24, y + 14, lbl, size=13, color=WHITE, anchor='start', o=0)
        sc.rect(f'{k}-bg', bx, y, bw, 18, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
        sc.rect(f'{k}-b', bx, y, 4, 18, fill=col, rx=4, o=0)
        sc.text(f'{k}-v', bx + bw + 8, y + 14, '', size=13, color=GREY, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 238, 364, 42, fill='#172136', stroke=YELLOW, sw=1.4, rx=8, o=0)
    sc.text('bt', 200, 238 + 21 + 5,
            bi('Skills cut decision calls, not the underlying path',
               '技能只减少高层调用，不能省掉底层真实步数'),
            size=13, color=YELLOW, weight=700, o=0)

    def meter_set(dec, stp, val, hi='dec'):
        return {
            'dec-b': {'o': 1, 'width': max(4, dec / 8.0 * bw), 'fill': YELLOW if hi == 'dec' else BLUE},
            'dec-v': {'o': 1, 'text': f'{dec:.1f}', 'fill': YELLOW if hi == 'dec' else BLUE},
            'stp-b': {'o': 1, 'width': max(4, stp / 16.0 * bw), 'fill': YELLOW if hi == 'stp' else PURPLE},
            'stp-v': {'o': 1, 'text': f'{stp:.1f}', 'fill': YELLOW if hi == 'stp' else PURPLE},
            'val-b': {'o': 1, 'width': max(4, val / 0.5 * bw), 'fill': YELLOW if hi == 'val' else TEAL},
            'val-v': {'o': 1, 'text': f'{val:.2f}', 'fill': YELLOW if hi == 'val' else TEAL},
        }

    # Step 1: Primitive actions
    s1 = {'scheme': {'o': 1}}
    for i in range(7):
        s1[f'c-{i}'] = {'o': 1}; s1[f'ct-{i}'] = {'o': 1}
    for k, _, _, _ in rows:
        s1[f'{k}-l'] = {'o': 1}; s1[f'{k}-bg'] = {'o': 1}
    s1.update(meter_set(p_dec, p_stp, p_val, hi='dec'))
    sc.change(bi(f'In this stochastic corridor, moving step by step takes {p_stp:.1f} real steps and {p_dec:.1f} decisions (value {p_val:.2f}).',
                 f'在这条随机走廊里，逐步移动平均要走 {p_stp:.1f} 步、做 {p_dec:.1f} 次决策（价值 {p_val:.2f}）。'), s1)

    # Step 2: Segmented skills ("reach 3", "reach 6")
    s2 = meter_set(s_dec, s_stp, s_val, hi='dec')
    s2.update({'scheme': {'text': bi('Two skills: reach 3, then 6', '两个技能：先到 3，再到 6'), 'fill': YELLOW},
               'arch-1': {'o': 1}, 'arch-2': {'o': 1}})
    sc.change(bi(f'Calling two segment skills cuts high-level decisions to {s_dec:.1f}, while real steps ({s_stp:.1f}) and value ({s_val:.2f}) stay the same.',
                 f'改用两段技能后，高层决策降到 {s_dec:.1f} 次，但真实步数（{s_stp:.1f}）与价值（{s_val:.2f}）保持不变。'), s2)

    # Step 3: Restricted detour skill
    s3 = meter_set(r_dec, r_stp, r_val, hi='stp')
    s3.update({'scheme': {'text': bi('Detouring skill only (1 call)', '仅用绕路技能（只调用 1 次）'), 'fill': RED},
               'arch-1': {'o': 0}, 'arch-2': {'o': 0},
               'det-arc': {'o': 1, 'stroke': YELLOW}, 'det-lbl': {'o': 1, 'fill': YELLOW},
               'val-b': {'width': max(4, r_val / 0.5 * bw), 'fill': RED},
               'val-v': {'text': f'{r_val:.2f}', 'fill': RED}})
    sc.change(bi(f'A single detouring skill uses just {r_dec:.1f} call, yet doubles real steps to {r_stp:.1f} and drops start value to {r_val:.2f}.',
                 f'单个绕路技能虽只需 {r_dec:.1f} 次调用，却把真实步数翻倍到 {r_stp:.1f}，起点价值跌到 {r_val:.2f}。'), s3)

    # Step 4: Takeaway
    sc.change(bi('In this small corridor, fewer high-level calls never erase the real steps inside a skill, and a poor skill lowers value.',
                 '在这条小走廊里，减少高层调用不会省去技能内部的真实步数，差技能反而会拉低任务价值。'), {
        'det-arc': {'stroke': RED}, 'det-lbl': {'fill': RED},
        'stp-b': {'fill': RED}, 'stp-v': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


name = 'decisions-vs-real-steps'
dims[name] = scene_decisions_vs_steps().write(OUT, name)
print(json.dumps(dims))
