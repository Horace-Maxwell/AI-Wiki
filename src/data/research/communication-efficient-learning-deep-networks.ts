import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'communication-efficient-learning-deep-networks',
  edition: 'AISTATS 2017 · arXiv 1602.05629v4',
  fullText: 'https://arxiv.org/pdf/1602.05629v4',
  question: t(
    'If two phones learn different weights, whose answer should the server keep?',
    '两部手机学到了不同权重，服务器听谁的？',
  ),
  baseline: t(
    'Imagine a device that can do hundreds of small calculations during a slow network exchange. Requiring a fresh global model after each step wastes that opportunity. Federated averaging lets clients work locally, then reconciles their models. The trade is additional local computation and possible disagreement between clients.',
    '假设一次缓慢的网络交换足够设备做几百次小计算。每走一步就等全局模型更新，会浪费这段时间。联邦平均让客户端先在本地工作，再把模型合起来，代价是增加本地计算，而且各端可能越走越远。',
  ),
  mechanism: t(
    'Start all participating clients at the same weights. On client k run E passes over local data in batches b of size B. Return the updated parameters. With full participation, a client with nₖ examples gets weight nₖ divided by the total. One full-batch step per client recovers the pooled gradient step. After multiple steps, gradients are evaluated at different points.',
    '各参与端从同一份权重出发。客户端 k 把本地数据分成大小为 B 的小批次 b，遍历 E 轮，交回更新后的参数。全员参与时，拥有 nₖ 个样本的端占总样本数的相应比例。各端只走一次全批量步时，相当于合并数据走一次梯度步。多走几次后，梯度就在不同位置计算。',
  ),
  formula: String.raw`\begin{aligned}w_{k,0}&=w_t,\quad n=\sum_k n_k\\w_{k,j+1}&=w_{k,j}-\eta\nabla\ell(w_{k,j};b_j)\\w_{t+1}&=\sum_k(n_k/n)w_{k,\rm end}\end{aligned}`,
  walk: t(
    'Two devices finish at weight 2 and weight 6. The first has 30 examples, the second 70. Treating devices equally would give 4. Weighting by examples gives (30 × 2 + 70 × 6)/100 = 4.8. A different goal, such as equal weight per user, changes the objective.',
    '两台设备最后的权重分别是 2 和 6。第一台有 30 个样本，第二台有 70 个。按设备等权会得到 4。按样本加权则是 (30 × 2 + 70 × 6)/100 = 4.8。若希望每位用户等权，优化目标也随之改变。',
  ),
  experiment: t(
    'MNIST was partitioned over 100 simulated clients. The shuffled split gave each 600 images. In the skewed split, labels were sorted into 200 shards and each client received two. For the convolutional model, FedSGD took 626 communication rounds to reach 99% test accuracy on shuffled data. FedAvg with 20 local epochs and batch size 10 took 18.',
    'MNIST 分给 100 个模拟客户端。打乱后每端 600 张图。偏斜分法先按标签排序切成 200 片，每端两片。卷积模型在打乱数据上用 FedSGD 达到 99% 测试准确率要通信 626 轮。本地跑 20 轮、批量为 10 的 FedAvg 用了 18 轮。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What if clients see very different digits?', '如果各端看到的数字差别很大呢？'),
    metric: t('Rounds to 99% accuracy on skewed MNIST', '偏斜 MNIST 达到 99% 准确率所用通信轮数'),
    unit: '',
    precision: 0,
    direction: 'lower',
    rows: [
      [t('FedSGD', 'FedSGD'), 483.0],
      [t('5 epochs, full batch', '5 轮，全批量'), 1000.0],
      [t('20 epochs, batch 50', '20 轮，批量 50'), 426.0],
      [t('5 epochs, batch 10', '5 轮，批量 10'), 229.0],
      [t('20 epochs, batch 10', '20 轮，批量 10'), 173.0],
    ],
    pair: [0, 4],
    at: t(
      'Table 2, MNIST CNN, non-IID column, selected settings',
      '表 2，MNIST 卷积网络，非独立同分布列，选取部分设置',
    ),
  },
  interpretation: t(
    'On the skewed split, the last setting saves 483 − 173 = 310 communication rounds. FedSGD needs 483/173 ≈ 2.8 times as many. But five local epochs using the entire local dataset in each update take 1,000 rounds. The benefit depends on batch size and how the data are split.',
    '在分布偏斜的数据上，末项节省了 483 − 173 = 310 轮通信。FedSGD 所需轮数是它的 483/173 ≈ 2.8 倍。但若在本地训练五轮，每次用本机全部数据更新，就要通信 1,000 轮。能省多少取决于批量大小和数据分配。',
  ),
  caveat: t(
    'Fewer rounds need not mean less wall time, energy or total computation. Stored-data simulations omit many device failures. Keeping raw records local also leaves open what a shared parameter update might reveal.',
    '轮数少未必意味着耗时、能耗或总计算量都少。用存储数据做仿真省略了许多设备故障。原始记录留在本地也没有回答共享参数更新会透露什么。',
  ),
  next: {
    title: 'Deep Learning with Differential Privacy',
    url: 'https://arxiv.org/pdf/1607.00133v2',
    guide: 'deep-learning-differential-privacy',
    where: t(
      'Deep Learning with Differential Privacy, Section 3.1',
      '《具有差分隐私的深度学习》第 3.1 节',
    ),
    lesson: t(
      'Averaging specifies where computation happens and how updates are combined. Clipping, noise and accounting address a different question about the influence of one record on a released result.',
      '平均规则说明在哪里计算、怎样合并更新。裁剪、加噪和隐私核算则处理单条记录能在多大程度上影响发布结果。',
    ),
  },
  checks: [
    [
      t(
        'When is the device average the same as the example average?',
        '按设备平均何时等于按样本平均？',
      ),
      t(
        'Equal local sample counts suffice. Identical endpoint values also make the weights irrelevant for that parameter, even with unequal counts.',
        '各端样本数相同就足够。即使样本数不同，只要这一参数的最终值都相同，权重也不会影响它。',
      ),
    ],
    [
      t(
        'Can extra local steps exactly replace the same number of global steps?',
        '额外的本地更新能精确替代同样多的全局更新吗？',
      ),
      t(
        'In general no. After the first update each client may be evaluating its next gradient at a different parameter vector. A global update would keep one shared point.',
        '通常不能。第一次更新后，各端可能已在不同参数向量上计算下一步梯度。全局更新会保持一个共同位置。',
      ),
    ],
  ],
  locations: t(
    'Algorithm 1 and MNIST partitions on p. 5, Table 2 on p. 6 and Section 1 on communication and privacy.',
    '第 5 页算法 1 与 MNIST 划分，第 6 页表 2，第 1 节通信和隐私。',
  ),
  model: trace(
    'system',
    t('Who pulls the average farther?', '谁把平均值拉得更远？'),
    t('Examples on device A', '设备 A 的样本数'),
    t(
      'Allocate 100 examples between two devices. Hold their final weights at 2 and 6 to isolate aggregation. In a new training run those endpoints could also move.',
      '给两台设备分配 100 个样本。把最终权重固定在 2 和 6，单独观察聚合。重新训练时这两个终点也可能改变。',
    ),
    3,
    [5.0, 10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 90.0, 95.0],
    {
      label: t('Device A contribution', '设备 A 的贡献'),
      tex: String.raw`\frac{2\cdot @x}{100}`,
      compute: (x) => (2 * x) / 100,
    },
    {
      label: t('Device B contribution', '设备 B 的贡献'),
      tex: String.raw`\frac{6(100-@x)}{100}`,
      compute: (x, _a) => (6 * (100 - x)) / 100,
    },
    {
      label: t('New global weight', '新全局权重'),
      tex: String.raw`@a+@b`,
      compute: (_x, a, b) => a + b,
    },
  ),
} satisfies Review;
