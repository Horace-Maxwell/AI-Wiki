import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('isolation-forest')
fit = ns['fit']
score = ns['score']
corrections = ns['corrections']

X = ((0, 0), (0, 1), (1, 0), (1, 1), (1, 2), (2, 1), (2, 2), (9, 9))
model = fit(X)
psi = model['sample_size']                                          # 6
max_d = model['max_depth']                                          # 3
n_trees = len(model['roots'])                                       # 7

q_ctr, q_far, q_ext = (1, 1), (9, 9), (90, 90)
res_ctr, res_far, res_ext = score(model, (q_ctr, q_far, q_ext))

corrs = corrections(psi)                                            # c(0)..c(6)
identical_m = fit(((4,),) * psi)
s_ident = score(identical_m, ((4,),))[0]['score']
stopped_m = fit(X, max_depth=0)
s_stop = score(stopped_m, (q_ctr,))[0]['score']
psi2_m = fit(X, sample_size=2)
s_psi2 = score(psi2_m, (q_ctr,))[0]['score']

OUT = R / 'public' / 'anim' / 'isolation-forest'
dims = {}


def scene_corrected_paths_and_extrapolation_tie():
    sc = Scene(bi(f'Corrected paths: {n_trees} trees (ψ={psi}, d≤{max_d})',
                  f'{n_trees} 棵孤立树校正路径对比（ψ={psi}, 深度≤{max_d}）'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=186, h=136,
              xlim=(-0.6, 6.6), ylim=(0.0, 5.4),
              xticks=[], yticks=[0, 1, 2, 3, 4, 5],
              xlabel=bi('tree b', '树编号 b'),
              ylabel=bi('path h_b', '校正路径 h_b'), shown=False)

    # Legend above plot/card
    sc.rect('lg0-b', 120, 34, 9, 9, fill=BLUE, stroke=BLUE, sw=1.0, rx=2, o=0)
    sc.text('lg0-t', 133, 44, str(q_ctr), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg1-b', 194, 34, 9, 9, fill=TEAL, stroke=TEAL, sw=1.0, rx=2, o=0)
    sc.text('lg1-t', 207, 44, str(q_far), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.circle('lg2-b', 274, 39, 4.4, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)
    sc.text('lg2-t', 284, 44, str(q_ext), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    # Dashed depth limit line at max_d = 3
    sc.line('dlim', ax.X(-0.55), ax.Y(max_d), ax.X(6.55), ax.Y(max_d),
            color=GREY, sw=1.3, dash='4 3', o=0)

    y0 = ax.Y(0.0)
    bw = 8
    for i in range(n_trees):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y0 + 18, f'T{i + 1}', size=13, color=GREY, weight=700, o=0)
        hc = float(res_ctr['paths'][i])
        hf = float(res_far['paths'][i])
        he = float(res_ext['paths'][i])
        sc.rect(f'bc-{i}', cx - bw - 1, ax.Y(hc), bw, y0 - ax.Y(hc),
                fill=BLUE, fill_opacity=0.80, stroke=BLUE, sw=1.2, rx=1.5, o=0)
        sc.rect(f'bf-{i}', cx + 1, ax.Y(hf), bw, y0 - ax.Y(hf),
                fill=TEAL, fill_opacity=0.80, stroke=TEAL, sw=1.2, rx=1.5, o=0)
        sc.circle(f'be-{i}', cx + 1 + bw / 2, ax.Y(he), 3.8,
                  fill=PURPLE, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 244, 62, 146, 136, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 80, bi(f'c({psi}) = {corrs[psi]}', f'归一化 c({psi})={corrs[psi]}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 105, bi(f'{q_ctr}: mean {res_ctr["mean_path"]}', f'{q_ctr}: 均 {res_ctr["mean_path"]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 317, 130, f's = {res_ctr["score"]:.4f}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 317, 155, bi(f'{q_far}: mean {res_far["mean_path"]}', f'{q_far}: 均 {res_far["mean_path"]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 317, 180, bi(f'both s={res_far["score"]:.4f}', f'同分 {res_far["score"]:.4f}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Shorter mean path → higher score; far points tie',
               '平均路径越短分数越高；超出切分范围的外推点同分'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Center (1,1) exceeds depth limit 3 via c(m) correction
    s1 = ax.show(1)
    s1.update({
        'lg0-b': {'o': 1}, 'lg0-t': {'o': 1},
        'dlim': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    for i in range(n_trees):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bc-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Center {q_ctr} exceeds depth {max_d} via c(m) ({max_d}+c(2)={max_d + corrs[2]}, {max_d}+c(3)={max_d + corrs[3]}), giving mean {res_ctr["mean_path"]} and score {res_ctr["score"]:.6f}.',
                 f'中心点 {q_ctr} 经未完成叶校正超过深度 {max_d}（{max_d}+c(2)={max_d + corrs[2]}，{max_d}+c(3)={max_d + corrs[3]}），均值 {res_ctr["mean_path"]}、分数 {res_ctr["score"]:.6f}。'), s1)

    # Step 2: (9,9) has corrected path 1 or 2 in every tree -> mean 9/7, score 0.735425
    s2 = {
        'dlim': {'stroke': GREY}, 'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'r3': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_trees):
        s2[f'bc-{i}'] = {'stroke': BLUE}
        s2[f'bf-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'({q_far[0]},{q_far[1]}) has corrected path 1 or 2 in every tree (mean {res_far["mean_path"]}, score {res_far["score"]:.6f}).',
                 f'({q_far[0]},{q_far[1]}) 在每棵树中的校正路径都是 1 或 2（均路径 {res_far["mean_path"]}，分数 {res_far["score"]:.6f}）。'), s2)

    # Step 3: Extrapolated (90,90) follows the exact same branches -> highlight purple markers & legend
    sc.change(bi(f'Extrapolated {q_ext} takes the exact same branch at every fitted threshold as {q_far}, so both get mean {res_ext["mean_path"]} and score {res_ext["score"]:.6f}.',
                 f'外推点 {q_ext} 在所有已拟合阈值处与 {q_far} 走完全相同的分支，因此均值同为 {res_ext["mean_path"]}，分数同为 {res_ext["score"]:.6f}。'), {
        **{f'bf-{i}': {'stroke': TEAL} for i in range(n_trees)},
        **{f'be-{i}': {'o': 1, 'fill': YELLOW} for i in range(n_trees)},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'r3': {'fill': TEAL}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('The score is a transformed isolation length, not a calibrated failure probability; a high rank still needs task-level interpretation.',
                 '分数只是隔离路径长度的变换，并非校准后的故障概率；高排名仍需结合业务场景解释。'), {
        **{f'be-{i}': {'fill': PURPLE} for i in range(n_trees)},
        'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_harmonic_correction_and_degenerate_half():
    sc = Scene(bi('Harmonic c(m) & degenerate 0.5 score cases',
                  '调和校正 c(m) 与恒得 0.5 的退化情形'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=186, h=144,
              xlim=(0.5, 6.5), ylim=(0.0, 3.3),
              xticks=[1, 2, 3, 4, 5, 6], yticks=[0, 1, 2, 3],
              xlabel=bi('leaf size m', '叶大小 m'),
              ylabel='c(m)', shown=False)

    ms = list(range(1, psi + 1))
    cs = [float(corrs[m]) for m in ms]
    sc.polyline('cm-l', ax.pts(ms, cs), color=BLUE, sw=2.3, o=0)
    for m, cv in zip(ms, cs):
        col = TEAL if m in (2, psi) else BLUE
        sc.circle(f'cm-{m}', ax.X(m), ax.Y(cv), 4.4, fill=col, stroke=BG, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 244, 54, 146, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 72, 'c(m) = 2H_m − 2', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 98, f'c(2)={corrs[2]}, c(3)={corrs[3]}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 317, 124, f'c(4)={corrs[4]}, c(6)={corrs[6]}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 317, 150, bi(f'depth=0 / same: {s_stop:.1f}', f'零深/同值: 全 {s_stop:.1f}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 317, 176, bi(f'ψ=2: all {s_psi2:.1f}', f'ψ=2: 全 {s_psi2:.1f}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Reference c(m); mean = c(ψ) gives 0.5, no rank',
               'c(m) 为参考校正；均路径等于 c(ψ) 时恒得 0.5'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: c(1)=0, c(2)=1, c(3)=5/3, c(4)=13/6, c(6)=29/10
    s1 = ax.show(1)
    s1.update({
        'cm-l': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    for m in ms:
        s1[f'cm-{m}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Exact harmonic corrections c(m) = 2H_m − 2 give c(2)={corrs[2]}, c(3)={corrs[3]}, c(4)={corrs[4]}, and c({psi})={corrs[psi]} for unfinished leaves.',
                 f'精确调和校正 c(m) = 2H_m − 2 给出 c(2)={corrs[2]}、c(3)={corrs[3]}、c(4)={corrs[4]} 与 c({psi})={corrs[psi]}，用于补齐未完成叶。'), s1)

    # Step 2: max_depth=0 and six identical training rows both yield score 0.5
    s2 = {
        'cm-l': {'stroke': BLUE},
        'r1': {'fill': BLUE}, 'r2': {'fill': TEAL},
        'r3': {'o': 1, 'fill': YELLOW},
    }
    for m in ms:
        s2[f'cm-{m}'] = {'fill': TEAL if m in (2, psi) else BLUE}
    s2[f'cm-{psi}'] = {'fill': YELLOW}
    assert abs(s_ident - s_stop) < 1e-12
    sc.change(bi(f'With max_depth = 0 or six identical training rows, every query stops at the root with path c({psi}) = {corrs[psi]} and score {s_stop:.1f}.',
                 f'当 max_depth = 0 或六行训练数据完全相同时，所有查询都停在根，路径为 c({psi}) = {corrs[psi]}，分数为 {s_stop:.1f}。'), s2)

    # Step 3: ψ = 2 always gives corrected path 1 and score 0.5
    sc.change(bi(f'At the minimum sample size ψ = 2, every query has corrected path {corrs[2]} and score {s_psi2:.1f}, so no ranking can be produced.',
                 f'在最小样本量 ψ = 2 时，每个查询校正路径均为 {corrs[2]}、分数均为 {s_psi2:.1f}，无法产生任何排序。'), {
        f'cm-{psi}': {'fill': TEAL}, 'r3': {'fill': RED},
        'cm-2': {'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('c(m) comes from a reference random BST law, not exact expected cuts for every dataset; score 0.5 is a reference point, not a false-alarm guarantee.',
                 'c(m) 来自参考随机二叉搜索树模型，不是任意数据集的精确期望切分数；0.5 只是参考基准，不是误报保证。'), {
        'cm-2': {'fill': TEAL}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('corrected-paths-and-extrapolation-tie', scene_corrected_paths_and_extrapolation_tie),
                 ('harmonic-correction-and-degenerate-half', scene_harmonic_correction_and_degenerate_half)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
