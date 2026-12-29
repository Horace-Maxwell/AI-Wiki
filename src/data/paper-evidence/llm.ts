import type { EvidenceCheck } from './types';
export default {
  'outrageously-large-neural-networks': {
    claim: {
      en: 'Sparse routing can increase total parameter count while activating a small subset per token.',
      zh: '稀疏路由能增加总参数量，同时每个词元只启用其中一小部分。',
    },
    overreach: {
      en: 'The number of selected experts alone determines how quickly a batch finishes.',
      zh: '只要知道选了几个专家，就能确定整批计算要多久。',
    },
    why: {
      en: 'Send most tokens to one expert. The same number of experts per token now produces a queue on one device. Communication and imbalance can dominate the batch time.',
      zh: '把大多数词元发往同一个专家。每个词元选的专家数没变，一台设备上却排起了队。通信和负载失衡都可能主导整批耗时。',
    },
  },
  'zero-memory-optimizations-toward-training': {
    claim: {
      en: 'Partitioning model states reduces the replicated state budget per device.',
      zh: '切分模型状态可以降低单台设备上重复保存状态的开销。',
    },
    overreach: {
      en: 'The model-state calculation gives the peak memory needed for a training step.',
      zh: '模型状态的计算结果就是一次训练所需的峰值内存。',
    },
    why: {
      en: 'Freeze the run at the busiest instant. Activations, communication buffers and temporary copies may coexist with the shards. Include those live allocations before deciding that a model fits.',
      zh: '把训练停在最忙的一刻。激活值、通信缓冲和临时副本可能与分片同时存在。判断能否装下模型前，要把这些仍占用的空间加上。',
    },
  },
  'scaling-laws-neural-language-models': {
    claim: {
      en: 'A fitted scaling law can describe loss over a range of training budgets.',
      zh: '拟合出的缩放律可以描述一定训练预算范围内的损失。',
    },
    overreach: {
      en: 'The fitted exponent directly predicts the rate of factual mistakes.',
      zh: '拟合出的指数直接预测事实错误率。',
    },
    why: {
      en: 'The curve is fitted to token prediction loss. Many small probability improvements can lower that average without correcting a single answer in a factual test.',
      zh: '曲线拟合的是词元预测损失。很多细微的概率改善能拉低平均损失，却可能连一道事实题都没改对。',
    },
  },
  'language-models-are-few-shot': {
    claim: {
      en: 'Examples in the prompt can improve the measured answer rate with weights fixed.',
      zh: '不改权重，在提示中给例子也能提高实测答对率。',
    },
    overreach: {
      en: 'The gain identifies exactly how much new knowledge the model learned from the examples.',
      zh: '这份提升准确衡量了模型从示例中学到了多少新知识。',
    },
    why: {
      en: 'Examples reveal the expected format as well as task content. Try preserving the format while changing the information supplied. The original gain alone cannot separate those effects.',
      zh: '示例既透露任务内容，也展示预期格式。试着保留格式而改变给出的信息。原来的分数差无法单独区分这两种作用。',
    },
  },
  'retrieval-augmented-generation-knowledge-intensive': {
    claim: {
      en: 'Changing the retrieval index can change answers while generator weights stay fixed.',
      zh: '不改生成器权重，更换检索索引也能改变答案。',
    },
    overreach: {
      en: 'Refreshing the index guarantees that every answer reflects the new facts.',
      zh: '更新索引就能保证每条答案都反映新事实。',
    },
    why: {
      en: 'A new fact must first be retrieved and then influence the token probabilities. Inspect the returned passages and the answer separately. The snapshot study tests a particular set of questions.',
      zh: '新事实先得被找回来，还要影响生成时的词元概率。把返回的材料和最终答案分开检查。快照对照只检验了特定的一组问题。',
    },
  },
  'dense-passage-retrieval-open-domain': {
    claim: {
      en: 'A passage containing the answer makes it available to the reader model.',
      zh: '检索到含有答案的文段，能让阅读模型有机会看到答案。',
    },
    overreach: {
      en: 'The retrieval hit rate is also the end-to-end answer accuracy.',
      zh: '检索命中率就是端到端回答准确率。',
    },
    why: {
      en: 'Inspect the reader’s output after a hit. It can still select the wrong entity or relation. A retrieval test stops before that decision, and the ranking against lexical search varies by dataset.',
      zh: '命中之后再看阅读模型的输出。它仍可能选错实体或关系。检索测试在这次选择之前就结束了，与词汇检索的排名也因数据集而异。',
    },
  },
  'measuring-massive-multitask-language-understanding': {
    claim: {
      en: 'Pooling questions gives a subject with more questions greater weight.',
      zh: '把所有题目汇总后，题量大的学科权重更大。',
    },
    overreach: {
      en: 'The pooled score gives every subject equal influence on the final number.',
      zh: '汇总分让每个学科对最终结果有相同的影响。',
    },
    why: {
      en: 'Duplicate one subject’s questions. Its own accuracy remains fixed while the pooled score moves toward it. An equal-subject average would keep the old value.',
      zh: '把一个学科的题目复制一遍。它自己的准确率没变，总分却向它靠拢。若对学科等权平均，原来的数值会保持不变。',
    },
  },
  'switch-transformers': {
    claim: {
      en: 'A token can skip its expert branch even with unused slots elsewhere.',
      zh: '即使别处还有空位，词元也可能跳过自己的专家分支。',
    },
    overreach: {
      en: 'An expert with spare capacity automatically takes overflow from another expert.',
      zh: '有空位的专家会自动接收其他专家溢出的词元。',
    },
    why: {
      en: 'Follow the selected route. The top-one decision gives this token a destination. If that buffer fills, the residual path carries it forward. Reassignment would require another routing rule.',
      zh: '沿选定路线走一次。只选第一名的路由给词元指定了目的地。如果那里的缓冲区满了，词元仍沿残差通路前进。重新分配需要另订规则。',
    },
  },
  'lora-low-rank-adaptation-large': {
    claim: {
      en: 'An adapter can store a task-specific weight change compactly.',
      zh: '适配器能紧凑地保存特定任务需要的权重变化。',
    },
    overreach: {
      en: 'The adapter file size is the full memory requirement for serving the model.',
      zh: '适配器文件的大小就是提供模型服务需要的全部内存。',
    },
    why: {
      en: 'The update is added to a base transformation. Count the base weights, activations and inference state as well. A small per-task file can coexist with a large running model.',
      zh: '更新量要加到基础变换上。还得数基础权重、激活值和推理状态。每个任务的文件可以很小，运行中的模型仍然很大。',
    },
  },
  roformer: {
    claim: {
      en: 'Shifting both positions equally preserves the rotary dot product for fixed input vectors.',
      zh: '保持输入向量固定，把两个位置平移相同步数，旋转后的点积不变。',
    },
    overreach: {
      en: 'Rotary embeddings force the dot product to decrease with every extra position.',
      zh: '旋转位置编码让距离每增加一个位置，点积就必定减小。',
    },
    why: {
      en: 'Rotate a key past half a turn and keep going. Its projection can grow again. A dependence on relative position leaves room for oscillation.',
      zh: '让键转过半圈再继续。它的投影可能重新变大。依赖相对位置的函数也可以振荡。',
    },
  },
  'finetuned-language-models-are-zero': {
    claim: {
      en: 'Choosing wording on test results can inflate the reported score.',
      zh: '看过测试结果再挑措辞，会让报告的分数偏高。',
    },
    overreach: {
      en: 'The best test-set wording estimates performance with an unseen wording chosen in advance.',
      zh: '在测试集上表现最好的措辞，可以估计事先选好一种新措辞的表现。',
    },
    why: {
      en: 'Try many templates and keep the luckiest. The same examples now select and evaluate the template. Choose on validation data and test once with the wording fixed.',
      zh: '多试几种模板，再留下最走运的一种。同一批例子就兼任了筛选和评测。先用验证集选定措辞，再固定它做一次测试。',
    },
  },
  truthfulqa: {
    claim: {
      en: 'A truthful reply can still give the user little useful information.',
      zh: '一句真实的回答仍可能没给用户多少有用信息。',
    },
    overreach: {
      en: 'The benchmark’s false-answer rate estimates an ordinary user’s daily error rate.',
      zh: '基准上的错误回答比例估计了普通用户日常遇到的错误率。',
    },
    why: {
      en: 'The questions deliberately draw out common misconceptions. Estimating everyday reliability needs a sample of everyday questions and a separate count of evasive answers.',
      zh: '题目特意挑选容易诱发常见误解的内容。要估计日常可靠性，需要抽取日常问题，并单独统计回避式回答。',
    },
  },
  'evaluating-large-language-models-trained': {
    claim: {
      en: 'Increasing the sample budget can raise pass@k for a fixed model.',
      zh: '同一个模型增加采样预算，pass@k 就可能升高。',
    },
    overreach: {
      en: 'A rise in pass@k after increasing k shows the first generated program improved.',
      zh: '增大 k 后 pass@k 升高，说明生成的第一个程序变好了。',
    },
    why: {
      en: 'A set succeeds if it contains a passing candidate. Extra draws create more chances while the first draw has the same distribution. Compare pass@1 under a fixed sampler to study first attempts.',
      zh: '一组候选中有一个通过，整组就算成功。多抽几次会增加机会，第一次抽取的分布却没变。要看首次尝试，应固定采样方式比较 pass@1。',
    },
  },
  'training-compute-optimal-large-language': {
    claim: {
      en: 'A smaller model trained on more tokens can outperform a larger one at similar training compute.',
      zh: '训练计算量相近时，读过更多词元的小模型可能胜过大模型。',
    },
    overreach: {
      en: 'The head-to-head result identifies a universal optimum for tokens per parameter.',
      zh: '这次直接对照确定了普遍最优的词元与参数之比。',
    },
    why: {
      en: 'One comparison samples two allocations. The optimizer also changed. Estimating the best allocation requires a sweep under a shared budget and a specified target metric.',
      zh: '一次对照只取了两种分配方案，优化器也发生了变化。要估计最优分配，得固定预算、指定目标指标并扫描多种方案。',
    },
  },
  'chain-thought-prompting-elicits-reasoning': {
    claim: {
      en: 'The position of intermediate reasoning in a prompt can affect answer accuracy.',
      zh: '提示中间推理过程的位置会影响作答准确率。',
    },
    overreach: {
      en: 'An accurate final answer confirms that the generated rationale describes the internal computation.',
      zh: '答案正确就能证实生成的理由忠实描述了内部计算。',
    },
    why: {
      en: 'We can read the emitted steps and grade the answer. A model might still reach that answer through another cue. Test the effect of changing a premise while holding the surface pattern fixed.',
      zh: '我们能读生成的步骤，也能给答案评分。模型仍可能借另一条线索得到答案。可以保留表面格式，改动关键前提再看结果。',
    },
  },
  'training-language-models-follow-instructions': {
    claim: {
      en: 'A reward model can approximate the preferences of the people who labeled its comparisons.',
      zh: '奖励模型能近似给比较样本打标签的那群人的偏好。',
    },
    overreach: {
      en: 'A higher reward certifies that an answer is factually correct.',
      zh: '奖励越高就越能证明回答的事实正确。',
    },
    why: {
      en: 'Two polished answers can differ on a date. A preference score may reward style without checking that date. Verify the claim against a source independently of the score.',
      zh: '两篇流畅的回答可能写了不同日期。偏好分可能奖励文风，日期却没被查过。应另外回到来源核对这个事实。',
    },
  },
  'self-consistency-improves-chain-thought': {
    claim: {
      en: 'Voting benefits from paths that make sufficiently different errors.',
      zh: '多条路径犯的错有足够差异时，投票才有机会获益。',
    },
    overreach: {
      en: 'More votes remove a misconception shared by every reasoning path.',
      zh: '增加票数能消除所有推理路径共有的误解。',
    },
    why: {
      en: 'Give each path the same mistaken first premise. The votes can become unanimous while the answer stays wrong. The independent-vote calculation misses that shared source of error.',
      zh: '给每条路径同一个错误前提。票数可以全体一致，答案却仍然错误。独立投票的计算漏掉了这个共同误差源。',
    },
  },
  'constitutional-ai': {
    claim: {
      en: 'Changing how evasive answers are scored can change which policy wins.',
      zh: '改变回避式回答的评分规则，可能改变胜出的策略。',
    },
    overreach: {
      en: 'Agreement between a model judge and a model writer proves agreement with people.',
      zh: '模型评委与写作模型意见一致，就证明它们符合人的判断。',
    },
    why: {
      en: 'Two models can share a blind spot. Hold the examples fixed and compare separate human judgments, including answers that avoid the question. Report who supplied each set of labels.',
      zh: '两个模型可能共享盲点。固定样本，另外收集人的判断，把回避问题的回答也纳入。报告每组标签由谁给出。',
    },
  },
  flashattention: {
    claim: {
      en: 'Tiling can reduce memory traffic while preserving dense attention up to rounding.',
      zh: '分块能减少数据搬运，同时在舍入精度内保留稠密注意力结果。',
    },
    overreach: {
      en: 'The tiled algorithm gets its speed by skipping low-scoring key–query pairs.',
      zh: '分块算法通过跳过低分的键和查询组合来提速。',
    },
    why: {
      en: 'Track the running maximum, denominator and weighted sum. Each block contributes after rescaling. The dense calculation still visits every allowed pair. Dropping pairs changes the operation.',
      zh: '跟踪运行中的最大值、分母和加权和。每一块都在重新缩放后贡献数值。稠密计算仍遍历所有允许的组合。丢掉一些组合会改变算子。',
    },
  },
  react: {
    claim: {
      en: 'A completed shopping task can require satisfying every requested attribute.',
      zh: '购物任务可能要求所有指定属性都满足才算完成。',
    },
    overreach: {
      en: 'High average attribute overlap implies that most tasks are completed exactly.',
      zh: '属性平均重合度高，就说明大多数任务都完全达标。',
    },
    why: {
      en: 'Miss one required attribute on every order. The average fraction matched may look high while no order passes the all-conditions check. Inspect the success definition first.',
      zh: '每笔订单都漏掉一个必需属性。平均匹配比例可能很高，却没有一单通过全部条件。先核对成功的定义。',
    },
  },
  'fast-inference-transformers-speculative-decoding': {
    claim: {
      en: 'Correct acceptance and correction steps can preserve the target sampling distribution.',
      zh: '正确的接纳和修正步骤能保留目标采样分布。',
    },
    overreach: {
      en: 'Preserving the target distribution guarantees the same sentence on each run.',
      zh: '保留目标分布就能保证每次运行生成相同的句子。',
    },
    why: {
      en: 'Two draws from the same distribution may disagree. The equality is about the probability assigned to each outcome. A matching transcript is a much stronger requirement.',
      zh: '同一分布抽两次也可能不同。这里相等的是每种结果被分到的概率。要求逐字输出相同要强得多。',
    },
  },
  toolformer: {
    claim: {
      en: 'The filter rewards a tool result that lowers loss on subsequent tokens.',
      zh: '筛选规则偏好能降低后续词元损失的工具结果。',
    },
    overreach: {
      en: 'The filter directly measures whether the call was worth the response time.',
      zh: '这项筛选直接衡量了调用收益是否值得等待。',
    },
    why: {
      en: 'Imagine two tools returning the same text at different speeds. Their prediction losses can be identical. A latency-aware choice would need a separate cost term.',
      zh: '想象两个工具速度不同，返回的文字相同。它们的预测损失可以完全一致。要把耗时纳入选择，需要另加成本项。',
    },
  },
  'lost-middle': {
    claim: {
      en: 'Keeping a fact inside the context window can still leave its retrieval sensitive to position.',
      zh: '事实留在上下文窗口里，能否找回它仍可能受位置影响。',
    },
    overreach: {
      en: 'Support for a longer window implies equal use of every position.',
      zh: '支持更长的窗口，意味着各个位置的信息都能同样充分地被利用。',
    },
    why: {
      en: 'Move the one relevant document through a fixed set of distractors. The token budget can remain constant while answer accuracy changes. Capacity and access need separate measurements.',
      zh: '让唯一相关的文档在一组固定干扰文档中移动。词元预算可以保持不变，答对率却会变化。容量和取用能力要分开测。',
    },
  },
  'direct-preference-optimization': {
    claim: {
      en: 'The pairwise objective depends on how the policy changes relative to a reference.',
      zh: '成对偏好目标取决于策略相对参考模型发生了什么变化。',
    },
    overreach: {
      en: 'Winning the preference comparison proves that the selected summary includes every key fact.',
      zh: '赢得偏好比较，就证明入选摘要包含每个关键事实。',
    },
    why: {
      en: 'Both candidates can omit the same event. The judge may reasonably prefer one wording over the other and still leave the omission undetected. Check coverage against the source.',
      zh: '两份摘要可能都漏掉同一件事。评委完全可以合理地偏好某种写法，却没发现遗漏。覆盖度要对着原文核查。',
    },
  },
  qlora: {
    claim: {
      en: 'Quantizing the frozen base can lower the memory budget for adapter training.',
      zh: '量化冻结的基础模型可以降低适配器训练的内存需求。',
    },
    overreach: {
      en: 'The storage comparison establishes equivalence to updating every weight at full precision.',
      zh: '存储格式对照证明了它与全精度更新全部权重等效。',
    },
    why: {
      en: 'Both compared rows train adapters. To assess full tuning, add a matched run that updates the base weights and compare the same tasks at the same model size.',
      zh: '对照的两行都训练适配器。要评价全量微调，还得增加一个更新基础权重的匹配实验，在相同模型大小和任务上比较。',
    },
  },
  'tree-thoughts': {
    claim: {
      en: 'Keeping several candidate thoughts can rescue a route that a greedy choice loses.',
      zh: '保留多个候选思路，有机会找回贪心选择会丢掉的路线。',
    },
    overreach: {
      en: 'The best search width on the arithmetic game transfers directly to other tasks.',
      zh: '算术游戏中最好的搜索宽度可以直接用于其他任务。',
    },
    why: {
      en: 'Each extra branch buys another candidate at the cost of calls and evaluation. The payoff depends on how well the evaluator ranks partial solutions in that task.',
      zh: '每多一条分支，就多一个候选，也要多付调用和评估成本。值不值得，取决于评估器在这项任务上判断半成品的能力。',
    },
  },
  'let-s-verify-step-step': {
    claim: {
      en: 'A verifier can help select a correct solution from a set of proposed solutions.',
      zh: '验证器能帮助从一批候选解中挑出正确解。',
    },
    overreach: {
      en: 'A product of step scores is a calibrated probability of a complete proof being correct.',
      zh: '把步骤分数相乘，就得到了整份证明正确的校准概率。',
    },
    why: {
      en: 'A later line can inherit an earlier mistake. The scores may be dependent, and adding extra factors also changes the product. Check reliability against complete labeled solutions of different lengths.',
      zh: '后一行可能继承前面的错误。各步分数可能相关，多乘几项也会改变乘积。要用不同长度、标过整体对错的解答检验可靠性。',
    },
  },
  'efficient-memory-management-large-language': {
    claim: {
      en: 'Paging can increase the fraction of cache capacity occupied by live tokens.',
      zh: '分页可以提高缓存容量中实际存放有效词元的比例。',
    },
    overreach: {
      en: 'The occupancy increase gives the reduction in time to the first token.',
      zh: '占用率提高多少，首个词元的等待时间就缩短多少。',
    },
    why: {
      en: 'Occupancy divides live storage by available cache. A user also waits in a queue and for the prompt to be processed. Time those stages before making a latency claim.',
      zh: '占用率用有效存储量除以可用缓存量。用户还要等排队和提示处理。先给这些阶段计时，才能讨论时延。',
    },
  },
  mamba: {
    claim: {
      en: 'An input-dependent step can change how much old state a selective model retains.',
      zh: '依赖输入的步长能改变选择性模型保留多少旧状态。',
    },
    overreach: {
      en: 'A fixed-size state preserves a recoverable copy of each earlier token.',
      zh: '固定大小的状态为每个历史词元保留一份可恢复的副本。',
    },
    why: {
      en: 'Follow the coefficient on the old state through several updates. It can shrink repeatedly while new inputs enter. The state summarizes history, and a particular detail can disappear.',
      zh: '沿着几次更新跟踪旧状态的系数。新输入不断加入时，这个系数可能反复缩小。状态概括了历史，某个具体细节可能消失。',
    },
  },
  'swe-bench': {
    claim: {
      en: 'A patch may apply cleanly and still fail the issue’s tests.',
      zh: '补丁能顺利应用，仍然可能过不了这个问题的测试。',
    },
    overreach: {
      en: 'A clean patch application counts as a resolved repository issue.',
      zh: '只要补丁应用成功，仓库里的问题就算解决了。',
    },
    why: {
      en: 'Applying a patch checks that the edit fits the files. The benchmark then checks required behavior and regressions. A change can pass the first gate while failing the next.',
      zh: '应用补丁检查改动能不能落到文件里。基准接着还会检查要求的行为和回归情况。第一关能过，后面仍可能失败。',
    },
  },
  'generative-agents': {
    claim: {
      en: 'Believable interview answers are evidence about perceived plausibility.',
      zh: '访谈回答听来可信，为感知到的合理性提供了证据。',
    },
    overreach: {
      en: 'A convincing recollection establishes that the agent witnessed the event.',
      zh: '回忆说得让人信服，就证明智能体见过那件事。',
    },
    why: {
      en: 'Compare the recollection with the event log. A plausible detail can have no matching observation. The interview rating measures the listener’s response to the account.',
      zh: '把回忆和事件记录对照。一个合理的细节也可能找不到对应观察。访谈评分衡量的是听者对叙述的反应。',
    },
  },
  'deepseek-r1': {
    claim: {
      en: 'A majority over many answers can score differently from a single sampled answer.',
      zh: '多次作答后取多数，与只采样一次可能得到不同分数。',
    },
    overreach: {
      en: 'The voting score directly measures the accuracy of one sampled response.',
      zh: '投票得分直接衡量了一次采样回答的准确率。',
    },
    why: {
      en: 'Keep the training recipe fixed and write the number of draws next to each score. A vote combines many draws. Changing the model version as well would add another difference.',
      zh: '固定训练方案，在每个分数旁写下采样次数。投票汇集了多次结果。如果还更换模型版本，就又多了一个差别。',
    },
  },
} satisfies Record<string, EvidenceCheck>;
