import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('data-versioning')
sha = ns['sha']
short = ns['short']
version_id = ns['version_id']
fit_and_score = ns['fit_and_score']
rows_fn = ns['rows']

v0 = ns['v0']
later = ns['later']
test = ns['test']
versions = ns['versions']
store = ns['store']

n_v0 = len(v0)
rows_v0 = len(rows_fn(v0)[1])
id_v0 = short(version_id(v0))[:8]
id_later = short(version_id(later))[:8]
acc_v0 = float(ns['acc_day1'])
acc_later = float(fit_and_score(later, test))

n_vers = len(versions)
full_files = int(ns['full_files'])
cas_objs = len(store.objects)
full_bytes = int(ns['full_bytes'])
cas_bytes = int(ns['cas_bytes'])
ratio_cas = full_bytes / cas_bytes

# Cumulative file copies vs cumulative unique content hashes across versions 0..11
cum_full, cum_cas = [], []
seen_h = set()
tot_f = 0
for ds in versions:
    tot_f += len(ds)
    for blob in ds.values():
        seen_h.add(sha(blob))
    cum_full.append(tot_f)
    cum_cas.append(len(seen_h))

OUT = R / 'public' / 'anim' / 'data-versioning'
dims = {}


def scene_content_addressed_versions():
    sc = Scene(bi('Naming datasets by content fingerprints',
                  '用内容指纹给数据集版本命名'), h=296)

    # Left side: 4x5 grid of the 20 shards in version 0 (x = 22..142, y = 40..176)
    sc.text('g-head', 82, 24, bi('20 shards', '20 个数据分片'), size=13, color=GREY, weight=700, o=0)
    tw, th, gx, gy = 25, 22, 6, 5
    for i in range(n_v0):
        col, row = i % 4, i // 4
        x = 22 + col * (tw + gx)
        y = 38 + row * (th + gy)
        sc.rect(f'sh-{i}', x, y, tw, th, fill=BLUE, fill_opacity=0.8, rx=3, o=0)

    # Marker label inside shard 5 (col=1, row=1 -> x=53, y=65)
    sc.text('sh5-t', 22 + 1 * (tw + gx) + tw / 2, 38 + 1 * (th + gy) + th / 2 + 5,
            '5', size=13, color=BG, weight=700, o=0)

    sc.text('id-lbl', 82, 196,
            bi(f'ID: {id_v0}', f'指纹: {id_v0}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('acc-lbl', 82, 220,
            bi(f'acc {acc_v0:.4f}', f'准确率 {acc_v0:.4f}'),
            size=13, color=GREY, weight=700, o=0)

    # Right side: cumulative files stored across 12 versions (0..11)
    ax = Axes(sc, 'ax', x=212, y=28, w=164, h=144,
              xlim=(0, 12), ylim=(0, 280),
              xticks=[0, 4, 8, 12], yticks=[0, 140, 280],
              xlabel=bi('version', '版本'),
              ylabel=bi('stored files', '存储文件数'),
              shown=False)

    vs = list(range(n_vers))
    sc.polyline('c-full', ax.pts(vs, cum_full), color=RED, sw=2.1, o=0)
    sc.polyline('c-cas', ax.pts(vs, cum_cas), color=TEAL, sw=2.4, o=0)
    sc.circle('p-v0', ax.X(0), ax.Y(cum_cas[0]), 4.5, fill=TEAL, o=0)

    # Clean summary readout below right axes (y = 228, clear of xlabel at y = 206)
    sc.text('st-lbl', 294, 228,
            bi(f'{cas_objs} vs {full_files} ({ratio_cas:.1f}x less)',
               f'{cas_objs} 对 {full_files}（省 {ratio_cas:.1f} 倍）'),
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi('Hashes catch edits and store changes once',
               '哈希指纹能揪出无声篡改，且跨版本只存变化部分'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 20 shards hashed into one version ID
    s1 = {'g-head': {'o': 1}, 'id-lbl': {'o': 1, 'fill': YELLOW}, 'acc-lbl': {'o': 1}}
    for i in range(n_v0):
        s1[f'sh-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this synthetic example, version 0 holds {n_v0} data shards ({rows_v0} rows): hashing every file gives the whole dataset one content fingerprint.',
                 f'在这个合成示例里，版本 0 含 {n_v0} 个数据分片（共 {rows_v0} 行）：对所有文件算指纹，合成整个数据集的唯一标识。'), s1)

    # Step 2: Silent label flip in shard 5 changes hash & dataset ID immediately
    s2 = {f'sh-{i}': {'fill': BLUE} for i in range(n_v0)}
    s2.update({
        'sh-5': {'fill': YELLOW},
        'sh5-t': {'o': 1},
        'id-lbl': {'text': bi(f'ID: {id_later} ✗', f'指纹: {id_later} ✗'), 'fill': YELLOW},
        'acc-lbl': {'text': bi(f'acc {acc_later:.4f}', f'准确率 {acc_later:.4f}'), 'fill': YELLOW},
    })
    sc.change(bi(f'Flipping labels in shard 5 keeps file size and {rows_v0} rows unchanged (accuracy {acc_later:.3f}), yet its hash flags the edit at once.',
                 f'翻转分片 5 的标签后，文件大小与 {rows_v0} 行数未变（准确率 {acc_later:.3f}），但指纹变化立刻揪出篡改。'), s2)

    # Step 3: 12 versions -> full copies 258 vs content-addressed 30 (8.6x smaller)
    s3 = ax.show(1)
    s3.update({
        'sh-5': {'fill': RED},
        'sh5-t': {'fill': WHITE},
        'id-lbl': {'fill': RED},
        'acc-lbl': {'fill': GREY},
        'c-full': {'o': 1, 'stroke': RED},
        'c-cas': {'o': 1, 'stroke': YELLOW},
        'st-lbl': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Across {n_vers} versions, full copies store {full_files} files, while content hashing stores only {cas_objs} unique files ({ratio_cas:.1f} times smaller).',
                 f'历经 {n_vers} 个版本，全量复制要存 {full_files} 个文件，按内容哈希仅存 {cas_objs} 份独特内容（省 {ratio_cas:.1f} 倍）。'), s3)

    # Step 4: Time travel back to version 0 restores exact shards & 0.8686 accuracy
    s4 = {
        'c-cas': {'stroke': TEAL},
        'st-lbl': {'fill': TEAL},
        'p-v0': {'o': 1, 'fill': YELLOW},
        'sh-5': {'fill': YELLOW},
        'sh5-t': {'fill': BG},
        'id-lbl': {'text': bi(f'ID: {id_v0} ✓', f'指纹: {id_v0} ✓'), 'fill': YELLOW},
        'acc-lbl': {'text': bi(f'acc {acc_v0:.4f}', f'准确率 {acc_v0:.4f}'), 'fill': YELLOW},
    }
    sc.change(bi(f'Checking out version 0 by its fingerprint restores the exact original shards and reproduces the {acc_v0:.4f} test accuracy.',
                 f'按指纹检出版本 0，能取回一字不差的原始分片，并精确复现 {acc_v0:.4f} 的测试准确率。'), s4)

    # Step 5: Takeaway
    s5 = {
        'p-v0': {'fill': TEAL},
        'sh-5': {'fill': BLUE},
        'sh5-t': {'o': 0},
        'id-lbl': {'fill': TEAL},
        'acc-lbl': {'fill': TEAL},
        'bar': {'o': 1},
        'bt': {'o': 1},
    }
    sc.change(bi('Content fingerprints catch silent data edits, deduplicate unchanged files, and rebuild past versions while retained.',
                 '内容指纹能发现无声的数据改动、避免重复存储未变文件，并在保留期内精确回溯旧版。'), s5)

    return sc


dims['content-addressed-versions'] = scene_content_addressed_versions().write(OUT, 'content-addressed-versions')
print(json.dumps(dims))
