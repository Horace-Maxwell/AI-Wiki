import type { Bilingual } from '../lib/types';

const t = (en: string, zh: string): Bilingual => ({ en, zh });
const choice = (en: string, zh: string, reason: string, why: string) => ({
  label: t(en, zh),
  feedback: t(reason, why),
});
export type Scenario =
  | 'proposal'
  | 'validation'
  | 'hours'
  | 'prices'
  | 'slope'
  | 'reward'
  | 'center'
  | 'rank'
  | 'canary'
  | 'scale'
  | 'seeds'
  | 'shift';
interface Challenge {
  scene: Scenario;
  aim: Bilingual;
  prompt: Bilingual;
  choices: ReturnType<typeof choice>[];
  answer: number;
  practice: Bilingual;
  link: string;
  sources: [string, string][];
}
export const challenges: Record<string, Challenge> = {
  'foundations-1': {
    scene: 'proposal',
    aim: t('What can you learn from a research proposal?', '一份研究提案能证明什么？'),
    prompt: t(
      'Which statement does the Dartmouth proposal support?',
      '达特茅斯提案能支持哪种说法？',
    ),
    choices: [
      choice(
        'The meeting ended in 1955.',
        '会议在 1955 年结束。',
        'August 31, 1955 dates the proposal. The opening sentence looks ahead to the following summer.',
        '1955 年 8 月 31 日是提案的落款日期。第一句话谈的是第二年夏天的安排。',
      ),
      choice(
        'The authors planned a study for summer 1956.',
        '作者计划在 1956 年夏天开展研究。',
        'The authors dated their plan in August 1955. They asked for two months the following summer. You’d need another record to check how long it actually ran.',
        '作者在 1955 年 8 月写下计划，打算第二年夏天研究两个月。实际持续多久，还得查其他记录。',
      ),
      choice(
        'The team had proved machines could simulate all learning.',
        '团队已证明机器能模拟一切学习。',
        'The authors put that forward as a conjecture to investigate. Look for the words “conjecture” and “attempt” in the opening lines.',
        '作者把它当作有待研究的猜想。开头的 conjecture 和 attempt 分别表示“猜想”和“尝试”。',
      ),
    ],
    answer: 1,
    practice: t('Compare plan and meeting', '对照提案和会议'),
    link: 'history/#dartmouth-proposal',
    sources: [
      [
        'McCarthy et al. · 1955',
        'https://www-formal.stanford.edu/jmc/history/dartmouth/dartmouth.html',
      ],
    ],
  },
  'foundations-2': {
    scene: 'validation',
    aim: t('Why keep a final exam under wraps?', '为什么要把最后一份考卷藏起来？'),
    prompt: t(
      'You picked the most accurate of three models on the same 100 examples. How should you estimate its accuracy now?',
      '你用同一批 100 个样本挑出了最准的模型。现在怎么估计它的准确率？',
    ),
    choices: [
      choice(
        'Quote the winning score.',
        '直接报最高分。',
        'A few lucky guesses can win a close race. Selecting the winner on this set can make its score look too good.',
        '多猜对几题就可能胜出。用来选冠军的这批题，容易把冠军的成绩估得太高。',
      ),
      choice(
        'Run the winner again on the same examples.',
        '让它重做这批题。',
        'Even a repeatable score can flatter the winner. Those examples already helped you choose it.',
        '即使每次都拿同样的分数，也可能偏高。这批题已经影响了你选哪一个模型。',
      ),
      choice(
        'Freeze the choice and use fresh, representative examples.',
        '固定选择，用没见过且有代表性的样本测试。',
        'Keeping the test separate checks how your choice travels to new examples. There is still sampling noise. If you tune again, the new set becomes part of selection too.',
        '单独留一批题可以看它遇到新样本时的表现。分数仍有抽样误差。若根据分数又改模型，新题也参与了选择。',
      ),
    ],
    answer: 2,
    practice: t('Fit a curve to noisy points', '用曲线拟合带噪声的点'),
    link: 'labs/overfitting/',
    sources: [['Cawley & Talbot · 2010', 'https://www.jmlr.org/papers/v11/cawley10a.html']],
  },
  'foundations-3': {
    scene: 'hours',
    aim: t('How do you check a fluent answer?', '回答很流畅，怎样核对它的说法？'),
    prompt: t(
      'A bot says the library closes at eight tonight. Which check would you trust most?',
      '聊天机器人说图书馆今晚八点关门。你最信哪种核对方法？',
    ),
    choices: [
      choice(
        'Read today’s notice for this branch.',
        '查这家分馆今天的公告。',
        'The dated notice for this branch says six. A regular schedule can miss a special closing. Check the branch, date and exception before leaving.',
        '这家分馆当天的公告写着六点。常规时间表可能漏掉临时调整，出门前要核对分馆、日期和例外安排。',
      ),
      choice(
        'Ask the same bot three times.',
        '把同一个问题连问三遍。',
        'A model can repeat a mistake consistently. The three answers may all draw on the same old schedule.',
        '模型可能稳定地重复同一处错误。三次回答可能都来自同一份旧时间表。',
      ),
      choice(
        'Choose the answer with more detail.',
        '信细节更多的回答。',
        'An exact time is easy to invent. Find a source that applies to tonight and to this branch.',
        '报出一个精确时间很容易。要找的是针对今晚、针对这家分馆的资料。',
      ),
    ],
    answer: 0,
    practice: t('Trace a claim to a document', '追查回答的出处'),
    link: 'explainers/retrieval/',
    sources: [['TruthfulQA · 2022', 'https://aclanthology.org/2022.acl-long.229/']],
  },
  'mathematics-1': {
    scene: 'prices',
    aim: t(
      'What does a single entry in a matrix product buy?',
      '矩阵乘积里的一个数，能给哪张订单结账？',
    ),
    prompt: t(
      'Order A has two pens and three pads. What is its total at shop Y?',
      '订单 A 买两支笔、三本便笺。在 Y 店要付多少？',
    ),
    choices: [
      choice(
        '$13',
        '13 美元',
        'That buys the same basket at X. Pick column Y for this shop, then pair each item with its own price.',
        '这是在 X 店的花费。先选 Y 列，再把每件商品的数量和单价配好。',
      ),
      choice(
        '$14',
        '14 美元',
        'Two pens at $4 plus three pads at $2 gives 2 × 4 + 3 × 2 = 14. One entry of the product prices one basket at one shop.',
        '两支笔每支 4 美元，三本便笺每本 2 美元。2 × 4 + 3 × 2 = 14。乘积的每一项都给一张订单在一家店结账。',
      ),
      choice(
        '$16',
        '16 美元',
        'This swaps the counts. Keep the pen and pad order fixed in both tables. The pen price multiplies two.',
        '这里把件数对调了。两张表里的笔和便笺都要按相同次序排列。笔的单价该乘 2。',
      ),
    ],
    answer: 1,
    practice: t('Move a point with a matrix', '用矩阵移动一个点'),
    link: 'study/linear/',
    sources: [
      [
        'Interactive Linear Algebra · §3.4',
        'https://textbooks.math.gatech.edu/ila/matrix-multiplication.html',
      ],
    ],
  },
  'mathematics-2': {
    scene: 'slope',
    aim: t('How can one weight change a loss twice?', '一个权重怎么会从两条路影响损失？'),
    prompt: t(
      'At w = 2, what is the slope of L = (w − 3)² + 3w?',
      '当 w = 2 时，L = (w − 3)² + 3w 的斜率是多少？',
    ),
    choices: [
      choice(
        '−2',
        '−2',
        'That is the slope through the square alone. Increasing w also increases the linear term, three units per unit of w.',
        '这是平方项单独贡献的斜率。w 每增加 1，线性项还会增加 3。',
      ),
      choice(
        '3',
        '3',
        'The straight branch contributes 3. The square is falling here, so that branch offsets some of the rise.',
        '直线分支贡献 3。平方项此处正在下降，抵消了一部分上升。',
      ),
      choice(
        '1',
        '1',
        'Both branches use the same w. Their slopes add to 2(w − 3) + 3 = −2 + 3 = 1. A small step left lowers L.',
        '两条路用了同一个 w。把两边的斜率相加，得到 2(w − 3) + 3 = −2 + 3 = 1。往左挪一点会让 L 下降。',
      ),
    ],
    answer: 2,
    practice: t('Check a gradient in Python', '用 Python 核对梯度'),
    link: 'explainers/backpropagation/?step=dh',
    sources: [
      [
        'Dive into Deep Learning · §4.3',
        'https://d2l.ai/chapter_multilayer-perceptrons/backprop.html',
      ],
    ],
  },
  'mathematics-3': {
    scene: 'reward',
    aim: t('How far should a new reward move your estimate?', '拿到一次奖励，原来的估计该改多少？'),
    prompt: t(
      'Start at Q = 2. Collect 1, discount the best next value by ½, then move halfway to the target. Where does Q land?',
      '从 Q = 2 出发，拿到奖励 1。下一步最好的值打五折，再向目标走一半。新的 Q 是多少？',
    ),
    choices: [
      choice(
        '3',
        '3',
        'The larger next value is 6. The target is 1 + 0.5 × 6 = 4. With learning rate 0.5 the estimate moves from 2 to 3.',
        '下一步较大的值是 6。目标等于 1 + 0.5 × 6 = 4。学习率为 0.5，估计从 2 走到了 3。',
      ),
      choice(
        '4',
        '4',
        'That is the target. You would reach it in one update at a learning rate of 1. Here you only cover half the gap.',
        '这是目标值。学习率等于 1 才能一步到达，这次只走一半。',
      ),
      choice(
        '1.5',
        '1.5',
        'Moving toward the immediate reward alone would give 1.5. This transition has a next move, so include its discounted value.',
        '只看眼前奖励会得到 1.5。这里还可以再走一步，得把下一步打折后的价值也算进去。',
      ),
    ],
    answer: 0,
    practice: t('Play both update rules', '比较两种更新规则'),
    link: 'explainers/rewards/',
    sources: [
      ['Watkins & Dayan · 1992, §2', 'https://www.gatsby.ucl.ac.uk/~dayan/papers/cjch.pdf#page=3'],
    ],
  },
  'engineering-1': {
    scene: 'center',
    aim: t('Can a simple average leak test data?', '算个均值也会泄漏测试数据吗？'),
    prompt: t(
      'Center each value by subtracting the training mean. What should the held-out 10 become?',
      '每个值都减去训练集的均值来做中心化。留作测试的 10 会变成多少？',
    ),
    choices: [
      choice(
        '0',
        '0',
        'Using the only test value as its own mean would erase the very difference you want to measure. Keep the training rule fixed.',
        '用唯一的测试值做自己的均值，就抹掉了本来想测的差异。应固定训练时学到的规则。',
      ),
      choice(
        '6',
        '6',
        'The training mean is (2 + 4 + 6) / 3 = 4. Subtract that same 4 from the new value. The test set never gets to move the center.',
        '训练集的均值为 (2 + 4 + 6) / 3 = 4。新值也减去 4。测试集的取值不会改变中心。',
      ),
      choice(
        '4.5',
        '4.5',
        'A mean of 5.5 includes the test value 10. Now that value can change the training inputs, even without its label.',
        '均值 5.5 把测试值 10 算进去了。即使没有标签，它也能改变训练时看到的输入。',
      ),
    ],
    answer: 1,
    practice: t('Split a table for testing', '给一张表划分测试集'),
    link: 'projects/tabular/',
    sources: [
      ['scikit-learn · §11.2', 'https://scikit-learn.org/1.7/common_pitfalls.html#data-leakage'],
    ],
  },
  'engineering-2': {
    scene: 'rank',
    aim: t('What gets lost in the first four results?', '只看前四个搜索结果会漏掉什么？'),
    prompt: t(
      'Six documents are relevant in all. Three appear in the top four. What are precision and recall at four, in that order?',
      '一共有六篇相关文档，排在前四名的有三篇。前四名的精确率和召回率依次是多少？',
    ),
    choices: [
      choice(
        '75% · 50%',
        '75% · 50%',
        'Of the four returned, three are useful. Of the six useful, three came back. The same three hits give 3/4 precision and 3/6 recall.',
        '拿回四篇，三篇有用。有用的共六篇，拿回了三篇。同样的三次命中，精确率是 3/4，召回率是 3/6。',
      ),
      choice(
        '50% · 75%',
        '50% · 75%',
        'The denominators are reversed. Precision asks about the returned set first. Recall asks about all relevant documents.',
        '两个分母用反了。精确率先看拿回的集合，召回率看全部相关文档。',
      ),
      choice(
        '75% · 75%',
        '75% · 75%',
        'Both fractions here divide by four. To find recall, include the relevant documents left out of the top four in the denominator.',
        '这里两个数都除以了 4。召回率的分母还得算上没进前四的相关文档。',
      ),
    ],
    answer: 0,
    practice: t('Change the retrieval cutoff', '改变检索条数'),
    link: 'labs/retrieval/',
    sources: [
      [
        'Precision',
        'https://scikit-learn.org/1.7/modules/generated/sklearn.metrics.precision_score.html',
      ],
      [
        'Recall',
        'https://scikit-learn.org/1.7/modules/generated/sklearn.metrics.recall_score.html',
      ],
    ],
  },
  'engineering-3': {
    scene: 'canary',
    aim: t(
      'How can a healthy average hide a bad release?',
      '整体指标看着正常，新版本怎么还会出问题？',
    ),
    prompt: t(
      'Your rule says to roll back if more than 5% of the first 100 requests to the new version fail. What do you do?',
      '约定新版本头 100 次请求的失败率超过 5% 就回滚。现在该怎么做？',
    ),
    choices: [
      choice(
        'Expand. Only 0.2% failed overall.',
        '扩大流量，总失败率仅 0.2%。',
        'The older version handled 9,900 requests. It dilutes the 20 errors in the new version when you pool the two.',
        '旧版处理了 9,900 次请求。两组合并后，新版的 20 次错误就被稀释了。',
      ),
      choice(
        'Wait for another 100 requests.',
        '再等 100 次请求。',
        'The pre-agreed window has closed. Extending it after seeing the outcome changes the decision rule.',
        '事先约好的观察期已经结束。看了结果再延长观察期就改变了决策规则。',
      ),
      choice(
        'Roll back. The new version failed 20%.',
        '回滚，新版本的失败率为 20%。',
        'The new version failed 20 times in 100 requests. Its 20% crosses the 5% limit. Record the errors and investigate the cause separately.',
        '新版本在 100 次请求中失败了 20 次。20% 超过 5% 的界限。记录这些错误，另行排查原因。',
      ),
    ],
    answer: 2,
    practice: t('Test a model service', '测试模型服务'),
    link: 'projects/model-service/',
    sources: [
      [
        'The Site Reliability Workbook · Fig. 16-3',
        'https://sre.google/workbook/canarying-releases/',
      ],
    ],
  },
  'research-1': {
    scene: 'scale',
    aim: t('Where does the square root in attention come from?', '注意力公式里为什么有平方根？'),
    prompt: t(
      'A query and key have 16 components each. Their dot product is 8. What number enters softmax for this unmasked pair?',
      '查询和键各有 16 个分量，点积是 8。在没有遮挡时，这一对送进 softmax 的值是多少？',
    ),
    choices: [
      choice(
        '8',
        '8',
        'This is the raw dot product. In scaled attention it still needs to be divided by the square root of the key width.',
        '这是原始点积。在缩放点积注意力中，还要除以键维度的平方根。',
      ),
      choice(
        '0.5',
        '0.5',
        'That divides by the full width. With independent, zero-mean, unit-variance components the sum has variance 16 and standard deviation 4.',
        '这里除以了整个维度。若各分量相互独立、均值为零、方差为 1，和的方差为 16，标准差为 4。',
      ),
      choice(
        '2',
        '2',
        '8 / √16 = 2. Under independent, zero-mean, unit-variance components the dot product has standard deviation √16. Scaling controls that spread. The probability also depends on the other keys.',
        '8 / √16 = 2。若各分量相互独立、均值为零、方差为 1，点积的标准差就是 √16。缩放控制了分数的离散程度。概率还受其他键影响。',
      ),
    ],
    answer: 2,
    practice: t('Inspect one attention head', '观察一个注意力头'),
    link: 'explainers/transformer/',
    sources: [['Attention Is All You Need · §3.2.1', 'https://arxiv.org/pdf/1706.03762#page=4']],
  },
  'research-2': {
    scene: 'seeds',
    aim: t('Does the gain survive another run?', '换个随机种子，优势还在吗？'),
    prompt: t(
      'Within each seed only the new component changes. What do the three paired accuracy runs show?',
      '每个随机种子下只改变一个组件。三对准确率结果说明了什么？',
    ),
    choices: [
      choice(
        'It wins every time.',
        '新组件每次都赢。',
        'Check seed 2. Its score falls from 81% to 80% when the component is added.',
        '看种子 2。加上组件后，准确率从 81% 降到了 80%。',
      ),
      choice(
        'The mean change is +1 point. One pair got worse.',
        '平均提高 1 个百分点，有一对变差了。',
        'The paired changes are +2, −1 and +2 percentage points. Their mean is +1. Three pairs tell us about these runs. More runs and splits would help estimate uncertainty.',
        '配对差分别是 +2、−1 和 +2 个百分点，均值是 +1。三对结果能描述这几次运行。增加运行次数和数据划分有助于估计不确定性。',
      ),
      choice(
        'It gained 4 points, from 79% to 83%.',
        '从 79% 涨到 83%，提高 4 个百分点。',
        'Those scores came from different seeds. Comparing extremes mixes the change in the component with the change in the run.',
        '这两个分数来自不同种子。拿最低和最高的比，把组件的变化和运行之间的变化混在了一起。',
      ),
    ],
    answer: 1,
    practice: t('Run a reproduction study', '动手复现实验'),
    link: 'projects/reproduction/',
    sources: [['Bouthillier et al. · 2021', 'https://arxiv.org/abs/2103.03098']],
  },
  'research-3': {
    scene: 'shift',
    aim: t('What result would change your mind?', '什么样的结果会让你改变判断？'),
    prompt: t(
      'You predicted at least 90% accuracy on this locked set from a new camera. Which result tests that prediction?',
      '你预言模型在这份封存的新相机测试集上准确率至少有 90%。哪项结果能检验这个预言？',
    ),
    choices: [
      choice(
        'The frozen model gets 84% on camera C.',
        '固定的模型在相机 C 上得到 84%。',
        'C was reserved in advance. Its observed 84% misses the stated 90% target on this set. This alone cannot tell us why, or predict performance on every camera.',
        'C 的样本事先留出。实测 84%，没达到这份测试集上的 90% 目标。仅凭它还找不到原因，也无法推知在所有相机上的表现。',
      ),
      choice(
        'It gets 96% on the training images.',
        '训练图片上的准确率是 96%。',
        'Those pictures come from familiar cameras. They cannot settle the question about C.',
        '这些图片来自熟悉的相机，无法回答 C 上的问题。',
      ),
      choice(
        'After tuning on C, it gets 94% on the same images.',
        '用 C 调参，再在同一批图片上得到 94%。',
        'The model now depends on the test set. To study transfer again, specify another unseen camera and a new test before tuning.',
        '调过的模型已经依赖这份测试集。若要再研究迁移，先指定另一台未见过的相机和新的测试方案。',
      ),
    ],
    answer: 0,
    practice: t('Compare subgroup scores', '对照各分组成绩'),
    link: 'study/evidence/',
    sources: [['WILDS · 2021', 'https://arxiv.org/abs/2012.07421']],
  },
};

