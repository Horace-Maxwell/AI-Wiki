import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'zero-memory-optimizations-toward-training',
  edition: 'arXiv 1910.02054v3',
  question: t(
    'Why can eight GPUs hold eight copies of the same training state?',
    '为什么用八块 GPU 训练，还会存下八份相同的状态？',
  ),
  baseline: t(
    'In ordinary data parallelism each worker sees a different batch but uses the same model. After synchronizing gradients, workers perform the same optimizer update. A large part of each device is holding a duplicate answer.',
    '普通数据并行让每个工作进程读不同的批次，却使用同一模型。梯度同步后，各进程做相同的优化更新。设备上的很大一部分显存都在存重复结果。',
  ),
  mechanism: t(
    'Count bytes per parameter for mixed-precision Adam. The half-precision weight and gradient take 2 each. The master weight and two moment estimates take 4 each. With N workers, first divide those 12 optimizer bytes across ranks. Next partition gradients, then parameters. A rank updates its own slice. The ranks exchange the needed slices before using them.',
    '用混合精度 Adam，逐个参数数一遍字节。半精度权重和梯度各占 2，主权重和两个矩估计各占 4。设有 N 个进程，先分摊优化器的 12 字节，再依次切分梯度、参数。各进程更新自己的一段，用到别段时再通信取回。',
  ),
  formula: String.raw`\begin{aligned}M_0/\Psi&=16\\ M_1/\Psi&=4+12/N\\M_2/\Psi&=2+14/N\\ M_3/\Psi&=16/N\end{aligned}`,
  walk: t(
    'Ψ counts parameters. With 7.5 billion of them and N = 64, decimal gigabytes per device run from 120 to 31.40625 to 16.640625 to 1.875. Keep the fractions until the end. A replicated 2-byte weight alone still costs 15 GB at the second stage.',
    'Ψ 是参数量。取 75 亿参数、N = 64，按十进制 GB 算，每块卡从 120 依次降到 31.40625、16.640625、1.875。最后再舍入。第二阶段光是每卡保留的 2 字节权重就占 15 GB。',
  ),
  experiment: t(
    'Table 1 models state memory. The PyTorch implementation described in Section 10.1 included optimizer and gradient partitioning and additional memory optimizations. On 128 GPUs without model parallelism the authors report a feasible size of 13 billion parameters against 1.4 billion for plain data parallelism. The V100 throughput study measures training capacity, without a held-out language quality comparison.',
    '表 1 估算的是模型状态。第 10.1 节的 PyTorch 实现包括优化器切分、梯度切分和额外的显存优化。在 128 块 GPU 上关闭模型并行，作者报告可训练 130 亿参数，普通数据并行为 14 亿。V100 吞吐实验测训练容量，没有比较留出语料的语言质量。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What remains on each of 64 devices?', '64 块卡各自要留多少？'),
    metric: t('State per device', '每卡状态'),
    unit: ' GB',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('Replicated', '全复制'), 120.0],
      [t('Optimizer', '切优化器'), 31.4],
      [t('+ gradients', '再切梯度'), 16.6],
      [t('+ weights', '再切权重'), 1.88],
    ],
    pair: [0, 3],
    at: t(
      'Table 1, 7.5B model, projected GB. Replicated cost from the one-worker row.',
      '表 1，75 亿参数，估算 GB。全复制成本取单进程行。',
    ),
  },
  interpretation: t(
    'At stage two the fixed weight copy limits further savings. Only the last expression shrinks in direct proportion to N. Its 1.88 GB entry is a projection. The paper estimates 1.5 times the usual communication volume at that stage.',
    '第二阶段的整份权重限制了收益。只有最后一个表达式随 N 成反比缩小。表中 1.88 GB 是推算值。论文估计这一步的通信量是常规方案的 1.5 倍。',
  ),
  caveat: t(
    'Activations, communication buffers and fragmentation also consume memory. A state budget that fits on paper can still fail at peak demand. A different optimizer changes the 12-byte term.',
    '激活、通信缓冲和碎片也占显存。静态预算放得下，峰值仍可能超限。换优化器也会改变那 12 字节。',
  ),
  next: {
    title: 'Efficient Memory Management for Large Language Model Serving with PagedAttention',
    url: 'https://arxiv.org/pdf/2309.06180v1',
    guide: 'efficient-memory-management-large-language',
    where: t('PagedAttention, Section 4 and Figure 4', 'PagedAttention 第 4 节与图 4'),
    lesson: t(
      'At serving time there is a different growing object, the key and value cache. PagedAttention maps logical blocks to physical blocks. Splitting optimizer state would leave that cache untouched.',
      '服务阶段增长的是另一种对象，即键值缓存。PagedAttention 把逻辑块映射到物理块。切分优化器状态并不会缩小这份缓存。',
    ),
  },
  checks: [
    [
      t('What happens with one worker?', '只剩一个进程呢？'),
      t(
        'Substitute N = 1. Every expression gives 16 bytes per parameter. There is no second device to share the state.',
        '代入 N = 1，每式都是每个参数 16 字节。没有第二块卡可以分摊。',
      ),
    ],
    [
      t('Why might adding devices fail to halve elapsed time?', '加倍设备为什么未必让时间减半？'),
      t(
        'Each device holds fewer persistent bytes but still needs collective communication. Waiting on the network can offset the saving.',
        '每卡持久存储下降，但集合通信仍要花时间。等网络的开销可能抵消收益。',
      ),
    ],
  ],
  locations: t(
    'Pages 8 and 10–11, Table 1, Sections 7, 10.1 and 10.4. Compare the scale claim on p. 18.',
    '第 8、10–11 页，表 1，第 7、10.1、10.4 节。另看第 18 页的规模结论。',
  ),
  model: trace(
    'system',
    t('Where does the memory stop shrinking?', '显存占用会在哪一步遇到下限？'),
    t('Workers', '进程数'),
    t(
      'Hold the model at 7.5 billion parameters. The three rows estimate successive partitions in decimal GB per device. Ignore activations.',
      '固定为 75 亿参数。三行依次估算各阶段每卡的十进制 GB，忽略激活。',
    ),
    6,
    [1.0, 2.0, 4.0, 8.0, 16.0, 32.0, 64.0, 128.0, 256.0],
    {
      label: t('Split optimizer · GB', '切分优化器 · GB'),
      tex: String.raw`7.5(4+12/@x)`,
      compute: (x) => 7.5 * (4 + 12 / x),
    },
    {
      label: t('Also split gradients · GB', '再切梯度 · GB'),
      tex: String.raw`7.5(2+14/@x)`,
      compute: (x, _a) => 7.5 * (2 + 14 / x),
    },
    {
      label: t('Split all states · GB', '全切分 · GB'),
      tex: String.raw`120/@x`,
      compute: (x, _a, _b) => 120 / x,
    },
  ),
} satisfies Review;
