import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('human-ai-teaming')
phi = ns['phi']
acc_fn = ns['acc']

# Replay Scenario A ("comparable accuracy, opposite strengths") with exact seed 42
rng = np.random.default_rng(42)
k_ai = lambda z: 0.2 + 2.2 * z
k_h = lambda z: 2.4 - 2.2 * z


def make_cases(n):
    z = rng.uniform(0, 1, n)
    y = rng.uniform(0, 1, n) < 0.5
    sign = np.where(y, 1.0, -1.0)
    e_ai = sign * k_ai(z) + rng.normal(0, 1, n)
    e_h = sign * k_h(z) + rng.normal(0, 1, n)
    p_ai = 1 / (1 + np.exp(-2 * k_ai(z) * e_ai))
    return {'z': z, 'y': y, 'ai': p_ai > 0.5, 'conf': np.maximum(p_ai, 1 - p_ai),
            'logit': np.log(p_ai / (1 - p_ai)), 'hu': e_h > 0}


train = make_cases(20000)
d = make_cases(20000)
hu, ai = d['hu'], d['ai']

acc_h = 100.0 * float(acc_fn(hu, d))                    # 86.0
acc_ai = 100.0 * float(acc_fn(ai, d))                   # 86.3
sw50 = (hu != ai) & (rng.uniform(0, 1, len(hu)) < 0.5)
acc_unif = 100.0 * float(acc_fn(np.where(sw50, ai, hu), d))  # 86.3
_ = rng.uniform(0, 1, len(hu))

rely_cal = d['conf'] >= 0.8
acc_cal = 100.0 * float(acc_fn(np.where(rely_cal, ai, hu), d))  # 96.2

shown = 1 / (1 + np.exp(-3 * np.abs(d['logit'])))
rely_inf = shown >= 0.8
acc_inf = 100.0 * float(acc_fn(np.where(rely_inf, ai, hu), d))  # 91.7

bins = np.minimum((train['z'] * 10).astype(int), 9)
h_acc_bin = np.array([np.mean(train['hu'][bins == i] == train['y'][bins == i]) for i in range(10)])
defer = h_acc_bin[np.minimum((d['z'] * 10).astype(int), 9)] > d['conf']
acc_def = 100.0 * float(acc_fn(np.where(defer, hu, ai), d))    # 97.2

zs = np.linspace(0, 1, 51)
curve_h = [100.0 * phi(2.4 - 2.2 * float(z)) for z in zs]
curve_ai = [100.0 * phi(0.2 + 2.2 * float(z)) for z in zs]

OUT = R / 'public' / 'anim' / 'human-ai-teaming'
dims = {}


