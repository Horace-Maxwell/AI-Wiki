import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('genomics-ai')
BASES = ns['BASES']
MOTIF = ns['MOTIF']
W_LEN = int(ns['W_LEN'])
K = ns['K']
X = ns['X']
y = ns['y']
splits = ns['splits']
results = ns['results']
fit_logistic = ns['fit_logistic']
scan_logit = ns['scan_logit']
auroc = ns['auroc']

shared_fams = int(ns['shared'])
tot_fams = int(ns['N_CHROM'] * ns['N_FAM'])

# Recompute exact test AUROCs for both splits from article_ns objects
te_r = splits['random split']
tr_r = ~te_r
kmer_r = fit_logistic(K[tr_r], y[tr_r])
W_r, b_r, _ = results['random split']
auc_kmer_rand = float(auroc(kmer_r(K[te_r]), y[te_r]))
auc_scan_rand = float(auroc(scan_logit(X[te_r], W_r, b_r), y[te_r]))

te_c = splits['held-out chromosomes']
tr_c = ~te_c
kmer_c = fit_logistic(K[tr_c], y[tr_c])
W_c, b_c, _ = results['held-out chromosomes']
auc_kmer_chr = float(auroc(kmer_c(K[te_c]), y[te_c]))
auc_scan_chr = float(auroc(scan_logit(X[te_c], W_c, b_c), y[te_c]))

# Mutagenesis window around planted motif positions start..start+W_LEN-1 (40..46)
seq_pick = ns['s']
loss = ns['loss']
start = int(ns['start'])
end_pos = start + W_LEN - 1
win_lo, win_hi = start - 3, start + W_LEN + 3  # 13 bases: 3 flank + 7 motif + 3 flank
max_drop = float(loss[start:start + W_LEN].max())
out_drop = float(np.delete(loss, range(start, start + W_LEN)).max())

OUT = R / 'public' / 'anim' / 'genomics-ai'


