import sys; from pathlib import Path; R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / 'scripts')); from figkit import *
import json
import re


def load_article_namespace():
    mdx = (R / 'src' / 'content' / 'articles' / 'en' / 'overfitting.mdx').read_text(encoding='utf-8')
    m = re.search(r'```python\n(.*?)```', mdx, re.S)
    assert m, 'Python code block not found in overfitting.mdx'
    ns = {}
    exec(m.group(1), ns)
    return ns


def build_figures(ns):
    minimum_noise = ns['minimum_noise']
    expected_errors = ns['expected_errors']

    # Figure 1: Concept diagram of the two-stage selection pipeline
    fig1 = Figure(
        bi('Two rounds of selection hide coin-flip test risk',
           '两轮筛选压低分数，新测试仍是抛硬币'),
        bi('Toy example from this article\'s code: B candidates per group, C group winners compared',
           '本文代码中的玩具示例：每组搜索 B 条候选，再比较 C 条组内胜出者'),
        [
            Diagram(
                bi('How the two-stage noise experiment selects a sheet',
                   '两阶段噪声实验如何选出最终预测表'),
                nodes=[
                    Node('raw', 78, 32, bi('B random sheets / group', '每组 B 条随机表'), 'box'),
                    Node('train', 222, 32, bi('Pick min train error', '按训练错误选最优'), 'accent'),
                    Node('valid', 222, 98, bi('Compare C winners on validation', '验证集比较 C 条胜出者'), 'accent'),
                    Node('chosen', 78, 98, bi('1 final chosen sheet', '最终选中 1 条'), 'box'),
                    Node('test', 150, 162, bi('Untouched test set: 50% expected error', '测试集期望错误 50%'), 'box'),
                ],
                edges=[
                    Edge('raw', 'train', bi('fit', '拟合')),
                    Edge('train', 'valid', bi('C groups', 'C 组')),
                    Edge('valid', 'chosen', bi('min valid', '验证最小')),
                    Edge('chosen', 'test', bi('audit once', '最终核验')),
                ],
            ),
            Note(
                bi('Why scores drop without learning', '为何没有学习，分数却下降'),
                [
                    bi('Every candidate guesses fair coins on train, validation, and test. Keeping the lowest score among many candidates picks lucky noise on the seen sets, while a fresh test item stays a 50% coin flip.',
                       '每条候选在训练、验证和测试项上都只是公平猜硬币。从众多候选里留最低分，只是挑中了已见数据上的幸运噪声，而新测试项仍是 50% 的硬币结果。')
                ],
            ),
        ],
        wide=[0, 1],
    )

    # Figure 2: Exact minimum_noise(4, M) distribution and expected winning error
    ks = list(range(5))
    mass_1 = [float(p) for p in minimum_noise(4, 1)['mass']]
    mass_4 = [float(p) for p in minimum_noise(4, 4)['mass']]
    mass_16 = [float(p) for p in minimum_noise(4, 16)['mass']]

    ms = [1, 2, 4, 8, 12, 16]
    mean_m = [float(minimum_noise(4, m)['mean_error']) for m in ms]
    coin_baseline = [float(expected_errors(4, 4, 8, 1, 1)['test']) for _ in ms]

    fig2 = Figure(
        bi('More independent candidates push winning errors toward zero',
           '独立候选越多，胜出错误越趋近零'),
        bi('Toy example from this article\'s code: exact distribution for n = 4 fair items',
           '本文代码中的玩具示例：n = 4 公平项的精确分布'),
        [
            LinePlot(
                bi('Winning mistake count shifts left', '胜出者的错误数分布向左移动'),
                series=[
                    Series(bi('M=1', 'M=1'), ks, mass_1),
                    Series(bi('M=4', 'M=4'), ks, mass_4),
                    Series(bi('M=16', 'M=16'), ks, mass_16),
                ],
                xlabel=bi('Mistakes k (out of 4)', '错误数 k（共 4 项）'),
                ylabel=bi('Probability', '概率'),
                xlim=(0, 4),
                ylim=(0, 0.72),
            ),
            LinePlot(
                bi('Expected winning error m(4, M)', '期望胜出错误 m(4, M)'),
                series=[
                    Series(bi('Winning error', '胜出错误'), ms, mean_m),
                    Series(bi('Coin flip (0.5)', '抛硬币（0.5）'), ms, coin_baseline, dashed=True),
                ],
                xlabel=bi('Independent candidates M', '独立候选数 M'),
                ylabel=bi('Expected error', '期望错误'),
                xlim=(1, 16),
                ylim=(0, 0.6),
            ),
        ],
    )

    # Figure 3: Two-stage expected errors and probability of a perfect validation score
    cs = [1, 2, 4, 8, 12, 16]
    runs_c = [expected_errors(4, 4, 8, 4, c) for c in cs]
    tr_c = [float(r['train']) for r in runs_c]
    va_c = [float(r['validation']) for r in runs_c]
    te_c = [float(r['test']) for r in runs_c]

    pairs = ((1, 1), (4, 1), (4, 4), (4, 16))
    p_perf = [float(expected_errors(4, 4, 8, b, c)['perfect_validation']) for b, c in pairs]
    pair_labels = [bi(f'B={b}, C={c}', f'B={b}, C={c}') for b, c in pairs]

    fig3 = Figure(
        bi('More validation candidates cut validation error, not test error',
           '验证候选越多，验证错误越低，测试错误不变'),
        bi('Toy example from this article\'s code (n_t = 4, n_v = 4, n_e = 8)',
           '本文代码中的玩具示例（n_t = 4, n_v = 4, n_e = 8）'),
        [
            LinePlot(
                bi('Expected error as C grows (B = 4)', 'B = 4 时随 C 增大的期望错误'),
                series=[
                    Series(bi('Test', '测试'), cs, te_c, dashed=True),
                    Series(bi('Train', '训练'), cs, tr_c),
                    Series(bi('Validation', '验证'), cs, va_c),
                ],
                xlabel=bi('Validation candidates C', '验证候选数 C'),
                ylabel=bi('Expected error', '期望错误'),
                xlim=(1, 16),
                ylim=(0, 0.6),
            ),
            Bars(
                bi('Chance of 0 validation errors', '出现零错误验证分数的概率'),
                labels=pair_labels,
                values=p_perf,
                ylabel=bi('Probability', '概率'),
                ylim=(0, 0.78),
                highlight=3,
                value_fmt='{:.4g}',
            ),
        ],
    )

    return {
        'selection-pipeline': fig1,
        'minimum-distribution': fig2,
        'two-stage-results': fig3,
    }


def main():
    ns = load_article_namespace()
    figs = build_figures(ns)
    out_dir = R / 'public' / 'figures' / 'overfitting'
    dims = {}
    for name, fig in figs.items():
        dims[name] = fig.write(out_dir, name)
    print(json.dumps(dims))


if __name__ == '__main__':
    main()
