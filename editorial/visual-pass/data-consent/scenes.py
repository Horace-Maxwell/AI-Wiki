import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('data-consent')
n_sites = int(ns['n_sites'])
announce = int(ns['announce'])
months = [int(m) for m in ns['months']]
usable_share = ns['usable_share']
everyone = ns['everyone']
head = ns['head']
tokens = ns['tokens']
tos_only = ns['tos_only']

all_series = [float(usable_share(m, 'BotA', 'robots', everyone)) for m in months]
head_series = [float(usable_share(m, 'BotA', 'robots', head)) for m in months]

u_a12 = float(usable_share(12, 'BotA', 'robots', everyone))
u_a24 = float(usable_share(24, 'BotA', 'robots', everyone))
u_h24 = float(usable_share(24, 'BotA', 'robots', head))
u_b24 = float(usable_share(24, 'BotB', 'robots', everyone))
u_arc24 = float(usable_share(24, 'ArchiveBot', 'robots', everyone))
u_at24 = float(usable_share(24, 'BotA', 'robots+terms', everyone))
tos_share = float(tokens[tos_only].sum())

assert round(u_a24, 3) == 0.804 and round(u_h24, 3) == 0.719 and round(u_at24, 3) == 0.647

OUT = R / 'public' / 'anim' / 'data-consent'
dims = {}


def pts_path(xs, ys):
    return ' '.join(f"{'M' if i == 0 else 'L'}{x:.2f} {y:.2f}" for i, (x, y) in enumerate(zip(xs, ys)))


