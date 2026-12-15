import json, math, sys, types
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

try:
    import numpy as np  # noqa: F401
except ModuleNotFoundError:
    # Minimal pure-Python NumPy shim supporting layer-normalization.mdx's exact operations
    class _Arr:
        def __init__(self, data):
            self._data = data
            self.shape = self._infer_shape(data)
            self.ndim = len(self.shape)
            self.size = 1
            for d in self.shape:
                self.size *= d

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

        def tolist(self):
            return self._map(lambda x: x)

        def all(self):
            return all(self._flat())

        def mean(self, axis=None, keepdims=False):
            if axis is None:
                vals = list(self._flat())
                return sum(vals) / len(vals)
            axes = (axis,) if isinstance(axis, int) else tuple(axis)
            def reduce_rec(d, dim):
                if dim == self.ndim:
                    return d
                if dim in axes:
                    def leaves(sub, cur):
                        if cur == self.ndim:
                            yield sub
                        elif cur in axes:
                            for ch in sub:
                                yield from leaves(ch, cur + 1)
                        else:
                            raise NotImplementedError
                    vals = list(leaves(d, dim))
                    m = sum(vals) / len(vals)
                    if keepdims:
                        res = m
                        for _ in range(self.ndim - dim):
                            res = [res]
                        return res
                    return m
                return [reduce_rec(ch, dim + 1) for ch in d]
            return _Arr(reduce_rec(self._data, 0))

        def _bcast(self, other, fn):
            if isinstance(other, (int, float)):
                return _Arr(self._map(lambda x: fn(x, other)))
            if isinstance(other, _Arr):
                nd = max(self.ndim, other.ndim)
                sa = (1,) * (nd - self.ndim) + self.shape
                sb = (1,) * (nd - other.ndim) + other.shape
                da, db = self._data, other._data
                for _ in range(nd - self.ndim):
                    da = [da]
                for _ in range(nd - other.ndim):
                    db = [db]
                def rec(a, b, dim):
                    if dim == nd:
                        return fn(a, b)
                    la, lb = sa[dim], sb[dim]
                    n = max(la, lb)
                    return [rec(a[0 if la == 1 else i], b[0 if lb == 1 else i], dim + 1) for i in range(n)]
                return _Arr(rec(da, db, 0))
            raise NotImplementedError

        def __getitem__(self, idx):
            if isinstance(idx, tuple) and idx[0] is Ellipsis and len(idx) == 2 and isinstance(idx[1], int):
                def take_last(d):
                    return d[idx[1]] if d and not isinstance(d[0], list) else [take_last(x) for x in d]
                return _Arr(take_last(self._data))
            if isinstance(idx, tuple) and len(idx) == 3 and idx[0] == slice(None) and isinstance(idx[1], int) and isinstance(idx[2], int):
                return _Arr([x[idx[1]][idx[2]] for x in self._data])
            v = self._data[idx]
            return _Arr(v) if isinstance(v, list) else v

        def __add__(self, o): return self._bcast(o, lambda a, b: a + b)
        def __radd__(self, o): return self._bcast(o, lambda a, b: b + a)
        def __sub__(self, o): return self._bcast(o, lambda a, b: a - b)
        def __rsub__(self, o): return self._bcast(o, lambda a, b: b - a)
        def __mul__(self, o): return self._bcast(o, lambda a, b: a * b)
        def __rmul__(self, o): return self._bcast(o, lambda a, b: b * a)
        def __truediv__(self, o): return self._bcast(o, lambda a, b: a / b)
        def __pow__(self, o): return self._bcast(o, lambda a, b: a ** b)
        def __abs__(self): return _Arr(self._map(abs))
        def __gt__(self, o): return _Arr(self._map(lambda x: x > o))

    def _to_float_list(v):
        if isinstance(v, _Arr):
            return v._map(float)
        if isinstance(v, (list, tuple)):
            return [_to_float_list(x) for x in v]
        return float(v)

    def _fill(shape, val):
        if not shape:
            return val
        return [_fill(shape[1:], val) for _ in range(shape[0])]

    np_mod = types.ModuleType('numpy')
    np_mod.float64 = float
    np_mod.array = lambda v, dtype=float, copy=True: _Arr(_to_float_list(v))
    np_mod.isfinite = lambda a: _Arr(a._map(math.isfinite)) if isinstance(a, _Arr) else math.isfinite(a)
    np_mod.any = lambda a: any(a._flat())
    np_mod.abs = lambda a: abs(a)
    np_mod.sqrt = lambda a: _Arr(a._map(math.sqrt)) if isinstance(a, _Arr) else math.sqrt(a)
    np_mod.round = lambda a, n=0: _Arr(a._map(lambda x: round(x, n))) if isinstance(a, _Arr) else round(a, n)
    np_mod.ones = lambda sh: _Arr(_fill(sh if isinstance(sh, tuple) else (sh,), 1.0))
    np_mod.zeros = lambda sh: _Arr(_fill(sh if isinstance(sh, tuple) else (sh,), 0.0))
    sys.modules['numpy'] = np_mod

