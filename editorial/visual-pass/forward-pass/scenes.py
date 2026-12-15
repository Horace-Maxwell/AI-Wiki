import json, math, sys, types
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

try:
    import numpy as np  # noqa: F401
except ModuleNotFoundError:
    # Minimal pure-Python NumPy shim supporting forward-pass.mdx's exact operations
    class _DType:
        def __init__(self, kind='f'):
            self.kind = kind

    class _Arr:
        def __init__(self, data, kind='f'):
            self._data = data
            self.dtype = _DType(kind)
            self.shape = self._infer_shape(data)
            self.ndim = len(self.shape)

        @staticmethod
        def _infer_shape(d):
            if isinstance(d, list):
                if not d:
                    return (0,)
                sub = _Arr._infer_shape(d[0])
                return (len(d),) + sub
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

        def astype(self, _dt, copy=True):
            return _Arr(self._map(float), 'f')

        def tolist(self):
            return self._map(lambda x: x)

        def __abs__(self):
            return _Arr(self._map(abs), self.dtype.kind)

        def __gt__(self, v):
            return _Arr(self._map(lambda x: x > v), 'b')

        def __matmul__(self, other):
            a, b = self._data, other._data
            m, k, n = len(a), len(a[0]), len(b[0])
            res = [[sum(a[i][t] * b[t][j] for t in range(k)) for j in range(n)] for i in range(m)]
            return _Arr(res, 'f')

        def __add__(self, other):
            if self.ndim == 2 and other.ndim == 1:
                return _Arr([[x + y for x, y in zip(row, other._data)] for row in self._data], 'f')
            raise NotImplementedError

    def _to_list(v):
        if isinstance(v, _Arr):
            return v.tolist()
        if isinstance(v, (list, tuple)):
            return [_to_list(x) for x in v]
        return v

    def _infer_kind(d):
        if isinstance(d, list):
            kinds = {_infer_kind(x) for x in d}
            return 'U' if 'U' in kinds else ('f' if 'f' in kinds else 'i')
        if isinstance(d, bool):
            return 'b'
        if isinstance(d, int):
            return 'i'
        if isinstance(d, float):
            return 'f'
        return 'U'

    np_mod = types.ModuleType('numpy')
    np_mod.float64 = float
    np_mod.asarray = lambda v: v if isinstance(v, _Arr) else _Arr(_to_list(v), _infer_kind(_to_list(v)))
    np_mod.isfinite = lambda a: _Arr(a._map(math.isfinite), 'b')
    np_mod.all = lambda a: all(a._flat())
    np_mod.any = lambda a: any(a._flat())
    np_mod.abs = lambda a: abs(a)
    np_mod.maximum = lambda a, b: _Arr(a._map(lambda x: x if x > b else float(b)), 'f')
    np_mod.concatenate = lambda seq: _Arr([row for arr in seq for row in arr._data], 'f')
    np_mod.array_equal = lambda a, b: a.shape == b.shape and a.tolist() == b.tolist()
    sys.modules['numpy'] = np_mod

ns = article_ns('forward-pass')
forward = ns['forward']
X = ns['x']
W1, B1, W2, B2 = ns['w1'], ns['b1'], ns['w2'], ns['b2']
Y_arr, cache = forward(X, W1, B1, W2, B2)
Z = cache['preactivation'].tolist()
H = cache['hidden'].tolist()
O = Y_arr.tolist()
single_outs = [forward([row], W1, B1, W2, B2)[0] for row in X]
single_shape = single_outs[0].shape
SPLIT = [row for arr in single_outs for row in arr.tolist()]
assert O == SPLIT
perm_idx = [2, 0, 1]
PERM = forward([X[i] for i in perm_idx], W1, B1, W2, B2)[0].tolist()
assert PERM == [O[i] for i in perm_idx]
perm_compact = '[' + ','.join(str(i) for i in perm_idx) + ']'
perm_spaced = '[' + ', '.join(str(i) for i in perm_idx) + ']'

OUT = R / 'public' / 'anim' / 'forward-pass'
dims = {}


