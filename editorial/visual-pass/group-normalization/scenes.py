import json, math, sys, types
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

try:
    import numpy as np  # noqa: F401
except ModuleNotFoundError:
    # Minimal pure-Python NumPy shim supporting group-normalization.mdx's exact operations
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

        def mean(self):
            vals = list(self._flat())
            return sum(vals) / len(vals)

        def __getitem__(self, idx):
            if isinstance(idx, tuple):
                if len(idx) == 3 and idx[0] is None and idx[1] == slice(None) and idx[2] is None and self.ndim == 1:
                    return _Arr([[[x] for x in self._data]])
                if len(idx) == 3 and isinstance(idx[0], int) and isinstance(idx[1], slice) and idx[2] == slice(None):
                    return _Arr(self._data[idx[0]][idx[1]])
            raise NotImplementedError

        def __setitem__(self, idx, val):
            if isinstance(idx, tuple) and len(idx) == 3 and isinstance(idx[0], int) and isinstance(idx[1], slice) and idx[2] == slice(None):
                self._data[idx[0]][idx[1]] = val._data if isinstance(val, _Arr) else val
                return
            if isinstance(idx, tuple) and len(idx) == 2 and isinstance(idx[0], int) and isinstance(idx[1], int):
                self._data[idx[0]][idx[1]] = float(val)
                return
            raise NotImplementedError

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

        def __add__(self, o): return self._bcast(o, lambda a, b: a + b)
        def __sub__(self, o): return self._bcast(o, lambda a, b: a - b)
        def __mul__(self, o): return self._bcast(o, lambda a, b: a * b)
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
    np_mod.empty = lambda sh: _Arr(_fill(sh if isinstance(sh, tuple) else (sh,), 0.0))
    np_mod.empty_like = lambda a: _Arr(_fill(a.shape, 0.0))
    sys.modules['numpy'] = np_mod

ns = article_ns('group-normalization')
groupnorm = ns['groupnorm']

X = [[[0, 2], [4, 6], [10, 12], [14, 16]]]
EPS = 4.0

y1_arr, m1_arr, v1_arr = groupnorm(X, 1, [1, 1, 1, 1], [0, 0, 0, 0], eps=EPS)
y2_arr, m2_arr, v2_arr = groupnorm(X, 2, [1, 1, 1, 1], [0, 0, 0, 0], eps=EPS)
y4_arr, m4_arr, v4_arr = groupnorm(X, 4, [1, 1, 1, 1], [0, 0, 0, 0], eps=EPS)
y2_aff_arr, _, _ = groupnorm(X, 2, [1, 2, 1, 2], [0, 1, 0, 1], eps=EPS)

Y1 = y1_arr.tolist()[0]
Y2 = y2_arr.tolist()[0]
Y4 = y4_arr.tolist()[0]
Y2_AFF = y2_aff_arr.tolist()[0]
M1, V1 = m1_arr.tolist()[0], v1_arr.tolist()[0]
M2, V2 = m2_arr.tolist()[0], v2_arr.tolist()[0]
M4, V4 = m4_arr.tolist()[0], v4_arr.tolist()[0]

ORANGE = '#ffa657'
OUT = R / 'public' / 'anim' / 'group-normalization'
dims = {}


def sminus(s):
    return str(s).replace('-', '−')


