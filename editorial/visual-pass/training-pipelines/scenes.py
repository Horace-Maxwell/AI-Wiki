import contextlib, io, json, re, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('training-pipelines')
tot_c = int(ns['total'])
full_c = int(ns['full'])
order = list(ns['ORDER'])

# Re-run the 6 pipeline runs cleanly to capture per-step statuses and gate numbers
ns['cache'].clear()
ns['production'].update(model=None, key=None, label='none')
costs, grids, lines_out = [], [], []
for item in ns['plan']:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        c_spent = int(ns['run'](*item))
    costs.append(c_spent)
    txt = buf.getvalue()
    lines_out.append(txt)
    row_st = [re.search(rf'{st}:(\w+)', txt).group(1) for st in order]
    grids.append(row_st)

cand_r3 = float(re.search(r'candidate ([0-9.]+)', lines_out[2]).group(1))
cand_r6 = float(re.search(r'candidate ([0-9.]+)', lines_out[5]).group(1))
base_r6 = float(re.search(r'production ([0-9.]+)', lines_out[5]).group(1))

OUT = R / 'public' / 'anim' / 'training-pipelines'
dims = {}


def scene_pipeline_cache_and_gates():
    sc = Scene(bi('Caching, early stops and push gates',
                  '流水线的步骤缓存、早停与推送把关'), h=298)

    col_lbls = [
        bi('read', '读取'),
        bi('check', '校验'),
        bi('prep', '转换'),
        bi('train', '训练'),
        bi('score', '评估'),
        bi('gate', '关卡'),
    ]
    tw, th, gx = 36.0, 20.0, 6.0
    x0 = 44.0

    for j, lbl in enumerate(col_lbls):
        cx = x0 + j * (tw + gx) + tw / 2
        sc.text(f'ch-{j}', cx, 24, lbl, size=13, color=GREY, weight=700, o=0)

    verdicts = ['✓', '↺', '✓', '✓', '✗', '✗']
    v_cols = [TEAL, TEAL, TEAL, TEAL, RED, RED]

    for r in range(6):
        yr = 36.0 + r * 28.0
        sc.text(f'rl-{r}', 24, yr + 15, f'r{r + 1}', size=13, color=GREY, weight=700, o=0)
        for j in range(6):
            st = grids[r][j]
            x = x0 + j * (tw + gx)
            if st == 'run':
                sc.rect(f'c-{r}-{j}', x, yr, tw, th, fill=BLUE, fill_opacity=0.82, stroke=BLUE, sw=1.2, rx=4, o=0)
            elif st == 'cached':
                sc.rect(f'c-{r}-{j}', x, yr, tw, th, fill='#172136', stroke=TEAL, sw=1.5, rx=4, o=0)
            elif st == 'FAILED':
                sc.rect(f'c-{r}-{j}', x, yr, tw, th, fill=RED, stroke=RED, sw=1.5, rx=4, o=0)
                sc.text(f'fx-{r}-{j}', x + tw / 2, yr + 15, '✗', size=13, color=WHITE, weight=700, o=0)
            else:
                sc.rect(f'c-{r}-{j}', x, yr, tw, th, fill='#131c30', stroke=DIM, sw=1.1, rx=4, o=0)
        sc.text(f'rc-{r}', 346, yr + 15,
                f'{costs[r]} {verdicts[r]}', size=13, color=v_cols[r], weight=700, o=0)

    sc.text('tot-lbl', 200, 232,
            bi(f'total compute: {tot_c} vs {full_c} uncached',
               f'总算力开销: 缓存 {tot_c} 对 全跑 {full_c}'),
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 252, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 252 + 17 + 5,
            bi('Cache unchanged steps; block bad data and drops',
               '缓存跳过未变步骤；在训练前拦坏数据，推送前拦退步'),
            size=13, color=YELLOW, weight=700, o=0)

    def show_row(r, hi=False):
        d = {f'rl-{r}': {'o': 1, 'fill': YELLOW if hi else GREY},
             f'rc-{r}': {'o': 1, 'fill': YELLOW if hi else v_cols[r]}}
        for j in range(6):
            st = grids[r][j]
            if st == 'run':
                d[f'c-{r}-{j}'] = {'o': 1, 'fill': YELLOW if hi else BLUE,
                                   'stroke': YELLOW if hi else BLUE}
            elif st == 'cached':
                d[f'c-{r}-{j}'] = {'o': 1, 'stroke': YELLOW if hi else TEAL}
            elif st == 'FAILED':
                d[f'c-{r}-{j}'] = {'o': 1, 'fill': YELLOW if hi else RED,
                                   'stroke': YELLOW if hi else RED}
                d[f'fx-{r}-{j}'] = {'o': 1, 'fill': BG if hi else WHITE}
            else:
                d[f'c-{r}-{j}'] = {'o': 0.4}
        return d

    # Step 1: r1 full run (cost 19) & r2 cached rerun (cost 1)
    s1 = {f'ch-{j}': {'o': 1} for j in range(6)}
    s1.update(show_row(0, hi=False))
    s1.update(show_row(1, hi=True))
    sc.change(bi(f'In this toy pipeline (invented costs), run 1 does all 6 steps (cost {costs[0]}); an unchanged rerun redoes only the gate (cost {costs[1]}).',
                 f'这个玩具流水线的成本是编的：第 1 次跑满 6 步（耗时 {costs[0]}）；没改动再跑，只重做关卡（耗时 {costs[1]}）。'), s1)

    # Step 2: r3 train code edited -> upstream 3 cached, downstream 3 run (cost 13)
    s2 = show_row(1, hi=False)
    s2.update(show_row(2, hi=True))
    sc.change(bi(f'Editing only the training step reuses cached data prep and reruns from training onward (cost {costs[2]} of {costs[0]}, pushing {cand_r3:.3f}).',
                 f'只改训练步骤时，前段数据准备直接命中缓存，仅从训练往后重跑（花 {costs[2]}/{costs[0]}，推送 {cand_r3:.3f}）。'), s2)

    # Step 3: r4 new data (cost 19) & r5 bad data halted at validate (cost 4)
    s3 = show_row(2, hi=False)
    s3.update(show_row(3, hi=False))
    s3.update(show_row(4, hi=True))
    sc.change(bi(f'Fresh data reruns every step (cost {costs[3]}); when corrupted units arrive next, validation halts at cost {costs[4]} before training.',
                 f'新数据到达会重跑全部步骤（耗时 {costs[3]}）；下一批单位出错的数据在校验步即被叫停（仅花 {costs[4]}）。'), s3)

    # Step 4: r6 worse model blocked at gate + 69 vs 114 total compute
    s4 = show_row(4, hi=False)
    s4.update(show_row(5, hi=True))
    s4['tot-lbl'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'When over-penalised training drops to {cand_r6:.3f} (below live {base_r6:.3f}), the gate blocks it; caching spent {tot_c} units versus {full_c}.',
                 f'惩罚过重使新模型跌至 {cand_r6:.3f}（低于线上 {base_r6:.3f}），被关卡拦截；缓存总耗时 {tot_c}（全跑需 {full_c}）。'), s4)

    # Step 5: Takeaway
    s5 = show_row(5, hi=False)
    s5.update({
        'tot-lbl': {'fill': TEAL},
        'bar': {'o': 1},
        'bt': {'o': 1},
    })
    sc.change(bi('In this toy, the pipeline skipped unchanged work, halted broken data before training, and blocked a weaker model.',
                 '在这个玩具里，流水线跳过了没变的步骤，在训练前拦下坏数据，并挡住了一个更差的模型。'), s5)

    return sc


dims['pipeline-cache-and-gates'] = scene_pipeline_cache_and_gates().write(OUT, 'pipeline-cache-and-gates')
print(json.dumps(dims))
