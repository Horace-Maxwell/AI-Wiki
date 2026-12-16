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
    sc = Scene(bi('Outliers need fewer random cuts to isolate',
                  '离群点只需更少随机切分就能被单独隔开'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=182, h=136,
              xlim=(-0.6, 6.6), ylim=(0.0, 5.4),
              xticks=[], yticks=[0, 1, 2, 3, 4, 5],
              xlabel=bi('tree', '随机树'),
              ylabel=bi('path length', '隔离路径'), shown=False)

    # Legend above plot/card
    sc.rect('lg0-b', 112, 34, 9, 9, fill=BLUE, stroke=BLUE, sw=1.0, rx=2, o=0)
    sc.text('lg0-t', 125, 44, str(q_ctr), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg1-b', 188, 34, 9, 9, fill=TEAL, stroke=TEAL, sw=1.0, rx=2, o=0)
    sc.text('lg1-t', 201, 44, str(q_far), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.circle('lg2-b', 270, 39, 4.4, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)
    sc.text('lg2-t', 280, 44, str(q_ext), size=13, color=PURPLE, weight=700, anchor='start', o=0)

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
                fill=TEAL, fill_opacity=0.80, stroke=TEAL, sw=1.2, rx=1.5, rx_unused=0) if False else None
        sc.rect(f'bf-{i}', cx + 1, ax.Y(hf), bw, y0 - ax.Y(hf),
                fill=TEAL, fill_opacity=0.80, stroke=TEAL, sw=1.2, rx=1.5, o=0)
        sc.circle(f'be-{i}', cx + 1 + bw / 2, ax.Y(he), 3.8,
                  fill=PURPLE, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 240, 62, 150, 136, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 80, bi(f'6 per tree, cap {max_d}', f'每树 6 点，限深 {max_d}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 105, bi(f'(1, 1) avg: {res_ctr["mean_path"]}', f'(1, 1) 均长: {res_ctr["mean_path"]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 315, 130, bi(f'score: {res_ctr["score"]:.4f}', f'得分: {res_ctr["score"]:.4f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 315, 155, bi(f'(9, 9) avg: {res_far["mean_path"]}', f'(9, 9) 均长: {res_far["mean_path"]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 315, 180, bi(f'both far: {res_far["score"]:.4f}', f'远点同分: {res_far["score"]:.4f}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Fewer cuts → higher score; points past cuts tie',
               '路径越短得分越高；超出已切分边界的点得分相同'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Center (1,1) exceeds depth limit 3 via unfinished-leaf bonus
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
    sc.change(bi(f'In this made-up seven-tree forest (depth cap {max_d}), crowded center point (1, 1) averages path {res_ctr["mean_path"]}, giving a low score.',
                 f'在这个七棵树的虚构森林里（限深 {max_d}），拥挤处的中心点 (1, 1) 平均路径达 {res_ctr["mean_path"]}，异常分很低。'), s1)

    # Step 2: (9,9) has corrected path 1 or 2 in every tree -> mean 9/7, score 0.735425
    s2 = {
        'dlim': {'stroke': GREY}, 'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'r3': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_trees):
        s2[f'bc-{i}'] = {'stroke': BLUE}
        s2[f'bf-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Distant reading (9, 9) is isolated in one or two random cuts per tree, shortening its average path to {res_far["mean_path"]} (score {res_far["score"]:.3f}).',
                 f'远离群体的 (9, 9) 在每棵树里一两次随机切分就被隔开，平均路径缩至 {res_far["mean_path"]}（得分 {res_far["score"]:.3f}）。'), s2)

    # Step 3: Extrapolated (90,90) follows the exact same branches
    sc.change(bi(f'Even farther (90, 90) takes the exact same branch at every cut, so it ties at average path {res_ext["mean_path"]} and score {res_ext["score"]:.3f}.',
                 f'更远的 (90, 90) 在每道切分线处都走同一侧，平均路径同样是 {res_ext["mean_path"]}，得分同为 {res_ext["score"]:.3f}。'), {
        **{f'bf-{i}': {'stroke': TEAL} for i in range(n_trees)},
        **{f'be-{i}': {'o': 1, 'fill': YELLOW} for i in range(n_trees)},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'r3': {'fill': TEAL}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, the anomaly score reflects how quickly cuts isolate a point—it is a ranking, not a failure probability.',
                 '在这个小例子里，异常分只反映随机切分隔开该点的快慢；它只是排序依据，不是故障发生概率。'), {
        **{f'be-{i}': {'fill': PURPLE} for i in range(n_trees)},
        'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_harmonic_correction_and_degenerate_half():
    sc = Scene(bi('Extra depth for crowds and 0.5 tie traps',
                  '未切完叶子的补齐深度与全员 0.5 同分陷阱'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=182, h=144,
              xlim=(0.5, 6.5), ylim=(0.0, 3.3),
              xticks=[1, 2, 3, 4, 5, 6], yticks=[0, 1, 2, 3],
              xlabel=bi('items left in leaf', '叶内剩余点数'),
              ylabel=bi('added depth', '补齐深度'), shown=False)

    ms = list(range(1, psi + 1))
    cs = [float(corrs[m]) for m in ms]
    sc.polyline('cm-l', ax.pts(ms, cs), color=BLUE, sw=2.3, o=0)
    for m, cv in zip(ms, cs):
        col = TEAL if m in (2, psi) else BLUE
        sc.circle(f'cm-{m}', ax.X(m), ax.Y(cv), 4.4, fill=col, stroke=BG, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 240, 54, 150, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 72, bi('Unfinished-leaf bonus', '未分完叶补齐值'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 98, bi(f'2: +{corrs[2]}, 3: +{corrs[3]}', f'2点 +{corrs[2]}，3点 +{corrs[3]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 315, 124, bi(f'4: +{corrs[4]}, 6: +{corrs[6]}', f'4点 +{corrs[4]}，6点 +{corrs[6]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 315, 150, bi(f'0 cuts / copies: {s_stop:.1f}', f'零切分/全同: {s_stop:.1f}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 315, 176, bi(f'2 per tree: all {s_psi2:.1f}', f'每树 2 点: 全 {s_psi2:.1f}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Matching the baseline path gives every point 0.5',
               '一旦所有点都等于基准路径，全员同得 0.5 无法排序'),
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
    sc.change(bi(f'In our made-up six-point tree sample, leaves that stop early get a reference depth bonus: +{corrs[2]} for 2 points, rising to +{corrs[6]} for 6.',
                 f'在每树六点的虚构抽样里，提前停下的叶子要加上参考补齐深度：剩 2 点加 +{corrs[2]}，剩 6 点加 +{corrs[6]}。'), s1)

    # Step 2: depth 0 and six identical training rows both yield score 0.5
    s2 = {
        'cm-l': {'stroke': BLUE},
        'r1': {'fill': BLUE}, 'r2': {'fill': TEAL},
        'r3': {'o': 1, 'fill': YELLOW},
    }
    for m in ms:
        s2[f'cm-{m}'] = {'fill': TEAL if m in (2, psi) else BLUE}
    s2[f'cm-{psi}'] = {'fill': YELLOW}
    assert abs(s_ident - s_stop) < 1e-12
    sc.change(bi(f'If trees make zero cuts—or all six training rows are identical—every point stops at the root with bonus {corrs[psi]} and score {s_stop:.1f}.',
                 f'若限制为零次切分，或六条训练记录完全相同，所有查询都停在根节点，路径为 {corrs[psi]}，得分全为 {s_stop:.1f}。'), s2)

    # Step 3: sample size 2 always gives corrected path 1 and score 0.5
    sc.change(bi(f'Sampling only 2 points per tree also gives every query total path {corrs[2]}—either unsplit or 1 cut—locking every score at {s_psi2:.1f}.',
                 f'若每棵树只抽 2 个点，无论不切还是切 1 刀，总路径都是 {corrs[2]}，所有点同样锁死在 {s_psi2:.1f} 分。'), {
        f'cm-{psi}': {'fill': TEAL}, 'r3': {'fill': RED},
        'cm-2': {'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, the depth bonus comes from a reference search tree, and a 0.5 score is a baseline, not a false-alarm rate.',
                 '在这个小例子里，补齐深度来自参考搜索树模型；0.5 分只是基准刻度，并非误报率保证。'), {
        'cm-2': {'fill': TEAL}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('corrected-paths-and-extrapolation-tie', scene_corrected_paths_and_extrapolation_tie),
                 ('harmonic-correction-and-degenerate-half', scene_harmonic_correction_and_degenerate_half)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
