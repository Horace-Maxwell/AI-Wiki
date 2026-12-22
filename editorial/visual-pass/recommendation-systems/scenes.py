import json, sys
sys.path.insert(0, '/Users/horacedong/Desktop/Github/AI-Wiki-interactive/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('recommendation-systems')
fixture = ns['fixture']
recommend = ns['recommend']
recall = ns['recall']
ITEMS = ns['ITEMS']

events = fixture()
rel = {1, 5}
r_narrow = recommend(events, 'Ada', 10, pool=2, personalize=True)
r_wider = recommend(events, 'Ada', 10, pool=4, personalize=True)
rec_narrow = recall(r_narrow['recommendations'], rel)
rec_wider = recall(r_wider['recommendations'], rel)

OUT = R / 'public' / 'anim' / 'recommendation-systems'
dims = {}


def scene_candidate_pool_ceiling():
    sc = Scene(bi('Why a short list can hide the best picks',
                  '候选太少，好内容就进不来'), h=298)

    sc.text('stage', 24, 24, bi('All 7 articles', '全部 7 篇文章'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)
    sc.text('rec-lbl', 376, 24, bi('★ found: —', '命中 ★：—'),
            size=13, color=GREY, anchor='end', weight=700, o=0)

    # 7 item chips arranged in a row across the stage (y=56), then moving down into Pool / Top-2!
    cw, ch = 50, 44
    xs = [18 + i * 52 for i in range(7)]
    y_cat = 52
    y_pool = 122
    y_top = 186

    cats_short = [
        bi('Space', '太空'), bi('Space', '太空'), bi('Music', '音乐'),
        bi('Music', '音乐'), bi('Garden', '园艺'), bi('Space', '太空'), bi('Space', '太空'),
    ]
    sub_short = [
        bi('read', '已读'), '★', bi('5 reads', '读者5'),
        bi('4 reads', '读者4'), bi('gone', '下架'), '★', bi('later', '未发布'),
    ]

    # Lane dividers & labels
    sc.line('ln-1', 18, 108, 382, 108, color=DIM, sw=1.1, dash='3 3', o=0)
    sc.line('ln-2', 18, 174, 382, 174, color=DIM, sw=1.1, dash='3 3', o=0)
    sc.text('lbl-pool', 22, 122 + 26, bi('Short list', '候选'), size=13, color=GREY, anchor='start', o=0)
    sc.text('lbl-top', 22, 186 + 26, bi('Top 2', '推荐'), size=13, color=GREY, anchor='start', o=0)

    for i in range(7):
        sc.rect(f'b-{i}', xs[i], y_cat, cw, ch, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
        sc.text(f't-{i}', xs[i] + cw / 2, y_cat + 18, cats_short[i], size=13, color=WHITE, weight=700, o=0)
        sc.text(f's-{i}', xs[i] + cw / 2, y_cat + 36, sub_short[i], size=13, color=GREY, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 244, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 244 + 19 + 5,
            bi('List of 2: no ★ found. List of 4: both',
               '候选 2 篇一个没中，4 篇两个全中'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show all 7 catalog items
    s1 = {'stage': {'o': 1}, 'rec-lbl': {'o': 1}, 'ln-1': {'o': 1}, 'ln-2': {'o': 1},
          'lbl-pool': {'o': 1}, 'lbl-top': {'o': 1}}
    for i in range(7):
        s1[f'b-{i}'] = {'o': 1, 'stroke': YELLOW if i in rel else BLUE}
        s1[f't-{i}'] = {'o': 1, 'fill': YELLOW if i in rel else WHITE}
        s1[f's-{i}'] = {'o': 1, 'fill': YELLOW if i in rel else GREY}
    sc.change(bi('Made-up example: 7 articles. Ada has read a space article. The two marked ★ are the ones she should be shown.',
                 '虚构例子：7 篇文章。Ada 读过一篇太空文章。带 ★ 的两篇才是该推给她的。'), s1)

    # Step 2: Eligibility filter removes 0 (read), 4 (unavailable), 6 (future t=12)
    s2 = {'stage': {'text': bi('Filter: 4 can be shown', '过滤：剩 4 篇可推荐'), 'fill': YELLOW}}
    for i in (0, 4, 6):
        s2[f'b-{i}'] = {'o': 0.25, 'stroke': RED}
        s2[f't-{i}'] = {'o': 0.25, 'fill': RED}
        s2[f's-{i}'] = {'o': 0.25, 'fill': RED}
    for i in (1, 2, 3, 5):
        s2[f'b-{i}'] = {'stroke': YELLOW}
        s2[f't-{i}'] = {'fill': YELLOW}
    sc.change(bi('First drop what cannot be shown: one she has read, one taken down, one not yet published. Four are left.',
                 '先去掉不能推的：读过的、下架的、还没发布的。剩下四篇。'), s2)

    # Step 3: Narrow pool = 2 -> only music 2 & 3 enter pool and top 2 -> Recall@2 = 0!
    s3 = {
        'stage': {'text': bi('Short list of 2', '候选只取 2 篇'), 'fill': YELLOW},
        'rec-lbl': {'text': bi(f'★ found: {rec_narrow * 2:.0f} of 2', f'命中 ★：{rec_narrow * 2:.0f}/2'), 'fill': RED},
    }
    for i in (1, 5):
        s3[f'b-{i}'] = {'stroke': BLUE}
        s3[f't-{i}'] = {'fill': WHITE}
    for k, idx in enumerate((2, 3)):
        nx = 126 + k * 76
        s3[f'b-{idx}'] = {'x': nx, 'y': y_top, 'stroke': YELLOW}
        s3[f't-{idx}'] = {'x': nx + cw / 2, 'y': y_top + 18, 'fill': YELLOW}
        s3[f's-{idx}'] = {'x': nx + cw / 2, 'y': y_top + 36, 'fill': WHITE}
    sc.change(bi('Only the 2 most-read go on to be ranked. Both are about music, so the ranking step never sees a ★ article.',
                 '只让读者最多的 2 篇进入排序。两篇都是音乐，排序这一步根本看不到 ★ 文章。'), s3)

    # Step 4: Wider pool = 4 -> 1 & 5 enter pool and ranker promotes [1, 5] to top 2 -> Recall@2 = 1!
    s4 = {
        'stage': {'text': bi('Short list of 4', '候选取 4 篇'), 'fill': YELLOW},
        'rec-lbl': {'text': bi(f'★ found: {rec_wider * 2:.0f} of 2', f'命中 ★：{rec_wider * 2:.0f}/2'), 'fill': TEAL},
    }
    # Music 2 & 3 stay in pool lane; Space 1 & 5 move into top-2 lane!
    for k, idx in enumerate((2, 3)):
        nx = 104 + k * 70
        s4[f'b-{idx}'] = {'x': nx, 'y': y_pool, 'stroke': BLUE}
        s4[f't-{idx}'] = {'x': nx + cw / 2, 'y': y_pool + 18, 'fill': WHITE}
        s4[f's-{idx}'] = {'x': nx + cw / 2, 'y': y_pool + 36, 'fill': GREY}
    for k, idx in enumerate((1, 5)):
        nx = 126 + k * 76
        s4[f'b-{idx}'] = {'x': nx, 'y': y_top, 'stroke': YELLOW}
        s4[f't-{idx}'] = {'x': nx + cw / 2, 'y': y_top + 18, 'fill': YELLOW}
        s4[f's-{idx}'] = {'x': nx + cw / 2, 'y': y_top + 36, 'fill': YELLOW}
    sc.change(bi('Let 4 go on instead. The same ranking rule, which favours topics Ada has read, now puts both ★ on top.',
                 '改让 4 篇进入排序。同一条规则偏向 Ada 读过的题材，两篇 ★ 就排到了前两名。'), s4)

    # Step 5: Takeaway
    s5 = {'stage': {'fill': TEAL}, 'tbar': {'o': 1}, 'ttxt': {'o': 1}}
    for idx in (1, 5):
        s5[f'b-{idx}'] = {'stroke': TEAL, 'fill': '#132b28'}
        s5[f't-{idx}'] = {'fill': TEAL}
        s5[f's-{idx}'] = {'fill': TEAL}
    sc.change(bi('In this small example, ranking can only choose from what gets past the filter and into the short list.',
                 '在这个小例子里，排序只能从通过过滤、又进了候选名单的文章里挑。'), s5)

    return sc


dims['candidate-pool-ceiling'] = scene_candidate_pool_ceiling().write(OUT, 'candidate-pool-ceiling')
print(json.dumps(dims))
