import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ai-search-products')
N_Q = int(ns['N_Q'])
N_DOC = int(ns['N_DOC'])
runs = ns['runs']
depth = ns['depth']
ndcg10 = ns['ndcg10']

OUT = R / 'public' / 'anim' / 'ai-search-products'


def scene_search_funnel_budget():
    def mean_ndcg(rk):
        return float(np.mean([ndcg10(q, r) for q, r in enumerate(rk)]))

    q_bm25 = mean_ndcg(runs['BM25'])            # 0.680
    q_emb = mean_ndcg(runs['embedding'])        # 0.541
    q_hyb = mean_ndcg(runs['hybrid (RRF)'])     # 0.704

    ks = [10, 20, 50, 100]
    ms_per = 1.5
    t_ks = [float(ms_per * k) for k in ks]      # 15, 30, 75, 150
    q_ks = [mean_ndcg(depth[k]) for k in ks]    # 0.740, 0.814, 0.865, 0.877
    gain_tail = q_ks[3] - q_ks[2]               # 0.012

    k10, k20, k50, k100 = ks
    t10, t20, t50, t100 = [int(round(t)) for t in t_ks]
    xt_vals = [0, 50, 100, 150]
    yt_vals = [0.6, 0.7, 0.8, 0.9]

    sc = Scene(bi('Fast retrieval first, bounded reranking next',
                  '先快速检索候选，再在预算内重排序'), h=256)

    ax = Axes(sc, 'ax', x=56, y=46, w=316, h=156,
              xlim=(0, 160), ylim=(0.50, 0.92),
              xticks=xt_vals, yticks=yt_vals, shown=False)

    sc.text('xl', 214, 244, bi('extra reranker time (ms)', '重排序额外耗时（毫秒）'),
            size=13, color=GREY, o=0)

    # Curve from hybrid (0 ms) -> k=10 -> k=20 -> k=50, plus tail segment k=50 -> k=100
    pts_main = [(0.0, q_hyb), (t_ks[0], q_ks[0]), (t_ks[1], q_ks[1]), (t_ks[2], q_ks[2])]
    d_main = ' '.join(f'{"M" if i == 0 else "L"} {ax.X(t):.2f} {ax.Y(q):.2f}'
                      for i, (t, q) in enumerate(pts_main))
    d_tail = f'M {ax.X(t_ks[2]):.2f} {ax.Y(q_ks[2]):.2f} L {ax.X(t_ks[3]):.2f} {ax.Y(q_ks[3]):.2f}'

    sc.path('crv-main', d_main, color=TEAL, sw=2.5, o=0)
    sc.path('crv-tail', d_tail, color=RED, sw=2.3, dash='4 3', o=0)

    # Dots at x=0 (embedding, BM25, hybrid) and along rerank depths
    sc.circle('pt-emb', ax.X(0), ax.Y(q_emb), 4.0, fill=PURPLE, o=0)
    sc.circle('pt-bm25', ax.X(0), ax.Y(q_bm25), 4.0, fill=BLUE, o=0)
    sc.circle('pt-hyb', ax.X(0), ax.Y(q_hyb), 4.8, fill=BLUE, o=0)
    for i, (t, q) in enumerate(zip(t_ks, q_ks)):
        sc.circle(f'pt-k{i}', ax.X(t), ax.Y(q), 4.8, fill=TEAL, o=0)

    # Labels positioned strictly in open space away from dots and axes
    sc.text('badge', 214, 24,
            bi(f'ranking quality (nDCG@10) over {N_DOC} documents',
               f'{N_DOC} 篇文档上的排序质量 (nDCG@10)'),
            size=13, color=WHITE, weight=700, o=0)

    sc.text('lbl-ret', 74, 152,
            bi(f'hybrid retrieval ({q_hyb:.3f})', f'混合检索 ({q_hyb:.3f})'),
            size=13, color=BLUE, weight=600, anchor='start', o=0)
    sc.text('lbl-emb', 74, 188,
            bi(f'meaning vectors ({q_emb:.3f})', f'仅语义向量 ({q_emb:.3f})'),
            size=13, color=PURPLE, anchor='start', o=0)
    sc.text('lbl-k50', 204, 94,
            bi(f'✓ top {k50} ({t50} ms, {q_ks[2]:.3f})',
               f'✓ 重排前 {k50} ({t50} ms, {q_ks[2]:.3f})'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('lbl-k100', 288, 128,
            bi(f'✗ top {k100}: {t100} ms (+{gain_tail:.3f})',
               f'✗ 前 {k100}：{t100} ms（仅 +{gain_tail:.3f}）'),
            size=13, color=RED, weight=600, o=0)

    # Step 1: Fast first-stage retrieval at 0 ms rerank time
    s1 = ax.show(1)
    s1.update({
        'xl': {'o': 1}, 'badge': {'o': 1},
        'pt-emb': {'o': 0.85}, 'pt-bm25': {'o': 0.85},
        'pt-hyb': {'o': 1, 'fill': YELLOW},
        'lbl-emb': {'o': 1},
        'lbl-ret': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this toy search, matching words scores {q_bm25:.3f} and matching meaning {q_emb:.3f}. Merging both lists gives {q_hyb:.3f}.',
                 f'在这个玩具搜索里，按字词匹配得 {q_bm25:.3f}，按意思匹配得 {q_emb:.3f}。把两份名单合并后得 {q_hyb:.3f}。'), s1)

    # Step 2: Reranking top 10 (15 ms) and top 20 (30 ms)
    sc.change(bi(f'A second, careful pass re-orders only a short list. Re-ordering the top {k20} (about {t20} ms) lifts the score to {q_ks[1]:.3f}.',
                 f'第二遍更仔细的排序只处理一份短名单。重新排前 {k20} 篇（约 {t20} 毫秒），得分升到 {q_ks[1]:.3f}。'), {
        'pt-hyb': {'fill': BLUE}, 'lbl-ret': {'fill': BLUE},
        'pt-k0': {'o': 1, 'fill': YELLOW},
        'pt-k1': {'o': 1, 'fill': YELLOW},
        'badge': {'fill': YELLOW,
                  'text': bi(f'rerank top {k20} → quality {q_ks[1]:.3f} (~{t20} ms)',
                             f'重排前 {k20} 篇 → 质量 {q_ks[1]:.3f}（约 {t20} ms）')},
    })

    # Step 3: Sweet spot at top 50 (75 ms, 0.865)
    sc.change(bi(f'A longer list of {k50} (about {t50} ms) catches more good documents and reaches {q_ks[2]:.3f}.',
                 f'把名单加长到 {k50} 篇（约 {t50} 毫秒），能多抓到一些好文档，得分升到 {q_ks[2]:.3f}。'), {
        'pt-k0': {'fill': TEAL}, 'pt-k1': {'fill': TEAL},
        'crv-main': {'o': 1, 'stroke': YELLOW},
        'pt-k2': {'o': 1, 'fill': YELLOW},
        'lbl-k50': {'o': 1, 'fill': YELLOW},
        'badge': {'fill': YELLOW,
                  'text': bi(f'✓ rerank top {k50} → quality {q_ks[2]:.3f} (~{t50} ms)',
                             f'✓ 重排前 {k50} 篇 → 质量 {q_ks[2]:.3f}（约 {t50} ms）')},
    })

    # Step 4: Diminishing returns from 50 -> 100 (75 ms -> 150 ms, +0.012)
    sc.change(bi(f'A list of {k100} takes twice as long ({t100} ms) but adds only {gain_tail:.3f}.',
                 f'名单加到 {k100} 篇，耗时多一倍（{t100} 毫秒），得分却只多了 {gain_tail:.3f}。'), {
        'crv-main': {'stroke': TEAL},
        'pt-k2': {'fill': TEAL}, 'lbl-k50': {'fill': TEAL},
        'crv-tail': {'o': 1, 'stroke': YELLOW},
        'pt-k3': {'o': 1, 'fill': YELLOW},
        'lbl-k100': {'o': 1, 'fill': YELLOW},
        'badge': {'fill': YELLOW,
                  'text': bi(f'top {k50} → {k100}: time doubles ({t100} ms), +{gain_tail:.3f} gain',
                             f'前 {k50} → {k100}：耗时翻倍（{t100} ms），仅增 {gain_tail:.3f}')},
    })

    # Step 5: Settle takeaway
    sc.change(bi('In this toy run, search works like a funnel: cast a wide net first, then re-order a short list carefully within a time limit.',
                 '在这个玩具例子里，搜索像一个漏斗：先撒大网，再在时间限制内仔细重排一份短名单。'), {
        'crv-tail': {'stroke': RED},
        'pt-k3': {'fill': RED}, 'lbl-k100': {'fill': RED},
        'badge': {'fill': TEAL,
                  'text': bi(f'✓ staged funnel: hybrid ({q_hyb:.3f}) → top {k50} rerank ({q_ks[2]:.3f})',
                             f'✓ 分级漏斗：混合检索 ({q_hyb:.3f}) → 重排前 {k50} ({q_ks[2]:.3f})')},
    })

    return sc


dims = {'search-funnel-budget': scene_search_funnel_budget().write(OUT, 'search-funnel-budget')}
print(json.dumps(dims))