def fnum(v):
    s = f'{v:.1f}'.rstrip('0').rstrip('.') if v == int(v) else f'{v:.1f}'
    return s.replace('-', '−')


def fmt_row(row):
    return '[' + ', '.join(fnum(v) for v in row) + ']'


def scene_batch_shapes_and_relu_cache():
    sc = Scene(bi('Batch shapes & ReLU cache: X → Z → H → O',
                  '批量形状与 ReLU 缓存：X → Z → H → O'), h=322)

    # Colour legend at top (O in TEAL, never RED)
    sc.rect('leg-x', 18, 20, 10, 10, fill=GREY, rx=2, o=0)
    sc.text('leg-xt', 32, 29, bi('X (3×2)', '输入 X'), size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.rect('leg-z', 110, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-zt', 124, 29, bi('Z preact', '预激活 Z'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('leg-h', 214, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-ht', 228, 29, bi('H ReLU', '隐藏 H'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-o', 308, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-ot', 322, 29, bi('O (3×2)', '输出 O'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Four stage columns: X (x=12..86), Z (x=102..194), H (x=210..292), O (x=308..390)
    cols = [
        ('X', 12, 74, GREY, 'X (3×2)', X),
        ('Z', 102, 92, PURPLE, 'Z (3×3)', Z),
        ('H', 210, 82, BLUE, 'H (3×3)', H),
        ('O', 308, 82, TEAL, 'O (3×2)', O),
    ]
    row_ys = [78, 118, 158]

    for tag, bx, bw, col, hdr, mat in cols:
        sc.text(f'h-{tag}', bx + bw / 2, 66, hdr, size=13, color=col, weight=700, o=0)
        for i, row in enumerate(mat):
            yy = row_ys[i]
            sc.rect(f'b-{tag}-{i}', bx, yy, bw, 30, fill='#172136', stroke=col, sw=1.3, rx=5, o=0)
            sc.text(f't-{tag}-{i}', bx + bw / 2, yy + 20, fmt_row(row), size=13, color=WHITE, weight=700, o=0)

    # Arrows between stages
    sc.arrow('ar-1', 88, 133, 100, 133, stroke=GREY, width=1.8, o=0)
    sc.arrow('ar-2', 196, 133, 208, 133, stroke=GREY, width=1.8, o=0)
    sc.arrow('ar-3', 294, 133, 306, 133, stroke=GREY, width=1.8, o=0)

    # Bottom info card (split c2 for ReLU in step 3 and c3 for O needs no labels in step 4)
    sc.rect('card', 16, 200, 368, 52, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    b1_str = '(' + ','.join(fnum(v) for v in B1) + ')'
    b2_str = '(' + ','.join(fnum(v) for v in B2) + ')'
    sc.text('c1', 200, 220, bi(f'Biases b₁={b1_str}, b₂={b2_str} broadcast per row',
                               f'偏置 b₁={b1_str} 与 b₂={b2_str} 广播加到每一行'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('c2', 120, 241, bi('ReLU zeros negative Z', 'ReLU 仅把 Z 负项归零'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('c3', 292, 241, bi('O needs no labels', '计算 O 不需要标签'),
            size=13, color=TEAL, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 262, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 262 + 19 + 5,
            bi('Forward caches Z and H; loss & backward come later',
               '前向传播缓存 Z 与 H；损失与反向传播另行执行'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show input batch X (3x2)
    s1 = {
        'leg-x': {'o': 1}, 'leg-xt': {'o': 1},
        'h-X': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'c1': {'o': 1, 'fill': YELLOW},
    }
    for i in range(3):
        s1[f'b-X-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f't-X-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Three 2-feature rows form X of shape (3, 2); each bias vector broadcasts across all three rows.',
                 '三条 2 特征样本组成 (3, 2) 批量 X；每个偏置向量都会广播加到全部三行。'), s1)

    # Step 2: Z = XW1 + b1 (3x3)
    s2 = {'h-X': {'fill': GREY}, 'c1': {'fill': GREY},
          'leg-z': {'o': 1}, 'leg-zt': {'o': 1},
          'ar-1': {'o': 1}, 'h-Z': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s2[f'b-X-{i}'] = {'stroke': GREY}
        s2[f't-X-{i}'] = {'fill': WHITE}
        s2[f'b-Z-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f't-Z-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'First affine map Z = XW₁ + b₁ gives shape (3, 3): {fmt_row(Z[0])}, {fmt_row(Z[1])}, {fmt_row(Z[2])}.',
                 f'第一层仿射 Z = XW₁ + b₁ 得 (3, 3)：{fmt_row(Z[0])}、{fmt_row(Z[1])}、{fmt_row(Z[2])}。'), s2)

    # Step 3: H = ReLU(Z) (3x3)
    s3 = {'h-Z': {'fill': PURPLE}, 'leg-h': {'o': 1}, 'leg-ht': {'o': 1},
          'ar-2': {'o': 1}, 'h-H': {'o': 1, 'fill': YELLOW},
          'c2': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s3[f'b-Z-{i}'] = {'stroke': PURPLE}
        s3[f't-Z-{i}'] = {'fill': WHITE}
        s3[f'b-H-{i}'] = {'o': 1, 'stroke': YELLOW}
        s3[f't-H-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'ReLU clips only the negative entries of Z to 0, caching H: {fmt_row(H[0])}, {fmt_row(H[1])}, {fmt_row(H[2])}.',
                 f'ReLU 仅把 Z 的负项截断为 0，缓存 H：{fmt_row(H[0])}、{fmt_row(H[1])}、{fmt_row(H[2])}。'), s3)

    # Step 4: O = HW2 + b2 (3x2) — reveal c3 'O needs no labels' and O legend here
    s4 = {'h-H': {'fill': BLUE}, 'c2': {'fill': BLUE},
          'leg-o': {'o': 1}, 'leg-ot': {'o': 1},
          'ar-3': {'o': 1}, 'h-O': {'o': 1, 'fill': YELLOW}, 'c3': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s4[f'b-H-{i}'] = {'stroke': BLUE}
        s4[f't-H-{i}'] = {'fill': WHITE}
        s4[f'b-O-{i}'] = {'o': 1, 'stroke': YELLOW}
        s4[f't-O-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Second affine map O = HW₂ + b₂ outputs real vectors {fmt_row(O[0])}, {fmt_row(O[1])}, {fmt_row(O[2])} — no labels needed.',
                 f'第二层仿射 O = HW₂ + b₂ 输出实向量 {fmt_row(O[0])}、{fmt_row(O[1])}、{fmt_row(O[2])}，无需标签。'), s4)

    # Step 5: Takeaway (aligned EN & ZH)
    s5 = {'h-O': {'fill': TEAL}, 'c3': {'fill': TEAL}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in range(3):
        s5[f'b-O-{i}'] = {'stroke': TEAL}
        s5[f't-O-{i}'] = {'fill': WHITE}
    sc.change(bi('Changing the loss afterward does not change these fixed-parameter predictions; check the cached Z and H first.',
                 '参数固定时更换损失函数不会改变这些预测；调试时应先核对缓存的 Z 与 H。'), s5)

    return sc


def scene_row_wise_batch_invariance():
    sc = Scene(bi('Full batch vs single-row forward evaluation',
                  '整批前向与逐行独立前向结果对照'), h=318)

    # Legend at top
    sc.rect('leg-b', 72, 22, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-bt', 86, 31, bi('full batch', '整批计算'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-s', 200, 22, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-st', 214, 31, bi('single-row concat', '逐行拼接'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=56, w=170, h=124,
              xlim=(-0.6, 2.6), ylim=(-4.0, 14.0),
              xticks=[], yticks=[0, 6, 12],
              xlabel='', ylabel=bi('output O[:, 0]', '输出第 1 列'), shown=False)
    sc.line('zline', ax.X(-0.6), ax.Y(0), ax.X(2.6), ax.Y(0), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.text('xl-t', 133, ax.Y(-4.0) + 34, bi('batch row', '样本行'), size=13, color=GREY, o=0)

    for i in range(3):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(-4.0), cx, ax.Y(-4.0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(-4.0) + 16, bi(f'row {i}', f'行 {i}'), size=13, color=GREY, o=0)
        yb = ax.Y(O[i][0])
        ys = ax.Y(SPLIT[i][0])
        y0 = ax.Y(0)
        sc.rect(f'bb-{i}', cx - 14, yb, 12, y0 - yb, fill=BLUE, fill_opacity=0.82, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.rect(f'bs-{i}', cx + 2, ys, 12, y0 - ys, fill=TEAL, fill_opacity=0.82, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.text(f'vl-{i}', cx, yb - 6, fnum(O[i][0]), size=13, color=WHITE, weight=700, o=0)

    # Right summary card (includes permutation check row)
    sc.rect('card', 226, 44, 166, 174, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 309, 62, bi('Row-wise check', '逐行一致性核对'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 309, 86, bi(f'row 0: {fmt_row(O[0])}', f'行 0: {fmt_row(O[0])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 309, 108, bi(f'row 1: {fmt_row(O[1])}', f'行 1: {fmt_row(O[1])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 309, 130, bi(f'row 2: {fmt_row(O[2])}', f'行 2: {fmt_row(O[2])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 309, 154, bi(f'1-row {single_shape}, exact', f'单行 {single_shape} 完全相等'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4b', 309, 176, bi(f'Perm {perm_compact}: exact', f'行置换 {perm_compact}: 一致'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 309, 200, bi('BN/dropout can break', 'BN/dropout 可破坏'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Row independence holds here, not for every layer',
               '此处满足逐行独立，但并非所有层都如此'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Full batch outputs
    s1 = ax.show(1)
    s1.update({
        'leg-b': {'o': 1}, 'leg-bt': {'o': 1},
        'zline': {'o': 1}, 'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bb-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'vl-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Evaluating the whole 3×2 batch at once yields rows {fmt_row(O[0])}, {fmt_row(O[1])}, and {fmt_row(O[2])}.',
                 f'整批计算 3×2 输入，得到三行输出 {fmt_row(O[0])}、{fmt_row(O[1])} 与 {fmt_row(O[2])}。'), s1)

    # Step 2: Single-row evaluations + row permutation [2,0,1] match exactly
    s2 = {'r1': {'fill': BLUE}, 'r2': {'fill': BLUE}, 'r3': {'fill': BLUE},
          'leg-s': {'o': 1}, 'leg-st': {'o': 1},
          'r4': {'o': 1, 'fill': YELLOW}, 'r4b': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s2[f'bb-{i}'] = {'stroke': BLUE}
        s2[f'vl-{i}'] = {'fill': WHITE}
        s2[f'bs-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Running forward([row]) keeps shape {single_shape} and concatenates identically; permuting rows {perm_spaced} gives the same permuted output.',
                 f'逐行调用 forward([row]) 保留 {single_shape} 且拼接结果完全相等；按 {perm_spaced} 置换输入行也得到同样置换的输出。'), s2)

    # Step 3: Caveat: training-mode batch norm or uncontrolled dropout can couple rows
    s3 = {'r4': {'fill': TEAL}, 'r4b': {'fill': TEAL}, 'r5': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s3[f'bs-{i}'] = {'stroke': TEAL}
    sc.change(bi('This invariance relies on deterministic, row-independent layers; training-mode batch normalization or uncontrolled dropout can couple examples.',
                 '该不变性依赖确定且逐行独立的层；训练态批归一化或未受控 dropout 可能耦合样本并打破等式。'), s3)

    # Step 4: Takeaway (exact wording from batch-53.md)
    sc.change(bi('These tests check row equality and permutation; they do not apply blindly to stateful or stochastic layers.',
                 '这些测试核对逐行相等与行置换；但不能原封不动套用于有状态或随机层。'), {
        'r5': {'fill': RED}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('batch-shapes-and-relu-cache', scene_batch_shapes_and_relu_cache),
                 ('row-wise-batch-invariance', scene_row_wise_batch_invariance)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
