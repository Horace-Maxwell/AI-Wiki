import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('continual-learning')
run_cl = ns['run']
domain_task = ns['domain_task']

lam_hi = 10000
mem_20 = 20

R_ft = run_cl(domain_task, 2, 'plain', seed=0)[0]
R_ewc = run_cl(domain_task, 2, 'ewc', lam=float(lam_hi), seed=0)[0]
R_rep = run_cl(domain_task, 2, 'replay', mem=mem_20, seed=0)[0]

t1_init = int(round(R_ft[0, 0] * 100))     # 94
t2_init = int(round(R_ft[0, 1] * 100))     # 7
ft_t1 = int(round(R_ft[1, 0] * 100))       # 6
ft_t2 = int(round(R_ft[1, 1] * 100))       # 99

ewc_t1 = int(round(R_ewc[1, 0] * 100))     # 82
ewc_t2 = int(round(R_ewc[1, 1] * 100))     # 26

rep_t1 = int(round(R_rep[1, 0] * 100))     # 96
rep_t2 = int(round(R_rep[1, 1] * 100))     # 98

t0, t50, t100 = 0, 50, 100
assert (t1_init, ft_t1, ft_t2, ewc_t1, ewc_t2, rep_t1, rep_t2) == (94, 6, 99, 82, 26, 96, 98)

OUT = R / 'public' / 'anim' / 'continual-learning'
dims = {}