def scene_one_two_four_groups_comparison():
    sc = Scene(bi('Channel outputs for G = 1, 2, and 4 groups',
                  'G = 1、2、4 组时的各通道输出对比'), h=318)

    # Legend at top (revealed per step): BLUE = G=1, TEAL = G=2, PURPLE = G=4
    sc.rect('leg-1', 26, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-1t', 40, 29, bi('G = 1 (m=8)', 'G = 1（8 值）'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-2', 148, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-2t', 162, 29, bi('G = 2 (m=4)', 'G = 2（4 值）'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-4', 270, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-4t', 284, 29, bi('G = 4 (m=2)', 'G = 4（2 值）'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(-0.6, 3.6), ylim=(-1.65, 1.45),
              xticks=[], yticks=[-1, 0, 1],
              xlabel='', ylabel=bi('y[0, c, 0]', '首空间位输出'), shown=False)
    sc.line('zline', ax.X(-0.6), ax.Y(0), ax.X(3.6), ax.Y(0), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.text('xl-t', 130, ax.Y(-1.65) + 34, bi('channel c (ε = 4)', '通道 c（ε = 4）'), size=13, color=GREY, o=0)

    y0 = ax.Y(0)
    for c in range(4):
        cx = ax.X(c)
        sc.line(f'xtk-{c}', cx, ax.Y(-1.65), cx, ax.Y(-1.65) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{c}', cx, ax.Y(-1.65) + 16, f'c{c}', size=13, color=GREY, o=0)
        for tag, off, val, col in [('g1', -12, Y1[c][0], BLUE), ('g2', -4, Y2[c][0], TEAL), ('g4', 4, Y4[c][0], PURPLE)]:
            yv = ax.Y(val)
            sc.rect(f'{tag}-{c}', cx + off, min(yv, y0), 7, abs(y0 - yv),
                    fill=col, fill_opacity=0.84, stroke=col, sw=1.1, rx=1, o=0)

    # Right summary card
    sc.rect('card', 222, 48, 170, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, bi('C = 4, S = 2, ε = 4', 'C = 4, S = 2, ε = 4 '), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 92, bi(f'G=1: μ={M1[0]:.0f}, v={V1[0]:.0f}', f'G=1: 均值 {M1[0]:.0f}, 方差 {V1[0]:.0f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 118, bi(f'G=2: μ={M2[0]:.0f},{M2[1]:.0f}; v={V2[0]:.0f}', f'G=2: 均值 {M2[0]:.0f},{M2[1]:.0f}; v={V2[0]:.0f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 307, 144, bi('G=4: μ=1,5,11,15', 'G=4: 均值 1,5,11,15'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 307, 168, bi(f'G=4: each v = {V4[0]:.0f}', f'G=4: 各通道 v = {V4[0]:.0f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 307, 192, bi('1 sample only', '仅用当前单样本统计'), size=13, color=WHITE, weight=700, o=0)

    # Bottom takeaway bar (shortened for generous margin)
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Changing G alters which offsets remain',
               '改变组数 G 会改变保留下来的通道偏移'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: G = 1 (reveal leg-1; dropped "preserving the ordering across all four channels")
    s1 = ax.show(1)
    s1.update({
        'leg-1': {'o': 1}, 'leg-1t': {'o': 1},
        'zline': {'o': 1}, 'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    for c in range(4):
        s1[f'xtk-{c}'] = {'o': 1}
        s1[f'xtl-{c}'] = {'o': 1}
        s1[f'g1-{c}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'With G = 1, all 8 values share mean {M1[0]:.0f} and variance {V1[0]:.0f}, giving first entries ≈ {sminus(f"{Y1[0][0]:.2f}")}, {sminus(f"{Y1[1][0]:.2f}")}, {Y1[2][0]:.2f}, {Y1[3][0]:.2f}.',
                 f'G = 1 时 8 个数共用均值 {M1[0]:.0f} 与方差 {V1[0]:.0f}，四通道首空间位输出约 {sminus(f"{Y1[0][0]:.2f}")}、{sminus(f"{Y1[1][0]:.2f}")}、{Y1[2][0]:.2f}、{Y1[3][0]:.2f}。'), s1)

    # Step 2: G = 2 (reveal leg-2)
    s2 = {'r1': {'fill': BLUE}, 'leg-2': {'o': 1}, 'leg-2t': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW}}
    for c in range(4):
        s2[f'g1-{c}'] = {'stroke': BLUE}
        s2[f'g2-{c}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'With G = 2, the two channel pairs have means {M2[0]:.0f} and {M2[1]:.0f} (each v = {V2[0]:.0f}, denom 3), so both groups repeat (−1, −1/3, 1/3, 1).',
                 f'G = 2 时两组均值分别为 {M2[0]:.0f} 与 {M2[1]:.0f}（方差均为 {V2[0]:.0f}、分母 3），两组输出完全重复为 (−1, −1/3, 1/3, 1)。'), s2)

    # Step 3: G = 4 (reveal leg-4; r5 stays hidden until step 4!)
    s3 = {'r2': {'fill': TEAL}, 'leg-4': {'o': 1}, 'leg-4t': {'o': 1},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for c in range(4):
        s3[f'g2-{c}'] = {'stroke': TEAL}
        s3[f'g4-{c}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'With G = 4, each channel uses its own spatial mean (1, 5, 11, 15) and v = {V4[0]:.0f}, giving ≈ ({sminus(f"{Y4[0][0]:.2f}")}, {Y4[0][1]:.2f}) on every channel.',
                 f'G = 4 时各通道按自身空间均值 (1, 5, 11, 15) 与方差 {V4[0]:.0f} 归一化，全部变为约 ({sminus(f"{Y4[0][0]:.2f}")}, {Y4[0][1]:.2f})。'), s3)

    # Step 4: Takeaway (highlight r5 "1 sample only" here!)
    s4 = {'r3': {'fill': PURPLE}, 'r4': {'fill': PURPLE}, 'r5': {'o': 1, 'fill': YELLOW}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for c in range(4):
        s4[f'g4-{c}'] = {'stroke': PURPLE}
    sc.change(bi('Group normalization computes statistics within 1 sample; changing G alters which channel offsets remain, not just runtime.',
                 '组归一化仅在单条样本内部统计；改变 G 会改变保留下来的通道偏移，不只是速度设置。'), s4)

    return sc


def scene_per_channel_affine_and_ln_match():
    sc = Scene(bi('Group stats vs per-channel affine (G = 2)',
                  '共享组统计量与逐通道仿射参数（G = 2）'), h=318)

    # Consistent colours: TEAL = G=2 unit affine, ORANGE = G=2 per-channel affine (non-red), BLUE = G=1 / LN condition
    sc.rect('leg-u', 20, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-ut', 34, 29, bi('unit γ=1, β=0', '单位仿射'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-a', 150, 20, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-at', 164, 29, bi('per-ch γ, β', '逐通道 γ, β'), size=13, color=ORANGE, weight=700, anchor='start', o=0)
    sc.rect('leg-1', 274, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-1t', 288, 29, bi('G=1 vs LN', 'G=1 与 LN'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(-0.6, 3.6), ylim=(-1.0, 3.6),
              xticks=[], yticks=[0, 1.5, 3],
              xlabel='', ylabel=bi('y[0, c, 1]', '第二空间位输出'), shown=False)
    sc.line('zline', ax.X(-0.6), ax.Y(0), ax.X(3.6), ax.Y(0), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.text('xl-t', 130, ax.Y(-1.0) + 34, bi('channel c (G = 2)', '通道 c（G = 2）'), size=13, color=GREY, o=0)

    y0 = ax.Y(0)
    for c in range(4):
        cx = ax.X(c)
        sc.line(f'xtk-{c}', cx, ax.Y(-1.0), cx, ax.Y(-1.0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{c}', cx, ax.Y(-1.0) + 16, f'c{c}', size=13, color=GREY, o=0)
        vu = Y2[c][1]
        va = Y2_AFF[c][1]
        yu = ax.Y(vu)
        ya = ax.Y(va)
        sc.rect(f'bu-{c}', cx - 12, min(yu, y0), 10, abs(y0 - yu),
                fill=TEAL, fill_opacity=0.82, stroke=TEAL, sw=1.2, rx=1, o=0)
        sc.rect(f'ba-{c}', cx + 2, min(ya, y0), 10, abs(y0 - ya),
                fill=ORANGE, fill_opacity=0.82, stroke=ORANGE, sw=1.2, rx=1, o=0)

    # Right summary card
    sc.rect('card', 222, 48, 170, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, bi('G = 2, γ=(1,2,1,2)', 'G = 2, γ=(1,2,1,2) '), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 90, bi('ch 0,2: (−1, −1/3)', '通道 0,2: (−1, −1/3)'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 307, 114, bi('unit ch 1,3: (1/3, 1)', '单位 1,3: (1/3, 1)'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 307, 138, bi('aff ch 1,3: (5/3, 3)', '仿射 1,3: (5/3, 3)'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r4', 307, 164, bi('GN 2C vs LN 2CS', 'GN 2C 对 LN 2CS'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 307, 188, bi('G=1=LN if Γ,B share S', 'G=1 等价需 Γ,B 共享 S'), size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar (matches step 4 caption)
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Shared stats keep per-channel γ, β; check API details',
               '共享组统计仍保留逐通道 γ、β；比对接口须核对细节'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Unit affine G = 2 (reveal leg-u)
    s1 = ax.show(1)
    s1.update({
        'leg-u': {'o': 1}, 'leg-ut': {'o': 1},
        'zline': {'o': 1}, 'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    for c in range(4):
        s1[f'xtk-{c}'] = {'o': 1}
        s1[f'xtl-{c}'] = {'o': 1}
        s1[f'bu-{c}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('With unit affine parameters at G = 2, channels 0 and 2 give (−1, −1/3) and channels 1 and 3 give (1/3, 1).',
                 'G = 2 且使用单位仿射参数时，通道 0、2 输出 (−1, −1/3)，通道 1、3 输出 (1/3, 1)。'), s1)

    # Step 2: Per-channel affine γ=(1,2,1,2), β=(0,1,0,1) (reveal leg-a)
    s2 = {'r1': {'fill': TEAL}, 'r2': {'fill': TEAL},
          'leg-a': {'o': 1}, 'leg-at': {'o': 1}, 'r3': {'o': 1, 'fill': YELLOW}}
    for c in range(4):
        s2[f'bu-{c}'] = {'stroke': TEAL}
        s2[f'ba-{c}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Setting γ = (1, 2, 1, 2) and β = (0, 1, 0, 1) shifts channels 1 and 3 to (5/3, {Y2_AFF[1][1]:.0f}), while channels 0 and 2 stay (−1, −1/3).',
                 f'设 γ=(1,2,1,2)、β=(0,1,0,1) 后，通道 1、3 变为 (5/3, {Y2_AFF[1][1]:.0f})，通道 0、2 仍为 (−1, −1/3)。'), s2)

    # Step 3: Exact G = 1 vs LayerNorm(C, S) condition (restoring "general" + ε/variance convention sentence)
    s3 = {'r3': {'fill': ORANGE}, 'leg-1': {'o': 1}, 'leg-1t': {'o': 1},
          'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}}
    for c in range(4):
        s3[f'ba-{c}'] = {'stroke': ORANGE}
    sc.change(bi('GroupNorm has 2C params while a general LayerNorm(C, S) has 2CS; G = 1 matches when Γ, B share S. This also assumes the same ε and variance convention.',
                 'GroupNorm 有 2C 个参数，一般 LayerNorm(C, S) 有 2CS 个；Γ、B 共享 S 时 G = 1 等价；还假设 ε 与方差约定相同。'), s3)

    # Step 4: Takeaway (matches bar text!)
    sc.change(bi('Shared group stats still keep per-channel γ and β; when comparing APIs, check index set, variance divisor, ε, affine sharing, and eval mode.',
                 '共享组统计量仍保留逐通道 γ 与 β；比对归一化接口时，须一并核对归约集合、方差分母、ε、仿射共享与评估模式。'), {
        'r4': {'fill': WHITE}, 'r5': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('one-two-four-groups-comparison', scene_one_two_four_groups_comparison),
                 ('per-channel-affine-and-ln-match', scene_per_channel_affine_and_ln_match)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
