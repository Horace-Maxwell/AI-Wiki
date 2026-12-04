import numpy as np

# A toy model compiler, written for teaching. Nothing runs on a GPU.
# It traces a Python function into a graph, folds constants, simplifies,
# removes dead code, generates one fused loop, and counts memory traffic.


class Graph:
    def __init__(self):
        self.nodes = []  # [op, args, value]; value is the example result

    def add(self, op, args, value):
        self.nodes.append([op, tuple(args), np.asarray(value, dtype=float)])
        return Tensor(self, len(self.nodes) - 1)


class Tensor:
    def __init__(self, g, i):
        self.g, self.i = g, i

    @property
    def val(self):
        return self.g.nodes[self.i][2]

    def lift(self, other):
        if isinstance(other, Tensor):
            return other
        return self.g.add("const", (), other)

    def binary(self, op, other, fn, swap=False):
        o = self.lift(other)
        a, b = (o, self) if swap else (self, o)
        return self.g.add(op, (a.i, b.i), fn(a.val, b.val))

    def __add__(self, o): return self.binary("add", o, np.add)
    def __radd__(self, o): return self.binary("add", o, np.add, True)
    def __sub__(self, o): return self.binary("sub", o, np.subtract)
    def __rsub__(self, o): return self.binary("sub", o, np.subtract, True)
    def __mul__(self, o): return self.binary("mul", o, np.multiply)
    def __rmul__(self, o): return self.binary("mul", o, np.multiply, True)
    def __truediv__(self, o): return self.binary("div", o, np.divide)

    def sum(self):
        return self.g.add("sum", (self.i,), self.val.sum())


def sqrt(t): return t.g.add("sqrt", (t.i,), np.sqrt(t.val))
def exp(t): return t.g.add("exp", (t.i,), np.exp(t.val))
def relu(t): return t.g.add("relu", (t.i,), np.maximum(t.val, 0.0))


FN = {"add": np.add, "sub": np.subtract, "mul": np.multiply, "div": np.divide,
      "sqrt": np.sqrt, "exp": np.exp, "relu": lambda a: np.maximum(a, 0.0),
      "sum": np.sum}


def trace(fn, x, params):
    g = Graph()
    xt = g.add("input", (), x)
    pt = {k: g.add("const", (), v) for k, v in params.items()}  # frozen weights
    out = fn(xt, pt)
    return g, out.i


def count_ops(g, live):
    return sum(1 for i in live if g.nodes[i][0] not in ("input", "const"))


def traffic(g, live):
    # elements read and written if every op is its own kernel
    total = 0
    for i in live:
        op, args, val = g.nodes[i]
        if op not in ("input", "const"):
            total += sum(g.nodes[a][2].size for a in args) + val.size
    return total


def reachable(g, out):
    order, seen = [], set()

    def visit(i):
        if i not in seen:
            seen.add(i)
            for a in g.nodes[i][1]:
                visit(a)
            order.append(i)  # inputs before the ops that use them

    visit(out)
    return order


def fold_constants(g):
    folded = 0
    for node in g.nodes:
        op, args = node[0], node[1]
        if op not in ("input", "const") and all(g.nodes[a][0] == "const" for a in args):
            node[0], node[1] = "const", ()  # node[2] already holds the value
            folded += 1
    return folded


def to_affine(g, out):
    # Rewrite add/sub/mul/div chains on one input into s * x + b.
    form = {}
    for i, (op, args, val) in enumerate(g.nodes):
        if op == "input":
            form[i] = (i, 1.0, 0.0)
        elif op in ("add", "sub", "mul", "div") and len(args) == 2:
            fa, fb = form.get(args[0]), form.get(args[1])
            ca = g.nodes[args[0]][2] if g.nodes[args[0]][0] == "const" else None
            cb = g.nodes[args[1]][2] if g.nodes[args[1]][0] == "const" else None
            if fa and fb and fa[0] == fb[0] and op in ("add", "sub"):
                sign = 1.0 if op == "add" else -1.0
                form[i] = (fa[0], fa[1] + sign * fb[1], fa[2] + sign * fb[2])
            elif fa and cb is not None:
                s, b = fa[1], fa[2]
                form[i] = {"add": (fa[0], s, b + cb), "sub": (fa[0], s, b - cb),
                           "mul": (fa[0], s * cb, b * cb),
                           "div": (fa[0], s / cb, b / cb)}[op]
            elif fb and ca is not None and op in ("add", "mul"):
                s, b = fb[1], fb[2]
                form[i] = (fb[0], s, b + ca) if op == "add" else (fb[0], s * ca, b * ca)
    root = g.nodes[out][1][0]  # the relu's argument
    src, s, b = form[root]
    sc = g.add("const", (), s)
    bc = g.add("const", (), b)
    fma = g.add("fma", (src, sc.i, bc.i), g.nodes[src][2] * s + b)
    g.nodes[out][1] = (fma.i,)
    return s, b