ns = article_ns('layer-normalization')
layernorm = ns['layernorm']

X = [[[1, 2, 3], [11, 12, 13]], [[2, 4, 6], [4, 8, 12]]]
EPS = 1.0 / 3.0

z_feat_arr, m_feat_arr, v_feat_arr = layernorm(X, (3,), [1, 1, 1], [0, 0, 0], eps=EPS)
z_wide_arr, m_wide_arr, v_wide_arr = layernorm(X, (2, 3), [[1, 1, 1], [1, 1, 1]], [[0, 0, 0], [0, 0, 0]], eps=EPS)

z_feat_ex0 = z_feat_arr.tolist()[0][0] + z_feat_arr.tolist()[0][1]
z_wide_ex0 = z_wide_arr.tolist()[0][0] + z_wide_arr.tolist()[0][1]

m_feat_0 = [m_feat_arr.tolist()[0][0][0], m_feat_arr.tolist()[0][1][0]]
m_wide_0 = m_wide_arr.tolist()[0][0][0]
v_wide_0 = v_wide_arr.tolist()[0][0][0]

# Exact normalized empirical variance v / (v + eps) for x=(1,2,3) at eps=1/3
v_base_f = F(2, 3)
eps_f = F(1, 3)
emp_var_f = v_base_f / (v_base_f + eps_f)  # 2/3

# Figure 2: offset, scaling, and singleton collapse
z_base = layernorm([[1, 2, 3]], (3,), [1, 1, 1], [0, 0, 0], eps=EPS)[0].tolist()[0]
z_shift = layernorm([[11, 12, 13]], (3,), [1, 1, 1], [0, 0, 0], eps=EPS)[0].tolist()[0]
z_scale = layernorm([[2, 4, 6]], (3,), [1, 1, 1], [0, 0, 0], eps=EPS)[0].tolist()[0]
z_single = layernorm([[7]], (1,), [1], [0], eps=EPS)[0].tolist()[0]
y_single = layernorm([[7]], (1,), [3], [2], eps=EPS)[0].tolist()[0]

assert all(abs(a - b) < 1e-12 for a, b in zip(z_base, z_shift))
assert abs(z_single[0]) < 1e-12 and abs(y_single[0] - 2.0) < 1e-12

ORANGE = '#ffa657'
CYAN = '#39c5cf'
OUT = R / 'public' / 'anim' / 'layer-normalization'
dims = {}


