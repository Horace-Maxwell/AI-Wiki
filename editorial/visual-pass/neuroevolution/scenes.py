import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('neuroevolution')
N_W = int(ns['N_W'])
BUDGET = int(ns['BUDGET'])
RUNS = int(ns['RUNS'])
best_no_hid = int(ns['best'])
random_search = ns['random_search']
simple_ga = ns['simple_ga']

rs1 = [random_search(np.random.default_rng(s)) for s in range(RUNS)]
rs4 = [random_search(np.random.default_rng(s), 4.0) for s in range(RUNS)]
ga_res = [simple_ga(np.random.default_rng(s)) for s in range(RUNS)]

ok_rs1 = sum(r is not None for r in rs1)
ok_rs4_list = [r for r in rs4 if r is not None]
ok_ga_list = [r for r in ga_res if r is not None]

ok_rs4 = len(ok_rs4_list)
mean_rs4 = float(np.mean(ok_rs4_list))
ok_ga = len(ok_ga_list)
mean_ga = float(np.mean(ok_ga_list))
pop_sz = 50
n_hid = 2
n_pat = 4

assert (best_no_hid, ok_rs1, ok_rs4, ok_ga) == (3, 0, 43, 82)
assert (round(mean_rs4, 1), round(mean_ga, 1)) == (871.0, 576.8)

OUT = R / 'public' / 'anim' / 'neuroevolution'


