import json

import numpy as np

# A toy exchange format in the spirit of ONNX: a JSON model with an opset
# import, typed graph inputs/outputs, named initializers and a topologically
# sorted list of operator nodes. This is not the real ONNX protobuf format.


def softmax_v1(x, axis=1):
    # Old semantics: flatten to 2-D at `axis`, normalize each row, reshape back.
    shape = x.shape
    x2 = x.reshape(int(np.prod(shape[:axis])), -1)
    e = np.exp(x2 - x2.max(axis=1, keepdims=True))
    return (e / e.sum(axis=1, keepdims=True)).reshape(shape)


def softmax_v13(x, axis=-1):
    # New semantics: normalize along one axis only.
    e = np.exp(x - x.max(axis=axis, keepdims=True))
    return e / e.sum(axis=axis, keepdims=True)


def gemm(a, b, c=None, alpha=1.0, beta=1.0, transA=0, transB=0):
    a = a.T if transA else a
    b = b.T if transB else b
    y = alpha * (a @ b)
    return y if c is None else y + beta * c


def gelu(x):
    from math import erf
    return 0.5 * x * (1 + np.vectorize(erf)(x / np.sqrt(2)))


# (domain, op_type) -> list of (since_version, implementation)
REGISTRY = {
    ("", "Gemm"): [(1, gemm)],
    ("", "Relu"): [(1, lambda x: np.maximum(x, 0))],
    ("", "Softmax"): [(1, softmax_v1), (13, softmax_v13)],
    ("", "Gelu"): [(20, gelu)],
    ("toy.fused", "GemmRelu"): [(1, lambda *a, **k: np.maximum(gemm(*a, **k), 0))],
}


def resolve(domain, op_type, opset):
    versions = REGISTRY.get((domain, op_type))
    if versions is None:
        raise ValueError(f"unknown operator {domain or 'ai.onnx'}.{op_type}")
    usable = [(v, f) for v, f in versions if v <= opset]
    if not usable:
        raise ValueError(f"{op_type} needs opset >= {versions[0][0]}, model imports opset {opset}")
    return max(usable, key=lambda vf: vf[0])


def export(params, opset=13, act="Relu", batch="N"):
    w1, b1, w2, b2 = params
    model = {
        "ir_version": 1,
        "opset_import": [{"domain": "", "version": opset}],
        "graph": {
            "inputs": [{"name": "x", "elem_type": "double", "shape": [batch, w1.shape[0]]}],
            "outputs": [{"name": "probs", "elem_type": "double", "shape": [batch, w2.shape[1]]}],
            "initializers": {n: {"dims": list(t.shape), "data": t.ravel().tolist()}
                             for n, t in (("W1", w1), ("b1", b1), ("W2", w2), ("b2", b2))},
            "nodes": [
                {"op_type": "Gemm", "domain": "", "inputs": ["x", "W1", "b1"], "outputs": ["h"], "attrs": {}},
                {"op_type": act, "domain": "", "inputs": ["h"], "outputs": ["a"], "attrs": {}},
                {"op_type": "Gemm", "domain": "", "inputs": ["a", "W2", "b2"], "outputs": ["z"], "attrs": {}},
                {"op_type": "Softmax", "domain": "", "inputs": ["z"], "outputs": ["probs"], "attrs": {}},
            ],
        },
    }
    return json.dumps(model)


def load(text):
    model = json.loads(text)
    opsets = {o["domain"]: o["version"] for o in model["opset_import"]}
    g = model["graph"]
    defined = {i["name"] for i in g["inputs"]} | set(g["initializers"])
    plan = []
    for node in g["nodes"]:
        if node["domain"] not in opsets:
            raise ValueError(f"domain '{node['domain']}' not imported")
        _, fn = resolve(node["domain"], node["op_type"], opsets[node["domain"]])
        for name in node["inputs"]:
            if name not in defined:
                raise ValueError(f"input {name} used before it is defined (not topological)")
        for name in node["outputs"]:
            if name in defined:
                raise ValueError(f"{name} assigned twice (violates single assignment)")
            defined.add(name)
        plan.append((fn, node))
    consts = {n: np.array(t["data"], dtype=np.float64).reshape(t["dims"])
              for n, t in g["initializers"].items()}
    return model, plan, consts


