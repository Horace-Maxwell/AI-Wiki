import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('agent-evaluation')
TASKS = ns['TASKS']
TRIALS = ns['TRIALS']
probs = ns['true_probabilities']()
counts = {name: ns['run_trials'](p, seed) for seed, (name, p) in enumerate(probs.items())}
pass_hat = ns['pass_hat']
pass_at = ns['pass_at']

ks = list(range(1, TRIALS + 1))
st_at = [round(100 * pass_at(counts['steady'], TRIALS, k), 2) for k in ks]
sp_at = [round(100 * pass_at(counts['split'], TRIALS, k), 2) for k in ks]
st_hat = [round(100 * pass_hat(counts['steady'], TRIALS, k), 2) for k in ks]
sp_hat = [round(100 * pass_hat(counts['split'], TRIALS, k), 2) for k in ks]

OUT = R / 'public' / 'anim' / 'agent-evaluation'
dims = {}


def scene_reliability_vs_best_of_k():
    sc = Scene(bi('One try vs every try: which agent wins?',
                  '一次试对还是次次做对：谁更强？'), h=264)

    ax = Axes(sc, 'ax', x=46, y=26, w=180, h=156,
              xlim=(1, 8), ylim=(0, 105),
              xticks=[2, 4, 6, 8], yticks=[0, 50, 100],
              xlabel=bi('Tries per task', '每任务尝试次数'),
              ylabel=bi('Score (%)', '得分 (%)'),
              shown=False)

    # Curves & k=1 dots
    sc.polyline('c-st-at', ax.pts(ks, st_at), color=YELLOW, sw=2.2, dash='5 3', o=0)
    sc.polyline('c-sp-at', ax.pts(ks, sp_at), color=PURPLE, sw=2.2, dash='5 3', o=0)
    sc.polyline('c-st-hat', ax.pts(ks, st_hat), color=YELLOW, sw=2.6, o=0)
    sc.polyline('c-sp-hat', ax.pts(ks, sp_hat), color=YELLOW, sw=2.6, o=0)

    sc.circle('d-st1', ax.X(1), ax.Y(st_hat[0]), 4.5, fill=YELLOW, o=0)
    sc.circle('d-sp1', ax.X(1), ax.Y(sp_hat[0]), 4.5, fill=PURPLE, o=0)

    # Right summary cards (x=236..388, w=152)
    rx, rw = 236, 152
    cards = [
        ('c1', 't1', 26, bi(f'1 try: {st_hat[0]:.0f}% vs {sp_hat[0]:.0f}%',
                            f'单次：{st_hat[0]:.0f}% 对 {sp_hat[0]:.0f}%')),
        ('c2', 't2', 84, bi(f'Any of 4: {st_at[3]:.0f}% > {sp_at[3]:.0f}%',
                            f'4次对1次：{st_at[3]:.0f}% > {sp_at[3]:.0f}%')),
        ('c3', 't3', 142, bi(f'All 4: {sp_hat[3]:.0f}% > {st_hat[3]:.0f}% ✓',
                             f'4次全对：{sp_hat[3]:.0f}%>{st_hat[3]:.0f}% ✓')),
    ]
    for cid, tid, yy, label in cards:
        sc.rect(cid, rx, yy, rw, 44, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
        sc.text(tid, rx + rw / 2, yy + 27, label, size=13, color=WHITE, weight=600, o=0)

    # Legend swatches at bottom right
    sc.line('k-st', 244, 206, 262, 206, stroke=BLUE, width=2.8, o=0)
    sc.text('kl-st', 266, 210, bi('Steady', '稳定型'), size=13, color=BLUE, anchor='start', weight=600, o=0)
    sc.line('k-sp', 322, 206, 340, 206, stroke=PURPLE, width=2.8, o=0)
    sc.text('kl-sp', 344, 210, bi('Split', '两极型'), size=13, color=PURPLE, anchor='start', weight=600, o=0)

    # Step 1: Single-try average
    s1 = ax.show(1)
    s1.update({
        'd-st1': {'o': 1, 'fill': YELLOW}, 'd-sp1': {'o': 1, 'fill': PURPLE},
        'c1': {'o': 1, 'stroke': YELLOW}, 't1': {'o': 1, 'fill': YELLOW},
        'k-st': {'o': 1}, 'kl-st': {'o': 1}, 'k-sp': {'o': 1}, 'kl-sp': {'o': 1},
    })
    sc.change(bi(f'In a made-up audit of {TASKS} tasks, Steady averages {st_hat[0]:.0f}% on one try while Split averages {sp_hat[0]:.1f}%.',
                 f'在含 {TASKS} 个任务的虚构测试中，单次尝试下稳定型平均得 {st_hat[0]:.0f}%，两极型得 {sp_hat[0]:.1f}%。'), s1)

    # Step 2: At least one of k tries passes (pass@k)
    sc.change(bi(f'If tests can pick one good try out of 4, Steady climbs to {st_at[3]:.1f}%, beating Split at {sp_at[3]:.1f}%.',
                 f'若验证器能在 4 次尝试中挑出一次成功，稳定型升至 {st_at[3]:.1f}%，胜过两极型的 {sp_at[3]:.1f}%。'), {
        'd-st1': {'fill': BLUE}, 'c1': {'stroke': DIM}, 't1': {'fill': WHITE},
        'c-st-at': {'o': 1, 'stroke': YELLOW}, 'c-sp-at': {'o': 0.85, 'stroke': PURPLE},
        'c2': {'o': 1, 'stroke': YELLOW}, 't2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: All k tries must pass — Steady decays fast
    sc.change(bi(f'When every live interaction must be right, Steady plunges: all 4 tries succeed on only {st_hat[3]:.1f}% of tasks ({st_hat[7]:.1f}% for 8).',
                 f'若每次面向用户的交互都必须做对，稳定型急剧下滑：4 次全对仅 {st_hat[3]:.1f}%（8 次仅 {st_hat[7]:.1f}%）。'), {
        'c-st-at': {'stroke': BLUE, 'o': 0.4}, 'c-sp-at': {'o': 0.4},
        'c2': {'stroke': BLUE}, 't2': {'fill': BLUE},
        'c-st-hat': {'o': 1, 'stroke': YELLOW},
    })

    # Step 4: Split holds high pass^k because it always nails 22 tasks
    sc.change(bi(f'Split always solves 22 tasks and rarely solves the rest, so its all-4 score holds at {sp_hat[3]:.1f}%—more than double Steady.',
                 f'两极型在 22 个任务上每次必对，因此 4 次全对率保持在 {sp_hat[3]:.1f}%，是稳定型的两倍多。'), {
        'c-st-hat': {'stroke': BLUE},
        'c-sp-hat': {'o': 1, 'stroke': YELLOW},
        'c3': {'o': 1, 'stroke': YELLOW}, 't3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Lesson
    sc.change(bi('In this small audit, the ranking flips with the metric: score best-of-several when tests filter tries, and all-right when mistakes hurt.',
                 '在这个小例子里，排名随指标翻转：有测试筛选时看“至少对一次”，每次出错都有代价时看“次次全对”。'), {
        'c-sp-hat': {'stroke': PURPLE},
        'c3': {'stroke': TEAL}, 't3': {'fill': TEAL},
    })

    return sc


dims['reliability-vs-best-of-k'] = scene_reliability_vs_best_of_k().write(OUT, 'reliability-vs-best-of-k')
print(json.dumps(dims))
