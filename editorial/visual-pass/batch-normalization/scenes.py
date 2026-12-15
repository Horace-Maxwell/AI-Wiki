import json, math, sys, types
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

try:
    import numpy as np  # noqa: F401
except ModuleNotFoundError:
    # Minimal pure-Python NumPy shim supporting batch-normalization.mdx's exact operations
    class _Arr:
        def __init__(self, data):
            self._data = data
            self.shape = self._infer_shape(data)
            self.ndim = len(self.shape)

        @staticmethod
        def _infer_shape(d):
            if isinstance(d, list):
                return (len(d),) + (_Arr._infer_shape(d[0]) if d else ())
            return ()

        def _map(self, fn, d=None):
            if d is None:
                d = self._data
            return [self._map(fn, x) for x in d] if isinstance(d, list) else fn(d)

        def _flat(self, d=None):
            if d is None:
                d = self._data
            if isinstance(d, list):
                for x in d:
                    yield from self._flat(x)
            else:
                yield d

        def copy(self):
            return _Arr(self._map(lambda x: x))

        def tolist(self):
            return self._map(lambda x: x)

        def __len__(self):
            return self.shape[0]

        def __getitem__(self, idx):
            if isinstance(idx, tuple) and len(idx) == 2 and idx[0] == slice(None):
                return _Arr([row[idx[1]] for row in self._data])
            v = self._data[idx]
            return _Arr(v) if isinstance(v, list) else v

        def all(self):
            return all(self._flat())

        def mean(self, axis=None):
            if axis == 0 and self.ndim == 2:
                n, c = self.shape
                return _Arr([sum(self._data[i][j] for i in range(n)) / n for j in range(c)])
            vals = list(self._flat())
            return sum(vals) / len(vals)

        def _binop(self, other, fn):
            if isinstance(other, (int, float)):
                return _Arr(self._map(lambda x: fn(x, other)))
            if isinstance(other, _Arr):
                if self.shape == other.shape:
                    def zipop(a, b):
                        return [zipop(x, y) for x, y in zip(a, b)] if isinstance(a, list) else fn(a, b)
                    return _Arr(zipop(self._data, other._data))
                if self.ndim == 2 and other.ndim == 1 and self.shape[1] == other.shape[0]:
                    return _Arr([[fn(x, y) for x, y in zip(row, other._data)] for row in self._data])
                if self.ndim == 1 and other.ndim == 2 and self.shape[0] == other.shape[1]:
                    return _Arr([[fn(x, y) for x, y in zip(self._data, row)] for row in other._data])
            raise NotImplementedError

        def __add__(self, o): return self._binop(o, lambda a, b: a + b)
        def __radd__(self, o): return self._binop(o, lambda a, b: b + a)
        def __sub__(self, o): return self._binop(o, lambda a, b: a - b)
        def __rsub__(self, o): return self._binop(o, lambda a, b: b - a)
        def __mul__(self, o): return self._binop(o, lambda a, b: a * b)
        def __rmul__(self, o): return self._binop(o, lambda a, b: b * a)
        def __truediv__(self, o): return self._binop(o, lambda a, b: a / b)
        def __pow__(self, o): return self._binop(o, lambda a, b: a ** b)
        def __abs__(self): return _Arr(self._map(abs))
        def __gt__(self, o): return _Arr(self._map(lambda x: x > o))
        def __lt__(self, o): return _Arr(self._map(lambda x: x < o))

    def _to_float_list(v):
        if isinstance(v, _Arr):
            return v._map(float)
        if isinstance(v, (list, tuple)):
            return [_to_float_list(x) for x in v]
        return float(v)

    np_mod = types.ModuleType('numpy')
    np_mod.float64 = float
    np_mod.array = lambda v, dtype=float, copy=True: _Arr(_to_float_list(v))
    np_mod.isfinite = lambda a: _Arr(a._map(math.isfinite)) if isinstance(a, _Arr) else math.isfinite(a)
    np_mod.any = lambda a: any(a._flat())
    np_mod.abs = lambda a: abs(a)
    np_mod.sqrt = lambda a: _Arr(a._map(math.sqrt)) if isinstance(a, _Arr) else math.sqrt(a)
    np_mod.round = lambda a, n=0: _Arr(a._map(lambda x: round(x, n))) if isinstance(a, _Arr) else round(a, n)
    np_mod.zeros = lambda n: _Arr([0.0] * n) if isinstance(n, int) else _Arr([[0.0] * n[1] for _ in range(n[0])])
    np_mod.ones = lambda n: _Arr([1.0] * n) if isinstance(n, int) else _Arr([[1.0] * n[1] for _ in range(n[0])])
    np_mod.eye = lambda n: _Arr([[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)])
    np_mod.outer = lambda a, b: _Arr([[x * y for y in b._data] for x in a._data])
    np_mod.stack = lambda seq: _Arr([a._data for a in seq])
    sys.modules['numpy'] = np_mod

