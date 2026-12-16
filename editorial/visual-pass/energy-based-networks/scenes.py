import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('energy-based-networks')
TARGET = ns['TARGET']
q0, q1 = float(TARGET[0]), float(TARGET[1])

t0 = ns['initial']()
e0, _ = ns['energy_jac'](t0)
nll0, _, p0 = ns['loss_grad'](t0)
avg_e0 = float(TARGET @ e0)

t_tr, _, (nll_tr, _, p_tr) = ns['train']()
e_tr, _ = ns['energy_jac'](t_tr)
avg_e_tr = float(TARGET @ e_tr)
e_gap = float(e_tr[1] - e_tr[0])

shift_c = 100
shifted = t_tr.copy()
shifted[-1] -= shift_c
e_sh, _ = ns['energy_jac'](shifted)
avg_e_sh = float(TARGET @ e_sh)
nll_sh, _, p_sh = ns['loss_grad'](shifted)

OUT = R / 'public' / 'anim' / 'energy-based-networks'
dims = {}


def scene_energy_shift_and_normalization():
    sc = Scene(bi('Why lowering every energy is not enough',
                  '为什么只压低全部能量还不够'), h=250)

    xs_l = [38, 80, 122, 164]
    xs_r = [236, 278, 320, 362]
    y_bot = 198.0
    bw = 26.0
    state_tags = ['−−', '−+', '+−', '++']

    def e_bar(val, drop=0.0):
        top = 122.0 - 26.0 * float(val) + drop
        top = min(y_bot - 14.0, max(52.0, top))
        return top, y_bot - top

    def p_bar(prob):
        h = max(3.0, float(prob) * 240.0)
        return y_bot - h, h

    # Baselines, center divider, target caps, and energy-gap marker
    sc.line('base-l', 18, y_bot, 184, y_bot, stroke=DIM, width=1.2, o=0)
    sc.line('base-r', 216, y_bot, 384, y_bot, stroke=DIM, width=1.2, o=0)
    sc.line('mid', 200, 20, 200, 232, stroke=DIM, width=1.2, dash='4 3', o=0)

    for i, cx in enumerate(xs_r):
        ty, _ = p_bar(TARGET[i])
        sc.line(f'tgt-{i}', cx - 15, ty, cx + 15, ty, stroke=GREY, width=1.6, dash='3 2', o=0)

    top_low_sh, _ = e_bar(e_tr[0], drop=48.0)
    top_hi_sh, _ = e_bar(e_tr[1], drop=48.0)
    sc.line('gap-top', xs_l[0], top_hi_sh, xs_l[1], top_hi_sh, stroke=YELLOW, width=1.4, dash='3 2', o=0)
    sc.line('gap-v', xs_l[0], top_hi_sh, xs_l[0], top_low_sh, stroke=YELLOW, width=2.0, o=0)

    # All rects drawn before any text
    for i in range(4):
        ey, eh = e_bar(e0[i])
        sc.rect(f'eb-{i}', xs_l[i] - bw / 2, ey, bw, eh, fill=PURPLE, rx=4, o=0)
        py, ph = p_bar(p0[i])
        sc.rect(f'pb-{i}', xs_r[i] - bw / 2, py, bw, ph, fill=BLUE, rx=4, o=0)

    # All text elements drawn after rects
    sc.text('hdr-l', 101, 20, bi('energy E (lower wins)', '能量 E（越低越优）'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('avg-l', 101, 40, bi(f'mean E = {avg_e0:.2f}', f'平均 E = {avg_e0:.2f}'), size=13, color=GREY, weight=600, o=0)
    sc.text('hdr-r', 300, 20, bi('probability p', '归一化概率 p'), size=13, color=TEAL, weight=700, o=0)
    sc.text('status-r', 300, 40, bi('dashed = target', '虚线 = 目标概率'), size=13, color=GREY, weight=600, o=0)

    sc.text('gap-lbl', 101, top_hi_sh - 10, bi(f'gap = {e_gap:.2f}', f'能量差 = {e_gap:.2f}'),
            size=13, color=YELLOW, weight=700, o=0)

    for i in range(4):
        sc.text(f'sl-{i}', xs_l[i], 218, state_tags[i], size=13, color=GREY, weight=600, o=0)
        sc.text(f'sr-{i}', xs_r[i], 218, state_tags[i], size=13, color=GREY, weight=600, o=0)
        py, _ = p_bar(p0[i])
        sc.text(f'pv-{i}', xs_r[i], py - 7, f'{p0[i]:.2f}', size=13, color=BLUE, weight=700, o=0)

    # Step 1: Untrained energies and mismatched probabilities
    s1 = {
        'base-l': {'o': 1}, 'base-r': {'o': 1}, 'mid': {'o': 1},
        'hdr-l': {'o': 1}, 'avg-l': {'o': 1}, 'hdr-r': {'o': 1}, 'status-r': {'o': 1},
    }
    for i in range(4):
        s1[f'tgt-{i}'] = {'o': 1}
        s1[f'eb-{i}'] = {'o': 1}
        s1[f'pb-{i}'] = {'o': 1, 'fill': YELLOW}
        s1[f'pv-{i}'] = {'o': 1, 'fill': YELLOW}
        s1[f'sl-{i}'] = {'o': 1}
        s1[f'sr-{i}'] = {'o': 1}
    sc.change(bi(f'In this toy example, four sign pairs start with untrained energies (left); their probabilities miss targets {q0:.1f} and {q1:.1f}.',
                 f'在这个小例子里，四种正负组合起初有未训练的能量（左）；归一化后，概率偏离目标 {q0:.1f} 与 {q1:.1f}。'), s1)

    # Step 2: Training shapes energy valleys/hills -> probabilities match 0.40, 0.10, 0.10, 0.40
    s2 = {
        'avg-l': {'text': bi(f'mean E = {avg_e_tr:.2f}', f'平均 E = {avg_e_tr:.2f}')},
        'status-r': {'fill': YELLOW, 'text': bi('matches target ✓', '精确匹配目标 ✓')},
    }
    for i in range(4):
        ey, eh = e_bar(e_tr[i])
        py, ph = p_bar(p_tr[i])
        s2[f'eb-{i}'] = {'y': ey, 'height': eh, 'fill': YELLOW}
        s2[f'pb-{i}'] = {'y': py, 'height': ph, 'fill': YELLOW}
        s2[f'pv-{i}'] = {'y': py - 7, 'fill': YELLOW, 'text': f'{p_tr[i]:.2f}'}
    sc.change(bi(f'Training lowers favored states and raises rivals until probabilities match {p_tr[0]:.2f}, {p_tr[1]:.2f}, {p_tr[2]:.2f}, {p_tr[3]:.2f}.',
                 f'训练同时压低目标状态、抬高竞争状态，使概率精确匹配 {p_tr[0]:.2f}、{p_tr[1]:.2f}、{p_tr[2]:.2f}、{p_tr[3]:.2f}。'), s2)

    # Step 3: Subtract 100 from every energy -> all 4 energy bars drop together, probabilities unchanged!
    s3 = {
        'avg-l': {'fill': YELLOW, 'text': bi(f'mean E = {avg_e_sh:.1f} (−{shift_c})', f'平均 E = {avg_e_sh:.1f}（减 {shift_c}）')},
        'status-r': {'fill': TEAL, 'text': bi('unchanged ✓', '概率完全不变 ✓')},
    }
    for i in range(4):
        ey, eh = e_bar(e_tr[i], drop=48.0)
        s3[f'eb-{i}'] = {'y': ey, 'height': eh, 'fill': YELLOW}
        s3[f'pb-{i}'] = {'fill': TEAL}
        s3[f'pv-{i}'] = {'fill': TEAL}
    sc.change(bi(f'Now subtract {shift_c} from every energy: mean energy drops from {avg_e_tr:.2f} to {avg_e_sh:.1f}, yet probabilities do not move at all.',
                 f'若把所有能量同减 {shift_c}：平均能量从 {avg_e_tr:.2f} 降到 {avg_e_sh:.1f}，右侧概率却纹丝不动。'), s3)

    # Step 4: Highlight the preserved 1.39 energy gap that actually controls the 4:1 ratio
    s4 = {
        'avg-l': {'fill': GREY},
        'gap-top': {'o': 1}, 'gap-v': {'o': 1}, 'gap-lbl': {'o': 1, 'fill': YELLOW},
        'pb-0': {'fill': YELLOW}, 'pv-0': {'fill': YELLOW},
        'pb-1': {'fill': YELLOW}, 'pv-1': {'fill': YELLOW},
    }
    for i in range(4):
        s4[f'eb-{i}'] = {'fill': PURPLE}
    sc.change(bi(f'Dividing by the total cancels any shared shift; only the {e_gap:.2f} energy gap keeps {p_tr[0]:.2f} four times as likely as {p_tr[1]:.2f}.',
                 f'除以总和会抵消整体平移；只有 {e_gap:.2f} 的能量差，才让 {p_tr[0]:.2f} 的概率保持为 {p_tr[1]:.2f} 的四倍。'), s4)

    # Step 5: Final takeaway frame
    sc.change(bi('Pushing data energy down is only half the job: normalization means favored states must sit lower than competing ones.',
                 '压低数据能量只做了一半：由于归一化竞争，偏好状态必须比其他竞争状态更低才有效。'), {
        'gap-top': {'stroke': PURPLE}, 'gap-v': {'stroke': PURPLE}, 'gap-lbl': {'fill': PURPLE},
        'pb-0': {'fill': TEAL}, 'pv-0': {'fill': TEAL},
        'pb-1': {'fill': TEAL}, 'pv-1': {'fill': TEAL},
    })

    return sc


dims['energy-shift-and-normalization'] = scene_energy_shift_and_normalization().write(OUT, 'energy-shift-and-normalization')
print(json.dumps(dims))
