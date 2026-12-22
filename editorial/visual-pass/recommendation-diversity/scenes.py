import json, sys
sys.path.insert(0, '/Users/horacedong/Desktop/Github/AI-Wiki-interactive/scripts')
from animkit import *
import numpy as np

R = Path(__file__).resolve().parents[3]
ns = article_ns('recommendation-diversity')
similarities = ns['similarities']
rerank = ns['rerank']
measures = ns['measures']

r = np.array([.95, .94, .92, .85, .80, .35])
x = np.array([[1, 0, 0, 0], [.98, .05, 0, 0], [.96, .1, 0, 0], [0, 1, 0, 0], [.3, 0, 1, 0], [0, 0, 0, 1]], float)
s = similarities(x)
categories = ['space', 'space', 'space', 'music', 'garden', 'cooking']
lam = 0.7

# Compute exact MMR scores before each of the 3 picks
def mmr_scores(selected):
    out = []
    for i in range(6):
        red = max(float(s[i, j]) for j in selected) if selected else 0.0
        out.append(lam * float(r[i]) - (1 - lam) * red)
    return out

sc_round1 = mmr_scores([])
sc_round2 = mmr_scores([0])
sc_round3 = mmr_scores([0, 3])
chosen, _ = rerank(r, s, k=3, weight=lam)   # [0, 3, 4]
met = measures(chosen, r, s, categories)

item_names = [
    bi('Space A (0.95)', '太空 A (0.95)'),
    bi('Space B (0.94)', '太空 B (0.94)'),
    bi('Space C (0.92)', '太空 C (0.92)'),
    bi('Music (0.85)', '音乐 (0.85)'),
    bi('Garden (0.80)', '园艺 (0.80)'),
    bi('Cooking (0.35)', '烹饪 (0.35)'),
]

OUT = R / 'public' / 'anim' / 'recommendation-diversity'
dims = {}


def scene_mmr_rerank_steps():
    sc = Scene(bi('Picking a list without near-copies',
                  '挑推荐列表时怎样避开近似重复'), h=308)

    sc.text('rd-lbl', 24, 22, bi('Pick 1: no penalty yet', '第 1 选：还没有扣分'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)
    sc.text('sel-lbl', 376, 22, bi('List: [ ]', '已选：[ ]'),
            size=13, color=TEAL, anchor='end', weight=700, o=0)

    bx, bw, bh = 138, 178, 20
    ys = [44, 76, 108, 140, 172, 204]
    max_s = 0.72

    for i in range(6):
        sc.text(f'nm-{i}', bx - 8, ys[i] + 14, item_names[i], size=13, color=WHITE, anchor='end', o=0)
        sc.rect(f'bg-{i}', bx, ys[i], bw, bh, fill='#172136', stroke=DIM, sw=1.0, rx=4, o=0)
        sc.rect(f'bar-{i}', bx, ys[i], 2, bh, fill=BLUE, rx=4, o=0)
        sc.text(f'val-{i}', bx + bw + 8, ys[i] + 14, '', size=13, color=WHITE, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 254 + 19 + 5,
            bi('Marking down near-copies lets variety in',
               '给近似重复扣分，列表才有变化'),
            size=13, color=YELLOW, weight=700, o=0)

    def frame(scores, picked, hl_set, rd_text, sel_text, final=False):
        ch = {
            'rd-lbl': {'o': 1, 'text': rd_text, 'fill': TEAL if final else YELLOW},
            'sel-lbl': {'o': 1, 'text': sel_text, 'fill': TEAL},
        }
        for i, v in enumerate(scores):
            w_px = max(4, bw * max(0.0, v) / max_s)
            if i in picked:
                col = TEAL
                txt = bi('picked ✓', '已选 ✓')
            elif (not final) and i in hl_set:
                col = YELLOW
                txt = f'{v:.2f}'
            else:
                col = RED if (i in (1, 2) and 0 in picked) else BLUE
                txt = f'{v:.2f}'
            ch[f'bar-{i}'] = {'o': 1, 'width': w_px, 'fill': col}
            ch[f'val-{i}'] = {'o': 1, 'text': txt, 'fill': col if col in (YELLOW, TEAL) else WHITE}
        return ch

    # Step 1: Pick 1 (no redundancy yet -> Space A wins at 0.67)
    s1 = {}
    for i in range(6):
        s1[f'nm-{i}'] = {'o': 1}
        s1[f'bg-{i}'] = {'o': 1}
    s1.update(frame(sc_round1, [], {0}, bi('Pick 1: relevance only', '第 1 选：只看相关性'),
                    bi('List: [Space A]', '已选：[太空 A]')))
    sc.change(bi(f'Made-up list, using a method called MMR. At first only relevance counts, so Space A ({sc_round1[0]:.2f}, just ahead of B) is picked.',
                 f'虚构列表，用 MMR 方法逐个挑选。起初只看相关性，太空 A（{sc_round1[0]:.2f}，略高于 B）入选。'), s1)

    # Step 2: After Space A is picked -> Space B & C drop sharply!
    sc.change(bi(f'Near-copies of Space A now lose points: B falls to {sc_round2[1]:.2f}, C to {sc_round2[2]:.2f}. Music ({sc_round2[3]:.2f}) is top and picked.',
                 f'与太空 A 近似的要扣分：B 降到 {sc_round2[1]:.2f}，C 降到 {sc_round2[2]:.2f}。音乐（{sc_round2[3]:.2f}）最高，入选。'),
              frame(sc_round2, [0], {1, 2, 3}, bi('Pick 2: near-copies drop', '第 2 选：近似项降分'),
                    bi('List: [Space A, Music]', '已选：[太空 A, 音乐]')))

    # Step 3: Pick 3 -> Garden beats Space B, C and Cooking!
    sc.change(bi(f'Third pick: Garden ({sc_round3[4]:.2f}) is now highest, ahead of Space B ({sc_round3[1]:.2f}) and Cooking ({sc_round3[5]:.2f}).',
                 f'第三个：园艺（{sc_round3[4]:.2f}）最高，超过太空 B（{sc_round3[1]:.2f}）和烹饪（{sc_round3[5]:.2f}）。'),
              frame(sc_round3, [0, 3], {4}, bi('Pick 3: Garden wins', '第 3 选：园艺胜出'),
                    bi('List: [Space, Music, Garden]', '已选：[太空, 音乐, 园艺]')))

    # Step 4: Final list + Takeaway
    s4 = frame(sc_round3, [0, 3, 4], set(),
               bi(f'Relevance {met["mean_relevance"]:.2f} · difference {met["mean_dissimilarity"]:.2f}',
                  f'平均相关 {met["mean_relevance"]:.2f} · 差异 {met["mean_dissimilarity"]:.2f}'),
               bi('3 topics', '3 个类别'), final=True)
    s4.update({'tbar': {'o': 1}, 'ttxt': {'o': 1}})
    sc.change(bi(f'In this small example the three picks differ a lot ({met["mean_dissimilarity"]:.2f} out of 1) and stay fairly relevant ({met["mean_relevance"]:.2f}).',
                 f'在这个小例子里，选出的三项差异很大（{met["mean_dissimilarity"]:.2f}，满分 1），相关性仍有 {met["mean_relevance"]:.2f}。'), s4)

    return sc


dims['mmr-rerank-steps'] = scene_mmr_rerank_steps().write(OUT, 'mmr-rerank-steps')
print(json.dumps(dims))
