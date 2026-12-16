import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('overfitting')
ORANGE = '#ffa657'
OUT = R / 'public' / 'anim' / 'overfitting'


def two_stage_selection():
    groups = (((0, 2, 4), (1, 0, 0)), ((0, 0, 4), (1, 1, 0)))
    sizes = (2, 2, 4)
    res = ns['select'](groups, sizes)
    win_g, win_c = res['selected']
    errs = res['errors']

    sc = Scene(bi('Two selection rounds hide coin-flip risk',
                  '两轮挑选掩盖了抛硬币般的真实风险'), h=284)

    sc.text('g0-hdr', 20, 48, bi('Group 0', '第 0 组'), size=13, fill=GREY, anchor='start', o=0)
    sc.text('g1-hdr', 20, 134, bi('Group 1', '第 1 组'), size=13, fill=GREY, anchor='start', o=0)

    coords = {
        (0, 0): (20, 56),
        (0, 1): (208, 56),
        (1, 0): (20, 142),
        (1, 1): (208, 142),
    }
    for g in range(2):
        for c in range(2):
            x, y = coords[(g, c)]
            tr, va, te = groups[g][c]
            cid = f'c{g}{c}'
            sc.rect(f'{cid}-box', x, y, 172, 54, fill='#182238', rx=8, stroke=DIM, stroke_width=1.5, o=0)
            sc.text(f'{cid}-id', x + 10, y + 20, f'({g}, {c})', size=13, fill=WHITE, anchor='start', weight=650, o=0)
            sc.text(f'{cid}-tr', x + 162, y + 20, bi(f'Train {tr}/{sizes[0]}', f'训练 {tr}/{sizes[0]}'),
                    size=13, fill=BLUE, anchor='end', o=0)
            sc.text(f'{cid}-va', x + 10, y + 42, bi(f'Validation {va}/{sizes[1]}', f'验证 {va}/{sizes[1]}'),
                    size=13, fill=BLUE, anchor='start', o=0)
            sc.text(f'{cid}-te', x + 162, y + 42, bi(f'Test {te}/{sizes[2]}', f'测试 {te}/{sizes[2]}'),
                    size=13, fill=ORANGE if te == sizes[2] else GREY, anchor='end', o=0)

    sc.rect('banner', 20, 218, 360, 42, fill='#182238', rx=8, stroke=TEAL, stroke_width=2, o=0)
    sc.text('banner-txt', 200, 244, '', size=14, fill=TEAL, weight=650, o=0)

    # Step 1: reveal the four candidates and highlight their training mistakes
    s1 = {'g0-hdr': {'o': 1}, 'g1-hdr': {'o': 1}}
    for g in range(2):
        for c in range(2):
            cid = f'c{g}{c}'
            s1[f'{cid}-box'] = {'o': 1}
            s1[f'{cid}-id'] = {'o': 1}
            s1[f'{cid}-tr'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('In this handpicked, made-up table, four random guessers in two groups are scored on 2 training items. 0/2 means 0 mistakes.',
                 '在这张手选的虚构表里，四个随机猜测器分成两组，先在 2 项训练数据上打分；0/2 表示 2 项错 0 项。'), s1)

    # Step 2: Round 1 (training selection within each group)
    s2 = {}
    for g in range(2):
        w_idx = res['within_group'][g]
        for c in range(2):
            cid = f'c{g}{c}'
            if c == w_idx:
                s2[f'{cid}-box'] = {'stroke': YELLOW, 'stroke-width': 2}
                s2[f'{cid}-tr'] = {'fill': YELLOW}
            else:
                s2[f'{cid}-box'] = {'o': 0.28}
                s2[f'{cid}-id'] = {'o': 0.28}
                s2[f'{cid}-tr'] = {'fill': BLUE, 'o': 0.28}
    sc.change(bi('Round one keeps the best training score in each group: rules (0, 0) and (1, 0) both make zero mistakes.',
                 '第一轮在每组留下训练犯错最少的一条：规则 (0, 0) 与 (1, 0) 都是零失误，其余出局。'), s2)

    # Step 3: score the two training winners on the 2-item validation set
    s3 = {
        'c00-box': {'stroke': DIM, 'stroke-width': 1.5},
        'c10-box': {'stroke': DIM, 'stroke-width': 1.5},
        'c00-tr': {'fill': TEAL},
        'c10-tr': {'fill': TEAL},
        'c00-va': {'o': 1, 'fill': YELLOW},
        'c10-va': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi('Scoring both survivors on the two-item validation set eliminates the first (2/2 wrong) and leaves (1, 0) at 0/2.',
                 '再把两位胜出者放到两项验证集上比拼：前一条全错（2/2），而 (1, 0) 依然交出 0/2。'), s3)

    # Step 4: Round 2 picks (1, 0)
    s4 = {
        'c00-box': {'o': 0.28},
        'c00-id': {'o': 0.28},
        'c00-tr': {'o': 0.28},
        'c00-va': {'fill': BLUE, 'o': 0.28},
        f'c{win_g}{win_c}-box': {'stroke': YELLOW, 'stroke-width': 2.5},
        f'c{win_g}{win_c}-va': {'fill': TEAL},
        'banner': {'o': 1, 'stroke': YELLOW},
        'banner-txt': {
            'o': 1, 'fill': YELLOW,
            'text': bi(f'Picked ({win_g}, {win_c}): train {int(errs[0])}, validation {int(errs[1])}',
                       f'选中 ({win_g}, {win_c})：训练 {int(errs[0])}，验证 {int(errs[1])}'),
        },
    }
    sc.change(bi('Round two picks rule (1, 0), boasting 0/2 training mistakes and 0/2 validation mistakes—a seemingly spotless record.',
                 '第二轮最终选中 (1, 0)：训练 0/2、验证 0/2，账面成绩看起来完美无瑕。'), s4)

    # Step 5: check the untouched 4-item test set
    s5 = {
        f'c{win_g}{win_c}-box': {'stroke': ORANGE, 'stroke-width': 2.5},
        f'c{win_g}{win_c}-te': {'o': 1, 'fill': YELLOW},
        'banner': {'stroke': ORANGE},
        'banner-txt': {
            'fill': YELLOW,
            'text': bi(f'Test check ({win_g}, {win_c}): 4/4 wrong (error {errs[2]})',
                       f'终测核验 ({win_g}, {win_c})：4/4 全错（错误率 {errs[2]}）'),
        },
    }
    sc.change(bi('Checking the untouched test set last reveals the truth: rule (1, 0) misses all 4/4 test items.',
                 '最后揭开从未参与挑选的测试集：胜出的 (1, 0) 竟然在测试集上 4/4 全错。'), s5)

    # Step 6: takeaway — show eliminated test counts dimly for context
    s6 = {
        f'c{win_g}{win_c}-te': {'fill': ORANGE},
        'c00-te': {'o': 0.35},
        'c01-te': {'o': 0.45},
        'c11-te': {'o': 0.45},
        'banner': {'stroke': YELLOW},
        'banner-txt': {
            'fill': YELLOW,
            'text': bi('Used to pick: 0/2, 0/2  |  Untouched test: 4/4',
                       '选择用的数据：0/2、0/2  |  未动测试集：4/4 全错'),
        },
    }
    sc.change(bi('In this handpicked table, the winner looks perfect on the data used to pick it, yet fails on new data.',
                 '在这张手选的表里，胜出者在用来挑选它的数据上看似完美，在新数据上却全错。'), s6)
    return sc


