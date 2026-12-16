import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('neuromorphic-computing')
N = int(ns['N'])
FAN_OUT = int(ns['FAN_OUT'])
STEPS = int(ns['STEPS'])
ops_c = int(ns['ops_c'])
ops_e = int(ns['ops_e'])
rate_hz = float(ns['rate_hz'])
E_EVENT = float(ns['E_EVENT'])
E_DENSE = float(ns['E_DENSE'])
E_NEURON = float(ns['E_NEURON'])
p_star = float(ns['p_star'])
run_event_driven = ns['run_event_driven']

fewer_x = float(ops_c / ops_e)
hz_star = int(round(p_star * 1000.0))

p_exts = [0.001, 0.005, 0.02, 0.1, 0.2]
hzs, ratios = [], []
for p_ext in p_exts:
    rec, ops, upd = run_event_driven(p_ext)
    spikes = sum(len(r) for r in rec)
    hz = float(spikes / N / (STEPS / 1000.0))
    dense_ops = N * FAN_OUT * STEPS
    e_ev = E_EVENT * ops + E_NEURON * upd
    e_dn = E_DENSE * dense_ops + E_NEURON * upd
    hzs.append(hz)
    ratios.append(float(e_ev / e_dn))

r_low = ratios[1]
r_be = ratios[3]
r_hi = ratios[4]
hz_hi = hzs[4]

assert (round(rate_hz, 2), round(fewer_x, 1), hz_star) == (4.92, 203.4, 100)
assert [round(r, 3) for r in ratios] == [0.029, 0.068, 0.214, 0.999, 1.987]

OUT = R / 'public' / 'anim' / 'neuromorphic-computing'


