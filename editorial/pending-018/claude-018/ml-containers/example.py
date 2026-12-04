import hashlib

# A toy content-addressed layer store. Sizes, versions and speeds are invented.
MB = 1e6


def digest(data):
    return "sha256:" + hashlib.sha256(data.encode()).hexdigest()


def chain_ids(diff_ids):
    out = [diff_ids[0]]
    for d in diff_ids[1:]:
        out.append(digest(out[-1] + " " + d))
    return out


TAGS = {"python:3.12-slim": "base-build-1"}
INDEX = {"numpy": ["1.26.4", "2.1.0"], "torch": ["2.3.1", "2.4.0"]}


def resolve(req, month):
    name, _, pin = req.partition("==")
    return f"{name}=={pin or INDEX[name][month]}"


BUILDS = [0]


def build(steps, files, month, cache, base_ref="python:3.12-slim", epoch=None):
    BUILDS[0] += 1
    stamp = BUILDS[0] if epoch is None else epoch
    layers, parent, hit_chain = [], "", True
    base = TAGS.get(base_ref, base_ref)
    for instr, size in steps:
        if instr.startswith("FROM"):
            content = base
        elif instr.startswith("COPY"):
            src = instr.split()[1]
            content = instr + "|" + digest(files[src])
        elif "pip install" in instr:
            reqs = [resolve(r, month) for r in files["requirements.txt"].split()]
            content = instr + "|" + ",".join(reqs)
        else:
            content = instr
        key = digest(parent + "|" + (content if instr.startswith(("FROM", "COPY")) else instr))
        hit = hit_chain and key in cache
        if hit:
            diff = cache[key]
        else:
            hit_chain = False
            if instr.startswith("RUN"):
                content += f"|file-times-{stamp}"
            diff = digest(content)
            cache[key] = diff
        layers.append((instr, size, diff, hit, content))
        parent = key
    return layers


def report(title, layers, have):
    rebuilt = [l for l in layers if not l[3]]
    pull = sum(l[1] for l in layers if l[2] not in have)
    total = sum(l[1] for l in layers)
    top = chain_ids([l[2] for l in layers])[-1]
    print(f"{title}: rebuilt {len(rebuilt)}/{len(layers)} layers, "
          f"image {total / MB:.0f} MB, new bytes to pull {pull / MB:.0f} MB, top ChainID {top[7:19]}")
    return {l[2] for l in layers}


good = [("FROM python:3.12-slim", 130 * MB),
        ("RUN apt-get install libgomp1", 40 * MB),
        ("COPY requirements.txt /app/", 0.001 * MB),
        ("RUN pip install -r requirements.txt", 2200 * MB),
        ("COPY weights.bin /app/", 1400 * MB),
        ("COPY src /app/src", 2 * MB)]
bad = [good[0], good[1], ("COPY src /app/src", 2 * MB), good[2], good[3], good[4]]
files = {"requirements.txt": "numpy==1.26.4 torch==2.3.1", "src": "v1", "weights.bin": "w-2026-08"}

print("1) Layer reuse across builds (sizes uncompressed, invented)")
for name, steps in (("good order", good), ("bad order", bad)):
    cache = {}
    have = report(f"{name}, first build", build(steps, files, 0, cache), set())
    f2 = dict(files, src="v2")
    have = report(f"{name}, code change", build(steps, f2, 0, cache), have)
    f3 = dict(f2, **{"requirements.txt": "numpy==1.26.4 torch==2.4.0"})
    report(f"{name}, one requirements line", build(steps, f3, 0, cache), have)

print()
print("2) Pinning: the same Dockerfile rebuilt a month later with an empty cache")
for label, reqs in (("pinned", "numpy==1.26.4 torch==2.3.1"), ("unpinned", "numpy torch")):
    f = dict(files, **{"requirements.txt": reqs})
    for times in ("build-time file times", "fixed file times"):
        epoch = None if times.startswith("build") else 0
        a = build(good, f, 0, {}, epoch=epoch)
        b = build(good, f, 1, {}, epoch=epoch)
        same = sum(x[2] == y[2] for x, y in zip(a, b))
        pkgs_a = a[3][4].split("|")[1]
        pkgs_b = b[3][4].split("|")[1]
        print(f"{label:<9} {times:<22} identical layers {same}/{len(a)}; "
              f"packages {pkgs_a} -> {pkgs_b}")
cache = {}
build(good, files, 0, cache)
TAGS["python:3.12-slim"] = "base-build-2"
moved = build(good, files, 0, cache, base_ref="python:3.12-slim")
pinned = build(good, files, 0, cache, base_ref="base-build-1")
print(f"base tag now points to a new image: rebuilt {sum(not l[3] for l in moved)}/{len(moved)} layers; "
      f"base pinned by digest: rebuilt {sum(not l[3] for l in pinned)}/{len(pinned)}")
TAGS["python:3.12-slim"] = "base-build-1"

print()
print("3) Weights inside vs outside the image, and cold-start time (invented speeds)")
PULL, UNPACK, START, OBJ, LOAD = 100 * MB, 200 * MB, 1.5, 150 * MB, 1000 * MB
code_layers = 130 + 40 + 0.001 + 2200 + 2
weights = 1400
for label, image, fetch in (("weights baked in", code_layers + weights, 0),
                            ("weights outside", code_layers, weights)):
    pull_s = image * MB / PULL
    unpack_s = image * MB / UNPACK
    fetch_s = fetch * MB / OBJ
    load_s = weights * MB / LOAD
    total = pull_s + unpack_s + START + fetch_s + load_s
    print(f"{label:<17} image {image:7.0f} MB | pull {pull_s:5.1f} s unpack {unpack_s:5.1f} s "
          f"start {START:.1f} s fetch {fetch_s:5.1f} s load {load_s:4.1f} s | cold start {total:5.1f} s")
warm_new_code = 2 * MB / PULL + 2 * MB / UNPACK + START + weights * MB / LOAD
print(f"node already holding the old image, new code layer only: {warm_new_code:.2f} s")
new_weights_baked = weights * MB / PULL + weights * MB / UNPACK + START + weights * MB / LOAD
new_weights_outside = START + weights * MB / OBJ + weights * MB / LOAD
print(f"new weights, node holds old image: baked {new_weights_baked:.1f} s, outside {new_weights_outside:.1f} s")