def scene_feature_only_vs_time_feature_slice():
    sc = Scene(bi('Normalized z: feature (3,) vs joint (2, 3)',
                  '归一化值 z：仅特征 (3,) 对联合 (2, 3)'), h=318)

    # Distinct colours across both figures:
    # Fig 1: BLUE = feature (3,), TEAL = time-feature (2, 3)
    # Fig 2: ORANGE = x & x+10, CYAN = 2x (ε > 0), PURPLE = 1-feat [[7]]
    sc.rect('leg-f', 24, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-ft', 38, 29, bi('feature (3,)', '仅特征 (3,)'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-tf', 186, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-tft', 200, 29, bi('time-feat (2, 3)', '时间特征 (2, 3)'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(-0.6, 5.6), ylim=(-1.55, 1.55),
              xticks=[], yticks=[-1, 0, 1],
              xlabel='', ylabel=bi('zε value', '归一化 zε'), shown=False)
    sc.line('zline', ax.X(-0.6), ax.Y(0), ax.X(5.6), ax.Y(0), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.line('sep', ax.X(2.5), ax.Y(-1.55), ax.X(2.5), ax.Y(1.55), color=DIM, sw=1.0, dash='2 3', o=0)
    sc.text('xl-t0', ax.X(1.0), ax.Y(-1.55) + 18, bi('pos 0', '位置 0'), size=13, color=GREY, o=0)
    sc.text('xl-t1', ax.X(4.0), ax.Y(-1.55) + 18, bi('pos 1', '位置 1'), size=13, color=GREY, o=0)

    y0 = ax.Y(0)
    for i in range(6):
        cx = ax.X(i)
        vf = z_feat_ex0[i]
        vw = z_wide_ex0[i]
        yf = ax.Y(vf)
        yw = ax.Y(vw)
        if abs(y0 - yf) > 0.5:
            sc.rect(f'bf-{i}', cx - 9, min(yf, y0), 8, abs(y0 - yf),
                    fill=BLUE, fill_opacity=0.82, stroke=BLUE, sw=1.1, rx=1, o=0)
        else:
            sc.line(f'bf-{i}', cx - 9, y0, cx - 1, y0, color=BLUE, sw=2.6, o=0)
        sc.rect(f'bw-{i}', cx + 1, min(yw, y0), 8, abs(y0 - yw),
                fill=TEAL, fill_opacity=0.82, stroke=TEAL, sw=1.1, rx=1, o=0)

    # Right summary card (explicitly states ε = 1/3)
    sc.rect('card', 222, 48, 170, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, bi('ex 0, ε=1/3: (1,2,3),(11..)', '样本0 ε=1/3: (1,2,3)..'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 90, bi(f'(3,) μ: {m_feat_0[0]:.0f}, {m_feat_0[1]:.0f}; v=2/3', f'(3,) 均值 {m_feat_0[0]:.0f},{m_feat_0[1]:.0f}; v=2/3'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 114, bi('(3,) affine: 2D = 6', '(3,) 仿射: 2D = 6'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 307, 140, bi(f'(2,3) μ: {m_wide_0:.0f}; v=77/3', f'(2,3) 均值 {m_wide_0:.0f}; v=77/3'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 307, 164, bi('(2,3) affine: 2TD = 12', '(2,3) 仿射: 2TD = 12'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 307, 190, bi('no running state', '无运行平均状态'), size=13, color=WHITE, weight=700, o=0)

    # Bottom takeaway bar (matches step 4 caption: slice, affine count, & time mixing)
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Trailing axes set stats, affine count, & time mixing',
               '末尾轴决定统计切片、仿射数与跨时间混合'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Feature-only (3,) at ε = 1/3 (reveal leg-f)
    s1 = ax.show(1)
    s1.update({
        'leg-f': {'o': 1}, 'leg-ft': {'o': 1},
        'zline': {'o': 1}, 'sep': {'o': 1}, 'xl-t0': {'o': 1}, 'xl-t1': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    for i in range(6):
        s1[f'bf-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'With ε = 1/3, normalizing only axis (3,) gives means {m_feat_0[0]:.0f} and {m_feat_0[1]:.0f} (v = 2/3), mapping both tokens to (−1, 0, 1) with 2D = 6 affine params.',
                 f'取 ε = 1/3 只归约特征轴 (3,) 时，两位置均值为 {m_feat_0[0]:.0f} 与 {m_feat_0[1]:.0f}（方差 2/3），均映成 (−1, 0, 1)，仿射参数 6 个。'), s1)

    # Step 2: Time-feature (2, 3) preserves relative token offset (reveal leg-tf)
    s2 = {'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
          'leg-tf': {'o': 1}, 'leg-tft': {'o': 1},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for i in range(6):
        s2[f'bf-{i}'] = {'stroke': BLUE}
        s2[f'bw-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Normalizing both axes (2, 3) pools mean {m_wide_0:.0f} and variance 77/3 (≈ {v_wide_0:.2f}), keeping pos 0 negative and pos 1 positive with 2TD = 12 params.',
                 f'联合归约 (2, 3) 共用均值 {m_wide_0:.0f} 与方差 77/3（约 {v_wide_0:.2f}），保留位置 0、1 的正负高低，仿射参数增至 12 个。'), s2)

    # Step 3: No running average, batch-local property (restored EN hedge "(if the batch axis is not reduced)")
    s3 = {'r3': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'o': 1, 'fill': YELLOW}}
    for i in range(6):
        s3[f'bw-{i}'] = {'stroke': TEAL}
    sc.change(bi('Each slice uses its own stats in training and eval, so changing another example leaves these outputs unchanged (if the batch axis is not reduced).',
                 '训练和评估都直接由当前切片计算统计量，只要不归约 batch 轴，同批另一条样本不会影响输出。'), s3)

    # Step 4: Takeaway (matches bar text!)
    sc.change(bi('Trailing normalized_shape sets the stats slice and affine count, and reducing across time can mix past and future tokens unless causal bounds hold.',
                 '末尾 normalized_shape 决定统计切片与仿射参数数；若跨时间归约且切片同时含过去与未来，就会混合二者。'), {
        'r5': {'fill': WHITE}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_offset_scale_and_singleton_collapse():
    sc = Scene(bi('Offset, positive ε, & 1-feature collapse',
                  '平移不变性、正 ε 缩放偏差与单特征塌缩'), h=318)

    # Distinct colours from fig 1: ORANGE = x & x+10, CYAN = 2x (ε > 0), PURPLE = 1-feat [[7]]
    sc.rect('leg-sh', 18, 20, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-sht', 32, 29, bi('x & x+10', 'x 与 x+10'), size=13, color=ORANGE, weight=700, anchor='start', o=0)
    sc.rect('leg-sc', 130, 20, 10, 10, fill=CYAN, rx=2, o=0)
    sc.text('leg-sct', 144, 29, bi('2x (ε>0)', '缩放 2x (ε>0)'), size=13, color=CYAN, weight=700, anchor='start', o=0)
    sc.rect('leg-sg', 252, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-sgt', 266, 29, bi('1-feat [[7]]', '单特征 [[7]]'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(-0.6, 3.6), ylim=(0.0, 1.48),
              xticks=[], yticks=[0, 0.5, 1.0],
              xlabel='', ylabel=bi('last zε entry', '末分量 zε'), shown=False)
    sc.text('xl-t', 130, ax.Y(0) + 36, bi('input slice (ε = 1/3)', '输入切片（ε = 1/3）'), size=13, color=GREY, o=0)

    bars = [
        (0, bi('x', 'x '), z_base[2], f'{z_base[2]:.1f}', ORANGE),
        (1, bi('x+10', 'x+10 '), z_shift[2], f'{z_shift[2]:.1f}', ORANGE),
        (2, bi('2x', '2x '), z_scale[2], f'≈{z_scale[2]:.3f}', CYAN),
        (3, bi('[[7]]', '[[7]] '), z_single[0], f'{z_single[0]:.0f}', PURPLE),
    ]
    for i, lbl, val, txt, col in bars:
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        if ax.Y(0) - yv > 0.5:
            sc.rect(f'b-{i}', cx - 13, yv, 26, ax.Y(0) - yv,
                    fill=col, fill_opacity=0.82, stroke=col, sw=1.2, rx=2, o=0)
        else:
            sc.line(f'b-{i}', cx - 13, ax.Y(0), cx + 13, ax.Y(0), color=col, sw=3.0, o=0)
        sc.text(f'l-{i}', cx, yv - 8, txt, size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 222, 48, 170, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 68, bi('x = (1, 2, 3), ε = 1/3', 'x = (1, 2, 3), ε = 1/3 '), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 94, bi('z(x+10) = z(x) = (−1,0,1)', 'z(x+10)=z(x)=(−1,0,1)'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r2', 307, 120, bi(f'z(2x)[2] ≈ {z_scale[2]:.3f} ≠ 1', f'z(2x)[2] ≈ {z_scale[2]:.3f} ≠ 1'), size=13, color=CYAN, weight=700, o=0)
    sc.text('r3', 307, 146, bi(f'emp var = v/(v+ε) = {emp_var_f}', f'经验方差 v/(v+ε) = {emp_var_f}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 307, 174, bi(f'[[7]] → z=0, y=β={y_single[0]:.0f}', f'[[7]] → z=0, y=β={y_single[0]:.0f}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Not an invertible rescaling of arbitrary inputs',
               '层归一化不是对任意输入都可逆的缩放操作'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Offset invariance z(x + 10) = z(x) (reveal leg-sh)
    s1 = ax.show(1)
    s1.update({
        'leg-sh': {'o': 1}, 'leg-sht': {'o': 1},
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1}, 'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('At ε = 1/3, adding a scalar offset 10 to x = (1, 2, 3) shifts the mean by 10 and leaves zε unchanged at (−1, 0, 1).',
                 '取 ε = 1/3 时，给 x = (1, 2, 3) 加上标量偏移 10 会被中心化完全消除，zε 仍为 (−1, 0, 1)。'), s1)

    # Step 2: Positive ε breaks exact scale invariance (reveal leg-sc)
    sc.change(bi(f'Scaling x by 2 changes zε[2] from {z_base[2]:.1f} to ≈ {z_scale[2]:.3f} because ε = 1/3 does not scale with a²; normalized empirical variance is v/(v+ε) = {emp_var_f}.',
                 f'把 x 放大 2 倍后，因 ε = 1/3 不随 a² 缩放，zε[2] 从 {z_base[2]:.1f} 变为约 {z_scale[2]:.3f}；归一化经验方差为 v/(v+ε) = {emp_var_f}。'), {
        'b-0': {'stroke': ORANGE}, 'l-0': {'fill': ORANGE},
        'b-1': {'stroke': ORANGE}, 'l-1': {'fill': ORANGE}, 'r1': {'fill': ORANGE},
        'leg-sc': {'o': 1}, 'leg-sct': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1}, 'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: One-feature slice collapses to 0 -> output β (reveal leg-sg)
    sc.change(bi(f'For a one-feature slice [[7]] with γ = 3 and β = 2, centering sets zε = 0 and output equals β = {y_single[0]:.0f}, losing the input value.',
                 f'对单特征切片 [[7]]（γ = 3、β = 2），中心化使 zε = 0、输出恒为 β = {y_single[0]:.0f}，输入值完全丢失。'), {
        'b-2': {'stroke': CYAN}, 'l-2': {'fill': CYAN}, 'r2': {'fill': CYAN}, 'r3': {'fill': WHITE},
        'leg-sg': {'o': 1}, 'leg-sgt': {'o': 1},
        'xtk-3': {'o': 1}, 'xtl-3': {'o': 1}, 'b-3': {'o': 1, 'stroke': YELLOW}, 'l-3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Centering discards offsets and constant slices collapse to β; layer normalization is not an invertible rescaling of arbitrary inputs.',
                 '中心化会移除偏移，常数切片塌缩为 β；层归一化不是对任意输入都可逆的缩放。'), {
        'b-3': {'stroke': PURPLE}, 'l-3': {'fill': PURPLE}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('feature-only-vs-time-feature-slice', scene_feature_only_vs_time_feature_slice),
                 ('offset-scale-and-singleton-collapse', scene_offset_scale_and_singleton_collapse)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
