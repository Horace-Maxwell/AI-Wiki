import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('legal-document-analysis')
N = ns['N']                                             # 50000
R_tot = ns['R']                                         # 770
rel = ns['rel']
order = ns['order']
CUT = ns['CUT']                                         # 4000
wilson = ns['wilson']

# Exact recall and precision curves across cutoffs 500..9000
cuts = [500 * k for k in range(1, 19)]
xs_pct = [100.0 * c / N for c in cuts]
recs = [100.0 * float(rel[order[:c]].sum()) / R_tot for c in cuts]
precs = [100.0 * float(rel[order[:c]].sum()) / c for c in cuts]

sh_1k = 100.0 * 1000 / N                                # 2.0
rec_1k = 100.0 * float(rel[order[:1000]].sum()) / R_tot # 63.1
prec_1k = 100.0 * float(rel[order[:1000]].sum()) / 1000 # 48.6

sh_4k = 100.0 * CUT / N                                 # 8.0
rec_4k = 100.0 * float(rel[order[:CUT]].sum()) / R_tot  # 87.1
prec_4k = 100.0 * float(rel[order[:CUT]].sum()) / CUT   # 16.8

# Replay exact random samples of 1500 and 6000 from the article's seed (2011)
rng_rep = np.random.default_rng(2011)
_ = rng_rep.random(N) < ns['PREV']
_ = rng_rep.normal(0.0, 1.0, N)
reviewed = np.zeros(N, bool)
reviewed[order[:CUT]] = True

s1500 = rng_rep.choice(N, 1500, replace=False)
lo15, hi15 = [100.0 * v for v in wilson(int((rel[s1500] & reviewed[s1500]).sum()), int(rel[s1500].sum()))]
est15 = 100.0 * float((rel[s1500] & reviewed[s1500]).sum()) / float(rel[s1500].sum())

s6000 = rng_rep.choice(N, 6000, replace=False)
lo60, hi60 = [100.0 * v for v in wilson(int((rel[s6000] & reviewed[s6000]).sum()), int(rel[s6000].sum()))]
est60 = 100.0 * float((rel[s6000] & reviewed[s6000]).sum()) / float(rel[s6000].sum())

OUT = R / 'public' / 'anim' / 'legal-document-analysis'
dims = {}


