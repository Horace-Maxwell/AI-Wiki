import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('bert')
res = ns['demo']()

p_sel = float(res['population_selected_rate'])          # 0.15
p_unsel = round(1.0 - p_sel, 2)                         # 0.85
p_mask_all = float(res['population_mask_rate'])         # 0.12
b_mask = round(p_mask_all / p_sel, 2)                   # 0.80
b_rand = 0.10
b_keep = 0.10
p_unch = float(res['selected_unchanged_probability'])   # 0.11
b_match = round(p_unch - b_keep, 2)                     # 0.01
b_chg = round(b_rand - b_match, 2)                      # 0.09
vocab_v = 10

OUT = R / 'public' / 'anim' / 'bert'
dims = {}


def scene_selection_vs_corruption():
    sc = Scene(bi('How selected tokens split before the loss',
                  '选中词元在计算损失前如何分流'), h=304)

    x0, W_bar = 28, 344

    # Row 1: Eligible positions split into 0.15 selected vs 0.85 ignored (-1)
    w_sel = round(W_bar * p_sel, 2)
    w_unsel = round(W_bar - w_sel - 4, 2)
    sc.text('t-top', x0, 34, bi('Eligible positions', '可选词元位置'),
            size=13, fill=GREY, anchor='start', weight=700, o=0)
    sc.rect('r-sel', x0, 42, w_sel, 28, fill=BLUE, rx=5, o=0)
    sc.text('l-sel', x0 + w_sel / 2, 61, f'{p_sel:.2f}', size=13, fill=BG, weight=700, o=0)
    sc.rect('r-unsel', x0 + w_sel + 4, 42, w_unsel, 28, fill='#172136', stroke=DIM, sw=1.3, rx=5, o=0)
    sc.text('l-unsel', x0 + w_sel + 4 + w_unsel / 2, 61,
            bi(f'not selected: {p_unsel:.2f} (label −1)', f'未选中: {p_unsel:.2f}（标签 −1）'),
            size=13, fill=GREY, weight=700, o=0)

    # Connector from 0.15 selected block expanding to full-width selected bar
    sc.line('exp-l', x0, 70, x0, 102, stroke=GREY, width=1.2, dash='3 3', o=0)
    sc.line('exp-r', x0 + w_sel, 70, x0 + W_bar, 102, stroke=GREY, width=1.2, dash='3 3', o=0)
    sc.text('t-mid', x0, 96, bi('Inside the selected 0.15:', '在选中的 0.15 内部：'),
            size=13, fill=GREY, anchor='start', weight=700, o=0)

    # Row 2: Selected bar split into 0.80 MASK, 0.10 random (0.09 changed + 0.01 match), 0.10 keep
    # Reserve two 8px gaps between the 3 branches -> usable width 328
    U = W_bar - 16
    w_m = round(U * b_mask, 2)        # 262.4
    w_c = round(U * b_chg, 2)         # 29.52
    w_hit = round(U * b_match, 2)     # 3.28 (make at least 6px visually? Keep exact proportional + gap)
    w_k = round(U * b_keep, 2)        # 32.8

    x_m = x0
    x_c = x0 + w_m + 8
    x_hit_init = x_c + w_c
    x_k = x_c + w_c + w_hit + 8
    x_hit_final = x_k - w_hit         # slides across the 8px gap to merge with keep!

    sc.rect('b-mask', x_m, 106, w_m, 30, fill=PURPLE, rx=5, o=0)
    sc.text('lt-mask', x_m + w_m / 2, 126, bi(f'[MASK]: {b_mask:.2f}', f'遮盖 [MASK]: {b_mask:.2f}'),
            size=13, fill=BG, weight=700, o=0)

    sc.rect('b-chg', x_c, 106, w_c, 30, fill=RED, rx=4, o=0)
    sc.rect('b-hit', x_hit_init, 106, max(4.5, w_hit), 30, fill=RED, rx=2, o=0)
    sc.rect('b-keep', x_k, 106, w_k, 30, fill=TEAL, rx=4, o=0)

    # Labels below random and keep blocks (on y=154, well separated horizontally; arrows start below y=162)
    sc.text('lt-rand', 246, 154,
            bi(f'rand {b_rand:.2f}', f'随机 {b_rand:.2f}'), size=13, fill=RED, anchor='end', weight=700, o=0)
    sc.text('lt-keep', x0 + W_bar, 154,
            bi(f'keep {b_keep:.2f}', f'保留 {b_keep:.2f}'), size=13, fill=TEAL, anchor='end', weight=700, o=0)

    # Row 3: Prediction loss box receiving ALL selected branches
    sc.arrow('ar-1', 120, 140, 130, 198, stroke=PURPLE, width=1.8, o=0)
    sc.arrow('ar-2', 216, 162, 200, 198, stroke=RED, width=1.8, o=0)
    sc.arrow('ar-3', 326, 162, 270, 198, stroke=TEAL, width=1.8, o=0)

    sc.rect('loss-box', 64, 200, 272, 32, fill='#172136', stroke=BLUE, sw=1.5, rx=7, o=0)
    sc.text('loss-txt', 200, 200 + 16 + 5,
            bi('All selected targets enter loss', '全部选中位置都计入预测损失'),
            size=13, fill=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 18 + 5,
            bi('Selected ≠ masked: unchanged targets still score',
               '选中不等于遮盖：未改动的选中词元同样计算损失'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Select 0.15 of eligible tokens, ignore 0.85 (-1)
    sc.change(bi(f"BERT's recipe selects {p_sel:.2f} of eligible positions as prediction targets; the other {p_unsel:.2f} get the ignore label −1.",
                 f'按 BERT 的做法，可选位置中有 {p_sel:.2f} 被选作预测目标，其余 {p_unsel:.2f} 标为忽略值 −1。'), {
        't-top': {'o': 1}, 'r-sel': {'o': 1, 'fill': YELLOW}, 'l-sel': {'o': 1},
        'r-unsel': {'o': 1}, 'l-unsel': {'o': 1},
    })

    # Step 2: Split selected positions into 0.80 MASK, 0.10 random, 0.10 keep
    sc.change(bi(f'Selected targets split three ways: {b_mask:.2f} become [MASK] ({p_mask_all:.2f} overall), {b_rand:.2f} random, and {b_keep:.2f} kept.',
                 f'选中目标分三条支路：{b_mask:.2f} 变为 [MASK]（占总量 {p_mask_all:.2f}），{b_rand:.2f} 随机替换，{b_keep:.2f} 保持原样。'), {
        'r-sel': {'fill': BLUE},
        'exp-l': {'o': 1}, 'exp-r': {'o': 1}, 't-mid': {'o': 1},
        'b-mask': {'o': 1, 'fill': YELLOW}, 'lt-mask': {'o': 1},
        'b-chg': {'o': 1, 'fill': YELLOW}, 'b-hit': {'o': 1, 'fill': YELLOW},
        'b-keep': {'o': 1, 'fill': YELLOW},
        'lt-rand': {'o': 1, 'fill': YELLOW}, 'lt-keep': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 1/10 of random replacements match the original token in the V=10 toy vocabulary -> 0.11 unchanged
    sc.change(bi(f'With {vocab_v} uniform toy tokens, a {b_match:.2f} slice of random draws hits the original token, leaving {p_unch:.2f} unchanged.',
                 f'在 {vocab_v} 个等概率人工词元下，随机支路有 {b_match:.2f} 碰巧抽回原词，共 {p_unch:.2f} 保持不变。'), {
        'b-mask': {'fill': PURPLE}, 'b-chg': {'fill': RED},
        'b-hit': {'x': x_hit_final, 'fill': YELLOW},
        'b-keep': {'fill': YELLOW},
        'lt-rand': {'text': bi(f'changed {b_chg:.2f}', f'被改 {b_chg:.2f}'), 'fill': RED},
        'lt-keep': {'text': bi(f'unchanged {p_unch:.2f}', f'未变 {p_unch:.2f}'), 'fill': YELLOW},
    })

    # Step 4: All three selected outcomes feed the loss; unselected (-1) do not
    sc.change(bi('Every selected position—masked, changed, or unchanged—enters the average prediction loss, while −1 positions are skipped.',
                 '所有选中位置——无论被遮盖、被改词还是未变——都计入平均预测损失，−1 位置则跳过。'), {
        'b-hit': {'fill': TEAL}, 'b-keep': {'fill': TEAL}, 'lt-keep': {'fill': TEAL},
        'ar-1': {'o': 1, 'stroke': YELLOW},
        'ar-2': {'o': 1, 'stroke': YELLOW},
        'ar-3': {'o': 1, 'stroke': YELLOW},
        'loss-box': {'o': 1, 'stroke': YELLOW}, 'loss-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, selection picks which labels are scored and corruption picks what the input shows—they are not identical.',
                 '在这个小例子里，“选择”决定哪些标签计分，“破坏”决定输入显示什么，两者并不是同一回事。'), {
        'ar-1': {'stroke': PURPLE}, 'ar-2': {'stroke': RED}, 'ar-3': {'stroke': TEAL},
        'loss-box': {'stroke': BLUE}, 'loss-txt': {'fill': WHITE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['selection-vs-corruption'] = scene_selection_vs_corruption().write(OUT, 'selection-vs-corruption')
print(json.dumps(dims))