def scene_crawler_opt_outs():
    sc = Scene(bi('How site opt-outs shrink usable text',
                  '网站退出信号如何缩小可用文本池'), h=296)

    y_lo, y_hi = 0.5, 1.0
    x0, w_ax = 52.0, 232.0
    y_bot, h_ax = 108.0, 76.0

    def XM(m):
        return x0 + (float(m) / 24.0) * w_ax

    def YV(v):
        return y_bot - ((float(v) - y_lo) / (y_hi - y_lo)) * h_ax

    sc.text('y-hd', 18, 20, bi('Usable text share (months 0–24)', '可用文本占比（第 0–24 个月）'),
            size=13, fill=GREY, anchor='start', weight=600, o=0)
    sc.line('ax-x', x0, y_bot, x0 + w_ax, y_bot, stroke=GREY, width=1.5, o=0)
    sc.line('ax-y', x0, y_bot - h_ax - 2, x0, y_bot, stroke=GREY, width=1.5, o=0)
    sc.line('ann-ln', XM(announce), y_bot - h_ax, XM(announce), y_bot,
            stroke=GREY, width=1.4, dash='3 3', o=0)

    axis_ids = ['y-hd', 'ax-x', 'ax-y', 'ann-ln']
    for idx_y, yv in enumerate((y_lo, y_hi)):
        axis_ids.append(sc.text(f'yt-{idx_y}', x0 - 8, YV(yv) + 4, f'{yv:.1f}',
                                size=13, fill=GREY, anchor='end', o=0))
    for k, mv in enumerate((0, 6, 12, 18, 24)):
        axis_ids.append(sc.text(f'xt-{k}', XM(mv), y_bot + 17, str(mv),
                                size=13, fill=GREY, o=0))

    xs_m = [XM(m) for m in months]
    # Pre-announcement curve holds flat after month 12 before morphing to full drop in Step 2
    idx12 = months.index(12)
    ys_all_pre = [YV(v) for v in all_series[:idx12 + 1]] + [YV(all_series[idx12])] * (len(months) - idx12 - 1)
    ys_all_full = [YV(v) for v in all_series]
    ys_head_full = [YV(v) for v in head_series]

    sc.path('cur-all', pts_path(xs_m, ys_all_pre), stroke=BLUE, width=2.4, o=0)
    sc.circle('dot-all', XM(24), YV(u_a24), 3.8, fill=BLUE, o=0)
    sc.text('lbl-all', XM(24) + 8, 56,
            bi(f'All {u_a24:.3f}', f'全站 {u_a24:.3f}'),
            size=13, fill=BLUE, anchor='start', weight=700, o=0)

    sc.path('cur-hd', pts_path(xs_m, ys_head_full), stroke=RED, width=2.4, dash='4 3', o=0)
    sc.circle('dot-hd', XM(24), YV(u_h24), 3.8, fill=RED, o=0)
    sc.text('lbl-hd', XM(24) + 8, 80,
            bi(f'Top 200 {u_h24:.3f}', f'前200 {u_h24:.3f}'),
            size=13, fill=RED, anchor='start', weight=700, o=0)

    # Bottom bars: Month-24 usable share across all sites
    bx0, bw = 132.0, 192.0
    sc.text('b-a-l', 124, 163, bi('Crawler A', '爬虫 A'), size=13, fill=WHITE, anchor='end', weight=600, o=0)
    sc.rect('b-a-bg', bx0, 150, bw, 16, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    sc.rect('b-a-f', bx0, 150, bw * u_a24, 16, fill=BLUE, rx=4, o=0)
    sc.text('b-a-v', bx0 + bw + 8, 163, f'{u_a24:.3f}', size=13, fill=BLUE, anchor='start', weight=700, o=0)

    sc.text('b-b-l', 124, 193, bi('Crawler B', '爬虫 B'), size=13, fill=WHITE, anchor='end', weight=600, o=0)
    sc.rect('b-b-bg', bx0, 180, bw, 16, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    sc.rect('b-b-f', bx0, 180, bw * u_b24, 16, fill=TEAL, rx=4, o=0)
    sc.text('b-b-v', bx0 + bw + 8, 193, f'{u_b24:.3f}', size=13, fill=TEAL, anchor='start', weight=700, o=0)

    sc.text('b-c-l', 124, 223, bi('Archive bot', '档案爬虫'), size=13, fill=WHITE, anchor='end', weight=600, o=0)
    sc.rect('b-c-bg', bx0, 210, bw, 16, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    sc.rect('b-c-f', bx0, 210, bw * u_arc24, 16, fill=PURPLE, rx=4, o=0)
    sc.text('b-c-v', bx0 + bw + 8, 223, f'{u_arc24:.3f}', size=13, fill=PURPLE, anchor='start', weight=700, o=0)

    # Bottom takeaway banner
    sc.rect('take-bg', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 250 + 17 + 5,
            bi('Bot-name opt-outs leak and can hit archives',
               '按名称封禁易漏掉其他爬虫，一刀切又误伤档案库'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Months 0-12 before announcement -> 0.984 usable
    s1 = {aid: {'o': 1} for aid in axis_ids}
    s1['cur-all'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'In this made-up web of {n_sites:,} sites, few block AI before month {announce}, leaving {u_a12:.3f} of all text usable.',
                 f'在这个含 {n_sites:,} 个虚构网站的模拟中，第 {announce} 个月前设限很少，可用文本占 {u_a12:.3f}。'), s1)

    # Step 2: Months 12-24 -> drops to 0.804 overall and 0.719 on top-200 sites
    sc.change(bi(f'After crawler A is announced, blocks rise fast: by month 24 its usable text falls to {u_a24:.3f}, and to {u_h24:.3f} on the top 200 sites.',
                 f'爬虫 A 发布后设限激增：到第 24 个月总可用占比降至 {u_a24:.3f}，前 200 大网站降至 {u_h24:.3f}。'), {
        'cur-all': {'d': pts_path(xs_m, ys_all_full), 'stroke': BLUE},
        'dot-all': {'o': 1}, 'lbl-all': {'o': 1},
        'cur-hd': {'o': 1, 'stroke': YELLOW},
        'dot-hd': {'o': 1, 'fill': YELLOW},
        'lbl-hd': {'o': 1, 'fill': YELLOW},
        'b-a-l': {'o': 1}, 'b-a-bg': {'o': 1},
        'b-a-f': {'o': 1, 'fill': YELLOW}, 'b-a-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Naming crawlers leaks to crawler B (0.894), while wildcards hit archive (0.948)
    sc.change(bi(f'Because many sites name only crawler A, crawler B still reaches {u_b24:.3f} of text, while blanket blocks cut an archive to {u_arc24:.3f}.',
                 f'由于许多网站只点名爬虫 A，爬虫 B 仍能用 {u_b24:.3f} 的文本，而通配符封禁误伤档案爬虫至 {u_arc24:.3f}。'), {
        'cur-hd': {'stroke': RED}, 'dot-hd': {'fill': RED}, 'lbl-hd': {'fill': RED},
        'b-a-f': {'fill': BLUE}, 'b-a-v': {'fill': BLUE},
        'b-b-l': {'o': 1}, 'b-b-bg': {'o': 1},
        'b-b-f': {'o': 1, 'fill': YELLOW}, 'b-b-v': {'o': 1, 'fill': YELLOW},
        'b-c-l': {'o': 1}, 'b-c-bg': {'o': 1},
        'b-c-f': {'o': 1, 'fill': YELLOW}, 'b-c-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Respecting written site terms shrinks crawler A from 0.804 down to 0.647
    sc.change(bi(f'Some sites ban AI only in written terms ({tos_share:.3f} of text); obeying terms too shrinks crawler A from {u_a24:.3f} down to {u_at24:.3f}.',
                 f'部分网站仅在条款中禁 AI（占文本 {tos_share:.3f}）；连条款一并遵守后，爬虫 A 从 {u_a24:.3f} 缩至 {u_at24:.3f}。'), {
        'b-b-f': {'fill': TEAL}, 'b-b-v': {'fill': TEAL},
        'b-c-f': {'fill': PURPLE}, 'b-c-v': {'fill': PURPLE},
        'b-a-l': {'fill': YELLOW, 'text': bi('A + terms', 'A + 条款')},
        'b-a-f': {'width': bw * u_at24, 'fill': YELLOW},
        'b-a-v': {'text': f'{u_at24:.3f}', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy, bot-by-bot opt-out files shrink big-site text fastest, miss unnamed bots and terms-only rules, and can block archives.',
                 '在这个玩具例子中，按爬虫点名的退出文件最快削减大站文本，却会漏掉未点名爬虫与纯条款限制，还会误伤档案库。'), {
        'b-a-l': {'fill': WHITE},
        'b-a-f': {'fill': RED},
        'b-a-v': {'fill': RED},
        'take-bg': {'o': 1},
        'take-txt': {'o': 1},
    })

    return sc


dims['crawler-opt-outs'] = scene_crawler_opt_outs().write(OUT, 'crawler-opt-outs')
print(json.dumps(dims))
