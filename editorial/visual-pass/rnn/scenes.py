import json, math, sys, types
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

try:
    import numpy as np  # noqa: F401
except ModuleNotFoundError:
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

        def copy(self):
            return _Arr(self._map(lambda x: x))

        def tolist(self):
            return self._map(lambda x: x)

        def all(self):
            return all(self._flat())

        def reshape(self, *sh):
            if len(sh) == 1 and isinstance(sh[0], tuple):
                sh = sh[0]
            vals = list(self._flat())
            def build(s, idx):
                if len(s) == 1:
                    return vals[idx:idx + s[0]], idx + s[0]
                out = []
                for _ in range(s[0]):
                    sub, idx = build(s[1:], idx)
                    out.append(sub)
                return out, idx
            if any(d == 0 for d in sh):
                return _Arr([])
            res, _ = build(sh, 0)
            return _Arr(res)

        def __len__(self):
            return len(self._data)

        def __iter__(self):
            for x in self._data:
                yield _Arr(x) if isinstance(x, list) else x

        def __getitem__(self, idx):
            if isinstance(idx, tuple) and len(idx) == 2 and idx[0] == slice(None) and isinstance(idx[1], int):
                return _Arr([row[idx[1]] for row in self._data])
            if isinstance(idx, int):
                v = self._data[idx]
                return _Arr(v) if isinstance(v, list) else v
            raise NotImplementedError

        def __matmul__(self, other):
            a = self._data
            b = other._data if isinstance(other, _Arr) else other
            if self.ndim == 2 and (isinstance(other, _Arr) and other.ndim == 1):
                return _Arr([sum(row[j] * b[j] for j in range(len(b))) for row in a])
            raise NotImplementedError

        def __add__(self, o):
            ob = o._data if isinstance(o, _Arr) else o
            return _Arr([x + y for x, y in zip(self._data, ob)])

        def __sub__(self, o):
            ob = o._data if isinstance(o, _Arr) else o
            return _Arr([x - y for x, y in zip(self._data, ob)])

        def __abs__(self):
            return _Arr(self._map(abs))

        def __gt__(self, o):
            return _Arr(self._map(lambda x: x > o))

    def _to_float_list(v):
        if isinstance(v, _Arr):
            return v._map(float)
        if isinstance(v, (list, tuple)):
            return [_to_float_list(x) for x in v]
        return float(v)

    np_mod = types.ModuleType('numpy')
    np_mod.float64 = float
    np_mod.array = lambda v, dtype=float, copy=True: _Arr(_to_float_list(v))
    np_mod.zeros = lambda n: _Arr([0.0] * n)
    np_mod.isfinite = lambda a: _Arr(a._map(math.isfinite)) if isinstance(a, _Arr) else math.isfinite(a)
    np_mod.any = lambda a: any(a._flat())
    np_mod.abs = lambda a: abs(a)
    np_mod.tanh = lambda a: _Arr(a._map(math.tanh)) if isinstance(a, _Arr) else math.tanh(a)
    np_mod.round = lambda a, n=0: _Arr(a._map(lambda x: round(x, n))) if isinstance(a, _Arr) else round(a, n)
    np_mod.concatenate = lambda pair: _Arr(pair[0].tolist() + pair[1].tolist())
    np_mod.array_equal = lambda a, b: a.tolist() == b.tolist()
    sys.modules['numpy'] = np_mod

ns = article_ns('rnn')
rnn = ns['rnn']
X = ns['x']
WX = ns['wx']
WH = ns['wh']
BIAS = ns['b']

STATES = ns['states'].tolist()
first_arr = ns['first']
second_arr = ns['second']
reset_states = ns['reset_states'].tolist()
READOUT = [s[0] - s[1] for s in STATES]
CHUNK_MATCH = (first_arr.tolist() + second_arr.tolist()) == STATES

ORANGE = '#ffa657'
OUT = R / 'public' / 'anim' / 'rnn'
dims = {}


def sminus(s):
    return str(s).replace('-', '−')


# Shared colour convention across both scenes (one colour per meaning):
# BLUE = carried state h[0] (fig 1 only), ORANGE = reset-each-step (fig 1),
# TEAL = chunk 1 (t1, t2) (fig 2), PURPLE = chunk 2 with carry (t3, t4) (fig 2)


