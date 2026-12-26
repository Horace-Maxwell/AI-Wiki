# When a better policy gets the value wrong
# 策略变好，估值却仍然不准

This extension reproduces the grid-world comparison in §4.2, Figure 2 of [Hado van Hasselt, Double Q-learning (NeurIPS 2010)](https://papers.nips.cc/paper_files/paper/2010/file/091d584fced301b442654dd8c23b3fc9-Paper.pdf#page=7). See §3 and Algorithm 1 for the two tables and §4 for the schedules. All program text and observations here are new. The basketball exercise is a warm-up in experimental design and uses separate data.

这个扩展复现实验对应 [van Hasselt 的论文](https://papers.nips.cc/paper_files/paper/2010/file/091d584fced301b442654dd8c23b3fc9-Paper.pdf#page=7) 第 4.2 节的图 2。算法见第 3 节和算法 1，学习率见第 4 节。程序独立编写，数值来自本次运行。前面的篮球题练习如何设计实验，两者使用不同的数据。

## Run / 运行

The optional extension used CPython 3.12.4, NumPy 1.26.4, CPU only. The 12 main projects need only the Python standard library. Use a local environment with the pinned NumPy. Run the commands from the folder containing this file. No network or GPU is needed for the experiment.

扩展实验实测环境是 CPython 3.12.4、NumPy 1.26.4，只用 CPU。12 个主项目只需标准库。请在已装好指定版本 NumPy 的本地环境中，从本文件所在目录运行。实验不需要联网或显卡。

```sh
python3 replicate_double_q.py --check
python3 replicate_double_q.py --out small.json
python3 replicate_double_q.py --full --out rerun.json
python3 compare_double_q.py rerun.json
```

The small run uses 200 independent runs of 2,000 steps per setting. The full experiment uses 10,000 runs of 10,000 steps per setting, for 400 million transitions across four settings. It processes one setting at a time, in arrays of runs. Use the default run on slower hardware. The baseline script checks all four updates against a scalar implementation with the same random draws for 9 runs of 600 steps each. In the full experiment the seeds are 731 through 734, recorded in the file. Repeating with different seeds should produce different observations.

小规模运行每种设置做 200 次，每次 2,000 步。完整运行每种设置做 10,000 次，每次 10,000 步，四种设置共四亿次转移。程序依次跑四种设置，同时处理同一设置的多个独立实验。低配置电脑可先用默认规模。脚本先用相同随机数，与逐个运行的实现核对每种设置的 9 次实验，每次 600 步。完整实验的四个种子分别为 731 至 734。更换种子后应比较统计趋势。

## What we tested / 检验什么

1. Does Double Q earn more per step than standard Q-learning in this noisy grid?
2. Does a good reward imply the largest estimated action value at the start is close to the best attainable expected discounted return?

1. 在奖励波动很大的格子里，Double Q 每步的平均奖励更高吗？
2. 如果奖励较高，起点的动作价值最大估计就会接近最优期望折扣回报吗？

The grid has three rows and three columns. Begin in the lower left. Moving beyond the edge leaves the state unchanged. Each ordinary action pays either −12 or +10 with equal probability, including the action entering the top right. The next action there pays +5 and ends the episode. Start a new episode without resetting the learned values or counts. A shortest path uses four moves and that final action. Its expected reward per step is (−4 + 5) / 5 = 0.2. With a discount of 0.95 its start value is 5 × 0.95⁴ − (1 + 0.95 + 0.95² + 0.95³) = 0.36265625. These two benchmarks answer different questions.

格子为三行三列，从左下角出发，越界就留在原地。每次普通移动等概率得到 −12 或 +10，进入右上角那一步也是如此。在右上角再选一次动作才获得 +5 并结束本局。重新开局时保留学到的数值和计数。最短路径走四步，再执行终止动作。期望每步奖励为 (−4 + 5) / 5 = 0.2。用 0.95 折扣时，起点最优价值为 5 × 0.95⁴ − (1 + 0.95 + 0.95² + 0.95³) = 0.36265625。这两个基准回答不同的问题。

Action selection uses exploration probability 1/√(visits to this state). Updates use 1/n or 1/n⁰·⁸, counting each state-action pair separately in each table. A single table selects and evaluates the best next move with the same estimates. With two tables, the policy uses the mean. A fair coin chooses the table to update. That table picks the next move, and the other values it. No bootstrapping follows a terminal action.

以当前状态访问次数平方根的倒数作为探索概率。更新步长取 1/n 或 1/n⁰·⁸，按每张表中各个状态与动作的组合分别计数。单表法用同一组估计选择和评价下一步。双表法用两张表的均值选行动，随机等概率选择要更新的表。由这张表挑出下一状态的动作，再由另一张表给该动作估值。终止动作之后没有未来价值项。

### Choices made here / 本次实现的选择

- Start all estimates at zero. Count the present visit and update before using the respective denominators. Randomize ties uniformly. Use separate random streams across arms. Measure the maximum of the **average** tables for Double Q. Keep trials independent within a setting.
- Each row is [end step, mean reward in that 100-step block, standard error, mean maximum start estimate at end step, standard error]. Standard errors use the sample deviation across independent runs divided by √(run count). Repeated time points share training histories. They are correlated.
- 估值从零开始，分母包括当前访问或更新。并列时等概率抽取。各设置随机数流分开，设置内各次实验独立。Double Q 先按动作平均两张表，再取最大值。
- 每行依次为区间末步、这 100 步的平均奖励、标准误、末步起点最大估值的均值、标准误。先按独立实验计算样本标准差，再除以实验次数的平方根。同一次训练的相邻时间点彼此相关。

### Observed results / 实测结果

| α | Method / 方法 | Reward, steps 9,901–10,000 / 末百步奖励 | Max estimate at step 10,000 / 末步起点估值 |
|---|---|---:|---:|
| 1/n | Q | −1.0246 ± 0.0110 | 14.6659 ± 0.0556 |
| 1/n | Double Q | −0.1642 ± 0.0114 | −4.8385 ± 0.0448 |
| 1/n⁰·⁸ | Q | −0.9157 ± 0.0113 | 6.7226 ± 0.0387 |
| 1/n⁰·⁸ | Double Q | 0.1564 ± 0.0100 | −3.3569 ± 0.0396 |

Values show mean ± one standard error. The reward ordering matches the direction reported in the paper. Double Q still undervalues the starting position at step 10,000. The paper shows plots and leaves some implementation choices unspecified. This is a replication of its experiment and qualitative claim. We did not retrieve the authors’ training logs or their exact random sequences. We only tested the grid world in Figure 2. A useful next test is to reduce reward noise while holding each action’s expectation fixed. Record that result separately.

表中给出均值 ± 一个标准误。奖励排序与论文的趋势一致。到第 10,000 步，Double Q 仍低估了起点。论文展示的是曲线，部分实现细节没有说明。这里复现的是实验及其结论方向。我们没有取得作者的训练日志或原始随机序列，复现范围只包括图 2 的格子实验。可以再试一次，保持每步期望奖励不变，减小奖励波动。把结果另存一份。