def scene_chromosome_holdout_and_mutagenesis():
    sc = Scene(bi('Testing on DNA the model has not seen',
                  '在模型没见过的 DNA 上检验'), h=258)

    # Left panel: test ranking score (AUROC) under random split vs held-out chromosomes
    ax_l = Axes(sc, 'axl', x=46, y=42, w=134, h=144,
                xlim=(0, 2), ylim=(0.5, 1.0),
                xticks=[], yticks=[0.5, 0.75, 1.0],
                ylabel=bi('test score', '测试得分'), shown=False)

    base_l = ax_l.Y(0.5)
    bw_l = 32
    x_km = ax_l.X(0.46)
    x_sc = ax_l.X(1.54)

    y_km_r, y_km_c = ax_l.Y(auc_kmer_rand), ax_l.Y(auc_kmer_chr)
    y_sc_r, y_sc_c = ax_l.Y(auc_scan_rand), ax_l.Y(auc_scan_chr)

    sc.line('km-ghost', x_km - bw_l / 2 - 3, y_km_r, x_km + bw_l / 2 + 3, y_km_r,
            stroke=RED, width=1.4, dash='3 3', o=0)

    sc.rect('bar-km', x_km - bw_l / 2, base_l, bw_l, 0, fill=RED, rx=4, o=0)
    sc.rect('bar-sc', x_sc - bw_l / 2, base_l, bw_l, 0, fill=TEAL, rx=4, o=0)

    sc.text('val-km', x_km, y_km_r - 7, f'{auc_kmer_rand:.3f}',
            size=13, color=RED, weight=700, o=0)
    sc.text('val-sc', x_sc, y_sc_r - 7, f'{auc_scan_rand:.3f}',
            size=13, color=TEAL, weight=700, o=0)

    sc.text('cat-km', x_km, base_l + 20, bi('Word counts', '短词计数'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('cat-sc', x_sc, base_l + 20, bi('Scanner', '模式扫描'),
            size=13, color=GREY, weight=700, o=0)

    # Right panel: single-letter mutation loss scores across bases 37..49
    n_win = win_hi - win_lo
    ax_r = Axes(sc, 'axr', x=224, y=42, w=156, h=144,
                xlim=(-0.6, n_win - 0.4), ylim=(0, 3.0),
                xticks=[], yticks=[0, 1.5, 3.0],
                ylabel=bi('score drop', '分数降幅'), shown=False)

    base_r = ax_r.Y(0)
    flank_ids, motif_ids = [], []
    for k, pos in enumerate(range(win_lo, win_hi)):
        px = ax_r.X(k)
        letter = BASES[int(seq_pick[pos])]
        in_m = start <= pos < start + W_LEN
        col = TEAL if in_m else GREY
        sc.text(f'b-{k}', px, base_r + 18, letter, size=13, color=col, weight=700 if in_m else 400, o=0)
        sc.rect(f'mb-{k}', px - 4, base_r - 2, 8, 2, fill=col, rx=2, o=0)
        if in_m:
            motif_ids.append((k, float(loss[pos])))
        else:
            flank_ids.append((k, float(loss[pos])))

    sc.text('m-pos-lbl', ax_r.X((n_win - 1) / 2), base_r + 40,
            bi(f'bases {start}–{end_pos}: {MOTIF}', f'第 {start}–{end_pos} 位：{MOTIF}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('peak-lbl', ax_r.X((n_win - 1) / 2), ax_r.Y(max_drop) - 8,
            f'{max_drop:.2f}', size=13, color=TEAL, weight=700, o=0)

    # Step 1: Random split leaks 221 of 240 families -> word-count scores 0.884 vs scanner 0.760
    s1 = ax_l.show(1)
    s1.update({
        'cat-km': {'o': 1}, 'cat-sc': {'o': 1},
        'bar-km': {'o': 1, 'y': y_km_r, 'height': base_l - y_km_r, 'fill': YELLOW},
        'bar-sc': {'o': 1, 'y': y_sc_r, 'height': base_l - y_sc_r, 'fill': BLUE},
        'val-km': {'o': 1, 'fill': YELLOW},
        'val-sc': {'o': 1, 'fill': BLUE},
    })
    sc.change(bi(f'Made-up DNA. In a random split, {shared_fams} of {tot_fams} families of near-copies sit on both sides, so word counting looks best ({auc_kmer_rand:.3f} vs {auc_scan_rand:.3f}).',
                 f'虚构的 DNA。随机划分时，{tot_fams} 个近似拷贝家族里有 {shared_fams} 个两边都有成员，所以数短词的方法显得最好（{auc_kmer_rand:.3f} 对 {auc_scan_rand:.3f}）。'), s1)

    # Step 2: Hold out whole chromosomes -> word counts drop to 0.596 while scanner holds 0.713
    sc.change(bi(f'Testing on whole chromosomes it never saw removes that help. Word counting falls to {auc_kmer_chr:.3f}; the pattern scanner keeps {auc_scan_chr:.3f}.',
                 f'改用完全没见过的染色体来测，这种帮助就没了。数短词降到 {auc_kmer_chr:.3f}，模式扫描器仍有 {auc_scan_chr:.3f}。'), {
        'km-ghost': {'o': 1},
        'bar-km': {'y': y_km_c, 'height': base_l - y_km_c, 'fill': RED},
        'val-km': {'y': y_km_c - 7, 'fill': RED, 'text': f'{auc_kmer_chr:.3f}'},
        'bar-sc': {'y': y_sc_c, 'height': base_l - y_sc_c, 'fill': YELLOW},
        'val-sc': {'y': y_sc_c - 7, 'fill': YELLOW, 'text': f'{auc_scan_chr:.3f}'},
    })

    # Step 3: Show held-out DNA stretch and test single-letter flips outside the motif (0.00 drop)
    # Note: keep val-sc above sc-ghost or outside bar-sc so it cannot spill out of narrow bar-sc!
    s3 = ax_r.show(1)
    s3.update({
        'bar-sc': {'fill': TEAL},
        'val-sc': {'fill': TEAL},
    })
    for k in range(n_win):
        s3[f'b-{k}'] = {'o': 1}
    for k, _ in flank_ids:
        s3[f'mb-{k}'] = {'o': 1, 'fill': YELLOW}
        s3[f'b-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Now change one letter at a time in an unseen DNA strand. Changing a letter outside the pattern lowers the score by {out_drop:.2f}.',
                 f'再在一条没见过的 DNA 上，一次改一个字母。改动模式之外的字母，分数只降 {out_drop:.2f}。'), s3)

    # Step 4: Flipping each of the 7 motif bases (positions 40..46) spikes drop up to 2.61
    s4 = {}
    for k, _ in flank_ids:
        s4[f'mb-{k}'] = {'fill': GREY}
        s4[f'b-{k}'] = {'fill': GREY}
    for k, lv in motif_ids:
        yv = ax_r.Y(lv)
        s4[f'mb-{k}'] = {'o': 1, 'y': yv, 'height': max(2.0, base_r - yv), 'fill': YELLOW}
        s4[f'b-{k}'] = {'fill': YELLOW}
    s4['m-pos-lbl'] = {'o': 1, 'fill': YELLOW}
    s4['peak-lbl'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Changing any of the seven pattern letters (positions {start} to {end_pos}) lowers the score by up to {max_drop:.2f}. That shows what the scanner relies on.',
                 f'改动模式的七个字母（第 {start} 至 {end_pos} 位）中任何一个，分数最多降 {max_drop:.2f}。这就是扫描器所依赖的地方。'), s4)

    # Step 5: Takeaway
    s5 = {'m-pos-lbl': {'fill': TEAL}, 'peak-lbl': {'fill': TEAL}}
    for k, _ in motif_ids:
        s5[f'mb-{k}'] = {'fill': TEAL}
        s5[f'b-{k}'] = {'fill': TEAL}
    sc.change(bi('In this made-up example, unseen chromosomes stopped near-copies from helping, and changing letters found the scanner\'s pattern.',
                 '在这个虚构例子里，用没见过的染色体来测，近似拷贝就帮不上忙了；逐个改字母，则找到了扫描器依赖的模式。'), s5)

    return sc


dims = {'chromosome-holdout-and-mutagenesis': scene_chromosome_holdout_and_mutagenesis().write(OUT, 'chromosome-holdout-and-mutagenesis')}
print(json.dumps(dims))