def scene_complementary_reliance():
    sc = Scene(bi('When a human and an AI beat both alone',
                  '人和 AI 什么时候才能胜过双方单干'), h=304)

    # Top panel: Accuracy across case type z in [0, 1]
    ax = Axes(sc, 'ax', x=52, y=20, w=320, h=110,
              xlim=(0, 1), ylim=(50, 102),
              xticks=[0.0, 0.5, 1.0], yticks=[50, 75, 100],
              xlabel=bi('case type z', '案件类型 z'),
              ylabel=bi('accuracy (%)', '准确率 (%)'),
              shown=False)

    sc.polyline('c-h', ax.pts(zs, curve_h), color=BLUE, sw=2.3, o=0)
    sc.polyline('c-ai', ax.pts(zs, curve_ai), color=PURPLE, sw=2.3, o=0)
    sc.text('tag-h', ax.X(0.50), ax.Y(68), bi('Human curve', '人类准确率'),
            size=13, color=BLUE, anchor='middle', weight=700, o=0)
    sc.text('tag-ai', ax.X(0.50), ax.Y(55), bi('AI curve', 'AI 准确率'),
            size=13, color=PURPLE, anchor='middle', weight=700, o=0)

    # Bottom scoreboard (scale 80% to 100% so differences between 86.3%, 91.7%, 96.2%, 97.2% are crystal clear)
    bx, bw = 148, 174

    def w_of(pct):
        return max(4.0, bw * (pct - 80.0) / 20.0)

    x_solo = bx + w_of(acc_ai)
    sc.line('solo-line', x_solo, 178, x_solo, 224, color=GREY, width=1.4, dash='3 2', o=0)

    sc.text('r1-lbl', 18, 194, bi('Best solo (AI)', '单干最高 (AI)'),
            size=13, color=GREY, anchor='start', o=0)
    sc.rect('r1-bar', bx, 181, w_of(acc_ai), 15, fill=PURPLE, rx=3, o=0)
    sc.text('r1-val', bx + bw + 8, 194, f'{acc_ai:.1f}%',
            size=13, color=PURPLE, anchor='start', weight=700, o=0)

    sc.text('r2-lbl', 18, 218, bi('Team rule', '人机协作'),
            size=13, color=GREY, anchor='start', o=0)
    sc.rect('r2-bar', bx, 205, w_of(acc_unif), 15, fill=YELLOW, rx=3, o=0)
    sc.text('r2-val', bx + bw + 8, 218, f'{acc_unif:.1f}%',
            size=13, color=YELLOW, anchor='start', weight=700, o=0)

    sc.text('rule-note', 200, 244,
            bi('50/50 blind switch on disagreements', '分歧时盲目按 50% 概率听从 AI'),
            size=13, color=YELLOW, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 256, 368, 34, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 17 + 5,
            bi('Route each case by calibrated confidence',
               '靠校准后的置信度把案件交给更擅长的一方'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Show complementary skill curves across z (human 86.0%, AI 86.3%)
    s1 = ax.show(1)
    s1.update({
        'c-h': {'o': 1}, 'c-ai': {'o': 1},
        'tag-h': {'o': 1}, 'tag-ai': {'o': 1},
        'r1-lbl': {'o': 1, 'fill': YELLOW},
        'r1-bar': {'o': 1, 'fill': YELLOW},
        'r1-val': {'o': 1, 'fill': YELLOW},
        'solo-line': {'o': 1},
    })
    sc.change(bi(f'In this invented simulation, the human ({acc_h:.1f}%) excels on low-z cases and the AI ({acc_ai:.1f}%) excels on high-z cases.',
                 f'在这个虚构模拟中，人（{acc_h:.1f}%）擅长低 z 案件，AI（{acc_ai:.1f}%）擅长高 z 案件。'), s1)

    # Step 2: Uniform 50% switching lands at 86.3% — never beats both
    sc.change(bi(f'Switching to the AI on half of disagreements at random scores {acc_unif:.1f}%: blind reliance cannot beat the stronger partner.',
                 f'遇到分歧若不分案件盲目按一半概率听 AI，团队仅得 {acc_unif:.1f}%，无法超越单干。'), {
        'r1-lbl': {'fill': GREY}, 'r1-bar': {'fill': PURPLE}, 'r1-val': {'fill': PURPLE},
        'r2-lbl': {'o': 1, 'fill': YELLOW},
        'r2-bar': {'o': 1, 'fill': YELLOW},
        'r2-val': {'o': 1, 'fill': YELLOW},
        'rule-note': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Learned deferral / calibrated confidence jumps to 97.2%
    sc.change(bi(f'Letting whoever has higher calibrated accuracy handle each case lifts team accuracy to {acc_def:.1f}%, beating both alone.',
                 f'按校准后的把握把每类案件交给更准的一方，团队准确率跃升至 {acc_def:.1f}%，显著胜过双方单干。'), {
        'r2-bar': {'width': w_of(acc_def), 'fill': YELLOW},
        'r2-val': {'text': f'✓ {acc_def:.1f}%', 'fill': YELLOW},
        'rule-note': {'text': bi('Defer each case by calibrated strength', '按校准后的擅长区间分工转交'),
                      'fill': YELLOW},
    })

    # Step 4: Inflated confidence pulls confidence-threshold reliance down to 91.7%
    sc.change(bi(f'If the AI exaggerates its confidence, the user follows it on cases where the human is better, dropping accuracy to {acc_inf:.1f}%.',
                 f'如果 AI 夸大显示的置信度，人会在自己更擅长的案件上盲从 AI，准确率跌回 {acc_inf:.1f}%。'), {
        'r2-bar': {'width': w_of(acc_inf), 'fill': YELLOW},
        'r2-val': {'text': f'{acc_inf:.1f}%', 'fill': YELLOW},
        'rule-note': {'text': bi('Overconfident AI display (≥ 80% rule)', 'AI 置信度虚高导致过度依赖'),
                      'fill': YELLOW},
    })

    # Step 5: Restore calibrated complementary bar in TEAL + takeaway
    sc.change(bi('In this simulation, the team beat its best member only when errors differed and calibrated confidence decided each case.',
                 '在这个模拟里，只有双方长处互补、并由校准后的置信度决定每案听谁的，团队才超越了最强单方。'), {
        'r2-lbl': {'fill': GREY},
        'r2-bar': {'width': w_of(acc_def), 'fill': TEAL},
        'r2-val': {'text': f'✓ {acc_def:.1f}%', 'fill': TEAL},
        'rule-note': {'o': 0},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['complementary-reliance'] = scene_complementary_reliance().write(OUT, 'complementary-reliance')
print(json.dumps(dims))