def scene_carried_state_vs_reset():
    sc = Scene(bi('Carried hidden state vs reset-each-step',
                  '传递隐藏状态与每步重置对比'), h=322)

    # Legend: BLUE = carried h[0], ORANGE = reset h[0]
    sc.rect('leg-c', 24, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-ct', 38, 29, bi('carried state h[0]', '传递状态 h[0]'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-r', 194, 20, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-rt', 208, 29, bi('reset-each-step', '每步重置'), size=13, color=ORANGE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(-0.6, 3.6), ylim=(-0.65, 0.9),
              xticks=[], yticks=[-0.5, 0, 0.5],
              xlabel='', ylabel=bi('h[0] value', '第一坐标 h[0]'), shown=False)
    sc.line('zline', ax.X(-0.6), ax.Y(0), ax.X(3.6), ax.Y(0), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.text('xl-t', 130, ax.Y(-0.65) + 34, bi('step t (x = 1, 0, −1, 2)', '时间步 t（x = 1, 0, −1, 2）'), size=13, color=GREY, o=0)

    y0 = ax.Y(0)
    for t in range(4):
        cx = ax.X(t)
        sc.line(f'xtk-{t}', cx, ax.Y(-0.65), cx, ax.Y(-0.65) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{t}', cx, ax.Y(-0.65) + 16, f't{t + 1}', size=13, color=GREY, o=0)
        vc = STATES[t][0]
        vr = reset_states[t][0]
        yc = ax.Y(vc)
        sc.rect(f'bc-{t}', cx - 11, min(yc, y0), 10, abs(y0 - yc),
                fill=BLUE, fill_opacity=0.84, stroke=BLUE, sw=1.2, rx=1, o=0)
        if abs(vr) > 1e-6:
            yr = ax.Y(vr)
            sc.rect(f'br-{t}', cx + 1, min(yr, y0), 10, abs(y0 - yr),
                    fill=ORANGE, fill_opacity=0.84, stroke=ORANGE, sw=1.2, rx=1, o=0)
        else:
            sc.circle(f'br-{t}', cx + 6, y0, 3.5, fill=ORANGE, stroke=YELLOW, sw=1.3, o=0)

    # Right summary card (uses h[0], t2 传递 / t2 重置!)
    sc.rect('card', 220, 48, 174, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, bi('2-unit tanh RNN', '双单元 tanh RNN'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 90, f't1: ≈ ({STATES[0][0]:.3f}, {sminus(f"{STATES[0][1]:.3f}")})', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 114, bi(f't2: ≈ ({STATES[1][0]:.3f}, {sminus(f"{STATES[1][1]:.3f}")})',
                              f't2 传递: ≈({STATES[1][0]:.3f},{sminus(f"{STATES[1][1]:.3f}")})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 307, 140, bi(f't2 rst: (0, ≈ {reset_states[1][1]:.3f})',
                              f't2 重置: (0, ≈ {reset_states[1][1]:.3f})'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r4', 307, 164, bi(f't4 carry h[0] ≈ {STATES[3][0]:.3f}',
                              f't4 传递 h[0] ≈ {STATES[3][0]:.3f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r5', 307, 188, bi(f't4 reset h[0] ≈ {reset_states[3][0]:.3f}',
                              f't4 重置 h[0] ≈ {reset_states[3][0]:.3f}'), size=13, color=ORANGE, weight=700, o=0)

    # Takeaway bar (2 lines, exact wording per batch-59!)
    sc.rect('bar', 16, 250, 368, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Resetting may still run without a shape error,',
               '每步重置可能仍不报形状错误，'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('but drops context.',
               '但会丢掉循环上下文。'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Carried state trajectory (highlight r1 only; r2 highlighted in step 2!)
    s1 = ax.show(1)
    s1.update({
        'leg-c': {'o': 1}, 'leg-ct': {'o': 1},
        'zline': {'o': 1}, 'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    for t in range(4):
        s1[f'xtk-{t}'] = {'o': 1}
        s1[f'xtl-{t}'] = {'o': 1}
        s1[f'bc-{t}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Carrying h forward on (1, 0, −1, 2) gives h[0] ≈ {STATES[0][0]:.3f}, {STATES[1][0]:.3f}, {sminus(f"{STATES[2][0]:.3f}")}, {STATES[3][0]:.3f}.',
                 f'在 (1, 0, −1, 2) 上传递状态，h[0] 依次约为 {STATES[0][0]:.3f}、{STATES[1][0]:.3f}、{sminus(f"{STATES[2][0]:.3f}")}、{STATES[3][0]:.3f}。'), s1)

    # Step 2: Reset-each-step at t2 (reveal and highlight r2 AND r3!)
    s2 = {'r1': {'fill': BLUE},
          'leg-r': {'o': 1}, 'leg-rt': {'o': 1},
          'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
          'br-0': {'o': 1, 'stroke': ORANGE}, 'br-1': {'o': 1, 'stroke': YELLOW}}
    for t in range(4):
        s2[f'bc-{t}'] = {'stroke': YELLOW if t == 1 else BLUE}
    sc.change(bi(f'At t2, input is 0: carried state still yields ≈ ({STATES[1][0]:.3f}, {sminus(f"{STATES[1][1]:.3f}")}) via Wh, whereas resetting gives (0, ≈ {reset_states[1][1]:.3f}).',
                 f't2 输入为 0：传递状态经 Wh 仍得约 ({STATES[1][0]:.3f}, {sminus(f"{STATES[1][1]:.3f}")})，每步重置则变为 (0, 约 {reset_states[1][1]:.3f})。'), s2)

    # Step 3: Remaining reset steps t3, t4
    s3 = {'r2': {'fill': BLUE}, 'r3': {'fill': ORANGE}, 'bc-1': {'stroke': BLUE}, 'br-1': {'stroke': ORANGE},
          'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
          'br-2': {'o': 1, 'stroke': YELLOW}, 'br-3': {'o': 1, 'stroke': YELLOW}}
    sc.change(bi(f'Across t3 and t4, reset states drift to h[0] ≈ {sminus(f"{reset_states[2][0]:.3f}")}, {reset_states[3][0]:.3f} versus carried ≈ {sminus(f"{STATES[2][0]:.3f}")}, {STATES[3][0]:.3f}.',
                 f'到 t3、t4 时，重置状态的 h[0] 约为 {sminus(f"{reset_states[2][0]:.3f}")}、{reset_states[3][0]:.3f}，与传递状态约 {sminus(f"{STATES[2][0]:.3f}")}、{STATES[3][0]:.3f} 不同。'), s3)

    # Step 4: Takeaway (matches bar text verbatim!)
    sc.change(bi('Resetting may still run without a shape error, but drops context.',
                 '每步重置可能仍不报形状错误，但会丢掉循环上下文。'), {
        'r4': {'fill': BLUE}, 'r5': {'fill': ORANGE},
        'br-2': {'stroke': ORANGE}, 'br-3': {'stroke': ORANGE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_chunk_carry_and_readout():
    sc = Scene(bi('Chunked state carry and readout h[0] − h[1]',
                  '分块传递状态与读出 h[0] − h[1]'), h=322)

    # Legend: TEAL = chunk 1 (t1, t2), PURPLE = chunk 2 with carry (t3, t4) (BLUE kept exclusive to fig 1!)
    sc.rect('leg-1', 24, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-1t', 38, 29, bi('chunk 1 (t1, t2)', '分块 1（t1, t2）'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-2', 184, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-2t', 198, 29, bi('chunk 2 + carry (t3, t4)', '分块 2 接终态（t3, t4）'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(-0.6, 3.6), ylim=(-1.15, 1.45),
              xticks=[], yticks=[-1, 0, 1],
              xlabel='', ylabel=bi('h[0] − h[1]', '读出 h[0] − h[1]'), shown=False)
    sc.line('zline', ax.X(-0.6), ax.Y(0), ax.X(3.6), ax.Y(0), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.text('xl-t', 130, ax.Y(-1.15) + 34, bi('time step t', '时间步 t'), size=13, color=GREY, o=0)

    xb = (ax.X(1) + ax.X(2)) / 2
    sc.line('split-l', xb, ax.Y(1.45), xb, ax.Y(-1.15), color=YELLOW, sw=1.4, dash='4 3', o=0)

    y0 = ax.Y(0)
    for t in range(4):
        cx = ax.X(t)
        sc.line(f'xtk-{t}', cx, ax.Y(-1.15), cx, ax.Y(-1.15) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{t}', cx, ax.Y(-1.15) + 16, f't{t + 1}', size=13, color=GREY, o=0)
        vr = READOUT[t]
        yr = ax.Y(vr)
        col = TEAL if t < 2 else PURPLE
        sc.rect(f'ro-{t}', cx - 10, min(yr, y0), 20, abs(y0 - yr),
                fill=col, fill_opacity=0.84, stroke=col, sw=1.2, rx=2, o=0)

    # Right summary card
    sc.rect('card', 222, 48, 170, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, bi('chunk boundary check', '分块边界核对'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 90, f't1, t2: ≈ {READOUT[0]:.3f}, {READOUT[1]:.3f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 307, 114, bi(f'carry ≈ ({STATES[1][0]:.3f}, {sminus(f"{STATES[1][1]:.3f}")})',
                              f'终态 ≈ ({STATES[1][0]:.3f}, {sminus(f"{STATES[1][1]:.3f}")})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 307, 140, f't3, t4: ≈ {sminus(f"{READOUT[2]:.3f}")}, {READOUT[3]:.3f}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 307, 164, bi('chunk carry = full pass', '分块传递等于整段'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 307, 188, bi('same Wx, Wh, b reused', '四步复用同一参数'), size=13, color=WHITE, weight=700, o=0)

    # Takeaway bar (2 lines, exact wording per batch-59!)
    sc.rect('bar', 8, 250, 384, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Chunk 1 carry matches full pass, provided the',
               '传入第一块终态即可复现整段前向计算，'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('parameters and all relevant state remain unchanged',
               '在参数及全部相关状态不变时'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Chunk 1 (t1, t2)
    s1 = ax.show(1)
    s1.update({
        'leg-1': {'o': 1}, 'leg-1t': {'o': 1},
        'zline': {'o': 1}, 'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'ro-0': {'o': 1, 'stroke': YELLOW}, 'ro-1': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Chunk 1 processes t1, t2 (readout ≈ {READOUT[0]:.3f}, {READOUT[1]:.3f}) and ends at carry state ≈ ({STATES[1][0]:.3f}, {sminus(f"{STATES[1][1]:.3f}")}).',
                 f'分块 1 处理 t1、t2（读出约 {READOUT[0]:.3f}、{READOUT[1]:.3f}），得到终态约 ({STATES[1][0]:.3f}, {sminus(f"{STATES[1][1]:.3f}")})。'), s1)

    # Step 2: Chunk boundary + Chunk 2 with carried h0
    s2 = {'ro-0': {'stroke': TEAL}, 'ro-1': {'stroke': TEAL},
          'r1': {'fill': TEAL}, 'r2': {'fill': TEAL},
          'leg-2': {'o': 1}, 'leg-2t': {'o': 1}, 'split-l': {'o': 1},
          'xtk-2': {'o': 1}, 'xtl-2': {'o': 1}, 'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
          'ro-2': {'o': 1, 'stroke': YELLOW}, 'ro-3': {'o': 1, 'stroke': YELLOW},
          'r3': {'o': 1, 'fill': YELLOW}}
    sc.change(bi(f'Passing that carry state as h0 into chunk 2 yields readout ≈ {sminus(f"{READOUT[2]:.3f}")} at t3 and ≈ {READOUT[3]:.3f} at t4.',
                 f'将该终态作为初态 h0 传入分块 2，t3、t4 的读出分别约为 {sminus(f"{READOUT[2]:.3f}")} 与 {READOUT[3]:.3f}。'), s2)

    # Step 3: Exact match with full pass + shared parameters
    s3 = {'ro-2': {'stroke': PURPLE}, 'ro-3': {'stroke': PURPLE},
          'r3': {'fill': PURPLE}, 'split-l': {'stroke': GREY},
          'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}}
    assert CHUNK_MATCH
    sc.change(bi('Concatenating both chunks reproduces the full four-step forward pass identically, reusing the same Wx, Wh, and b at all steps.',
                 '两块结果拼接后与整段四步前向计算完全一致，四步始终复用同一组参数 Wx、Wh 与 b。'), s3)

    # Step 4: Takeaway (matches bar text verbatim!)
    sc.change(bi('Passing chunk 1’s final state matches the full forward pass, provided the parameters and all relevant state remain unchanged.',
                 '在参数及全部相关状态不变时，传入第一块终态即可复现整段前向计算。'), {
        'r4': {'fill': PURPLE}, 'r5': {'fill': WHITE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('carried-state-vs-reset', scene_carried_state_vs_reset),
                 ('chunk-carry-and-readout', scene_chunk_carry_and_readout)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