ns = article_ns('batch-normalization')
batchnorm = ns['batchnorm']
training_jacobians = ns['training_jacobians']

X = [[1, 2], [2, 4], [3, 6]]
GAMMA = [2.0, math.sqrt(3.0)]
BETA = [1.0, -1.0]
EPS = 1.0 / 3.0
MOM = 0.5

y_tr_arr, run_mean_arr, run_var_arr = batchnorm(X, GAMMA, BETA, [0, 0], [1, 1], training=True, eps=EPS, momentum=MOM)
y_ev_arr, _, _ = batchnorm(X, GAMMA, BETA, run_mean_arr.tolist(), run_var_arr.tolist(), training=False, eps=EPS, momentum=MOM)
J0 = training_jacobians(X, GAMMA, EPS)[0].tolist()

Y_TR = y_tr_arr.tolist()
Y_EV = y_ev_arr.tolist()
RUN_MEAN = run_mean_arr.tolist()
RUN_VAR = run_var_arr.tolist()

for row in J0:
    assert abs(sum(row)) < 1e-12

ORANGE = '#ffa657'
OUT = R / 'public' / 'anim' / 'batch-normalization'
dims = {}


def sminus(s):
    return str(s).replace('-', '−')


def fmt_j(v):
    if abs(v) < 1e-9:
        return '0'
    if abs(v - 2.0 / 3.0) < 1e-9:
        return '2/3'
    if abs(v + 2.0 / 3.0) < 1e-9:
        return '−2/3'
    if abs(v - 4.0 / 3.0) < 1e-9:
        return '4/3'
    return sminus(f'{v:.2f}')