def scene_tar_ranking_and_recall_interval():
    sc = Scene(bi('Ranking legal files and bounding missed ones',
                  '给法律文档排序并抽样估计遗漏范围'), h=304)

    ax = Axes(sc, 'ax', x=52, y=22, w=320, h=118,
              xlim=(0, 18), ylim=(0, 105),
              xticks=[0, 6, 12, 18], yticks=[0, 50, 100],
              xlabel=bi('ranked files read (%)', '按排序审阅的文档比例 (%)'),
              ylabel=bi('rate (%)', '百分比 (%)'),
              shown=False)

    sc.polyline('c-rec', ax.pts(xs_pct, recs), color=TEAL, sw=2.4, o=0)
    sc.polyline('c-prec', ax.pts(xs_pct, precs), color=BLUE, sw=2.2, o=0)

    sc.text('lbl-rec', ax.X(17.6), ax.Y(78), bi('✓ Recall', '✓ 召回率'),
            size=13, color=TEAL, anchor='end', weight=700, o=0)
    sc.text('lbl-prec', ax.X(17.6), ax.Y(22), bi('Precision', '精确率'),
            size=13, color=BLUE, anchor='end', weight=700, o=0)

    sc.circle('d-rec', ax.X(sh_1k), ax.Y(rec_1k), 5.0, fill=YELLOW, o=0)
    sc.circle('d-prec', ax.X(sh_4k), ax.Y(prec_4k), 5.0, fill=YELLOW, o=0)

    # Bottom 95% confidence-interval gauge for recall at 8% reviewed (scale 50%..100%)
    gx, gw = 132, 232

    def gx_of(pct):
        return gx + (pct - 50.0) / 50.0 * gw

    sc.text('ci-lbl', 18, 214, bi('95% recall range', '95% 召回率区间'),
            size=13, color=GREY, anchor='start', o=0)
    sc.rect('ci-tr', gx, 202, gw, 14, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    sc.rect('ci-bar', gx_of(lo15), 202, gx_of(hi15) - gx_of(lo15), 14, fill=YELLOW, rx=4, o=0)
    sc.line('ci-true', gx_of(rec_4k), 197, gx_of(rec_4k), 221, color=TEAL, width=2.0, o=0)
    sc.text('ci-txt', gx + gw / 2, 238,
            bi(f'1,500 sampled: [{lo15:.1f}%, {hi15:.1f}%]',
               f'抽检 1,500 份：[{lo15:.1f}%, {hi15:.1f}%]'),
            size=13, color=YELLOW, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 254, 368, 34, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 17 + 5,
            bi('Rank to read less; sample and verify to trust',
               '靠排序减少阅读量，靠随机抽样与人工核查保质量'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Reading top 2.0% (1,000 ranked files) already finds 63.1% of relevant ones
    s1 = ax.show(1)
    s1.update({
        'c-rec': {'o': 1},
        'lbl-rec': {'o': 1},
        'd-rec': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this synthetic review, ranking 50,000 files puts likely matches first: reading the top {sh_1k:.1f}% already finds {rec_1k:.1f}% of relevant documents.',
                 f'在这个合成评审里，给 50,000 份文档按相关性排序后，只审阅前 {sh_1k:.1f}% 就已找出 {rec_1k:.1f}% 的相关文件。'), s1)

    # Step 2: Cutoff at 8.0% (4,000 files) lifts recall to 87.1% while precision drops to 16.8%
    sc.change(bi(f'Reading down to {sh_4k:.1f}% lifts recall to {rec_4k:.1f}%, while precision drops to {prec_4k:.1f}% as remaining matches thin out.',
                 f'继续审到前 {sh_4k:.1f}% 时，召回率升至 {rec_4k:.1f}%，但因剩余相关文件变稀，精确率降至 {prec_4k:.1f}%。'), {
        'c-prec': {'o': 1}, 'lbl-prec': {'o': 1},
        'd-rec': {'cx': ax.X(sh_4k), 'cy': ax.Y(rec_4k), 'fill': YELLOW},
        'd-prec': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: True recall is unknown without reading the rest -> 1,500-file random sample bounds it
    sc.change(bi(f'Because unread files may hide matches, a 1,500-file random sample puts recall in a 95% range of [{lo15:.1f}%, {hi15:.1f}%].',
                 f'未读文档里还可能藏有相关文件，随机抽检 1,500 份可得出召回率的 95% 区间 [{lo15:.1f}%, {hi15:.1f}%]。'), {
        'd-rec': {'fill': TEAL}, 'd-prec': {'fill': BLUE},
        'ci-lbl': {'o': 1}, 'ci-tr': {'o': 1}, 'ci-bar': {'o': 1, 'fill': YELLOW},
        'ci-true': {'o': 1}, 'ci-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Quadrupling the sample to 6,000 shrinks the 95% interval in place to [75.3%, 90.7%]
    sc.change(bi(f'Sampling 6,000 random files narrows that range to [{lo60:.1f}%, {hi60:.1f}%], still holding the {rec_4k:.1f}% true value.',
                 f'把随机抽检扩大到 6,000 份，这一区间收窄至 [{lo60:.1f}%, {hi60:.1f}%]，仍包含真实值 {rec_4k:.1f}%。'), {
        'ci-bar': {'x': gx_of(lo60), 'width': gx_of(hi60) - gx_of(lo60), 'fill': YELLOW},
        'ci-txt': {'text': bi(f'6,000 sampled: [{lo60:.1f}%, {hi60:.1f}%]',
                              f'抽检 6,000 份：[{lo60:.1f}%, {hi60:.1f}%]'),
                   'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Ranking focuses lawyer time, random sampling gives a range for what was missed.',
                 '排序替律师聚焦重点，随机抽样给出遗漏范围。'), {
        'ci-bar': {'fill': TEAL},
        'ci-txt': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['tar-ranking-and-recall-interval'] = scene_tar_ranking_and_recall_interval().write(OUT, 'tar-ranking-and-recall-interval')
print(json.dumps(dims))