def scene_evolving_network_wiring_and_weights():
    sc = Scene(bi('Evolving network weights without gradients',
                  '不用梯度，靠进化训练神经网络'), h=262)

    # Left panel: Network topology diagram (2 inputs -> optional 2 hidden -> 1 output)
    sc.text('net-hdr', 92, 18, bi('XOR network', '异或网络'), size=14, fill=WHITE, weight=700, o=0)

    in_pts = [(36, 66), (36, 134)]
    hid_pts = [(92, 66), (92, 134)]
    out_pt = (148, 100)

    # Direct wires (no hidden layer: 2 inputs -> 1 output, plus bias = 3 weights)
    sc.line('dw-0', in_pts[0][0] + 12, in_pts[0][1], out_pt[0] - 12, out_pt[1], stroke=RED, width=2.2, o=0)
    sc.line('dw-1', in_pts[1][0] + 12, in_pts[1][1], out_pt[0] - 12, out_pt[1], stroke=RED, width=2.2, o=0)

    # 2-2-1 wires (4 input->hidden + 2 hidden->output, plus 3 biases = 9 weights)
    for i, ip in enumerate(in_pts):
        for j, hp in enumerate(hid_pts):
            sc.line(f'hw-{i}{j}', ip[0] + 12, ip[1], hp[0] - 12, hp[1], stroke=BLUE, width=1.9, o=0)
    for j, hp in enumerate(hid_pts):
        sc.line(f'ow-{j}', hp[0] + 12, hp[1], out_pt[0] - 12, out_pt[1], stroke=BLUE, width=2.1, o=0)

    # Nodes
    for i, (cx, cy) in enumerate(in_pts):
        sc.circle(f'nd-in{i}', cx, cy, 11, fill='#172136', stroke=BLUE, sw=2, o=0)
    for j, (cx, cy) in enumerate(hid_pts):
        sc.circle(f'nd-h{j}', cx, cy, 11, fill='#172136', stroke=PURPLE, sw=2, o=0)
    sc.circle('nd-out', out_pt[0], out_pt[1], 11, fill='#172136', stroke=RED, sw=2, o=0)

    # Status badge under network
    sc.rect('net-box', 18, 174, 148, 34, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    sc.text('net-st', 92, 196,
            bi(f'no hidden: {best_no_hid}/{n_pat} ✗', f'无隐藏层：{best_no_hid}/{n_pat} ✗'),
            size=13, fill=RED, weight=700, o=0)

    # Right panel: 100-run solve count bars (budget 2000 evaluations)
    bx0, bw = 184, 196

    def bar_w(cnt):
        return max(4.0, bw * (cnt / RUNS))

    bars = [
        ('rs1', 54, bi(f'blind start draws: {ok_rs1}/{RUNS} ✗',
                       f'按初值盲抽：{ok_rs1}/{RUNS} ✗'), RED),
        ('rs4', 114, bi(f'wider blind draws: {ok_rs4}/{RUNS}',
                        f'宽四倍盲抽：{ok_rs4}/{RUNS}'), BLUE),
        ('ga', 174, bi(f'evolve top of {pop_sz}: {ok_ga}/{RUNS} ✓',
                       f'{pop_sz} 个体择优变异：{ok_ga}/{RUNS} ✓'), TEAL),
    ]
    for key, yb, lbl, col in bars:
        sc.text(f'lb-{key}', bx0, yb - 7, lbl, size=13, fill=col, anchor='start', weight=700, o=0)
        sc.rect(f'bg-{key}', bx0, yb, bw, 12, fill='#172136', stroke=DIM, sw=1, rx=3, o=0)
        sc.rect(f'fg-{key}', bx0, yb, 4, 12, fill=col, rx=3, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 224, 368, 30, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244,
            bi('Select & mutate networks—no gradients needed here',
               '在此测试中，靠择优与变异无需梯度也能训好网络'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: No hidden layer fails XOR (at most 3 of 4 patterns)
    sc.change(bi(f'In this synthetic XOR test, wiring inputs straight to the output gets at most {best_no_hid} of {n_pat} cases right in {BUDGET} tries.',
                 f'在这个合成异或测试中，输入直连输出而无隐藏单元时，{BUDGET} 次尝试最多只能答对 {n_pat} 种输入中的 {best_no_hid} 种。'), {
        'net-hdr': {'o': 1},
        'dw-0': {'o': 1, 'stroke': YELLOW}, 'dw-1': {'o': 1, 'stroke': YELLOW},
        'nd-in0': {'o': 1}, 'nd-in1': {'o': 1},
        'nd-out': {'o': 1, 'stroke': YELLOW},
        'net-box': {'o': 1}, 'net-st': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Add 2 hidden units (9 weights), blind start draws solve 0 of 100
    s2 = {
        'dw-0': {'o': 0}, 'dw-1': {'o': 0},
        'nd-h0': {'o': 1, 'stroke': YELLOW}, 'nd-h1': {'o': 1, 'stroke': YELLOW},
        'nd-out': {'stroke': BLUE},
        'net-st': {'text': bi(f'{n_hid} hidden ({N_W} weights)', f'{n_hid} 隐藏单元（{N_W} 权重）'), 'fill': YELLOW},
        'lb-rs1': {'o': 1, 'fill': YELLOW}, 'bg-rs1': {'o': 1}, 'fg-rs1': {'o': 1, 'width': bar_w(ok_rs1), 'fill': YELLOW},
    }
    for i in range(2):
        for j in range(2):
            s2[f'hw-{i}{j}'] = {'o': 1, 'stroke': YELLOW}
    for j in range(2):
        s2[f'ow-{j}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Adding {n_hid} hidden nodes gives {N_W} weights, yet {BUDGET} blind draws from the starting spread solve zero of {RUNS} runs.',
                 f'加入 {n_hid} 个隐藏单元共有 {N_W} 个权重，但按初始范围盲抽 {BUDGET} 次，在 {RUNS} 次运行中解出零次。'), s2)

    # Step 3: Wider blind draws (sd 4) solve 43 of 100 (mean 871.0 tries)
    s3 = {
        'nd-h0': {'stroke': PURPLE}, 'nd-h1': {'stroke': PURPLE},
        'net-st': {'fill': PURPLE},
        'lb-rs1': {'fill': RED}, 'fg-rs1': {'fill': RED},
        'lb-rs4': {'o': 1, 'fill': YELLOW}, 'bg-rs4': {'o': 1}, 'fg-rs4': {'o': 1, 'width': bar_w(ok_rs4), 'fill': YELLOW},
    }
    for i in range(2):
        for j in range(2):
            s3[f'hw-{i}{j}'] = {'stroke': PURPLE}
    for j in range(2):
        s3[f'ow-{j}'] = {'stroke': PURPLE}
    sc.change(bi(f'Drawing blind guesses four times wider solves {ok_rs4} of {RUNS} runs, taking {mean_rs4:.1f} tries on average when solved.',
                 f'把随机盲抽范围放宽四倍后，在 {RUNS} 次运行中解出 {ok_rs4} 次，成功时平均需 {mean_rs4:.1f} 次评估。'), s3)

    # Step 4: Simple neuroevolution GA solves 82 of 100 (mean 576.8 tries) with no gradients
    s4 = {
        'lb-rs4': {'fill': BLUE}, 'fg-rs4': {'fill': BLUE},
        'nd-h0': {'stroke': YELLOW}, 'nd-h1': {'stroke': YELLOW}, 'nd-out': {'stroke': YELLOW},
        'net-st': {'text': bi(f'all {n_pat}/{n_pat} solved ✓', f'全部 {n_pat}/{n_pat} 答对 ✓'), 'fill': YELLOW},
        'lb-ga': {'o': 1, 'fill': YELLOW}, 'bg-ga': {'o': 1}, 'fg-ga': {'o': 1, 'width': bar_w(ok_ga), 'fill': YELLOW},
    }
    for i in range(2):
        for j in range(2):
            s4[f'hw-{i}{j}'] = {'stroke': YELLOW}
    for j in range(2):
        s4[f'ow-{j}'] = {'stroke': YELLOW}
    sc.change(bi(f'Keeping the top networks of {pop_sz} and nudging weights—with no gradients—solves {ok_ga} of {RUNS} runs (mean {mean_ga:.1f} tries).',
                 f'每代从 {pop_sz} 个网络中择优并微调权重（不用梯度），在 {RUNS} 次运行中解出 {ok_ga} 次（均需 {mean_ga:.1f} 次）。'), s4)

    # Step 5: Takeaway
    s5 = {
        'nd-h0': {'stroke': TEAL}, 'nd-h1': {'stroke': TEAL}, 'nd-out': {'stroke': TEAL},
        'net-st': {'fill': TEAL},
        'lb-ga': {'fill': TEAL}, 'fg-ga': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    }
    for i in range(2):
        for j in range(2):
            s5[f'hw-{i}{j}'] = {'stroke': TEAL}
    for j in range(2):
        s5[f'ow-{j}'] = {'stroke': TEAL}
    sc.change(bi('In this small test, selecting and mutating a population trains network weights without gradients once the wiring fits the task.',
                 '在这个小测试里，只要网络结构足以表达任务，靠种群择优与变异不用梯度也能找出合适权重。'), s5)

    return sc


dims = {'evolving-network-wiring-and-weights': scene_evolving_network_wiring_and_weights().write(OUT, 'evolving-network-wiring-and-weights')}
print(json.dumps(dims))
