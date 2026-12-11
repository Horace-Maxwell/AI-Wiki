import sys; from pathlib import Path; R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / 'scripts')); from figkit import *
import contextlib
import io
import json
import re


def load_article_namespace():
    mdx = (R / 'src' / 'content' / 'articles' / 'en' / 'quantization.mdx').read_text(encoding='utf-8')
    m = re.search(r'```python\n(.*?)```', mdx, re.S)
    assert m, 'Python code block not found in quantization.mdx'
    ns = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(m.group(1), ns)
    return ns


def build_figures(ns):
    quant_sym = ns['quant_sym']
    quant_asym = ns['quant_asym']
    rel = ns['rel']
    W = ns['W']
    a = ns['a']
    P = ns['P']
    out_dim, in_dim = ns['out_dim'], ns['in_dim']

    # Figure 1: Storage for a 7-billion-parameter model across formats
    formats = (
        (bi('FP32\n(32b)', 'FP32\n(32位)'), 32),
        (bi('FP16\n(16b)', 'FP16\n(16位)'), 16),
        (bi('INT8\n(8b)', 'INT8\n(8位)'), 8),
        (bi('INT4+scale\n(4.125b)', 'INT4+缩放\n(4.125位)'), 4 + 16 / 128),
        (bi('INT4\n(4b)', 'INT4\n(4位)'), 4),
    )
    mem_labels = [lab for lab, _ in formats]
    mem_gb = [P * bits / 8 / 1e9 for _, bits in formats]

    fig1 = Figure(
        bi('Dropping from 32 to 4 bits cuts 7B model storage by 8x',
           '从 32 位降到 4 位，70 亿参数模型存储减至八分之一'),
        bi('Computed from the article\'s 7B-parameter storage formula (P = 7e9 weights)',
           '按本文 70 亿参数存储公式计算（P = 7e9 个权重）'),
        [
            Bars(
                bi('Weight storage for 7 billion parameters (GB)',
                   '70 亿参数模型的权重存储占用（GB）'),
                labels=mem_labels,
                values=mem_gb,
                ylabel=bi('Gigabytes (GB)', '存储（GB）'),
                ylim=(0, 32),
                highlight=[2, 4],
                value_fmt='{:.4g}',
            ),
        ],
        wide=[0],
    )

    # Figure 2: Concept diagram of integer-only matrix multiplication
    fig2 = Figure(
        bi('A layer runs on integers, rescaled by multiply and shift',
           '整层只用整数运算，一次乘移完成重缩放'),
        bi('Uniform affine integer-only inference (Jacob et al., 2018)',
           '均匀仿射纯整数推理流程（Jacob 等人，2018）'),
        [
            Diagram(
                bi('Integer-only layer pipeline (uint8 in, int32 sum, uint8 out)',
                   '纯整数层流水线（uint8 输入、int32 累加、uint8 输出）'),
                nodes=[
                    Node('inp', 78, 30, bi('uint8 inputs q1, q2', 'uint8 输入 q1、q2'), 'box'),
                    Node('acc', 222, 30, bi('int32 multiply-accumulate', 'int32 乘积累加'), 'accent'),
                    Node('bias', 222, 95, bi('Add int32 bias & zero-points', '加 int32 偏置与零点项'), 'box'),
                    Node('res', 78, 95, bi('Rescale by M = 2^-n M0', '按 M = 2^-n M0 重缩放'), 'accent'),
                    Node('out', 150, 160, bi('Add Z3, saturating cast to uint8, then clamp', '加 Z3、饱和转 uint8、再裁剪'), 'box'),
                ],
                edges=[
                    Edge('inp', 'acc', bi('8-bit prod', '8 位相乘')),
                    Edge('acc', 'bias', bi('32-bit sum', '32 位和')),
                    Edge('bias', 'res', bi('mul + shift', '乘并移位')),
                    Edge('res', 'out', bi('requantize', '再量化')),
                ],
            ),
            Note(
                bi('Why no floating-point arithmetic is needed',
                   '为何全程不需要浮点运算'),
                [
                    bi('M = S1 S2 / S3 is fixed before inference: M0 is stored as the 32-bit integer nearest 2^31 M0, and 2^-n becomes a rounding right shift. After the saturating cast to 8 bits, ReLU-type clamps cost nothing extra.',
                       'M = S1 S2 / S3 在推理前就已确定：M0 存为最接近 2^31 M0 的 32 位整数，2^-n 变成带舍入的右移。饱和转成 8 位之后，ReLU 一类的裁剪不需要额外代价。')
                ],
            ),
        ],
        wide=[0, 1],
    )

    # Figure 3: Granularity and symmetry errors from the article's synthetic code
    bit_widths = [3, 4, 8]
    err_tensor, err_chan, err_grp = [], [], []
    for bits in bit_widths:
        q, s = quant_sym(W, bits)
        err_tensor.append(100.0 * float(rel(q * s, W)))
        q, s = quant_sym(W, bits, axis=1)
        err_chan.append(100.0 * float(rel(q * s, W)))
        Wg3 = W.reshape(out_dim, in_dim // 32, 32)
        q, s = quant_sym(Wg3, bits, axis=2)
        err_grp.append(100.0 * float(rel((q * s).reshape(out_dim, in_dim), W)))

    sym_labels = [
        bi('8b sym', '8位 对称'),
        bi('8b asym', '8位 非对称'),
        bi('4b sym', '4位 对称'),
        bi('4b asym', '4位 非对称'),
    ]
    sym_vals = []
    for bits in (8, 4):
        q, s = quant_sym(a, bits)
        sym_vals.append(100.0 * float(rel(q * s, a)))
        q, s, z = quant_asym(a, bits)
        sym_vals.append(100.0 * float(rel(s * (q - z), a)))

    fig3 = Figure(
        bi('Finer scales and asymmetric grids cut error',
           '更细的缩放粒度与非对称网格大幅降低量化误差'),
        bi('Toy example from this article\'s code on synthetic weights and GELU-like activations',
           '本文代码中的玩具示例：合成权重矩阵与类 GELU 激活值'),
        [
            LinePlot(
                bi('Weight error drops with finer scales',
                   '缩放粒度越细，权重误差越低'),
                series=[
                    Series(bi('Per-tensor', '逐张量'), bit_widths, err_tensor),
                    Series(bi('Per-channel', '逐通道'), bit_widths, err_chan),
                    Series(bi('Per-group (32)', '每 32 个一组'), bit_widths, err_grp),
                ],
                xlabel=bi('Bit width', '位宽（bit）'),
                ylabel=bi('Weight error (%)', '权重误差（%）'),
                xlim=(3, 8),
                xticks=[3, 4, 8],
                ylim=(0, 50),
            ),
            Bars(
                bi('GELU-like activation error (%)',
                   '类 GELU 激活值误差（%）'),
                labels=sym_labels,
                values=sym_vals,
                ylabel=bi('Relative error (%)', '相对误差（%）'),
                ylim=(0, 26),
                highlight=[1, 3],
                value_fmt='{:.2f}%',
            ),
        ],
    )

    return {
        'memory-savings': fig1,
        'integer-matmul-pipeline': fig2,
        'granularity-and-symmetry': fig3,
    }


def main():
    ns = load_article_namespace()
    figs = build_figures(ns)
    out_dir = R / 'public' / 'figures' / 'quantization'
    dims = {}
    for name, fig in figs.items():
        dims[name] = fig.write(out_dir, name)
    print(json.dumps(dims))


if __name__ == '__main__':
    main()