def run(loaded, x, dtype=np.float64):
    model, plan, consts = loaded
    spec = model["graph"]["inputs"][0]
    if x.ndim != len(spec["shape"]):
        raise ValueError("rank mismatch")
    for want, got in zip(spec["shape"], x.shape):
        if isinstance(want, int) and want != got:
            raise ValueError(f"shape mismatch: declared {spec['shape']}, got {list(x.shape)}")
    env = {k: v.astype(dtype) for k, v in consts.items()}
    env["x"] = x.astype(dtype)
    for fn, node in plan:
        env[node["outputs"][0]] = fn(*[env[n] for n in node["inputs"]], **node["attrs"])
    return env[model["graph"]["outputs"][0]["name"]]


def fuse_gemm_relu(text):
    """Graph optimization: replace Gemm followed by Relu with one fused node."""
    model = json.loads(text)
    nodes = model["graph"]["nodes"]
    out, i = [], 0
    while i < len(nodes):
        n = nodes[i]
        if (i + 1 < len(nodes) and n["op_type"] == "Gemm" and nodes[i + 1]["op_type"] == "Relu"
                and nodes[i + 1]["inputs"] == n["outputs"]):
            out.append({"op_type": "GemmRelu", "domain": "toy.fused", "inputs": n["inputs"],
                        "outputs": nodes[i + 1]["outputs"], "attrs": n["attrs"]})
            i += 2
        else:
            out.append(n)
            i += 1
    model["graph"]["nodes"] = out
    model["opset_import"].append({"domain": "toy.fused", "version": 1})
    return json.dumps(model)


def framework_forward(params, x):
    w1, b1, w2, b2 = params
    return softmax_v13(np.maximum(x @ w1 + b1, 0) @ w2 + b2)


rng = np.random.default_rng(0)
params = [rng.normal(0, 0.5, (4, 16)), rng.normal(0, 0.1, 16), rng.normal(0, 0.5, (16, 3)), rng.normal(0, 0.1, 3)]
x = rng.normal(0, 1, (5, 4))

# 1. Export, reload, run: identical results.
text = export(params)
loaded = load(text)
ref = framework_forward(params, x)
out = run(loaded, x)
print(f"exported model: {len(text)} bytes of JSON, {len(loaded[1])} nodes, "
      f"{sum(c.size for c in loaded[2].values())} weights, opset {loaded[0]['opset_import'][0]['version']}")
print(f"framework vs interpreter (float64): bitwise equal {np.array_equal(ref, out)}, max diff {np.abs(ref - out).max():.1e}")

# 2. A dimension variable "N" lets one file serve any batch size; a fixed dimension does not.
print("batch 1 and 7 outputs:", run(loaded, x[:1]).shape, run(loaded, rng.normal(0, 1, (7, 4))).shape)
try:
    run(load(export(params, batch=5)), x[:3])
except ValueError as e:
    print("static batch 5, input of 3 rows -> rejected:", e)

# 3. Opset checks: an operator newer than the imported opset, and an unknown operator.
for act, opset in (("Gelu", 17), ("Gelu", 20), ("FancyAct", 20)):
    try:
        load(export(params, opset=opset, act=act))
        print(f"{act} with opset {opset}: accepted")
    except ValueError as e:
        print(f"{act} with opset {opset}: rejected ({e})")

# 4. Same operator name, different semantics across opsets (Softmax-1/11 vs Softmax-13).
t = rng.normal(0, 1, (2, 3, 4))
old = resolve("", "Softmax", 11)[1](t)
new = resolve("", "Softmax", 13)[1](t)
print(f"Softmax on a 2x3x4 tensor: opset 11 row sums over last axis {old.sum(-1)[0].round(3).tolist()}, "
      f"opset 13 {new.sum(-1)[0].round(3).tolist()}, max diff {np.abs(old - new).max():.3f}")

# 5. Graph optimization: fusion keeps the result and removes nodes.
fused = load(fuse_gemm_relu(text))
out_f = run(fused, x)
print(f"after Gemm+Relu fusion: {len(fused[1])} nodes (was {len(loaded[1])}), bitwise equal {np.array_equal(out, out_f)}")

# 6. Numerical differences: a runtime that computes in float32.
out32 = run(loaded, x, dtype=np.float32)
print(f"float32 runtime vs float64: max diff {np.abs(out32 - out).max():.1e}, "
      f"same argmax {np.array_equal(out32.argmax(1), out.argmax(1))}")
v = rng.normal(0, 1, 100000).astype(np.float32)
seq = np.float32(0)
for a in v:
    seq = np.float32(seq + a)
print(f"float32 sum of 100000 numbers: sequential {float(seq):.6f}, pairwise (numpy) {float(v.sum()):.6f}, "
      f"float64 {float(v.astype(np.float64).sum()):.6f}")
