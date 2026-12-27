import type { Locale } from '../lib/types';

type Pair = [string, string];
type Stop = [string, Pair, Pair];
type Trail = { idea: Pair; stops: [Stop, Stop, Stop]; question: Pair; answer: Pair };
const t = (en: string, zh: string): Pair => [en, zh];
const s = (href: string, en: string, zh: string, line: string, zhLine: string): Stop => [
  href,
  t(en, zh),
  t(line, zhLine),
];
const trail = (idea: Pair, a: Stop, b: Stop, c: Stop, question: Pair, answer: Pair): Trail => ({
  idea,
  stops: [a, b, c],
  question,
  answer,
});

// Each stop has one concrete task with an address in this edition. Keep
// links independent of a reader's progress, language and saved searches.
const routes: Record<string, Trail> = {
  '': trail(
    t(
      'How does a computer learn from a wrong guess? Follow one number from a cup of lemonade to the first update of a language model.',
      '计算机猜错以后怎么学？跟着一个数，从一杯柠檬水走到语言模型第一次更新。',
    ),
    s(
      'learn/what-ai-does/',
      'Make a prediction',
      '做一次预测',
      'At 28 degrees, three cups per degree gives 84 cups. Compare the line with the five days of sales.',
      '28 度，每度三杯，预测 84 杯。把直线和五天的实际销量对照起来。',
    ),
    s(
      'learn/loss/',
      'Measure the miss',
      '量一量误差',
      'A miss of four contributes sixteen to squared error. What happens if the miss halves?',
      '误差为四，平方就是十六。误差减半后呢？',
    ),
    s(
      'explainers/train-gpt/?step=backprop',
      'Trace the correction',
      '追踪一次修正',
      'A language model scores the next word. Follow a loss backwards to the weights that produced the scores.',
      '语言模型给下一个词打分。沿着损失往回找，看看哪些权重参与了打分。',
    ),
    t(
      'If the model fits those five days exactly, do we know tomorrow’s sales?',
      '模型正好拟合这五天，明天的销量就能确定吗？',
    ),
    t(
      'No. Rain, a holiday or simply different customers could change the outcome. Keep fresh days for testing.',
      '不能。下雨、放假或换了一批顾客，结果都可能不同。留一些新日期做测试。',
    ),
  ),
  catalogue: trail(
    t(
      'Pick a decision you want to understand. Suppose you have to classify a new dot on a map. Two methods can agree for entirely different reasons.',
      '从一个实际判断开始。在图上放一个新点，两个方法可能给它分到同一类，理由却完全不同。',
    ),
    s(
      'wiki/knn/#diagram',
      'Ask nearby points',
      '问附近的点',
      'Watch which neighbours get a vote. A small move can bring a new voter into range.',
      '看哪些邻居能投票。稍微移动一下，就可能有新的邻居入选。',
    ),
    s(
      'wiki/decision-trees/#diagram',
      'Ask a sequence of questions',
      '依次问几个问题',
      'Follow a point through one threshold at a time. Watch for the first split that changes the path.',
      '每次过一个阈值，跟着点往下走。找出最先改变路径的分叉。',
    ),
    s(
      'wiki/train-test-splits/',
      'Compare fairly',
      '公平比较',
      'Give both fitted models exactly the same unseen points. Keep those points out of the choices you make while training.',
      '给两个训练好的模型同一批未见点。训练时作选择，先别看这些点。',
    ),
    t(
      'Which method can change its prediction when you change only the number of voting neighbours?',
      '只改参与投票的邻居数，哪个方法可能改变预测？',
    ),
    t(
      'k-nearest neighbours. A fitted decision tree follows its stored split rules and never takes that vote.',
      'k 近邻。训练好的决策树沿着已存下的分裂规则走，没有邻居投票这一步。',
    ),
  ),
  courses: trail(
    t(
      'Before choosing a linear algebra course, try to explain one cell of a matrix product. The first step you cannot explain tells you where to start.',
      '挑一门线性代数课之前，先试着讲清矩阵乘积中的一个格子。第一个讲不清的地方就是起点。',
    ),
    s(
      'learn/dot-product/',
      'Score a drink',
      '给饮料打分',
      'Match two preferences to two flavours. Multiply in pairs and add.',
      '两项偏好对上两种味道。成对相乘，再加起来。',
    ),
    s(
      'learn/matrices/',
      'Repeat across a table',
      '把计算铺成表',
      'Select 14 and find its customer row and drink column. Write down the two products.',
      '选中 14，找到对应的顾客行和饮料列，写出两个乘积。',
    ),
    s(
      'courses/#course-mit-18-06',
      'Find a course',
      '找一门课',
      'Use the MIT 18.06 entry to continue from a numerical recipe to the linear transformation behind it.',
      '从 MIT 18.06 条目继续，看看数字计算背后的线性变换。',
    ),
    t(
      'A row has three entries. Can you multiply it by a column with only two?',
      '一行有三项，能直接和只有两项的一列做矩阵乘法吗？',
    ),
    t(
      'The inner dimensions must agree. A third row entry would have no partner. Check the feature order as well as the length.',
      '内维必须一致。第三项找不到配对。长度对上以后还要检查特征顺序。',
    ),
  ),
  edition: trail(
    t(
      'What does a coverage count tell you? Try checking one item at three different levels.',
      '覆盖数字说明了什么？挑一项，从三个层次核对。',
    ),
    s(
      'wiki/transformer/',
      'Count a topic',
      '核对主题',
      'Switch languages on the Transformer article. The stable address after the language code identifies one topic in both languages.',
      '在 Transformer 文章里切换语言。语言代码之后的路径不变，中英文对应同一主题。',
    ),
    s(
      'papers/attention-all-you-need/#finding-1',
      'Check a finding',
      '核对论点',
      'Follow the first research finding to its evidence. Count what you have actually read.',
      '从第一项研究结果追到原文证据。分清自己实际读过哪些材料。',
    ),
    s(
      'projects/reproduction/',
      'Reproduce a claim',
      '复现一项结论',
      'A separate program and a recorded result give another kind of evidence. Match the evaluation conditions.',
      '另行运行程序、记录结果，会得到另一种证据。还要对齐评测条件。',
    ),
    t(
      'Do two language versions and a reading guide count as three independent encyclopedia topics?',
      '两种语言的正文加一份论文导读，算三个独立百科主题吗？',
    ),
    t(
      'One topic has two articles. Research guides are tracked separately. Coverage alone cannot certify a translation or a result.',
      '一个主题有两篇正文。论文导读另计。覆盖数量本身无法证明翻译或结果正确。',
    ),
  ),
  explainers: trail(
    t(
      'Take the same short sentence through three experiments. Follow where the information comes from, what gets stored and what changes during learning.',
      '让同一句短句穿过三个实验。看信息从哪里来、哪些会存下来、学习时什么会改变。',
    ),
    s(
      'explainers/transformer/',
      'Read',
      '读取',
      'Compare two keys for one query. Then hold the scores still and follow the values into the output.',
      '用一个查询比较两个键。接着固定分数，看值怎样合成输出。',
    ),
    s(
      'explainers/kv-cache/?step=reuse',
      'Reuse',
      '复用',
      'Generate another token. Point to the earlier keys and values that the next query can read again.',
      '再生成一个词元。指出新查询可以再次读取哪些旧键和值。',
    ),
    s(
      'explainers/train-gpt/?step=backprop',
      'Learn',
      '学习',
      'Make a training update and inspect the change to a weight. A different operation changes the model here.',
      '做一次训练更新，观察权重怎样改变。这里改变模型的是训练操作。',
    ),
    t(
      'Does adding one token to the cache teach the model a new permanent fact?',
      '在缓存里追加一个词元，会让模型永久学到一个事实吗？',
    ),
    t(
      'No. The cache stores intermediate results for a particular context. Training updates parameters.',
      '不会。缓存为某段上下文保存中间结果。训练才会更新参数。',
    ),
  ),
  graph: trail(
    t(
      'Think of the map as a way to ask “what am I missing?” Follow just one connection at a time and check what the line means.',
      '带着“我还缺什么知识”看图。一次只跟一条连线，先看它表示哪种关系。',
    ),
    s(
      'graph/?topic=backpropagation',
      'Choose a centre',
      '选一个中心',
      'Start at backpropagation. Read the relation label before opening a neighbour.',
      '从反向传播出发。先读连线的关系标签，再打开邻居。',
    ),
    s(
      'wiki/backpropagation/#prerequisites',
      'Find the prerequisites',
      '找先修知识',
      'Compare the dependencies with what you can already compute by hand.',
      '看看依赖哪些知识，再和自己能手算的部分对照。',
    ),
    s(
      'learn/chain-rule/',
      'Repair a gap',
      '补一处缺口',
      'Practise multiplying two rates. Come back and trace how an error reaches an earlier weight.',
      '练习让两个变化率相乘。再回来看误差如何传到前面的权重。',
    ),
    t(
      'If two ideas are related, must you learn one first?',
      '两个概念相关，就一定得先学其中一个吗？',
    ),
    t(
      'A related link suggests a comparison. A prerequisite gives a reading order. A historical link needs dated evidence.',
      '相关链接提示你比较。先修关系建议阅读顺序。历史影响则要有时间和证据。',
    ),
  ),
  history: trail(
    t(
      'You may see both 1955 and 1956 given for the start of AI. Before choosing a date, ask what actually happened then.',
      '说起 AI 的起点，有人写 1955 年，有人写 1956 年。先分清各自在说什么事。',
    ),
    s(
      'history/#dartmouth-proposal',
      'Read the proposal date',
      '读提案日期',
      'The proposal is dated August 31, 1955. Its authors describe a research plan.',
      '提案的日期是 1955 年 8 月 31 日。作者写下的是研究计划。',
    ),
    s(
      'history/#dartmouth',
      'Find the meeting',
      '找到研讨会',
      'The summer project took place in 1956. A programme and a record of what happened answer different questions.',
      '暑期研究项目在 1956 年举行。原定计划和实际经过回答的是不同问题。',
    ),
    s(
      'wiki/ai-origins/#references',
      'Check the record',
      '对照档案',
      'Compare the contemporary proposal with later recollections. Notice where the dates are precise and where only a season is known.',
      '把当年的提案和后来的回忆对读。留意哪里能精确到日，哪里只能说到季节。',
    ),
    t(
      'Does the proposal date tell you the exact day the workshop started?',
      '提案的日期能告诉你研讨会正式开始的那一天吗？',
    ),
    t(
      'No. It dates the document. You need a separate record of the meeting to establish its start.',
      '不能。它只能给这份文件定年。要确定会议开始时间，还得找独立的会议记录。',
    ),
  ),
  labs: trail(
    t(
      'Can a classifier get better on its practice data and worse on fresh points? Compare two runs with the same evaluation rule.',
      '分类或预测模型可能在练过的数据上进步，在新数据上退步吗？用同一套评测规则比较两次运行。',
    ),
    s(
      'labs/overfitting/',
      'Watch two errors',
      '同时看两种误差',
      'Compare the two presets. Read the training error and the noise-free test error separately.',
      '对比两组预设，分别看训练误差和无噪声测试误差。',
    ),
    s(
      'labs/overfitting/#experiment-math',
      'Read the units',
      '看清单位',
      'Squared errors give large misses extra weight. Verify what each displayed number averages.',
      '平方会放大大的误差。核实屏幕上的每个数是对什么取平均。',
    ),
    s(
      'learn/overfitting/',
      'Try a new day',
      '换新一天试试',
      'Hide the fresh days. Pick a curve and predict what will happen before revealing them.',
      '先藏起新日期。选一条曲线，猜完再揭开新数据。',
    ),
    t(
      'Which error would expose a curve that just memorised noisy training points?',
      '曲线只记住了带噪训练点，哪种误差更能暴露它的问题？',
    ),
    t(
      'Look at fresh points. Training error can keep falling even as error away from the fitted points grows.',
      '看新点。即使拟合点以外的误差越来越大，训练误差仍可能继续下降。',
    ),
  ),
  learn: trail(
    t(
      'Build your first predictor in three moves. Use the same cup forecast throughout, so each new line of code has a familiar meaning.',
      '三步做出第一个预测器。始终用同一个销量例子，每行新代码都有熟悉的含义。',
    ),
    s(
      'learn/what-ai-does/',
      'Draw a rule',
      '画出规则',
      'Try three cups per degree. Look at the size of the misses on the chart.',
      '试试每度三杯。看看图上每一天差了多少。',
    ),
    s(
      'learn/first-code/',
      'Write it down',
      '把它写下来',
      'Calculate 3 * 28 in Python. Change only the 28 and predict the new result.',
      '用 Python 算 3 * 28。只改 28，先猜新结果。',
    ),
    s(
      'learn/variables/',
      'Give the inputs names',
      '给输入起名字',
      'Use temperature for the number you intend to change. Rerun the calculation after each change.',
      '把要改的数命名为 temperature。每次改完再运行计算。',
    ),
    t(
      'Why is being able to run 3 * 28 only part of learning this model?',
      '能跑出 3 * 28 的结果，为什么还不够？',
    ),
    t(
      'You can compute 84 and still choose a bad rule. Compare predictions with observations to see what the rule misses.',
      '就算会算出 84，规则也可能选错。用真实观测对照预测，才能看出它漏掉了什么。',
    ),
  ),
  'learn/practice': trail(
    t(
      'Try a question before reopening the lesson. An error can tell you exactly which operation to revisit.',
      '先答一道题，再回去翻课文。答错的地方能帮你找到该重练的操作。',
    ),
    s(
      'learn/lists/',
      'Recall the rule',
      '回忆规则',
      'A five-item list has positions 0 through 4. Predict the index of the middle item.',
      '五个元素的位置从 0 到 4。先猜中间一项的下标。',
    ),
    s(
      'learn/numpy/',
      'Change one thing',
      '只改一处',
      'Try multiplying a list by three, then try a NumPy array. Check both the length and the values.',
      '把列表乘三，再换 NumPy 数组。长度和数值都要检查。',
    ),
    s(
      'learn/practice/',
      'Try without notes',
      '合上笔记再试',
      'Start a practice round. When you miss a question, write down the assumption behind your answer.',
      '开始一轮练习。答错时，记下自己当时用了什么假设。',
    ),
    t(
      'A list has five items. What is the middle index, and what would index 5 do?',
      '列表有五项。中间项的下标是多少？用下标 5 会怎样？',
    ),
    t(
      'The middle is at index 2. Index 5 would ask for a sixth item and raise IndexError.',
      '中间项是下标 2。下标 5 要取第六项，会触发 IndexError。',
    ),
  ),
  learning: trail(
    t(
      'Keep three pieces of evidence separate. You can recognise an idea, recall it unaided and build something with it at different times.',
      '把三类证据分开看。看懂一个概念、独立回忆、动手做出来，往往发生在不同时间。',
    ),
    s(
      'learning/#read',
      'Reading',
      '阅读',
      'A read mark tells you where you have been. Add a note about a step that is still unclear.',
      '已读标记说明你来过这里。把仍没弄懂的一步记下来。',
    ),
    s(
      'learn/practice/',
      'Recall',
      '回忆',
      'Answer without the text in view. Return to the explanation if your reasoning breaks down.',
      '先合上课文作答。思路断在哪里，就回到那一步看解释。',
    ),
    s(
      'projects/text-classification/#tasks',
      'Application',
      '应用',
      'Try an independent change to a spam filter. Compare your prediction with the program output.',
      '独立改一处垃圾短信过滤器。把预期和程序输出对照。',
    ),
    t('How can you move your record to another browser?', '怎么把学习记录带到另一个浏览器？'),
    t(
      'Export the local record as JSON, then import that file there. Keep the file private because it can include your notes.',
      '把本地记录导出成 JSON，再到另一个浏览器导入。文件可能包含个人笔记，请妥善保管。',
    ),
  ),
  papers: trail(
    t(
      'Read one result closely before tackling a whole paper. Start with the question, rebuild a tiny example, then check what the authors measured.',
      '读整篇论文之前，先吃透一项结果。从问题入手，重算一个小例子，再核对作者实际测了什么。',
    ),
    s(
      'papers/attention-all-you-need/#paper-one',
      'State the problem',
      '说出问题',
      'What replaces recurrence in the authors’ translation system? Try answering in one sentence.',
      '作者用什么替代翻译系统中的循环结构？试着用一句话回答。',
    ),
    s(
      'papers/attention-all-you-need/#qkv',
      'Work one row',
      '手算一行',
      'Follow a query to a key and then to its value. Change the value and watch the output.',
      '从一个查询跟到键，再跟到对应的值。改一下值，观察输出。',
    ),
    s(
      'papers/attention-all-you-need/#finding-1',
      'Check the evidence',
      '查找证据',
      'Follow a research finding to the paper. Write down the task, measurement and comparison before quoting a result.',
      '沿研究结果回到原文。引用前先写清任务、衡量方式和比较对象。',
    ),
    t(
      'Does matching the four-token calculation reproduce the paper’s translation results?',
      '算对四个词元的例子，就复现了论文的翻译结果吗？',
    ),
    t(
      'It checks one operation. Reproducing translation scores requires the data, trained system, decoding choices and evaluation protocol.',
      '它只检验一步运算。复现翻译分数还需要数据、训练好的系统、解码设置和评测规程。',
    ),
  ),
  paths: trail(
    t(
      'Choose a path by what you want to do when you finish. The same idea can lead to three different tasks.',
      '先想想学完要做什么，再选择路线。同一个概念可以通向三种任务。',
    ),
    s(
      'paths/#foundations',
      'Explain a prediction',
      '解释预测',
      'Start with the foundations. Tell someone why a good-looking answer can still need checking.',
      '从通识路线开始。讲清为什么听起来很像真的答案仍然要核查。',
    ),
    s(
      'study/attention/',
      'Compute it',
      '算一遍',
      'Work through attention. Track how a score turns into a share and how all shares add to one.',
      '逐步算注意力。看分数怎样变成权重，各项又怎样合计为一。',
    ),
    s(
      'projects/retrieval/',
      'Build and test',
      '搭起来验证',
      'Build a retrieval example. Try a question whose answer is missing from the documents.',
      '做一个检索示例。问一个文档没有回答的问题。',
    ),
    t(
      'You can compute every weight but cannot tell whether the answer is supported. Where next?',
      '你能算出每个权重，却说不准答案有没有依据。接下来练什么？',
    ),
    t(
      'Practise checking retrieved passages against claims. A large weight says little about whether the passage contains enough evidence.',
      '练习把检索段落与结论逐句对照。单看权重大，判断不了段落的证据够不够。',
    ),
  ),
  projects: trail(
    t(
      'A spam filter makes two kinds of mistakes. Decide which one matters in your setting before you tune the model.',
      '短信过滤器会犯两种错误。开始调模型前，先想清楚在你的场景里哪种更要紧。',
    ),
    s(
      'projects/text-classification/#experiment',
      'Find a difficult case',
      '找个难例',
      'Try a friendly message containing a word that sounds like an advertisement. Check the predicted class.',
      '写一句带有广告常用词的朋友留言，看看模型分成哪一类。',
    ),
    s(
      'projects/text-classification/#step-1',
      'Run the baseline',
      '跑基线',
      'Follow the first block of code. Keep a copy of the input and its prediction so you can repeat the test.',
      '跟着第一段代码做。保留输入和预测，方便以后重复验证。',
    ),
    s(
      'projects/text-classification/#assessment',
      'Decide what counts',
      '核对标准',
      'Record blocked friendly messages and missed spam separately. Check the project rubric before marking it complete.',
      '误拦的朋友留言和漏过的垃圾短信分开记。标记完成前核对评分标准。',
    ),
    t(
      'A filter blocks every message. Which error disappears, and what gets worse?',
      '过滤器把每条消息都拦了。哪种错误消失了，哪种变得更严重？',
    ),
    t(
      'No spam slips through, but every legitimate message gets blocked. One attractive metric can hide an unusable system.',
      '没有垃圾短信漏过，正常留言也全被拦截。一个好看的指标可能掩盖整个系统的问题。',
    ),
  ),
  sources: trail(
    t(
      'Start with a precise claim. “A proposal used the name artificial intelligence in 1955” calls for a document you can date and read.',
      '先限定要核实的说法。“一份 1955 年的提案使用了人工智能这个名称”，需要有日期而且可读的文件作证。',
    ),
    s(
      'sources/#dartmouth-proposal',
      'Find the document',
      '找文件',
      'Read the title and authors of the Dartmouth proposal. Open the source and look at its date.',
      '读达特茅斯提案的标题和作者，再打开原文看日期。',
    ),
    s(
      'history/#dartmouth-proposal',
      'Match the event',
      '核对事件',
      'Check which part of the timeline this record supports. A plan dates a proposal.',
      '看这份记录对应时间线上的哪件事。计划书能给提案定年。',
    ),
    s(
      'wiki/ai-origins/#references',
      'Seek another angle',
      '换个角度',
      'Find a retrospective account. Ask which details it adds and how much later it was written.',
      '再找一份回顾材料。它补充了哪些细节？离当时过去了多久？',
    ),
    t(
      'Could a signed proposal alone establish who attended every meeting?',
      '仅凭提案上的署名，能确定每次会议谁到场了吗？',
    ),
    t(
      'No. Authorship and attendance require different records. Look for dated correspondence or contemporary notes.',
      '不能。署名和到场是两件事。还要查当时有日期的通信或笔记。',
    ),
  ),
  visuals: trail(
    t(
      'Pick one object to follow through a diagram. For a Transformer, follow the row that is trying to predict the next token.',
      '看图时选定一个对象跟到底。以 Transformer 为例，盯住正在预测下一个词元的那一行。',
    ),
    s(
      'visuals/?scene=transformer-1',
      'Freeze the start',
      '停在开始',
      'Find the row and point to the positions that come later in the sentence.',
      '找到这一行，指出句子中比当前位置靠后的词元。',
    ),
    s(
      'wiki/transformer/#diagram',
      'Compare two frames',
      '比较两帧',
      'Open the guide on the article. Hold the first frame still and move the other. Which columns disappear from the calculation?',
      '打开文章导读。固定起始画面，移动另一幅图，观察哪些列不再参与计算。',
    ),
    s(
      'learn/no-peeking/',
      'Test your prediction',
      '检验预测',
      'Switch the mask off. Can the row now read the very token it is trying to predict?',
      '关掉掩码。这一行能不能直接看到它要预测的词元？',
    ),
    t(
      'Why can the current word stay visible in next-token training?',
      '训练预测下一个词时，为什么可以保留当前词？',
    ),
    t(
      'The target is shifted one position to the right. Using the current word is allowed. Reading its successor would leak the answer.',
      '目标在右边一格。当前词是允许使用的输入，读到下一个词就泄露了答案。',
    ),
  ),
  words: trail(
    t(
      'Three nearby words can sound interchangeable. Link each one to an operation in the same attention calculation.',
      '三个相关术语听起来很像。把它们分别放回同一次注意力计算，看看各自负责哪一步。',
    ),
    s(
      'learn/qkv/',
      'Query',
      '查询',
      'Choose cat as the reader. Its query tells the system what to match.',
      '让 cat 发起读取。它的查询决定用什么去匹配。',
    ),
    s(
      'wiki/self-attention/#diagram',
      'Key',
      '键',
      'Compare that query with each visible key. The scores determine the mixing weights.',
      '把查询和每个可见的键比较。分数决定混合权重。',
    ),
    s(
      'papers/attention-all-you-need/#qkv',
      'Value',
      '值',
      'Move only a value coordinate and compare the output. A value carries the information being combined.',
      '只改值向量中的一项，对照输出。值携带了真正参与混合的信息。',
    ),
    t(
      'Which of the three can you edit directly while leaving these attention weights fixed?',
      '直接编辑三者中的哪一个，可以保持这次注意力权重不变？',
    ),
    t(
      'Edit V alone while keeping Q and K fixed. In a full model all three may come from the same input, so changing the original token is a different experiment.',
      '固定 Q 和 K，单独改 V。完整模型里三者可能来自同一个输入，所以改原始词元是另一个实验。',
    ),
  ),
  '404.html': trail(
    t(
      'Recover a missing page by its subject or find it in the other language.',
      '可以按主题重新查找，或从另一种语言进入。',
    ),
    s(
      'catalogue/',
      'Browse topics',
      '查看目录',
      'Look for a concept or its common abbreviation.',
      '用概念名称或常见缩写查找。',
    ),
    s(
      'learn/',
      'Start a lesson',
      '从课程开始',
      'Follow the first lesson if you know the idea but have forgotten its name.',
      '记得大意却忘了名字，可以从第一课开始。',
    ),
    s(
      'words/',
      'Check a term',
      '查看术语',
      'Find the word in context and open its related article.',
      '在例子里找到术语，打开相关文章。',
    ),
    t('How do you keep a link in the other language?', '怎样保留另一种语言的链接？'),
    t(
      'Open the topic and use the language switch. Copy the new address.',
      '打开主题，再切换语言。复制新的地址。',
    ),
  ),
};
export function routeExample(key: string, locale: Locale) {
  const entry = routes[key];
  if (!entry) throw Error('Missing guide for ' + key);
  const pick = (x: Pair) => x[locale === 'en' ? 0 : 1]!;
  return {
    idea: pick(entry.idea),
    ask: pick(entry.question),
    answer: pick(entry.answer),
    stops: entry.stops.map(([route, title, body]) => ({
      href: `/${locale}/${route}`,
      label: pick(title),
      body: pick(body),
    })),
  };
}
