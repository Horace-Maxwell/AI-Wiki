"""Stepped animations for the overfitting article (follows ANIMATION-STANDARD.md)."""
import contextlib, io, json, re, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *  # noqa: E402

mdx = (R / 'src/content/articles/en/overfitting.mdx').read_text(encoding='utf-8')
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(re.search(r'```python\n(.*?)```', mdx, re.S).group(1), ns)
OUT = R / 'public' / 'anim' / 'overfitting'


# ---------------------------------------------------------------------------------------------
# Scene 1: Two-stage selection on the article's concrete count table (select(groups, (2, 2, 4)))
# ---------------------------------------------------------------------------------------------
def two_stage_selection():
    groups = (((0, 2, 4), (1, 0, 0)), ((0, 0, 4), (1, 1, 0)))
    sizes = (2, 2, 4)
    res = ns['select'](groups, sizes)
    win_g, win_c = res['selected']
    errs = res['errors']

    sc = Scene(bi('Two rounds of selection hide coin-flip test risk',
                  '两轮筛选压低分数，新测试仍是抛硬币'), h=250)

    # Group headers
    sc.text('g0-hdr', 20, 22, bi('Group 0', '第 0 组'), size=13, fill=GREY, anchor='start', o=0)
    sc.text('g1-hdr', 20, 108, bi('Group 1', '第 1 组'), size=13, fill=GREY, anchor='start', o=0)

    # Four candidate cards: (g, c)
    coords = {
        (0, 0): (20, 30),
        (0, 1): (208, 30),
        (1, 0): (20, 116),
        (1, 1): (208, 116),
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
            sc.text(f'{cid}-va', x + 10, y + 42, bi(f'Val {va}/{sizes[1]}', f'验证 {va}/{sizes[1]}'),
                    size=13, fill=BLUE, anchor='start', o=0)
            sc.text(f'{cid}-te', x + 162, y + 42, bi(f'Test {te}/{sizes[2]}', f'测试 {te}/{sizes[2]}'),
                    size=13, fill=RED if te == sizes[2] else GREY, anchor='end', o=0)

    # Bottom status / audit banner
    sc.rect('banner', 20, 192, 360, 42, fill='#182238', rx=8, stroke=TEAL, stroke_width=2, o=0)
    sc.text('banner-txt', 200, 218, '', size=14, fill=TEAL, weight=650, o=0)

    # Step 1: reveal the four candidates and their training mistakes
    s1 = {'g0-hdr': {'o': 1}, 'g1-hdr': {'o': 1}}
    for g in range(2):
        for c in range(2):
            cid = f'c{g}{c}'
            s1[f'{cid}-box'] = {'o': 1}
            s1[f'{cid}-id'] = {'o': 1}
            s1[f'{cid}-tr'] = {'o': 1}
    sc.change(bi('Four random candidates in two groups of two, scored on 2 training items.',
                 '两组各两条、共四条随机候选，先看它们在 2 项训练数据上的错误数。'), s1)

    # Step 2: Stage 1 (training selection within each group)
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
                s2[f'{cid}-tr'] = {'o': 0.28}
    sc.change(bi('Stage 1 keeps the fewest training mistakes per group: (0, 0) and (1, 0) both score 0/2.',
                 '第一轮每组留下训练错误最少的一条：(0, 0) 和 (1, 0) 都是 0/2，另外两条出局。'), s2)

    # Step 3: score the two training winners on the 2-item validation set
    s3 = {
        'c00-box': {'stroke': DIM, 'stroke-width': 1.5},
        'c10-box': {'stroke': DIM, 'stroke-width': 1.5},
        'c00-tr': {'fill': TEAL},
        'c10-tr': {'fill': TEAL},
        'c00-va': {'o': 1, 'fill': YELLOW},
        'c10-va': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi('Now score both training winners on 2 validation items: (0, 0) misses 2/2, (1, 0) misses 0/2.',
                 '再把两位训练胜出者放到 2 项验证集上：(0, 0) 错 2/2，(1, 0) 错 0/2。'), s3)

    # Step 4: Stage 2 picks (1, 0)
    s4 = {
        'c00-box': {'o': 0.28},
        'c00-id': {'o': 0.28},
        'c00-tr': {'o': 0.28},
        'c00-va': {'o': 0.28},
        f'c{win_g}{win_c}-box': {'stroke': TEAL, 'stroke-width': 2.5},
        f'c{win_g}{win_c}-va': {'fill': TEAL},
        'banner': {'o': 1},
        'banner-txt': {
            'o': 1,
            'text': bi(f'Selected ({win_g}, {win_c}): train {int(errs[0])}, valid {int(errs[1])}',
                       f'选中 ({win_g}, {win_c})：训练 {int(errs[0])}，验证 {int(errs[1])}'),
        },
    }
    sc.change(bi('Stage 2 picks (1, 0): zero training errors and zero validation errors—a perfect score.',
                 '第二轮选中 (1, 0)：训练 0/2、验证 0/2，报告分数看起来完美无缺。'), s4)

    # Step 5: audit the untouched 4-item test set
    s5 = {
        f'c{win_g}{win_c}-box': {'stroke': RED, 'stroke-width': 2.5},
        f'c{win_g}{win_c}-te': {'o': 1, 'fill': RED},
        'banner': {'stroke': RED},
        'banner-txt': {
            'fill': RED,
            'text': bi(f'Audit ({win_g}, {win_c}): train {errs[0]}, valid {errs[1]}, test {errs[2]}',
                       f'核验 ({win_g}, {win_c})：训练 {errs[0]}，验证 {errs[1]}，测试 {errs[2]}'),
        },
    }
    sc.change(bi('Only now do we audit the untouched 4-item test set: (1, 0) misses 4/4 (error 1).',
                 '最后才核验未动过的 4 项测试集：(1, 0) 错了 4/4（错误率 1）。'), s5)

    # Step 6: takeaway — show eliminated test counts dimly for context
    s6 = {
        'c01-te': {'o': 0.45},
        'c11-te': {'o': 0.45},
        'banner-txt': {
            'fill': WHITE,
            'text': bi('Seen 0/2, 0/2  |  Test 4/4',
                       '已见 0/2、0/2  |  测试 4/4'),
        },
    }
    sc.change(bi('Handpicked table: test counts (dim) never steered the choice, and the winner misses 4/4. Perfect seen scores say nothing about test data.',
                 '手选的表：测试数（暗色）从不参与选择，胜出者测试 4 项全错。完美的已见分数说明不了测试表现。'), s6)
    return sc


# ---------------------------------------------------------------------------------------------
# Scene 2: Exact minimum_noise(4, M) distribution morphing as M turns 1 -> 4 -> 16
# ---------------------------------------------------------------------------------------------
def selection_optimism():
    r1 = ns['minimum_noise'](4, 1)
    r4 = ns['minimum_noise'](4, 4)
    r16 = ns['minimum_noise'](4, 16)
    test_mean = float(ns['expected_errors'](4, 4, 8, 4, 16)['test'])

    m1 = [float(p) for p in r1['mass']]
    m4 = [float(p) for p in r4['mass']]
    m16 = [float(p) for p in r16['mass']]
    e1, e4, e16 = float(r1['mean_error']), float(r4['mean_error']), float(r16['mean_error'])

    sc = Scene(bi('More candidates pile probability onto 0 mistakes',
                  '候选越多，概率越向零错误集中'), h=250)
    ax = Axes(sc, 'ax', x=48, y=38, w=328, h=144, xlim=(-0.5, 4.5), ylim=(0, 0.72),
              xlabel=bi('Mistakes k (out of 4)', '错误数 k（共 4 项）'),
              ylabel=bi('Probability', '概率'),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 0.2, 0.4, 0.6])

    bw = 42
    base_y = ax.Y(0)
    for k in range(5):
        sc.rect(f'b{k}', ax.X(k) - bw / 2, base_y, bw, 0, fill=BLUE, rx=3, o=0)

    # Value readout above bar 0
    sc.text('p0-lbl', ax.X(0) - 4, base_y - 6, '', size=13, fill=YELLOW, weight=650, o=0)

    # Moving winning-mean vertical line + label
    sc.line('mean-ln', ax.X(4 * e1), ax.y, ax.X(4 * e1), base_y, stroke=YELLOW, width=2, o=0)
    sc.text('mean-lbl', ax.X(4 * e1) + 6, ax.y + 10, '', size=13, fill=YELLOW, weight=650, anchor='start', o=0)

    # Fixed untouched test mean line + optimism gap
    sc.line('test-ln', ax.X(4 * test_mean), ax.y, ax.X(4 * test_mean), base_y,
            stroke=RED, width=2, stroke_dasharray='5 4', o=0)
    sc.text('test-lbl', ax.X(4 * test_mean) + 6, ax.y + 18,
            bi(f'test avg {4 * test_mean:.2f}', f'测试平均 {4 * test_mean:.2f}'),
            size=13, fill=RED, anchor='start', weight=650, o=0)
    sc.arrow('gap-ln', ax.X(4 * e16) + 2, ax.y + 36, ax.X(4 * test_mean) - 2, ax.y + 36,
             stroke=RED, width=2, o=0)

    # Bottom readout
    sc.text('foot', W / 2, 238, '', size=13, fill=WHITE, o=0)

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
    s1['mean-ln'] = {'o': 1, 'x1': ax.X(4 * e1), 'x2': ax.X(4 * e1), 'stroke': BLUE}
    s1['mean-lbl'] = {'o': 1, 'x': ax.X(4 * e1) + 6, 'fill': BLUE, 'text': bi(f'avg {4 * e1:.2f} wrong', f'平均错 {4 * e1:.2f} 项')}
    s1['foot'] = {'o': 1, 'text': bi('M = 1 candidate (no selection)', 'M = 1 条候选（无选择）')}
    sc.change(bi(f'One random candidate on 4 fair items: symmetric around 2 mistakes (expected error {e1:.3f}).',
                 f'1 条随机候选在 4 项公平数据上：错误分布对称居中于 2 错（期望错误 {e1:.3f}）。'), s1)

    # Step 2: highlight k = 0 bar at M = 1 (ordinary sampling luck = 1/16)
    s2 = {
        'b0': {'fill': YELLOW},
        'p0-lbl': {'o': 1, 'y': ax.Y(m1[0]) - 6, 'text': f'{m1[0]:.4f}'},
    }
    sc.change(bi(f'Even with no selection, one candidate makes 0/4 mistakes with probability 1/16 ({m1[0]:.4f}).',
                 f'即使完全不做选择，单条候选也有 1/16（{m1[0]:.4f}）的概率碰巧 0 错。'), s2)

    # Step 3: turn knob to M = 4
    s3 = bar_changes(m4, highlight_zero=True, color=BLUE)
    s3['p0-lbl'] = {'y': ax.Y(m4[0]) - 6, 'text': f'{m4[0]:.4f}'}
    s3['mean-ln'] = {'x1': ax.X(4 * e4), 'x2': ax.X(4 * e4), 'stroke': YELLOW}
    s3['mean-lbl'] = {'x': ax.X(4 * e4) + 6, 'fill': YELLOW, 'text': bi(f'avg {4 * e4:.2f} wrong', f'平均错 {4 * e4:.2f} 项')}
    s3['foot'] = {'text': bi(f'M = 4 candidates: P(0 errors) = {m4[0]:.4f}, mean = {e4:.3f}',
                             f'M = 4 条候选：零错概率 {m4[0]:.4f}，均值 {e4:.3f}')}
    sc.change(bi(f'Pick the best of 4 independent candidates: mass shifts left, expected error drops to {e4:.3f}.',
                 f'从 4 条独立候选中挑最优：分布向左挤压，期望胜出错误降至 {e4:.3f}。'), s3)

    # Step 4: turn knob to M = 16
    s4 = bar_changes(m16, highlight_zero=True, color=BLUE)
    s4['p0-lbl'] = {'y': ax.Y(m16[0]) - 6, 'text': f'{m16[0]:.4f}'}
    s4['mean-ln'] = {'x1': ax.X(4 * e16), 'x2': ax.X(4 * e16), 'stroke': YELLOW}
    s4['mean-lbl'] = {'x': ax.X(4 * e16) + 6, 'y': ax.y + 30, 'fill': YELLOW, 'text': bi(f'avg {4 * e16:.2f} wrong', f'平均错 {4 * e16:.2f} 项')}
    s4['foot'] = {'text': bi(f'M = 16 candidates: P(0 errors) = {m16[0]:.4f}, mean = {e16:.3f}',
                             f'M = 16 条候选：零错概率 {m16[0]:.4f}，均值 {e16:.3f}')}
    sc.change(bi(f'Pick the best of 16 candidates: {100 * m16[0]:.2f}% chance of 0 errors, mean error falls to {e16:.3f}.',
                 f'从 16 条候选中挑最优：零错概率升至 {100 * m16[0]:.2f}%，平均错误降至 {e16:.3f}。'), s4)

    # Step 5: reveal fixed fresh-test line at 0.500 and the optimism gap
    s5 = {
        'b0': {'fill': GREY},
        'p0-lbl': {'fill': GREY},
        'mean-ln': {'stroke': GREY},
        'mean-lbl': {'fill': GREY},
        'test-ln': {'o': 1},
        'test-lbl': {'o': 1},
    }
    sc.change(bi(f'Meanwhile, the winning sheet\'s expected error on untouched test items stays at {test_mean:.3f}.',
                 f'然而，胜出表在未动测试项上的期望错误始终停在 {test_mean:.3f}。'), s5)

    # Step 6: takeaway
    s6 = {
        'gap-ln': {'o': 1},
        'mean-ln': {'stroke': YELLOW},
        'mean-lbl': {'fill': YELLOW},
        'foot': {
            'fill': WHITE,
            'text': bi(f'M: 1 → 16  |  seen mean {e1:.3f} → {e16:.3f}  |  test {test_mean:.3f}',
                       f'M：1 → 16  |  已见均值 {e1:.3f} → {e16:.3f}  |  测试 {test_mean:.3f}'),
        },
    }
    sc.change(bi(f'In this no-signal experiment, more candidates lower the best seen error while test risk stays {test_mean:.3f}, so the gap (arrow) grows.',
                 f'在这个没有信号的实验里，候选越多，已见最佳错误越低，测试风险却停在 {test_mean:.3f}，差距（箭头）随之变大。'), s6)
    return sc


if __name__ == '__main__':
    dims = {}
    for name, fn in (('two-stage-selection', two_stage_selection), ('selection-optimism', selection_optimism)):
        dims[name] = fn().write(OUT, name)
    print(json.dumps(dims))
