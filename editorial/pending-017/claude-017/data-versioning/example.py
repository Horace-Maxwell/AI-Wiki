import hashlib
import json

import numpy as np

TRUE_W = np.array([1.0, -0.5, 0.25])


def sha(data):
    return hashlib.sha256(data).hexdigest()


def to_csv(x, y):
    lines = ["x1,x2,x3,label"]
    lines += [f"{a:.3f},{b:.3f},{c:.3f},{int(label)}" for (a, b, c), label in zip(x, y)]
    return ("\n".join(lines) + "\n").encode()


def make_shard(n, seed):
    r = np.random.default_rng(seed)
    x = np.round(r.normal(size=(n, 3)), 3)
    y = (x @ TRUE_W + 0.5 * r.normal(size=n) > 0).astype(int)
    return to_csv(x, y)


def invert_labels(blob):
    lines = blob.decode().splitlines()
    out = [lines[0]] + [line[:-1] + ("1" if line[-1] == "0" else "0") for line in lines[1:]]
    return ("\n".join(out) + "\n").encode()


def rows(dataset):
    table = []
    for path in sorted(dataset):
        for line in dataset[path].decode().splitlines()[1:]:
            table.append([float(v) for v in line.split(",")])
    a = np.array(table)
    return a[:, :3], a[:, 3]


def version_id(dataset):
    entries = [[path, sha(dataset[path])] for path in sorted(dataset)]
    return sha(json.dumps(entries).encode())


def fit_and_score(dataset, test):
    x, y = rows(dataset)
    a = np.c_[x, np.ones(len(x))]
    w = np.linalg.lstsq(a, 2 * y - 1, rcond=None)[0]
    xt, yt = rows(test)
    return np.mean((np.c_[xt, np.ones(len(xt))] @ w > 0) == yt)


class SnapshotStore:
    def __init__(self):
        self.objects = {}
        self.manifests = []

    def commit(self, dataset):
        new = 0
        for blob in dataset.values():
            h = sha(blob)
            if h not in self.objects:
                self.objects[h] = blob
                new += 1
        self.manifests.append([[path, sha(dataset[path])] for path in sorted(dataset)])
        return new

    def checkout(self, k):
        return {path: self.objects[h] for path, h in self.manifests[k]}


def short(h):
    return h[:12]


test = {"test.csv": make_shard(5000, 999)}
v0 = {f"shard-{i:02d}.csv": make_shard(500, i) for i in range(20)}

print("Part 1: a silent change caught by content hashes")
recorded = {path: sha(blob) for path, blob in v0.items()}
acc_day1 = fit_and_score(v0, test)
later = dict(v0)
later["shard-05.csv"] = invert_labels(v0["shard-05.csv"])
same_names = sorted(later) == sorted(v0)
same_sizes = all(len(later[p]) == len(v0[p]) for p in v0)
same_rows = len(rows(later)[1]) == len(rows(v0)[1])
changed = [p for p in sorted(later) if sha(later[p]) != recorded[p]]
print(f"same file names: {same_names}, same sizes: {same_sizes}, same row count: {same_rows} ({len(rows(v0)[1])} rows)")
print(f"files whose hash changed: {changed}")
print(f"  recorded {short(recorded['shard-05.csv'])}..., now {short(sha(later['shard-05.csv']))}...")
print(f"version id day 1: {short(version_id(v0))}..., day 30: {short(version_id(later))}...")
print(f"test accuracy day 1: {acc_day1:.4f}, day 30 retrain: {fit_and_score(later, test):.4f}")

print()
print("Part 2: twelve versions, full copies versus a content-addressed store")
store = SnapshotStore()
log = []
versions = [v0]
store.commit(v0)
log.append({"add": {p: sha(b) for p, b in v0.items()}, "remove": []})
current = dict(v0)
next_seed = 20
for v in range(1, 12):
    add, remove = {}, []
    if v == 3:
        remove = ["shard-07.csv"]
    elif v % 2 == 1:
        add[f"shard-{next_seed:02d}.csv"] = make_shard(500, next_seed)
        next_seed += 1
    else:
        path = f"shard-{(3 * v) % 20:02d}.csv"
        add[path] = invert_labels(current[path]) if v == 2 else make_shard(500, 1000 + v)
    for p in remove:
        del current[p]
    current.update(add)
    versions.append(dict(current))
    store.commit(current)
    log.append({"add": {p: sha(b) for p, b in add.items()}, "remove": remove})

full_files = sum(len(d) for d in versions)
full_bytes = sum(len(b) for d in versions for b in d.values())
cas_bytes = sum(len(b) for b in store.objects.values())
print(f"versions: {len(versions)}, files in last version: {len(current)}")
print(f"full copies: {full_files} files, {full_bytes / 1e6:.2f} MB")
print(f"content-addressed store: {len(store.objects)} objects, {cas_bytes / 1e6:.2f} MB "
      f"({full_bytes / cas_bytes:.1f}x smaller)")
manifest_entries = sum(len(m) for m in store.manifests)
log_entries = sum(len(e["add"]) + len(e["remove"]) for e in log)
print(f"snapshot manifests: {manifest_entries} entries; delta log: {log_entries} entries")


def replay(k):
    state = {}
    for entry in log[: k + 1]:
        for p in entry["remove"]:
            del state[p]
        state.update(entry["add"])
    return state


ok = all(replay(k) == dict(store.manifests[k]) for k in range(len(versions)))
print(f"delta replay equals the snapshot manifest at every version: {ok}")

print()
print("Part 3: time travel reproduces an old result exactly")
acc_v0 = fit_and_score(v0, test)
restored = store.checkout(0)
print(f"version 0 id {short(version_id(v0))}..., restored id {short(version_id(restored))}...")
print(f"accuracy on version 0: {acc_v0:.4f}; on restored copy: {fit_and_score(restored, test):.4f}; "
      f"identical: {acc_v0 == fit_and_score(restored, test)}")
print(f"accuracy on version 11: {fit_and_score(versions[11], test):.4f}")

print()
print("Part 4: a Git LFS style pointer and a lineage record")
blob = v0["shard-00.csv"]
pointer = f"version https://git-lfs.github.com/spec/v1\noid sha256:{sha(blob)}\nsize {len(blob)}\n"
print(pointer, end="")
print(f"pointer size: {len(pointer.encode())} bytes, file size: {len(blob)} bytes")
transform = "drop rows with |x1| > 2.5"
x, y = rows(versions[11])
keep = np.abs(x[:, 0]) <= 2.5
clean = {"clean.csv": to_csv(x[keep], y[keep])}
lineage = {"inputs": [short(version_id(versions[11]))], "transform": short(sha(transform.encode())),
           "output": short(version_id(clean)), "rows_in": int(len(y)), "rows_out": int(keep.sum())}
print(json.dumps(lineage))
again = {"clean.csv": to_csv(x[keep], y[keep])}
print(f"rerunning the transform gives the same output id: {version_id(again) == version_id(clean)}")
copies = SnapshotStore().commit({"a.csv": blob, "copy-of-a.csv": blob})
print(f"two paths with identical bytes stored as {copies} object")
