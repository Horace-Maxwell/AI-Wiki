import json, sys
sys.path.insert(0, '/Users/horacedong/Desktop/Github/AI-Wiki-interactive/scripts')
from animkit import *
import numpy as np

R = Path(__file__).resolve().parents[3]
ns = article_ns('ranking-objectives')
loss_gradient = ns['loss_gradient']
ndcg = ns['ndcg']

rng = np.random.default_rng(23)
x = rng.normal(size=(3, 5, 3))
latent = x @ np.array([1., -.5, .3])
y = np.zeros((3, 5))
for q in range(3):
    order = np.argsort(-latent[q])
    y[q, order[0]] = 2
    y[q, order[1:3]] = 1

# Track mean NDCG@3 and Query-1 NDCG@3 across steps 0, 10, 40, 120, 400
ckpts = (0, 10, 40, 120, 400)
hist = {}
for kind in ('pointwise', 'pairwise', 'listwise'):
    w = np.zeros(3)
    rec = {}
    for step in range(401):
        if step in ckpts:
            sc_mat = x @ w
            n_list = [ndcg(y[q], sc_mat[q], k=3) for q in range(3)]
            rec[step] = (float(np.mean(n_list)), float(n_list[1]))
        if step < 400:
            _, g = loss_gradient(x, y, w, kind, 0.01)
            w -= 0.2 * g
    hist[kind] = rec

OUT = R / 'public' / 'anim' / 'ranking-objectives'
dims = {}


def scene_objective_ndcg_race():
    sc = Scene(bi('Three ways to train a ranker, one test list',
                  '三种排序训练方法，看同一份列表'), h=304)

    base_y = 200
    top_y = 58
    max_h = base_y - top_y

    sc.text('st-lbl', 200, 24, bi('Step 0', '第 0 步'), size=14, color=YELLOW, weight=700, o=0)
    sc.line('base', 32, base_y, 368, base_y, color=GREY, sw=1.5, o=0)
    sc.line('top1', 32, top_y, 368, top_y, color=TEAL, sw=1.3, dash='4 3', o=0)
    sc.text('t1-lbl', 32, top_y - 8, bi('ideal 1.00', '理想 1.00'), size=13, color=TEAL, anchor='start', o=0)

    # Three bars: Pointwise, Pairwise, Listwise (showing Query 1 NDCG@3, where they split!)
    bw = 72
    xs = {'pointwise': 56, 'pairwise': 164, 'listwise': 272}
    cols = {'pointwise': RED, 'pairwise': TEAL, 'listwise': BLUE}
    lbls = {
        'pointwise': bi('Pointwise', '点式'),
        'pairwise': bi('Pairwise', '成对'),
        'listwise': bi('Listwise', '列表'),
    }
    for k in ('pointwise', 'pairwise', 'listwise'):
        sc.rect(f'b-{k}', xs[k], base_y, bw, 0, fill=cols[k], rx=5, o=0)
        sc.text(f'v-{k}', xs[k] + bw / 2, base_y - 8, '', size=14, color=WHITE, weight=700, o=0)
        sc.text(f'l-{k}', xs[k] + bw / 2, base_y + 20, lbls[k], size=13, color=WHITE, weight=700, o=0)

    sc.text('sub', 200, base_y + 40, bi('Top-3 score on list 2 (NDCG@3)', '列表 2 前三名得分（NDCG@3）'),
            size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 16, 252, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 252 + 19 + 5,
            bi('Pairwise and listwise hit 1.00; pointwise stops at 0.73',
               '成对与列表目标达到 1.00，点式目标停在 0.73'),
            size=13, color=YELLOW, weight=700, o=0)

    def frame(step_n, hl_keys, final=False):
        ch = {'st-lbl': {'o': 1, 'text': bi(f'Step {step_n}', f'第 {step_n} 步'),
                         'fill': TEAL if final else YELLOW}}
        for k in ('pointwise', 'pairwise', 'listwise'):
            val = hist[k][step_n][1]
            h = max(4, max_h * val)
            c = YELLOW if (not final and k in hl_keys) else cols[k]
            ch[f'b-{k}'] = {'o': 1, 'y': base_y - h, 'height': h, 'fill': c}
            near = 0.8 < val < 0.97   # above the bar the number would sit on the dashed line, so it goes inside
            ch[f'v-{k}'] = {'o': 1, 'y': base_y - h + (20 if near else -8), 'text': f'{val:.2f}',
                            'fill': '#0e1524' if near else c if c == YELLOW else WHITE}
        return ch

    # Step 1: Step 0
    s1 = {'base': {'o': 1}, 'top1': {'o': 1}, 't1-lbl': {'o': 1}, 'sub': {'o': 1},
          'l-pointwise': {'o': 1}, 'l-pairwise': {'o': 1}, 'l-listwise': {'o': 1}}
    s1.update(frame(0, ('pointwise', 'pairwise', 'listwise')))
    sc.change(bi(f'Made-up example: three ways to train a ranker. Its score for the top 3 of list 2 starts at {hist["pointwise"][0][1]:.2f}; 1.00 is perfect.',
                 f'虚构例子：用三种方法训练排序模型。列表 2 前三名的得分起初都是 {hist["pointwise"][0][1]:.2f}，1.00 为完美。'), s1)

    # Step 2: Step 10
    sc.change(bi(f'After 10 training steps all rise. Pointwise, which scores each item on its own, has {hist["pointwise"][10][1]:.2f}; the others {hist["pairwise"][10][1]:.2f}.',
                 f'训练 10 步后都上升。逐条单独打分的点式到 {hist["pointwise"][10][1]:.2f}，另外两种到 {hist["pairwise"][10][1]:.2f}。'),
              frame(10, ('pointwise', 'pairwise', 'listwise')))

    # Step 3: Step 40
    sc.change(bi(f'By step 40, listwise (whole list at once) hits {hist["listwise"][40][1]:.2f} and pairwise (two items at a time) {hist["pairwise"][40][1]:.2f}. Pointwise stays put.',
                 f'到第 40 步，整份列表一起看的列表式到 {hist["listwise"][40][1]:.2f}，两两比较的成对式到 {hist["pairwise"][40][1]:.2f}，点式没变。'),
              frame(40, ('pairwise', 'listwise')))

    # Step 4: Step 120
    sc.change(bi(f'By step 120, pairwise also reaches 1.00. Pointwise is still at {hist["pointwise"][120][1]:.2f}.',
                 f'到第 120 步，成对式也达到 1.00，点式仍停在 {hist["pointwise"][120][1]:.2f}。'),
              frame(120, ('pointwise', 'pairwise')))

    # Step 5: Step 400 + Takeaway
    s5 = frame(400, (), final=True)
    s5.update({'tbar': {'o': 1}, 'ttxt': {'o': 1}})
    sc.change(bi(f'In this small run, the two methods that learn order got list 2 right; scoring each item alone stopped at {hist["pointwise"][400][1]:.2f}.',
                 f'在这个小例子里，两种学顺序的方法把列表 2 排对了，逐条单独打分的停在 {hist["pointwise"][400][1]:.2f}。'), s5)

    return sc


dims['objective-ndcg-race'] = scene_objective_ndcg_race().write(OUT, 'objective-ndcg-race')
print(json.dumps(dims))
