import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'diffusion-policy',
  edition: 'IJRR 2024 · arXiv 2303.04137v5',
  question: t(
    'Why plan eight moves if you might discard half of them?',
    '既然可能丢掉一半，为什么还要先规划八步？',
  ),
  baseline: t(
    'A demonstrator can push a block by approaching from either side. Averaging those two approaches can send the hand straight into the block. Diffusion Policy learns a distribution over whole motion sequences, so one draw can follow a coherent route around a side.',
    '示范者可以从两侧绕过去推方块。两条路线逐点平均，手可能径直撞上方块。扩散策略学习整段动作的分布，一次抽样就有机会沿同一侧连贯地绕行。',
  ),
  mechanism: t(
    'Let O contain recent observations and A a clean action sequence. Corrupt A at noise level k, then train a network to estimate the added noise given O. At inference start from noise and iteratively refine a sequence. The policy sees Tₒ frames, predicts Tₚ actions, executes only Tₐ of them and requests a fresh plan. Keep these horizons separate from the count of denoising iterations.',
    '用 O 表示近期观测，A 表示干净的动作序列。在噪声等级 k 扰动 A，再训练网络依据 O 估计所加的噪声。推理从噪声开始，反复修整序列。策略看 Tₒ 帧，预测 Tₚ 个动作，只执行其中 Tₐ 个就重新规划。这几个长度和去噪迭代次数要分开。',
  ),
  formula: String.raw`\begin{aligned}A^k&=A^0+\epsilon^k\\L&=\mathbb E\|\epsilon^k-\epsilon_\theta(O,A^k,k)\|^2\\N_{\rm plans}&=\lceil H/T_a\rceil,\quad 1\le T_a\le T_p\end{aligned}`,
  walk: t(
    'For a 24-action episode, predict 8 at a time but execute 4 before looking again. You need 6 plans, each with its own denoising trajectory. At 10 denoising iterations per plan that is 60 network evaluations. The unused suffix helps define where the first moves are heading.',
    '一段任务要做 24 个动作，每次预测 8 个，执行 4 个就重新观察。需要 6 次规划，各有一条去噪轨迹。每次规划去噪 10 轮，就是 60 次网络求值。未执行的后半段为前几步提供了方向。',
  ),
  experiment: t(
    'Section 3.4 describes 100 training noise steps and 10 DDIM inference steps with latency near 0.1 s on an NVIDIA 3080. In real Push-T, the final overlap between block and target masks is the intersection area divided by the union. Success uses a threshold derived from the minimum human demonstration overlap.',
    '第 3.4 节使用 100 步训练噪声日程和 10 步 DDIM 推理，在 NVIDIA 3080 上延迟约 0.1 秒。实机 Push-T 以方块和目标掩码最终的交集面积除以并集面积衡量重合度。成功门槛来自人工示范的最低重合度。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'Who finished the real push in the target region?',
      '谁能在实机推动结束时把方块留在目标区？',
    ),
    metric: t('Real Push-T success', '实机 Push-T 成功率'),
    unit: '%',
    precision: 0,
    direction: 'higher',
    rows: [
      [t('IBC (position)', 'IBC（位置）'), 0.0],
      [t('LSTM-GMM (position)', 'LSTM-GMM（位置）'), 20.0],
      [t('Diffusion R3M', '扩散策略 R3M'), 80.0],
      [t('Diffusion end to end', '端到端扩散策略'), 95.0],
    ],
    pair: [0, 3],
    at: t(
      'Table 6, success row, selected variants on the physical task',
      '表 6，实机任务成功率行，选列若干版本',
    ),
  },
  interpretation: t(
    'The end-to-end version achieved mean overlap 0.80 and success 95%. A thresholded success count can exceed the mean overlap expressed as a percentage. The 46.9% average relative improvement on simulated benchmarks answers a separate question.',
    '端到端版本的平均重合度为 0.80，成功率为 95%。按门槛计数的成功率可能高于用百分数表示的平均重合度。仿真基准上平均相对改善 46.9% 回答的是另一问题。',
  ),
  caveat: t(
    'Executing a longer prefix reduces planning calls but delays reactions to surprises. Sampling also cannot guarantee a useful recovery if demonstrations never show how to recover. Latency depends on the hardware and sampling schedule.',
    '多执行一段能减少规划调用，却让突发情况更晚得到响应。示范里从没出现过的补救动作也不能指望靠抽样就学会。延迟还取决于硬件和采样日程。',
  ),
  next: {
    title: 'Denoising Diffusion Probabilistic Models',
    url: 'https://arxiv.org/pdf/2006.11239v2',
    guide: 'denoising-diffusion-probabilistic-models',
    where: t('Denoising Diffusion Probabilistic Models, Section 2', '《去噪扩散概率模型》第 2 节'),
    lesson: t(
      'The diffusion paper explains a fixed forward corruption process and a learned reverse chain. Here the object being cleaned is a motion sequence, and recent observations guide each reverse step.',
      '扩散论文解释固定的正向加噪过程和学出的反向链。这里去噪的对象换成动作序列，近期观测会引导每次反向更新。',
    ),
  },
  checks: [
    [
      t(
        'Why can two valid demonstrations have an invalid average?',
        '两次都合理的示范，平均后怎么会出错？',
      ),
      t(
        'A left detour and a right detour may both clear an obstacle. The point halfway between them can lie inside the obstacle.',
        '左右绕行可能都能避开障碍物，两条路径之间的中点却可能落到障碍物内部。',
      ),
    ],
    [
      t('Must every denoising iteration produce a robot movement?', '每次去噪都让机器人动一次吗？'),
      t(
        'No. Several iterations refine the same candidate sequence in memory. Physical commands are taken only from the chosen execution prefix.',
        '不用。多次迭代在内存里修整同一条候选序列。实际指令只取自选定的执行前缀。',
      ),
    ],
  ],
  locations: t(
    'Figure 2, Equations 4–5, Section 3.4, Section 6.1 and Table 6 on p. 9 of version 5.',
    '第 5 版图 2、式 4–5、第 3.4 节，以及第 9 页的第 6.1 节与表 6。',
  ),
  model: trace(
    'experiment',
    t('How much computation buys a fresh look?', '多看一眼要付出多少计算？'),
    t('Actions before replanning', '重算前执行动作数'),
    t(
      'Budget 24 actions. Predict 8, execute a chosen prefix and replan, shortening the final prefix if needed. Assume 10 serial evaluations per plan at 10 ms each. Exclude movement time.',
      '共做 24 个动作。每次预测 8 个，执行选定的前缀就重算，末段按需缩短。假设每次规划串行求值 10 次，每次 10 毫秒。忽略动作耗时。',
    ),
    3,
    [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0],
    {
      label: t('Planning calls', '规划调用数'),
      tex: String.raw`\lceil24/@x\rceil`,
      compute: (x) => Math.ceil(24 / x),
    },
    {
      label: t('Network evaluations', '网络求值数'),
      tex: String.raw`10\cdot @a`,
      compute: (_x, a) => 10 * a,
    },
    {
      label: t('Compute seconds', '计算秒数'),
      tex: String.raw`0.01\cdot @b`,
      compute: (_x, _a, b) => b * 0.01,
    },
  ),
} satisfies Review;
