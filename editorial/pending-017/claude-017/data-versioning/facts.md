# data-versioning — fact sheet (batch 017)

## Scope

**This article answers:** what it means to version a dataset alongside code; content addressing (a file is named by a hash of its bytes, so identical bytes are stored once and any change gives a new name); how a dataset version can be a small manifest of (path, hash) pairs that Git can track while the bytes live in a separate store (DVC `.dvc` files and the DVC cache, Git LFS pointer files); snapshots (a full manifest per version) versus deltas (a log of add/remove actions replayed to rebuild a version, as in the Delta Lake transaction log, with checkpoints); immutable versions and why data files must not be overwritten; time travel and its retention limits; lineage records linking an output version to input versions and the transform; how versioning supports reproducibility (rebuild the exact training data of an old run); and dataset documentation (Gebru et al.'s datasheets, especially the maintenance/versioning questions) as the human-readable companion to version ids.

**Neighbouring topics (catalogue IDs):**
- `git-reproducibility` (published, link): Git snapshots, the index, ignored data files; the article that shows why "same commit" is not enough. Data versioning extends that record to the data bytes.
- `data-deduplication` (published, link): hashes used to find duplicate training documents; there hashing is a matching decision, here it is an identity for versions.
- `data-formats` (published, link): file formats; `train-test-splits` (published, link): fixed splits that must stay fixed.
- `random-seeds`, `notebook-practice` (published, link): other parts of a reproducible run.
- Batch 017, unpublished (inline code): `ml-lifecycle`, `data-pipelines` (owns ingestion, validation, backfills and pipeline-level lineage/provenance), `feature-stores` (owns point-in-time feature retrieval), `experiment-tracking` (sibling in this pair: records which data version each run used), `model-registry`, `training-pipelines`.
- Later, unpublished (inline code): `dataset-documentation` (owns datasheets, data cards and documentation practice in depth; here only a short section), `data-drift`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `dvc-docs-2026-07-scoped-017` | DVC documentation source (repository treeverse/dvc.org, formerly iterative/dvc.org), Markdown files at commit 9d7e8a80c544e9e336fb0e0af9722f313c5dcb72 (committed 2026-07-23; latest commit before 2026-09-01). Read in full: `content/docs/user-guide/project-structure/internal-files.md` (222 lines: `.dvc/` directory, cache structure, files and directories, run cache), `content/docs/user-guide/project-structure/dvc-files.md` (98 lines: `.dvc` file example and field tables), `content/docs/user-guide/data-management/modifying-large-datasets.md` (158 lines). Read lines 1–80 of `content/docs/user-guide/data-management/large-dataset-optimization.md` (link types). Not read: the rest of the docs (command reference, pipelines, experiments, remote storage pages), and DVC source code; no DVC command was run. |
| `git-lfs-spec-v3-8-0-scoped-017` | Git LFS specification `docs/spec.md` at tag v3.8.0 (commit aece9221f8c09221a14395d964806b956289bc07, committed 2026-08-27; release published 2026-08-28). Read the whole file (176 lines): pointer format, required keys, clean and smudge filters, `.git/lfs/objects` layout, `.gitattributes`. Not read: the batch API and server docs, other docs. |
| `delta-protocol-v4-4-0-scoped-017` | Delta Lake "Delta Transaction Log Protocol", `PROTOCOL.md` at tag v4.4.0 (commit 88c008d55b38fb8f49a9a80982004cb5b06a2b59, committed 2026-08-20). Read lines 142–280 (Overview; Delta Table Specification; File Types incl. data files, deletion vector files, change data files, Delta log entries, Checkpoints opening), lines 542–575 (Add File and Remove File), lines 913–934 (Action Reconciliation), lines 2355–2382 (Metadata Cleanup; Data Files writer requirement). Not read: the remaining ~2,800 lines (protocol evolution, table features, column mapping, deletion vector format, catalog-managed tables, checkpoint formats in detail, row tracking, etc.). The user-facing time-travel query syntax docs were not read. |
| `gebru-datasheets-2021-scoped-017` | T. Gebru, J. Morgenstern, B. Vecchione, J. W. Vaughan, H. Wallach, H. Daumé III, K. Crawford, "Datasheets for Datasets", arXiv 1803.09010v8 (1 Dec 2021), 18 pp. pdftotext. Read pp. 1–5 (§1 incl. §1.1 objectives, §2 development process, §3 opening, §3.1 motivation, §3.2 composition first half), p. 6 (end of §3.2: errors/noise, external resources, confidential data), pp. 8–11 (end of §3.3, §3.4 preprocessing, §3.5 uses, §3.6 distribution, §3.7 maintenance, §4 impact and challenges). In the appendix example datasheet (pp. 14–18) only the version/maintenance answers were located by search and read (pp. 17–18). Not read: most of §3.3 collection process (p. 7), most of the appendix, references. The published CACM version was not checked. |

Not read (do not cite): lakeFS docs (only seen mentioned inside the DVC docs), Pachyderm, Delta Lake user docs on `VERSION AS OF`, Iceberg/Hudi specs, Git internals docs, the Sculley et al. technical-debt paper (read by the sibling `ml-lifecycle`; not used here), any cryptographic analysis of MD5 or SHA-256.

## Key claims

1. DVC's cache is a content-addressable store that adds a layer of indirection between code and data. [dvc internal-files.md lines 75–76]
2. DVC computes a 32-character file hash (usually MD5); the first two characters name a subdirectory of the cache and the rest the file name, e.g. `.dvc/cache/files/md5/ec/1d29…`. [dvc internal-files.md lines 88–94]
3. DVC file hashes depend on contents only: files with different names and identical contents are stored once in the cache, avoiding duplication. [dvc internal-files.md lines 96–99]
4. A tracked directory gets its own cache entry with a `.dir` extension containing a JSON list of (md5, relpath) pairs for the files inside; files are renamed and directory trees flattened in the cache. [dvc internal-files.md lines 81–83, 128–138]
5. DVC adds the cache directory to `.gitignore`; data tracked by DVC should never be pushed to the Git repository, only the small DVC files needed to download or reproduce it. [dvc internal-files.md lines 38–43]
6. A `.dvc` file is a small YAML placeholder that can be versioned with Git; its `outs` entries record `path`, a hash (`md5`, or `etag`/`checksum` for some remote locations), `size`, and for directories `nfiles`. [dvc dvc-files.md lines 10–20, 43–59]
7. For data imported from another DVC repository, the `.dvc` file's `deps` entry records the source `url`, an optional `rev`, and `rev_lock`, the Git commit of the source repository at import time. [dvc dvc-files.md lines 65–87]
8. When one file is added to a large DVC-tracked directory and pushed, DVC pushes two files: the new file and the updated directory listing. [dvc modifying-large-datasets.md lines 147–156]
9. To avoid duplicating data between workspace and cache, DVC can place file links (reflink, hardlink, symlink) in the workspace instead of copies; hard and soft links are made read-only because editing them in place would corrupt the cache. [dvc large-dataset-optimization.md lines 13–16, 40–51]
10. DVC's run cache identifies a run by the exact contents of its dependencies (or parameter values) and the literal command, represented by hashes, and assumes stage commands are deterministic. [dvc internal-files.md lines 140–185]
11. Git LFS writes a small text pointer file into Git instead of the large blob; the pointer has the keys `version`, `oid` (currently only `sha256:` plus lowercase hex) and `size` in bytes, and must be under 1024 bytes. [git-lfs spec.md lines 7–47]
12. Pointer files are unique: there is exactly one valid encoding for a pointer, with keys sorted (after `version`). [git-lfs spec.md lines 16–25]
13. Git LFS's clean filter streams the file to a temporary file while computing its SHA-256 and moves it to `.git/lfs/objects/OID[0:2]/OID[2:4]/OID`; the smudge filter replaces a pointer by the stored object on checkout, downloading it if missing. Which files go through LFS is set in `.gitattributes`. [git-lfs spec.md lines 126–176]
14. The Delta transaction protocol brings ACID properties to collections of data files in a file system or object store; readers see a consistent snapshot of a table using the transaction log. [delta PROTOCOL.md lines 143–153]
15. A Delta table has a single serial history of atomic versions named by contiguous increasing integers; the state at a version is a snapshot (protocol, metadata, set of files, tombstones, application transactions). [delta PROTOCOL.md lines 163–172]
16. Each commit is a JSON file in `_delta_log` named by its version number zero-padded to 20 digits; it holds an atomic set of actions applied to the previous version's state to build the next snapshot, for example adding or removing a file. [delta PROTOCOL.md lines 214–232]
17. Writers first write new data files (or updated copies) and then commit a log entry listing which files to logically add and remove; Delta keeps multiple copies of data rather than replacing files in place (MVCC). [delta PROTOCOL.md lines 151–159]
18. A snapshot is computed by replaying committed actions in version order and keeping the newest reference to each logical file; `add` actions give the files in the table and `remove` actions are tombstones kept for VACUUM. [delta PROTOCOL.md lines 913–932]
19. Checkpoints contain the complete replay of all actions up to a version so readers can skip reading the whole log; for time travel the checkpoint used must not be newer than the requested version. [delta PROTOCOL.md lines 265–276]
20. Data files no longer in the latest version can be deleted by VACUUM after a retention period (default 7 days); metadata cleanup deletes log entries and checkpoints older than a cutoff checkpoint and preserves the commits after it "to enable time travel" for them, so versions before the cutoff can no longer be rebuilt from the log. [delta PROTOCOL.md line 161; lines 2355–2378]
21. Delta data files must be uniquely named and must not be overwritten; the reference implementation uses a GUID in the name. [delta PROTOCOL.md lines 2380–2381]
22. Gebru et al. propose that every dataset be accompanied by a datasheet documenting its motivation, composition, collection process, recommended uses and so on, by analogy with electronics datasheets. [gebru §1, pp. 1–2]
23. Datasheets have a primary objective of informing dataset consumers and prompting reflection by creators, and a secondary objective of facilitating reproducibility: people without access to a dataset may build alternative datasets with similar characteristics. [gebru §1.1, p. 2]
24. The questions are grouped by dataset lifecycle stage: motivation, composition, collection process, preprocessing/cleaning/labeling, uses, distribution and maintenance; the authors stress that creating a datasheet is not meant to be automated. [gebru §3, p. 4; §1.1, p. 3]
25. The maintenance questions ask whether there is an erratum, whether the dataset will be updated (how often, by whom, how communicated), and whether older versions will continue to be hosted; the composition questions ask whether external resources are guaranteed to remain constant and whether official archival versions exist; the preprocessing questions ask whether the raw data was saved. [gebru §3.7, p. 10; §3.2, p. 6; §3.4, p. 8]
26. Gebru et al. note the questions may pose problems for dynamic datasets and recommend that infrequently changing datasets publish updated datasheets with updated versions. [gebru §4, p. 11]

## Equations

Symbols: $H$ a cryptographic hash function applied to bytes (SHA-256 in the example and in Git LFS; MD5 in DVC); $f$ a file; $p_i$ the path of the $i$-th file, $h_i=H(f_i)$; $D_v$ the set of (path, hash) entries of version $v$; $A_v$, $R_v$ the entries added and the paths removed by commit $v$; $|f|$ the size of $f$ in bytes; $T$ the number of versions.

$$\mathrm{id}(f)=H(\text{bytes of }f)$$

$$\mathrm{id}(D)=H\big((p_1,h_1),(p_2,h_2),\dots,(p_m,h_m)\big),\qquad p_1<p_2<\dots<p_m$$

$$D_v=\big(D_{v-1}\setminus R_v\big)\cup A_v$$

$$S_{\text{full}}=\sum_{v=1}^{T}\sum_{f\in D_v}|f|,\qquad S_{\text{cas}}=\sum_{h\in\bigcup_v D_v}|f_h|$$

Readings: the file's name is the hash of its contents; the version's name is the hash of its sorted (path, hash) list, so changing any byte of any file, or renaming or removing a file, changes the version id; a version is the previous version minus the removed paths plus the added entries (delta log replay); full copies pay for every file in every version, a content-addressed store pays once per distinct content.

## Worked example (example.py, numpy + hashlib + json, < 1 s)

Synthetic CSV shards: each shard has 500 rows of three features (normal, rounded to 3 decimals) and a binary label from a noisy linear rule. Version 0 has 20 shards (10,000 rows). A least-squares linear classifier (labels coded ±1) is fitted on all rows and scored on a separate 5,000-row synthetic test file. SHA-256 everywhere.

Printed numbers to quote:
- Part 1 (silent change): a re-export inverts the labels of shard-05. Same file names True, same sizes True, same row count True (10,000 rows). Files whose hash changed: ['shard-05.csv']; recorded hash 9a3a8fee7a5d…, now f832b026a671…. Version id day 1 176ff31c6ac1…, day 30 99aebdd7b016…. Test accuracy day 1 0.8686, day 30 retrain 0.8664.
- Part 2 (12 versions: v1, v5, v7, v9, v11 add a shard; v2 inverts shard-06's labels; v4, v6, v8, v10 replace one shard; v3 removes shard-07): 24 files in the last version. Full copies: 258 files, 2.78 MB. Content-addressed store: 30 objects, 0.32 MB (8.6x smaller). Snapshot manifests: 258 entries; delta log: 31 entries. Delta replay equals the snapshot manifest at every version: True.
- Part 3 (time travel): version 0 id 176ff31c6ac1…, restored id 176ff31c6ac1…; accuracy 0.8686 on version 0 and 0.8686 on restored copy, identical True; accuracy on version 11: 0.8680.
- Part 4: Git LFS style pointer for shard-00 (oid sha256:f452563c…851f, size 10785): pointer size 130 bytes vs file 10,785 bytes. Lineage record {"inputs": ["42830191cc9e"], "transform": "2fffee4b163d", "output": "e71e682b9f5b", "rows_in": 12000, "rows_out": 11834}; rerunning the transform gives the same output id: True. Two paths with identical bytes stored as 1 object.

Readings: names, sizes and row counts all miss a label inversion; hashes find the exact file. Storage grows with changes, not with versions × files: 30 objects instead of 258 file copies (20 initial shards + 10 new contents). A manifest per version costs 258 entries; the delta log costs 31, but rebuilding version k needs a replay (Delta uses checkpoints to bound that). Restoring version 0 by its id gives bit-identical training data and the identical metric. The accuracy differences between versions are small; the example demonstrates identity and storage, not a model-quality effect.

## Exercises (with answers)

1. (Understanding) Why does a dataset version id change when only one label in one file changes, while the file name, size and row count stay the same? — The id is a hash of the sorted (path, file hash) list; the file hash covers every byte; one changed byte gives a different file hash and so a different version id. Name, size and row count are summaries that a same-length edit leaves unchanged (Part 1: all three True, hash changed).
2. (Hand calculation) A dataset has 50 files of 2 MB each. Over 10 versions (version 1 plus 9 later commits) each later commit replaces 3 files with new content and adds 1 new 2 MB file. How much storage do full copies and a content-addressed store need? — Version v has 50 + (v−1) files, so full copies hold Σ_{v=1}^{10} (49 + v) = 490 + 55 = 545 files = 1090 MB. The content-addressed store holds 50 + 9 × (3 + 1) = 86 distinct objects = 172 MB, about 6.3x less.
3. (Boundary/counterexample) A team pins a dataset version id in every run but runs VACUUM daily with a 7-day retention and keeps log entries for 30 days. Can they reproduce a 60-day-old run? — Not from the table itself: the old log entries and the data files removed since then may be gone, so the snapshot cannot be rebuilt. The pinned id still proves which data was used and detects mismatches, but reproduction needs the bytes; retention must be longer than the reproducibility horizon, or the version must be copied to an archive.
4. (Transfer/method choice) Images arrive daily (millions of small files, rarely edited) for a vision model; a tabular feature table is rewritten by many concurrent jobs. Which approach fits each? — Images: content-addressed snapshots with per-directory manifests (DVC-style or LFS-style pointers) work, but DVC's docs warn that scanning and hashing tens of thousands of files is costly and suggest narrower targets or a lakeFS-style store at object-store scale. The concurrently written table fits a transaction-log format (Delta-style add/remove commits with atomic versions, checkpoints and time travel). Either way, record the version id in the run record.
5. (Evidence judgment) A colleague says "hashes make our results reproducible." What is missing? — Hashes identify data; they do not keep it (retention), do not record what the data means or how it was collected (a datasheet: motivation, collection, preprocessing, whether raw data was saved, maintenance), and do not fix code, environment or seeds (see `experiment-tracking`, `git-reproducibility`, `random-seeds`).

## Chinese terminology

| English | 中文 |
|---|---|
| data versioning (catalogue title) | 数据版本管理 |
| dataset version / version id | 数据集版本 / 版本标识 |
| content addressing / content-addressable storage | 内容寻址 / 内容寻址存储 |
| hash / hash function / digest | 哈希 / 哈希函数 / 摘要 |
| cache | 缓存 |
| manifest | 清单 |
| pointer file | 指针文件 |
| snapshot | 快照 |
| delta / transaction log / commit | 增量 / 事务日志 / 提交 |
| checkpoint | 检查点 |
| tombstone | 墓碑记录 |
| time travel | 时间回溯（time travel） |
| retention period / VACUUM | 保留期 / VACUUM 清理 |
| immutable | 不可变 |
| lineage | 血缘（lineage） |
| reproducibility | 可复现性 |
| datasheet for a dataset | 数据集说明书（datasheet） |
| erratum | 勘误 |
| deduplication | 去重 |
| object store | 对象存储 |
| workspace | 工作区 |
| reflink / hardlink / symlink | 写时复制链接 / 硬链接 / 符号链接 |

## Pitfalls for the writer

- DVC uses MD5 by default (claim 2), Git LFS SHA-256 (claim 11); the example uses SHA-256. Do not claim anything about MD5's cryptographic weakness: no source was read.
- A version id proves identity; it does not store data. Reproduction needs the bytes kept somewhere (retention, claim 20).
- "Delta" here means a log of add/remove actions at file granularity (Delta Lake), not byte-level binary diffs. Do not say Delta Lake stores row diffs; changed rows are written to new files (claim 17).
- The DVC push of "2 files" (claim 8) is from DVC's docs example, not measured here.
- Storage numbers (8.6x) are for this toy, with 500-row shards and one change per version; real ratios depend on how much changes.
- Datasheets are documentation, not automation; Gebru et al. explicitly say they are not meant to be automated (claim 24). Do not conflate a datasheet with a manifest.
- Do not describe lakeFS, Iceberg or Delta user-facing time-travel syntax: not read.
- The accuracy changes in the example are small (0.8686 → 0.8664); do not present them as a big model effect.
