import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('autonomous-driving')
FATAL = ns['FATAL']
FLEET_MILES_PER_YEAR = ns['FLEET_MILES_PER_YEAR']
miles_zero_failures = ns['miles_zero_failures']
miles_better = ns['miles_better']

m10, m100 = 10.0, 100.0
p10 = math.exp(-FATAL * m10 * 1e6) * 100
p100 = math.exp(-FATAL * m100 * 1e6) * 100
m_zero = miles_zero_failures(FATAL, 0.95) / 1e6
p_zero = math.exp(-FATAL * m_zero * 1e6) * 100
yr_zero = miles_zero_failures(FATAL, 0.95) / FLEET_MILES_PER_YEAR

m_zero_b = miles_zero_failures(FATAL, 0.95) / 1e9
m_zero_yi = m_zero_b * 10
m_better_b = miles_better(FATAL, 0.20, power=0.80) / 1e9
m_better_yi = m_better_b * 10
yr_better = miles_better(FATAL, 0.20, power=0.80) / FLEET_MILES_PER_YEAR

OUT = R / 'public' / 'anim' / 'autonomous-driving'
dims = {}


def scene_miles_to_prove_safety():
    sc = Scene(bi('Why test miles alone cannot prove safety',
                  '为什么单靠路测难以证明安全'), h=304)

    ax = Axes(sc, 'ax', x=54, y=24, w=318, h=124,
              xlim=(0, 300), ylim=(0, 105),
              xticks=[0, 100, 200, 300], yticks=[0, 50, 100],
              xlabel=bi('clean miles (millions)', '无死亡里程（百万英里）'),
              ylabel=bi('chance of 0 deaths (%)', '零死亡概率 (%)'),
              shown=False)

    xs = [i * 5 for i in range(61)]
    ys = [math.exp(-FATAL * x * 1e6) * 100 for x in xs]
    sc.polyline('curve', ax.pts(xs, ys), color=BLUE, sw=2.4, o=0)

    # 5% threshold line (for 95% confidence)
    sc.line('thr', ax.X(0), ax.Y(5), ax.X(300), ax.Y(5),
            color=TEAL, sw=1.4, dash='4 3', o=0)
    sc.text('thr-lbl', ax.X(18), ax.Y(5) - 8, bi('5% goal', '5% 门槛'),
            size=13, color=TEAL, anchor='start', o=0)

    # Breadcrumb dots and moving marker
    sc.circle('p10', ax.X(m10), ax.Y(p10), 4.2, fill=BLUE, o=0)
    sc.circle('p100', ax.X(m100), ax.Y(p100), 4.2, fill=BLUE, o=0)
    sc.circle('dot', ax.X(m10), ax.Y(p10), 5.5, fill=YELLOW, o=0)
    sc.text('tag', ax.X(36), ax.Y(93),
            bi(f'10M: {p10:.1f}%', f'1000万: {p10:.1f}%'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Bottom scale comparison: 0.27B (match human) vs 11.34B (prove 20% safer)
    bx, bw = 132, 240
    w_zero = max(6.0, bw * (m_zero_b / m_better_b))
    sc.text('b1-lbl', 20, 214, bi('Match humans', '不差于人类'),
            size=13, color=GREY, anchor='start', o=0)
    sc.rect('b1', bx, 201, w_zero, 16, fill=TEAL, rx=3, o=0)
    sc.text('b1-val', bx + w_zero + 8, 214,
            bi(f'{m_zero_b:.2f}B mi', f'{m_zero_yi:.2f}亿英里'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    sc.text('b2-lbl', 20, 244, bi('20% safer', '比人安全 20%'),
            size=13, color=GREY, anchor='start', o=0)
    sc.rect('b2', bx, 231, w_zero, 16, fill=YELLOW, rx=3, o=0)
    sc.text('b2-val', bx + bw - 4, 225,
            bi(f'{m_better_b:.2f}B mi ({yr_better:.0f} yr)',
               f'{m_better_yi:.1f}亿英里（{yr_better:.0f}年）'),
            size=13, color=YELLOW, anchor='end', weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 260, 368, 34, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 260 + 17 + 5,
            bi('Road miles need simulation and scenario tests',
               '单靠路测不够，还需结合仿真与场景测试'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: 10M clean miles -> 89.7%
    s1 = ax.show(1)
    s1.update({
        'curve': {'o': 1},
        'dot': {'o': 1, 'fill': YELLOW},
        'tag': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Even if a test fleet is no safer than human drivers, 10 million fatal-crash-free miles still happens {p10:.1f}% of the time.',
                 f'就算测试车队只和人类司机一样安全，开 1000 万英里零死亡的概率仍有 {p10:.1f}%。'), s1)

    # Step 2: Slide to 100M clean miles -> 33.6%, reveal 5% goal
    sc.change(bi(f'After 100 million clean miles, that chance is still {p100:.1f}%, far above the 5% needed for 95% confidence.',
                 f'零死亡开到 1 亿英里后，这一概率仍有 {p100:.1f}%，远高于 95% 置信所需的 5% 门槛。'), {
        'p10': {'o': 1},
        'dot': {'cx': ax.X(m100), 'cy': ax.Y(p100), 'fill': YELLOW},
        'tag': {'x': ax.X(118), 'y': ax.Y(44),
                'text': bi(f'100M: {p100:.1f}%', f'1亿: {p100:.1f}%'), 'fill': YELLOW},
        'thr': {'o': 1}, 'thr-lbl': {'o': 1},
    })

    # Step 3: Slide to 274.8M clean miles -> crosses 5% goal (12.6 years)
    sc.change(bi(f'Reaching 5% takes {m_zero:.1f} million clean miles—{yr_zero:.1f} years for 100 nonstop cars—just to match the human rate.',
                 f'降到 5% 需要 {m_zero:.1f} 百万英里无死亡（100 辆车不停开 {yr_zero:.1f} 年），仅证明不比人差。'), {
        'p100': {'o': 1},
        'dot': {'cx': ax.X(m_zero), 'cy': ax.Y(p_zero), 'fill': YELLOW},
        'tag': {'x': ax.X(282), 'y': ax.Y(25), 'anchor': 'end',
                'text': bi(f'{m_zero:.1f}M ({yr_zero:.1f} yr)', f'{m_zero:.1f}百万（{yr_zero:.1f}年）'),
                'fill': YELLOW},
        'thr': {'stroke': YELLOW}, 'thr-lbl': {'fill': YELLOW},
    })

    # Step 4: Bottom comparison bar grows to 11.34B miles (518 fleet-years)
    sc.change(bi(f'Proving the fleet is 20% safer with 80% detection power jumps to {m_better_b:.2f} billion miles, or {yr_better:.0f} fleet-years.',
                 f'要以 80% 把握证明比人类安全 20%，所需里程暴增到 {m_better_yi:.1f} 亿英里（{yr_better:.0f} 个车队年）。'), {
        'dot': {'fill': TEAL}, 'tag': {'fill': TEAL},
        'thr': {'stroke': TEAL}, 'thr-lbl': {'fill': TEAL},
        'b1-lbl': {'o': 1}, 'b1': {'o': 1}, 'b1-val': {'o': 1},
        'b2-lbl': {'o': 1, 'fill': YELLOW},
        'b2': {'o': 1, 'width': bw, 'fill': YELLOW},
        'b2-val': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Because fatal crashes are rare, road miles alone cannot prove safety before release; teams combine them with simulation and scenario tests.',
                 '致命事故极罕见，单靠路测无法在发布前证明安全，必须结合仿真与场景测试。'), {
        'b2-lbl': {'fill': GREY},
        'b2': {'fill': RED},
        'b2-val': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['miles-to-prove-safety'] = scene_miles_to_prove_safety().write(OUT, 'miles-to-prove-safety')
print(json.dumps(dims))