export const scenarioText: Record<Scenario, Bilingual> = {
  proposal: t(
    'Dated August 1955. The document proposes research in summer 1956.',
    '落款是 1955 年 8 月，文件提议在 1956 年夏天开展研究。',
  ),
  validation: t(
    'On the shared set A scored 88%, B 90% and C 87%. Fresh test scores are sealed.',
    '同一批题上 A 得 88%，B 得 90%，C 得 87%。新题分数尚未揭晓。',
  ),
  hours: t(
    'For branch A the bot says 20:00. The regular schedule and tonight’s notice are available.',
    '机器人说 A 分馆 20:00 闭馆。可以查常规时间表和今天的公告。',
  ),
  prices: t(
    'Pens then pads. Order A has 2 and 3, order B has 1 and 4. Shop X charges $2 and $3, shop Y charges $4 and $2.',
    '先笔后便笺。A 买 2 支和 3 本，B 买 1 支和 4 本。X 店单价为 2 和 3 美元，Y 店为 4 和 2 美元。',
  ),
  slope: t(
    'One weight w = 2 feeds both branches. Add the square (w − 3)² to 3w to get the loss L.',
    '同一权重 w = 2 进入两个分支。把平方项 (w − 3)² 与 3w 相加得到损失 L。',
  ),
  reward: t(
    'Q = 2, immediate reward 1. In the next state the two action values are 6 and 3. Discount and learning rate both equal 0.5.',
    'Q = 2，即时奖励 1。下一状态两个动作的值为 6 和 3，折扣和学习率均为 0.5。',
  ),
  center: t('Training inputs 2, 4 and 6. Test input 10.', '训练输入为 2、4、6。测试输入为 10。'),
  rank: t(
    'Results 1, 3, 4, 6, 7 and 8 are relevant. Return the first four.',
    '第 1、3、4、6、7、8 条相关。先返回前四条。',
  ),
  canary: t(
    'Old version, zero failures in 9,900 requests. New version, 20 failures in 100 requests.',
    '旧版 9,900 次请求无失败。新版 100 次请求中有 20 次失败。',
  ),
  scale: t(
    'A dot product of 8 with key width 16. Divide the dot product by the square root of the key width.',
    '点积 8，键维度 16。把点积除以键维度的平方根。',
  ),
  seeds: t(
    'Base and modified accuracy for each seed, in percent. First 79 and 81, second 81 and 80, third 81 and 83.',
    '逐对列出基线和修改后的准确率。第一对 79% 和 81%，第二对 81% 和 80%，第三对 81% 和 83%。',
  ),
  shift: t(
    'Training on cameras A and B, 96%. Evaluate the fixed model on C, 84%. The target is at least 90%.',
    '在相机 A、B 上训练，准确率 96%。固定模型，在 C 上测得 84%。目标为至少 90%。',
  ),
};
export const finish: Record<string, { project: string; task: Bilingual }> = {
  foundations: {
    project: 'text-classification',
    task: t(
      'Test the message filter on two new messages. Explain one mistake and name a missing clue.',
      '给短信过滤器两条新消息。解释一次误判，指出缺了哪种线索。',
    ),
  },
  mathematics: {
    project: 'reinforcement-learning',
    task: t(
      'Follow one robot move. Compute the update by hand, then check the same cell in the program.',
      '跟着机器人走一步。手算一次更新，再和程序中同一格的值核对。',
    ),
  },
  engineering: {
    project: 'model-service',
    task: t(
      'Add one invalid request to the test suite. Specify which warning would send you back to the old version.',
      '给自动测试加一条无效请求。写出哪个警告会触发回滚。',
    ),
  },
  research: {
    project: 'reproduction',
    task: t(
      'Compare two methods across runs. Report the spread and name one condition under which your conclusion might reverse.',
      '让两种方法多跑几次。报告结果的波动，写出一种可能让结论反转的条件。',
    ),
  },
};