def scene_cross_example_training_jacobian():
    sc = Scene(bi('First-channel training Jacobian ∂yᵢ/∂xⱼ',
                  '第一通道训练态雅可比 ∂yᵢ/∂xⱼ'), h=328)

    # Consistent colours across both figures:
    # Fig 1: ORANGE = diagonal (i=j), PURPLE = nonzero off-diagonal, TEAL = eval mode
    # Fig 2: BLUE = training (div m), TEAL = eval mode
    sc.rect('leg-d', 16, 12, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-dt', 30, 21, bi('diag (i = j)', '对角项 i = j'), size=13, color=ORANGE, weight=700, anchor='start', o=0)
    sc.rect('leg-o', 140, 12, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-ot', 154, 21, bi('nonzero off-diagonal', '非零非对角'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('leg-e', 16, 30, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-et', 30, 39, bi('eval mode', '评估模式'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    # 3x3 matrix grid on the left (clear row/col labels in0..in2, out0..out2 so not confused with ch 0)
    gx, gy, cw, ch_cell, gap = 50, 74, 48, 40, 6
    for j in range(3):
        sc.text(f'ch-{j}', gx + j * (cw + gap) + cw / 2, gy - 8, bi(f'in {j}', f'入 {j}'), size=13, color=GREY, weight=700, o=0)
    for i in range(3):
        sc.text(f'rh-{i}', gx - 20, gy + i * (ch_cell + gap) + ch_cell / 2 + 5, bi(f'out {i}', f'出 {i}'), size=13, color=GREY, weight=700, o=0)
        for j in range(3):
            v = J0[i][j]
            col = ORANGE if i == j else (PURPLE if abs(v) > 1e-9 else DIM)
            tcol = WHITE if (i == j or abs(v) > 1e-9) else GREY
            bx = gx + j * (cw + gap)
            by = gy + i * (ch_cell + gap)
            sc.rect(f'c-{i}-{j}', bx, by, cw, ch_cell, fill='#172136', stroke=col, sw=1.4, rx=5, o=0)
            sc.text(f't-{i}-{j}', bx + cw / 2, by + ch_cell / 2 + 5, fmt_j(v), size=13, color=tcol, weight=700, o=0)

    # Right summary card (ch 0 column named explicitly to avoid confusion with row 0)
    sc.rect('card', 222, 54, 170, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 72, bi('ch 0=(1,2,3), γ=2, ε=1/3', '通道0=(1,2,3),γ=2,ε=1/3'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 98, bi('diag: 2/3, 4/3, 2/3', '对角: 2/3, 4/3, 2/3'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r2', 307, 124, bi('off-diag: −2/3 ≠ 0', '非对角: −2/3 ≠ 0'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 307, 150, bi('every row sum = 0', '每一行之和均为 0'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 307, 176, bi('eval: rows independent', '评估模式：各行独立'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar (matches step 4 caption)
    sc.rect('bar', 16, 260, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 260 + 19 + 5,
            bi('Training couples rows (row sum 0); eval is indep.',
               '训练态耦合各行（行和为 0）；评估态各行独立'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Diagonal entries (reveal leg-d)
    s1 = {
        'leg-d': {'o': 1}, 'leg-dt': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    }
    for k in range(3):
        s1[f'ch-{k}'] = {'o': 1}
        s1[f'rh-{k}'] = {'o': 1}
        s1[f'c-{k}-{k}'] = {'o': 1, 'stroke': YELLOW}
        s1[f't-{k}-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('For channel 0 with column (1, 2, 3), γ = 2, and ε = 1/3, the diagonal entries ∂y_i/∂x_i are 2/3, 4/3, and 2/3.',
                 '第一通道列向量 (1, 2, 3)、γ = 2、ε = 1/3 时，对角导数 ∂y_i/∂x_i 为 2/3、4/3、2/3。'), s1)

    # Step 2: Off-diagonal nonzero entries (reveal leg-o)
    s2 = {'r1': {'fill': ORANGE}, 'leg-o': {'o': 1}, 'leg-ot': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW}}
    for k in range(3):
        s2[f'c-{k}-{k}'] = {'stroke': ORANGE}
        s2[f't-{k}-{k}'] = {'fill': WHITE}
    for i, j in [(0, 1), (1, 0), (1, 2), (2, 1)]:
        s2[f'c-{i}-{j}'] = {'o': 1, 'stroke': YELLOW}
        s2[f't-{i}-{j}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Nonzero off-diagonal entries are −2/3 because changing another row alters the shared batch mean and variance.',
                 '非零非对角项为 −2/3，因为改变另一条样本会改变共享的批均值与批方差。'), s2)

    # Step 3: Entries (0,2) and (2,0) are 0 and row sums = 0
    s3 = {'r2': {'fill': PURPLE}, 'r3': {'o': 1, 'fill': YELLOW}}
    for i, j in [(0, 1), (1, 0), (1, 2), (2, 1)]:
        s3[f'c-{i}-{j}'] = {'stroke': PURPLE}
        s3[f't-{i}-{j}'] = {'fill': WHITE}
    for i, j in [(0, 2), (2, 0)]:
        s3[f'c-{i}-{j}'] = {'o': 1, 'stroke': YELLOW}
        s3[f't-{i}-{j}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Entries (0,2) and (2,0) are 0 and every row sums to 0: adding a constant to all three inputs leaves training normalization unchanged.',
                 '项 (0,2) 与 (2,0) 为 0，且每一行之和均为 0：给三条输入加上同一常数不会改变训练归一化输出。'), s3)

    # Step 4: Evaluation mode contrast + takeaway (matches bar text, no ε clause)
    sc.change(bi('Training couples batch rows with row sum 0, whereas evaluation mode uses stored statistics so each row is independent.',
                 '训练态耦合各样本且每行之和为 0；评估态改用已存统计量，各行彼此独立。'), {
        'c-0-2': {'stroke': DIM}, 't-0-2': {'fill': GREY},
        'c-2-0': {'stroke': DIM}, 't-2-0': {'fill': GREY},
        'r3': {'fill': WHITE},
        'leg-e': {'o': 1}, 'leg-et': {'o': 1}, 'r4': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_train_vs_eval_and_running_var():
    sc = Scene(bi('Training vs evaluation on same 3 rows',
                  '同样三行在训练与评估模式下的输出对比'), h=318)

    # Legend at top (same colour meanings: BLUE = training, TEAL = evaluation; revealed per step)
    sc.rect('leg-tr', 34, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-trt', 48, 29, bi('training (div m)', '训练态（分母 m）'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-ev', 206, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-evt', 220, 29, bi('eval (running)', '评估态（运行态）'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(-0.6, 2.6), ylim=(-2.0, 5.6),
              xticks=[], yticks=[-1, 2, 5],
              xlabel='', ylabel=bi('ch 0 output', '第 1 列输出'), shown=False)
    sc.line('zline', ax.X(-0.6), ax.Y(0), ax.X(2.6), ax.Y(0), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.text('xl-t', 130, ax.Y(-2.0) + 34, bi('input row', '样本行'), size=13, color=GREY, o=0)

    y0 = ax.Y(0)
    for i in range(3):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(-2.0), cx, ax.Y(-2.0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(-2.0) + 16, bi(f'row {i}', f'行 {i}'), size=13, color=GREY, o=0)
        v_tr = Y_TR[i][0]
        v_ev = Y_EV[i][0]
        y_tr = ax.Y(v_tr)
        y_ev = ax.Y(v_ev)
        sc.rect(f'bt-{i}', cx - 15, min(y_tr, y0), 13, abs(y0 - y_tr),
                fill=BLUE, fill_opacity=0.82, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.rect(f'be-{i}', cx + 2, min(y_ev, y0), 13, abs(y0 - y_ev),
                fill=TEAL, fill_opacity=0.82, stroke=TEAL, sw=1.2, rx=2, o=0)
        lt_y = y_tr - 6 if v_tr >= 0 else y_tr + 14
        sc.text(f'lt-{i}', cx - 8, lt_y, sminus(f'{v_tr:.0f}'), size=13, color=BLUE, weight=700, o=0)
        ev_lbl = f'{v_ev:.0f}' if abs(v_ev - round(v_ev)) < 1e-6 else f'≈{v_ev:.1f}'
        sc.text(f'le-{i}', cx + 10, y_ev - 6, ev_lbl, size=13, color=TEAL, weight=700, o=0)

    # Right summary card (×m/(m−1) = 3/2 instead of "unbiased ×3/2")
    sc.rect('card', 222, 48, 170, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, bi('ε = 1/3, a = 0.5, m = 3', 'ε = 1/3, a = 0.5, m = 3 '), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 90, bi('fwd var: (2/3, 8/3)', '前向方差: (2/3, 8/3)'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 114, bi('×m/(m−1)=3/2: (1, 4)', '×m/(m−1)=3/2: (1, 4)'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 307, 138, bi(f'run μ: ({RUN_MEAN[0]:.0f}, {RUN_MEAN[1]:.0f})', f'运行均值: ({RUN_MEAN[0]:.0f}, {RUN_MEAN[1]:.0f})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 307, 164, bi(f'run v: ({RUN_VAR[0]:.0f}, {RUN_VAR[1]:.1f})', f'运行方差: ({RUN_VAR[0]:.0f}, {RUN_VAR[1]:.1f})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 307, 188, bi('row 0: (−1,−3) vs (1,−1)', '首行: (−1,−3) 对 (1,−1)'), size=13, color=WHITE, weight=700, o=0)

    # Bottom takeaway bar (matches step 4 caption)
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Forward uses divisor m; running var uses m/(m−1)',
               '前向方差除以 m；运行方差更新乘以 m/(m−1)'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Training outputs with divisor m = 3 (reveal leg-tr)
    s1 = ax.show(1)
    s1.update({
        'leg-tr': {'o': 1}, 'leg-trt': {'o': 1},
        'zline': {'o': 1}, 'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bt-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'lt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('In training mode, batch variances (2/3, 8/3) use divisor m = 3, producing column-0 outputs −1, 1, and 3.',
                 '训练模式下，批方差 (2/3, 8/3) 使用分母 m = 3，第一列输出为 −1、1 与 3。'), s1)

    # Step 2: Running stats update with m/(m-1) = 3/2 correction
    s2 = {'r1': {'fill': BLUE}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s2[f'bt-{i}'] = {'stroke': BLUE}
        s2[f'lt-{i}'] = {'fill': BLUE}
    sc.change(bi(f'Updating stored state with a = 0.5 multiplies batch variance by m/(m−1) = 3/2 to (1, 4), giving running mean ({RUN_MEAN[0]:.0f}, {RUN_MEAN[1]:.0f}) and variance ({RUN_VAR[0]:.0f}, {RUN_VAR[1]:.1f}).',
                 f'以 a = 0.5 更新状态时把批方差乘以 m/(m−1) = 3/2 得 (1, 4)，更新后运行均值为 ({RUN_MEAN[0]:.0f}, {RUN_MEAN[1]:.0f})、方差为 ({RUN_VAR[0]:.0f}, {RUN_VAR[1]:.1f})。'), s2)

    # Step 3: Evaluation outputs on the same 3 rows (reveal leg-ev)
    s3 = {'r2': {'fill': WHITE}, 'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
          'leg-ev': {'o': 1}, 'leg-evt': {'o': 1}, 'r5': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s3[f'be-{i}'] = {'o': 1, 'stroke': YELLOW}
        s3[f'le-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Evaluating the same rows with stored state yields column-0 outputs {Y_EV[0][0]:.0f}, ≈ {Y_EV[1][0]:.2f}, ≈ {Y_EV[2][0]:.2f}; row 0 shifts from (−1, −3) to (1, −1).',
                 f'用已存状态评估同样三行，第一列变为 {Y_EV[0][0]:.0f}、约 {Y_EV[1][0]:.2f}、约 {Y_EV[2][0]:.2f}；首行从 (−1, −3) 变为 (1, −1)。'), s3)

    # Step 4: Takeaway (matches bar text)
    s4 = {'r5': {'fill': WHITE}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in range(3):
        s4[f'be-{i}'] = {'stroke': TEAL}
        s4[f'le-{i}'] = {'fill': TEAL}
    sc.change(bi('Training forward uses divisor m while running variance updates with m/(m−1), so training and evaluation outputs differ on the same rows.',
                 '训练前向用分母 m，运行方差更新乘以 m/(m−1)，因此同样三行在训练与评估模式下输出不同。'), s4)

    return sc


for name, fn in [('cross-example-training-jacobian', scene_cross_example_training_jacobian),
                 ('train-vs-eval-and-running-var', scene_train_vs_eval_and_running_var)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