def scene_stability_plasticity_and_replay():
    sc = Scene(bi('Keeping old skills while learning new ones',
                  '学习新任务时如何保住旧任务'), h=294)

    x0, bw = 134.0, 152.0

    def W_p(pct):
        return max(bw * (pct / 100.0), 3.0)

    # Top legend: top bar = Task 1 (old), bottom bar = Task 2 (new)
    sc.rect('lg-1', 136, 16, 12, 8, fill=BLUE, rx=2, o=0)
    sc.text('lgt-1', 152, 24, bi('Old task', '旧任务'),
            size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg-2', 238, 16, 12, 8, fill=TEAL, rx=2, o=0)
    sc.text('lgt-2', 254, 24, bi('New task', '新任务'),
            size=13, color=TEAL, anchor='start', o=0)

    # Bottom accuracy axis (0%, 50%, 100%)
    sc.line('ax-x', x0, 196, x0 + bw, 196, color=GREY, sw=1.4, o=0)
    for tv in (t0, t50, t100):
        tx = x0 + W_p(tv)
        sc.line(f'tk-{tv}', tx, 196, tx, 202, color=GREY, sw=1.3, o=0)
        sc.text(f'tl-{tv}', tx, 218, f'{tv}%', size=13, color=GREY, o=0)
    sc.text('ax-lbl', 68, 218, bi('Accuracy', '测试准确率'), size=13, color=GREY, o=0)

    # Row 1 (y=48..74): Plain fine-tuning (starts at 94% / 7%, then after Task 2 becomes 6% / 99%)
    sc.text('r1-l', 126, 65, bi('Plain training', '直接微调'),
            size=13, color=GREY, anchor='end', weight=700, o=0)
    sc.rect('r1-b1', x0, 48, W_p(t1_init), 10, fill=BLUE, rx=2, o=0)
    sc.rect('r1-b2', x0, 62, W_p(t2_init), 10, fill=TEAL, rx=2, o=0)
    sc.text('r1-v', x0 + bw + 8, 65, f'{t1_init}%',
            size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Row 2 (y=100..126): Stiff weight penalty (EWC lambda=10000: 82% old / 26% new)
    sc.text('r2-l', 126, 117, bi('Strong penalty', '强力惩罚'),
            size=13, color=GREY, anchor='end', weight=700, o=0)
    sc.rect('r2-b1', x0, 100, W_p(ewc_t1), 10, fill=BLUE, rx=2, o=0)
    sc.rect('r2-b2', x0, 114, W_p(ewc_t2), 10, fill=PURPLE, rx=2, o=0)
    sc.text('r2-v', x0 + bw + 8, 117, f'{ewc_t1}% / {ewc_t2}%',
            size=13, color=PURPLE, anchor='start', weight=700, o=0)

    # Row 3 (y=152..178): Replay (20 stored examples: 96% old / 98% new)
    sc.text('r3-l', 126, 169, bi(f'Replay ({mem_20})', f'回放（{mem_20}例）'),
            size=13, color=GREY, anchor='end', weight=700, o=0)
    sc.rect('r3-b1', x0, 152, W_p(rep_t1), 10, fill=BLUE, rx=2, o=0)
    sc.rect('r3-b2', x0, 166, W_p(rep_t2), 10, fill=TEAL, rx=2, o=0)
    sc.text('r3-v', x0 + bw + 8, 169, f'{rep_t1}% / {rep_t2}% ✓',
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('tbar', 12, 238, 376, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 261,
            bi('Stored old examples helped here',
               '在这个例子里，存下旧样本有帮助'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Learn first task -> 94% on old task before new task arrives
    s1 = {'lg-1': {'o': 1}, 'lgt-1': {'o': 1}, 'lg-2': {'o': 1}, 'lgt-2': {'o': 1},
          'ax-x': {'o': 1}, 'ax-lbl': {'o': 1},
          'r1-l': {'o': 1, 'fill': YELLOW},
          'r1-b1': {'o': 1, 'fill': YELLOW}, 'r1-b2': {'o': 0.3},
          'r1-v': {'o': 1, 'fill': YELLOW}}
    for tv in (t0, t50, t100):
        s1[f'tk-{tv}'] = {'o': 1}
        s1[f'tl-{tv}'] = {'o': 1}
    sc.change(bi(f'A small network learns a made-up first task and gets {t1_init}% of its test questions right.',
                 f'一个小网络先学一个虚构的任务，在该任务的测试题上答对 {t1_init}%。'), s1)

    # Step 2: Train on opposite second task -> old collapses 94% -> 6%, new jumps to 99%!
    sc.change(bi(f'Next it trains only on a new task with the opposite rule. New task: {ft_t2}%. Old task: down from {t1_init}% to {ft_t1}%.',
                 f'接着只训练规则相反的新任务：新任务答对 {ft_t2}%，旧任务从 {t1_init}% 掉到 {ft_t1}%。'), {
        'r1-b1': {'width': W_p(ft_t1), 'fill': RED},
        'r1-b2': {'o': 1, 'width': W_p(ft_t2), 'fill': YELLOW},
        'r1-v': {'text': f'{ft_t1}% / {ft_t2}%', 'fill': YELLOW},
    })

    # Step 3: Heavy EWC penalty (lambda=10000) holds old at 82%, blocks new at 26%
    sc.change(bi(f'A very strong penalty on changing the network keeps the old task at {ewc_t1}%, but the new task reaches only {ewc_t2}%.',
                 f'对改动网络施加很强的惩罚，旧任务保住 {ewc_t1}%，新任务却只学到 {ewc_t2}%。'), {
        'r1-l': {'fill': GREY}, 'r1-b2': {'fill': TEAL}, 'r1-v': {'fill': RED},
        'r2-l': {'o': 1, 'fill': YELLOW},
        'r2-b1': {'o': 1, 'fill': YELLOW}, 'r2-b2': {'o': 1, 'fill': YELLOW},
        'r2-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Replay 20 saved examples -> 96% old and 98% new!
    sc.change(bi(f'Replay: mix {mem_20} saved old examples into the training. The old task stays at {rep_t1}% and the new one reaches {rep_t2}%.',
                 f'回放：训练时混入 {mem_20} 个存下的旧样本。旧任务保持 {rep_t1}%，新任务达到 {rep_t2}%。'), {
        'r2-l': {'fill': GREY}, 'r2-b1': {'fill': BLUE}, 'r2-b2': {'fill': PURPLE}, 'r2-v': {'fill': PURPLE},
        'r3-l': {'o': 1, 'fill': YELLOW},
        'r3-b1': {'o': 1, 'fill': YELLOW}, 'r3-b2': {'o': 1, 'fill': YELLOW},
        'r3-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small run, protecting the old task made the new one hard to learn, and mixing in a few old examples did well on both.',
                 '在这个小例子里，死守旧任务会让新任务难学；混入少量旧样本，两边都学得不错。'), {
        'r3-l': {'fill': GREY}, 'r3-b1': {'fill': BLUE}, 'r3-b2': {'fill': TEAL}, 'r3-v': {'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['stability-plasticity-and-replay'] = scene_stability_plasticity_and_replay().write(
    OUT, 'stability-plasticity-and-replay'
)
print(json.dumps(dims))