def selection_optimism():
    r1 = ns['minimum_noise'](4, 1)
    r4 = ns['minimum_noise'](4, 4)
    r16 = ns['minimum_noise'](4, 16)
    test_mean = float(ns['expected_errors'](4, 4, 8, 4, 16)['test'])

    m1 = [float(p) for p in r1['mass']]
    m4 = [float(p) for p in r4['mass']]
    m16 = [float(p) for p in r16['mass']]
    e1, e4, e16 = float(r1['mean_error']), float(r4['mean_error']), float(r16['mean_error'])
    pct_p0_16 = 100.0 * m16[0]

    sc = Scene(bi('More trials pile luck onto zero errors',
                  '尝试的候选越多，零失误假象越明显'), h=290)
    ax = Axes(sc, 'ax', x=48, y=54, w=328, h=144, xlim=(-0.5, 4.5), ylim=(0, 0.72),
              xlabel=bi('Mistakes k (out of 4)', '错误数 k（共 4 项）'),
              ylabel=bi('Probability', '概率'),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 0.2, 0.4, 0.6], shown=False)

    bw = 42
    base_y = ax.Y(0)
    for k in range(5):
        sc.rect(f'b{k}', ax.X(k) - bw / 2, base_y, bw, 0, fill=BLUE, rx=3, o=0)

    sc.text('p0-lbl', ax.X(0) - 4, base_y - 6, '', size=13, fill=WHITE, weight=650, o=0)

    sc.line('mean-ln', ax.X(4 * e1), ax.y, ax.X(4 * e1), base_y, stroke=BLUE, width=2, o=0)
    sc.text('mean-lbl', ax.X(4 * e1) + 6, ax.y + 12, '', size=13, fill=BLUE, weight=650, anchor='start', o=0)

    sc.line('test-ln', ax.X(4 * test_mean), ax.y, ax.X(4 * test_mean), base_y,
            stroke=ORANGE, width=2, stroke_dasharray='5 4', o=0)
    sc.text('test-lbl', ax.X(4 * test_mean) + 6, ax.y + 18,
            bi(f'test avg {4 * test_mean:.2f}', f'测试平均 {4 * test_mean:.2f}'),
            size=13, fill=ORANGE, anchor='start', weight=650, o=0)
    sc.arrow('gap-ln', ax.X(4 * e16) + 2, ax.y + 54, ax.X(4 * test_mean) - 2, ax.y + 54,
             stroke=ORANGE, width=2, o=0)

    sc.text('foot', W / 2, 270, '', size=13, fill=WHITE, weight=650, o=0)

    def bar_changes(mass, highlight_zero=False, color=BLUE):
        ch = {}
        for k, p in enumerate(mass):
            top = ax.Y(p)
            ch[f'b{k}'] = {
                'y': top,
                'height': max(base_y - top, 0.5 if p > 0 else 0),
                'o': 0.95 if p > 0 else 0,
                'fill': YELLOW if (highlight_zero and k == 0) else color,
            }
        return ch

    # Step 1: M = 1 (single candidate, no selection)
    s1 = ax.show(1)
    s1.update(bar_changes(m1, highlight_zero=False, color=BLUE))
    s1['mean-ln'] = {'o': 1, 'x1': ax.X(4 * e1), 'x2': ax.X(4 * e1), 'stroke': YELLOW}
    s1['mean-lbl'] = {'o': 1, 'x': ax.X(4 * e1) + 6, 'fill': YELLOW,
                      'text': bi(f'avg {4 * e1:.2f} wrong', f'平均错 {4 * e1:.2f} 项')}
    s1['foot'] = {'o': 1, 'text': bi('M = 1 guesser (no selection)', 'M = 1 条猜测器（不筛选）')}
    sc.change(bi(f'In this made-up pure-noise test on 4 coin-flip items, 1 random guesser averages 2 mistakes (error rate {e1:.3f}).',
                 f'在这个 4 项抛硬币纯噪声虚构实验里，单条随机候选平均错 2 项（平均错误率 {e1:.3f}）。'), s1)

    # Step 2: highlight k = 0 bar at M = 1 (ordinary sampling luck = 1/16)
    s2 = {
        'mean-ln': {'stroke': BLUE},
        'mean-lbl': {'fill': BLUE},
        'b0': {'fill': YELLOW},
        'p0-lbl': {'o': 1, 'fill': YELLOW, 'y': ax.Y(m1[0]) - 6, 'text': f'{m1[0]:.4f}'},
    }
    sc.change(bi(f'Even without searching, a single guesser hits zero mistakes by pure luck 1/16 of the time ({m1[0]:.4f}).',
                 f'即使完全不筛选，单条猜测器也有 1/16（{m1[0]:.4f}）的概率单凭运气拿到零失误。'), s2)

    # Step 3: turn knob to M = 4
    s3 = bar_changes(m4, highlight_zero=True, color=BLUE)
    s3['p0-lbl'] = {'fill': YELLOW, 'y': ax.Y(m4[0]) - 6, 'text': f'{m4[0]:.4f}'}
    s3['mean-ln'] = {'x1': ax.X(4 * e4), 'x2': ax.X(4 * e4), 'stroke': YELLOW}
    s3['mean-lbl'] = {'x': ax.X(4 * e4) + 6, 'fill': YELLOW,
                      'text': bi(f'avg {4 * e4:.2f} wrong', f'平均错 {4 * e4:.2f} 项')}
    s3['foot'] = {'text': bi(f'Best of 4: chance of 0 wrong {m4[0]:.4f}; mean error {e4:.3f}',
                             f'4 选 1：零错概率 {m4[0]:.4f}，平均错误 {e4:.3f}')}
    sc.change(bi(f'Picking the best of 4 independent guessers shifts the bars left, lowering average winning error to {e4:.3f}.',
                 f'若从 4 条独立猜测器中挑最好的一条，分布向左挤压，胜出者的平均错误率降到 {e4:.3f}。'), s3)

    # Step 4: turn knob to M = 16
    s4 = bar_changes(m16, highlight_zero=True, color=BLUE)
    s4['p0-lbl'] = {'fill': YELLOW, 'y': ax.Y(m16[0]) - 6, 'text': f'{m16[0]:.4f}'}
    s4['mean-ln'] = {'x1': ax.X(4 * e16), 'x2': ax.X(4 * e16), 'stroke': YELLOW}
    s4['mean-lbl'] = {'x': ax.X(4 * e16) + 6, 'y': ax.y + 30, 'fill': YELLOW,
                      'text': bi(f'avg {4 * e16:.2f} wrong', f'平均错 {4 * e16:.2f} 项')}
    s4['foot'] = {'text': bi(f'Best of 16: chance of 0 wrong {m16[0]:.4f}; mean error {e16:.3f}',
                             f'16 选 1：零错概率 {m16[0]:.4f}，平均错误 {e16:.3f}')}
    sc.change(bi(f'Picking the best of 16 guessers gives a {pct_p0_16:.2f}% chance of zero mistakes; its average error on the picking data falls to {e16:.3f}.',
                 f'从 16 条里挑最优，有 {pct_p0_16:.2f}% 的概率零错，它在挑选所用数据上的平均错误降到 {e16:.3f}。'), s4)

    # Step 5: reveal fixed fresh-test line at 0.500
    s5 = {
        'b0': {'fill': BLUE},
        'p0-lbl': {'fill': GREY},
        'mean-ln': {'stroke': TEAL},
        'mean-lbl': {'fill': TEAL},
        'test-ln': {'o': 1, 'stroke': YELLOW},
        'test-lbl': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Yet on fresh untouched test items, that winning guesser still averages {4 * test_mean:.2f} mistakes (error rate {test_mean:.3f}).',
                 f'然而放到未动过的新测试项上，那位胜出者平均仍会错 {4 * test_mean:.2f} 项（错误率停在 {test_mean:.3f}）。'), s5)

    # Step 6: takeaway
    s6 = {
        'test-ln': {'stroke': ORANGE},
        'test-lbl': {'fill': ORANGE},
        'gap-ln': {'o': 1},
        'foot': {
            'fill': YELLOW,
            'text': bi(f'Picking data {e1:.3f} → {e16:.3f}  |  new data {test_mean:.3f}',
                       f'挑选用数据 {e1:.3f} → {e16:.3f}  |  新数据恒为 {test_mean:.3f}'),
        },
    }
    sc.change(bi(f'In this pure-noise setup, more guessers widen the gap between picking-data error ({e16:.3f}) and new-data error ({test_mean:.3f}). Keep a clean test set.',
                 f'在这个纯噪声实验里，候选越多，挑选用数据上的错误（{e16:.3f}）与新数据上的错误（{test_mean:.3f}）差得越远，所以要留一份干净的测试集。'), s6)
    return sc


if __name__ == '__main__':
    dims = {}
    for name, fn in (('two-stage-selection', two_stage_selection),
                     ('selection-optimism', selection_optimism)):
        dims[name] = fn().write(OUT, name)
    print(json.dumps(dims))