KERNEL = '''def kernel(x, s, b, out):
    rows, cols = x.shape
    for i in range(rows):
        for j in range(cols):
            v = x[i, j] * s[j] + b[j]
            out[i, j] = v if v > 0.0 else 0.0
'''


def block(x, p):
    h = (x - p["mean"]) / sqrt(p["var"] + 1e-5) * p["gamma"] + p["beta"]
    debug = exp(h)  # computed but never used
    return relu(h * 0.5 + x * 0.5)


def eager(x, p):
    h = (x - p["mean"]) / np.sqrt(p["var"] + 1e-5) * p["gamma"] + p["beta"]
    return np.maximum(h * 0.5 + x * 0.5, 0.0)


rng = np.random.default_rng(0)
N, C = 64, 16
params = {"mean": rng.normal(size=C), "var": rng.uniform(0.5, 2.0, C),
          "gamma": rng.normal(size=C), "beta": rng.normal(size=C)}
x_example = rng.normal(size=(N, C))

g, out = trace(block, x_example, params)
live = list(range(len(g.nodes)))
t0 = traffic(g, live)
print(f"1) Traced graph: {len(g.nodes)} nodes, {count_ops(g, live)} ops "
      f"(one kernel each), traffic {t0} elements")
print("   ops:", " ".join(n[0] for n in g.nodes if n[0] not in ("input", "const")))
n_fold = fold_constants(g)
print(f"   constant folding: {n_fold} ops evaluated at compile time "
      f"-> {count_ops(g, range(len(g.nodes)))} ops left")
s, b = to_affine(g, out)
live = reachable(g, out)
print(f"   simplify + dead-code elimination: {count_ops(g, live)} ops left: "
      + " ".join(g.nodes[i][0] for i in live if g.nodes[i][0] not in ("input", "const")))
print(f"   traffic as separate kernels {traffic(g, live)} elements")
fused = N * C + 2 * C + N * C
print(f"   fused into 1 kernel: reads x once, s and b once, writes y once: {fused} elements")
print(f"   traffic ratio, traced graph / fused kernel: {t0 / fused:.1f}x")
print("   generated kernel:")
print("     " + KERNEL.rstrip().replace("\n", "\n     "))
scope = {}
exec(compile(KERNEL, "<generated>", "exec"), scope)
x_new = rng.normal(size=(N, C))
y = np.empty_like(x_new)
scope["kernel"](x_new, s, b, y)
print(f"   new input: max |compiled - eager| = {np.abs(y - eager(x_new, params)).max():.1e}")

print("\n2) Tracing records one path through Python control flow")


def gated(x):
    if float(x.sum().val) > 0:  # the tracer reads a concrete value here
        return x * 2.0
    return x - 1.0


def replay(g, out, x):
    vals = {}
    for i, (op, args, val) in enumerate(g.nodes[: out + 1]):
        if op == "input":
            vals[i] = x
        elif op == "const":
            vals[i] = val
        else:
            vals[i] = FN[op](*[vals[a] for a in args])
    return vals


xa = np.array([1.0, 2.0, 3.0])
xb = np.array([-1.0, -2.0, -3.0])
g2 = Graph()
xt = g2.add("input", (), xa)
o2 = gated(xt)
sum_node = 1  # the guard: sign of x.sum() must match the traced example
expected_positive = True
y_replay = replay(g2, o2.i, xb)[o2.i]
y_true = xb * 2.0 if xb.sum() > 0 else xb - 1.0
print(f"   traced on {xa.tolist()}: graph = {' '.join(n[0] for n in g2.nodes)}")
print(f"   replay on {xb.tolist()}: {y_replay.tolist()}, correct {y_true.tolist()}")
guard_ok = (replay(g2, sum_node, xb)[sum_node] > 0) == expected_positive
print(f"   guard 'x.sum() > 0' holds for new input: {guard_ok} -> retrace instead of replay")

print("\n3) Recompilation when the batch size changes (300 calls)")
sizes = rng.integers(1, 65, size=300)
static = len(set(sizes.tolist()))
buckets = [1 << int(np.ceil(np.log2(n))) for n in sizes]
waste = 1 - sizes.sum() / sum(buckets)
symbolic = len({"1" if n == 1 else "n>=2" for n in sizes.tolist()})
print(f"   distinct batch sizes seen: {static}")
print(f"   specialise on exact shape:      {static} compilations")
print(f"   pad to power of two:            {len(set(buckets))} compilations, "
      f"{100 * waste:.1f}% of computed rows are padding")
print(f"   symbolic batch (1 kept apart):  {symbolic} compilations")