def scene_event_driven_sparsity_breakeven():
    sc = Scene(bi('Event-driven savings depend on sparsity',
                  '事件驱动能否节能取决于脉冲稀疏度'), h=264)

    # Left panel: event/dense assumed energy ratio vs firing rate (0..210 Hz)
    sc.text('ax-hdr', 103, 20, bi('event / dense energy', '事件驱动与稠密能耗比'),
            size=13, fill=WHITE, weight=700, o=0)
    ax = Axes(sc, 'ax', 36, 34, 134, 134, (0.0, 210.0), (0.0, 2.1),
              xticks=[0, 100, 200], yticks=[0, 1, 2])

    sc.line('be-h', ax.X(0.0), ax.Y(1.0), ax.X(210.0), ax.Y(1.0),
            stroke=DIM, width=1.2, dash='3 3', o=0)
    sc.line('be-v', ax.X(float(hz_star)), ax.Y(0.0), ax.X(float(hz_star)), ax.Y(2.1),
            stroke=DIM, width=1.2, dash='3 3', o=0)
    sc.polyline('cv-er', ax.pts(hzs, ratios), stroke=TEAL, width=2.1, o=0)

    dot_cols = [TEAL, TEAL, TEAL, BLUE, RED]
    for i in range(len(hzs)):
        sc.circle(f'er-{i}', ax.X(hzs[i]), ax.Y(ratios[i]), 3.8, fill=dot_cols[i], o=0)

    sc.text('ax-sub', 103, 206, bi(f'firing rate (break-even {hz_star} Hz)', f'发放率（平衡点 {hz_star} Hz）'),
            size=13, fill=GREY, weight=600, o=0)

    # Right panel: 4 cards (rects drawn before text)
    cards = [
        ('ops', 34, bi(f'{rate_hz:.2f} Hz: {fewer_x:.1f}x less ✓',
                       f'{rate_hz:.2f} Hz：省 {fewer_x:.1f} 倍 ✓'), TEAL),
        ('low', 74, bi(f'{rate_hz:.2f} Hz ratio: {r_low:.3f} ✓',
                       f'{rate_hz:.2f} Hz 能耗比：{r_low:.3f} ✓'), TEAL),
        ('be', 114, bi(f'{hz_star} Hz tie: {r_be:.3f}',
                       f'{hz_star} Hz 持平：{r_be:.3f}'), BLUE),
        ('hi', 154, bi(f'{hz_hi:.1f} Hz: {r_hi:.3f} ✗',
                       f'{hz_hi:.2f} Hz 比：{r_hi:.3f} ✗'), RED),
    ]
    for key, yb, lbl, col in cards:
        sc.rect(f'bx-{key}', 182, yb, 204, 32, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
        sc.text(f'tx-{key}', 190, yb + 21, lbl, size=13, fill=col, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 224, 368, 30, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244,
            bi('Few spikes save energy; many spikes lose',
               '脉冲少时省能；脉冲多时反而吃亏'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Identical spike trains with 203.4x fewer synaptic ops at 4.92 Hz
    s1 = ax.show()
    s1.update({
        'ax-hdr': {'o': 1}, 'ax-sub': {'o': 1},
        'er-1': {'o': 1, 'fill': YELLOW, 'r': 5.0},
        'bx-ops': {'o': 1, 'stroke': YELLOW}, 'tx-ops': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this toy network, firing {rate_hz:.2f} times a second, working only when spikes arrive gives the same result with {fewer_x:.1f} times fewer operations.',
                 f'在这个玩具网络里（每秒发放 {rate_hz:.2f} 次），只在脉冲到来时才计算，结果相同，运算少了 {fewer_x:.1f} 倍。'), s1)

    # Step 2: Assumed unit energy costs -> 0.068 energy ratio at 4.92 Hz
    sc.change(bi(f'Assume each spike event costs {E_EVENT:.0f} energy units and a regular step costs {E_DENSE:.0f}. Even so, this network uses only {r_low:.3f} of the regular energy.',
                 f'假设每个脉冲事件耗 {E_EVENT:.0f} 个能量单位，常规一步耗 {E_DENSE:.0f} 个。即便如此，这个网络也只用常规方案的 {r_low:.3f}。'), {
        'bx-ops': {'stroke': DIM}, 'tx-ops': {'fill': TEAL},
        'cv-er': {'o': 1},
        'er-0': {'o': 1}, 'er-2': {'o': 1}, 'er-3': {'o': 1}, 'er-4': {'o': 1},
        'er-1': {'fill': YELLOW, 'r': 5.0},
        'bx-low': {'o': 1, 'stroke': YELLOW}, 'tx-low': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Break-even around 100 Hz (0.999)
    sc.change(bi(f'As firing gets busier, the extra cost adds up. Around {hz_star} Hz (spikes per second) the two designs use the same energy ({r_be:.3f}).',
                 f'发放越频繁，额外开销越多。在 {hz_star} Hz（每秒脉冲数）附近，两种设计耗能相同（{r_be:.3f}）。'), {
        'er-1': {'fill': TEAL, 'r': 3.8},
        'bx-low': {'stroke': DIM}, 'tx-low': {'fill': TEAL},
        'be-h': {'o': 1, 'stroke': YELLOW}, 'be-v': {'o': 1, 'stroke': YELLOW},
        'er-3': {'fill': YELLOW, 'r': 5.0},
        'bx-be': {'o': 1, 'stroke': YELLOW}, 'tx-be': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Dense firing at 200.91 Hz -> event-driven loses (1.987x)
    sc.change(bi(f'Past that point the event-driven design loses: at {hz_hi:.2f} Hz it uses {r_hi:.3f} times the energy of the regular one.',
                 f'过了这一点，事件驱动反而吃亏：在 {hz_hi:.2f} Hz 时，它的耗能是常规方案的 {r_hi:.3f} 倍。'), {
        'be-h': {'stroke': DIM}, 'be-v': {'stroke': DIM},
        'er-3': {'fill': BLUE, 'r': 3.8},
        'bx-be': {'stroke': DIM}, 'tx-be': {'fill': BLUE},
        'er-4': {'fill': YELLOW, 'r': 5.0},
        'bx-hi': {'o': 1, 'stroke': YELLOW}, 'tx-hi': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy with assumed costs, working only on spikes saves energy only while spikes are sparse enough.',
                 '在这个用假设代价的玩具例子里，只有脉冲足够稀疏时，只在脉冲到来时才计算才省能。'), {
        'er-4': {'fill': RED, 'r': 3.8},
        'bx-hi': {'stroke': DIM}, 'tx-hi': {'fill': RED},
        'bx-low': {'stroke': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims = {'event-driven-sparsity-breakeven': scene_event_driven_sparsity_breakeven().write(OUT, 'event-driven-sparsity-breakeven')}
print(json.dumps(dims))
