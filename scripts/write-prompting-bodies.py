"""Write the four original bilingual013g manuscripts once; equations are explicitly paired."""
from pathlib import Path
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013/drafts-013g'
def save(topic,equations,en,zh):
 for lang,body in [('en',en),('zh',zh)]:
  for i,eq in enumerate(equations,1):
   marker='@@EQ'+str(i)+'@@';assert body.count(marker)==1,(topic,lang,marker);body=body.replace(marker,'$$\n'+eq+'\n$$')
  assert '@@EQ' not in body and body.count('@@PROGRAM@@')==1
  with (P/topic/(lang+'.body')).open('x') as f:f.write(body.strip()+'\n')

def main():
 save('in-context-learning',[
 r'p_\theta(y\mid D,x_*),\qquad D=((x_1,y_1),\ldots,(x_k,y_k)),\qquad \theta_{\mathrm{after}}=\theta_{\mathrm{before}}.',
 r'P(h\mid D)=\frac{P(h)\prod_{i=1}^{k}P(y_i\mid x_i,h)}{\sum_{g\in\mathcal H}P(g)\prod_{i=1}^{k}P(y_i\mid x_i,g)}.',
 r'\mathcal H=\{h_{a,b}(x)=ax+b:a\in\{-2,-1,0,1,2\},\ b\in\{-1,0,1\}\},\qquad P(h)=\frac1{15}.',
 r'P(y_i\mid x_i,h)\propto\begin{cases}\mathbf 1[y_i=h(x_i)],&\sigma=0,\\\exp\!\left(-\frac{(y_i-h(x_i))^2}{2\sigma^2}\right),&\sigma>0.\end{cases}',
 r'\mu_* =\sum_h P(h\mid D)h(x_*),\qquad V_* =\sum_h P(h\mid D)(h(x_*)-\mu_*)^2.',
 r'\mathbb E[(Y_*-c)^2\mid D]=V_*+(\mu_*-c)^2,\qquad \operatorname{Var}(Y_*+\epsilon\mid D)=V_*+\sigma^2.',
 r'\min_\theta\ \mathbb E_{h,D}\!\left[\frac1{k+1}\sum_{i=0}^{k}\ell\big(M_\theta(D_i,x_{i+1}),h(x_{i+1})\big)\right].'
 ],r'''
<h2 id="intuition">Two examples can reveal more than twenty copies</h2>

A clearly specified toy task hides a rule of the form “multiply by a number, then add another number.” You see `0 → 1`. That tells you the offset, but nothing about the multiplier. Repeating the same pair twenty times does not answer what happens at2. Seeing `1 → 3` instead can settle the question, provided the true rule belongs to the candidate family.

In-context learning changes a model's behavior through the context supplied at inference time. In the setup studied by [Brown and colleagues][brown], section2, examples appear in the input sequence; the model does not take task-specific gradient updates. Its activations and generated answer change, even though its learned parameters stay fixed. This distinguishes context from fine-tuning; it does not imply that the model has learned nothing during its earlier training.

[Garg and colleagues][garg], sections2–3, train Transformers from scratch on numerical function tasks. A prompt contains examples of one sampled function and a query; the network learns across many such prompts before evaluation. That is evidence about a controlled task distribution, not a proof that every language model internally runs the same algorithm.

The program below uses an explicit Bayesian estimator over15 rules. It gives a transparent example of task inference with a fixed mechanism. It is not a Transformer or a reproduction of either paper.

<h2 id="theory">Keep model parameters and task uncertainty separate</h2>

Write the context as an ordered list of input-output pairs. An autoregressive model conditions its answer on both the context and the new input:

@@EQ1@@

The equality refers to stored model parameters during this inference call. Hidden states, attention weights for the current input and the context itself can change. “No parameter update” does not mean “no computation,” “no cost,” or “permanent learning.” A later request without these examples need not retain the same behavior.

For our finite estimator, introduce a hidden task identity h. Assume one task generated every pair, a fixed prior over tasks, and conditionally independent observation errors. Bayes' rule gives:

@@EQ2@@

This is an authored explanatory model. It is one possible mechanism for conditioning on examples, not an asserted description of all neural in-context learning. The denominator must be positive. If noiseless observations contradict every candidate, the model cannot explain the context and must report that failure.

Here the candidate family is small enough to enumerate:

@@EQ3@@

The hypotheses and prior are fixed. Context changes their posterior weights, not their slopes or offsets. For noiseless observations, incompatible rules receive zero mass. For independent Gaussian noise with known standard deviation sigma, all finite rules can retain likelihood:

@@EQ4@@

The Gaussian normalization is the same for every rule and cancels in the posterior. The implementation subtracts the largest log likelihood before exponentiation to avoid unnecessary underflow. Its supported positive sigma range is1e-6 through10; zero selects the noiseless branch. These are numerical limits of the example.

Use the posterior to average candidate predictions and measure remaining task uncertainty:

@@EQ5@@

With no examples and a query at2, the mean is0 up to floating-point rounding and the variance is26/3. After `0 → 1`, five slopes remain; their predictions at2 are−3,−1,1,3,5. The mean becomes1 and the variance8. A duplicate pair leaves both unchanged. Adding `1 → 3` identifies `2x+1`, giving5 with zero task variance.

Why average? Under squared loss, any estimate c has the following posterior risk. If the queried observation also contains independent zero-mean noise of variance sigma squared, add that observation noise to the task variance:

@@EQ6@@

Expand the square around the posterior mean. The cross term vanishes because the mean residual is zero. This proves the mean minimizes posterior squared error under the stated model. It does not certify that the task family or noise assumptions match reality.

Garg's setup has a different, outer training step. A model is optimized over sampled tasks and prompt prefixes:

@@EQ7@@

Here D_i contains only the first i examples. The future answer is a training target, not part of that prefix. After this training, weights remain fixed while the model predicts a new task. Their paper uses learned Transformer representations; our program directly enumerates hypotheses and performs no outer training.

<h2 id="implementation">Run task inference without a language model</h2>

Run this complete program with Python3.12 and NumPy1.26.4. Inputs are at most100 finite pairs with coordinates bounded in absolute value by100. A hypothesis is an affine rule; the program does not discover new rule forms. The returned posterior follows the order of `HYPOTHESES`.

@@PROGRAM@@

The four `prefix_results` expose the no-context, one-example, duplicate-example and identifying-example cases. `ambiguity_curve` moves the query while leaving the context fixed: all surviving tasks agree at0 and disagree away from0. `noisy` shows the different positive-noise model; repeated noisy measurements would count as additional independent evidence under that assumption.

For H hypotheses and k scalar examples, the batch calculation costs O(Hk) arithmetic and stores an H-by-k residual array. A streaming implementation could use O(H) working memory. There is no language-model prefill, tokenization or learned attention here. A least-squares baseline is useful for larger linear families, but it carries different assumptions about admissible functions and noise.

<h2 id="limitations">A confident answer can come from a wrong family</h2>

A finite posterior only considers the rules supplied to it. A nonlinear true rule can agree on observed points and disagree at the query. Zero posterior variance then means agreement within this model, not truth. Our noiseless procedure is order-invariant; real autoregressive prompts can be sensitive to order and position. The [few-shot prompting article](/en/wiki/few-shot-prompting/) examines that issue separately.

Task recognition, retrieval of learned associations and induction of a new input-output mapping are different explanations for successful examples. This program demonstrates the last idea within an explicit finite family. It cannot decide which explanation accounts for a particular neural model. Measure performance on new queries and new tasks, state the training distribution, and compare against a non-neural baseline before attributing a mechanism.

<h2 id="exercises">Predict before running</h2>

1. After observing only `0 → 1`, what does the estimator predict at2, and why is it not necessarily5?

<strong>Answer:</strong> It predicts the mean1 with task variance8. Five equally weighted slopes remain. The rule `2x+1` is only one of them.

2. Which is more informative in the noiseless example: another `0 → 1`, or `1 → 3`?

<strong>Answer:</strong> The new input is informative. A duplicate rejects no additional hypothesis; `1 → 3` leaves only slope2 with offset1. This conclusion changes if repeated observations have independent noise.

3. Why does `0 → 1` followed by `0 → 0` raise an error when sigma is zero?

<strong>Answer:</strong> No deterministic rule can satisfy both observations. The posterior denominator is zero. Quietly returning a uniform posterior would conceal a model-data contradiction.

4. Does the program establish that Transformers implement Bayesian inference?

<strong>Answer:</strong> No. It establishes the behavior of this explicit estimator. A claim about a Transformer requires evidence about that trained model and competing explanations; matching a few predictions is insufficient.

<h2 id="research">Read the setup before the conclusion</h2>

[Brown, section2 and Figure2.1][brown], distinguishes zero-shot, one-shot, few-shot and fine-tuning evaluation. [Garg, sections2–3][garg], specifies the task distribution, prefix training objective and baselines for a numerical study. The latter is trained from scratch on numerical prompts, not obtained by asking a general chat model a few arithmetic questions. Continue to [instruction tuning](/en/wiki/instruction-tuning/) for changing parameters and to [few-shot prompting](/en/wiki/few-shot-prompting/) for choosing demonstrations.

[brown]: https://arxiv.org/pdf/2005.14165v4
[garg]: https://arxiv.org/pdf/2208.01066v1
''',r'''
<h2 id="intuition">两个不同的例子，可能胜过二十次重复</h2>

设想一个明确的玩具任务：隐藏规则是“先乘一个数，再加一个数”。你看到`0 → 1`，只能确定加数，不能确定乘数。把这对输入输出重复二十次，也不一定知道2对应什么。若下一例是`1 → 3`，且真规则属于候选集合，问题就可能确定下来。

上下文学习通过推理时提供的上下文改变模型行为。[Brown等人][brown]第2节研究的设置把示例放进输入序列，不为当前任务做梯度更新。模型的激活和答案可以变化，已学参数保持不变。这与微调不同，但不意味着模型在此前训练中没有学过东西。

[Garg等人][garg]第2—3节从零训练Transformer，让它处理数值函数任务。每段提示来自一个抽取的函数，包括示例和查询；网络先跨许多这类提示训练，再接受评测。这是受控任务分布上的证据，不能证明所有语言模型内部都执行同一种算法。

下面的程序显式计算15条规则的贝叶斯后验，让“固定机制如何根据示例推断任务”变得可见。它不是Transformer，也不是两篇论文的复现。

<h2 id="theory">分清模型参数与任务不确定性</h2>

把上下文记为有序输入输出对。自回归模型根据它和新输入生成答案：

@@EQ1@@

等式说的是本次推理中的已存模型参数。隐藏状态、当前输入上的注意力权重以及上下文本身仍会变化。“没有参数更新”不等于“没有计算”“没有成本”或“永久学会”。以后不带这些例子的请求，不一定保留相同行为。

对有限估计器，引入隐藏任务h。假设所有示例由同一个任务生成，任务先验固定，观测误差在给定任务后相互独立。贝叶斯公式给出：

@@EQ2@@

这是原创解释模型，展示一种根据示例条件化的机制，不是对所有神经网络上下文学习的断言。分母必须为正。若无噪声观测排除了全部候选，就应报告模型无法解释输入。

本例的规则少到可以全部枚举：

@@EQ3@@

规则及先验保持固定。上下文改变的是后验权重，不是每条规则的斜率和截距。无噪声时，不符合观测的规则概率为零；独立高斯噪声且标准差sigma已知时，有限规则仍可能保留似然：

@@EQ4@@

高斯归一化常数对所有规则相同，会在后验中抵消。实现先减去最大对数似然再取指数，减少不必要的下溢。程序支持1e-6到10的正sigma；零表示无噪声分支。这是示例的数值输入边界。

按后验平均候选预测，并计算剩余的任务不确定性：

@@EQ5@@

没有示例、查询为2时，均值在浮点舍入范围内为0，方差为26/3。观察`0 → 1`后还剩五种斜率，在2处分别预测−3、−1、1、3、5，所以均值为1、方差为8。重复这对样本不改变结果；再加入`1 → 3`，只剩`2x+1`，预测5，任务方差降为零。

为什么取平均？在平方损失下，任意估计c的后验风险满足下式。若查询结果本身还带独立、零均值、方差为sigma平方的噪声，则预测方差还要加入这部分：

@@EQ6@@

围绕后验均值展开平方，因为残差均值为零，交叉项消失。因此在已声明模型下，后验均值使平方误差最小。这并不证明候选任务和噪声假设符合现实。

Garg的设置另有外层训练：在抽取的任务和提示前缀上优化模型。

@@EQ7@@

D_i仅含前i个示例；未来答案是训练目标，不在该前缀内。训练完成后，模型以固定权重预测新任务。原论文学习Transformer表示；本程序直接枚举候选，没有外层训练。

<h2 id="implementation">不用语言模型，也能看清任务推断</h2>

完整程序使用Python3.12和NumPy1.26.4。最多输入100对有限数值，输入输出的绝对值不超过100。每个候选都是仿射规则，程序不会发现新的规则形式。返回后验的次序与`HYPOTHESES`一致。

@@PROGRAM@@

四个`prefix_results`依次展示无上下文、单示例、重复示例和识别规则的示例。`ambiguity_curve`固定上下文、移动查询位置：存活规则在0处一致，离开0后可能分歧。`noisy`展示正噪声模型；在独立噪声假设下，重复测量会成为额外证据。

若有H个候选、k个标量示例，批量实现需要O(Hk)算术运算，并存储H乘k的残差数组。流式版本可只用O(H)工作内存。这里没有语言模型预填充、分词或学习到的注意力。对较大的线性函数族，最小二乘是有用的基线，但它对允许的函数和噪声另有假设。

<h2 id="limitations">错误的候选集合，也可能给出笃定答案</h2>

有限后验只能考虑预先给定的规则。真实非线性函数可能在观测点上与候选相同，在查询点上却不同。此时零方差只表示模型内部一致，不是真实性的保证。本例无噪声计算对示例次序不敏感；真实自回归提示可能受次序与位置影响，见[少样本提示](/zh/wiki/few-shot-prompting/)。

识别任务、调用已学关联、推断新输入输出映射，是示例有效的不同解释。本程序在显式有限函数族中展示最后一种思路，不能替某个神经网络判定内部机制。应在新查询、新任务上测量表现，交代训练分布，并与非神经基线比较，再讨论机制归因。

<h2 id="exercises">先预测，再运行</h2>

1. 只观察`0 → 1`，在2处预测什么？为什么不一定是5？

<strong>答案：</strong>预测均值1，任务方差8。五个等权斜率仍然可行，`2x+1`只是其中一个。

2. 无噪声时，再给一遍`0 → 1`，还是给`1 → 3`更有用？

<strong>答案：</strong>新输入更有用。重复例子没有排除新候选；`1 → 3`把斜率确定为2、截距为1。若重复观测带独立噪声，结论会变化。

3. sigma为零时，为什么`0 → 1`之后再给`0 → 0`会报错？

<strong>答案：</strong>没有确定性规则同时满足两条观测，后验分母为零。悄悄返回均匀后验会掩盖模型与数据的矛盾。

4. 程序是否证明Transformer执行贝叶斯推断？

<strong>答案：</strong>没有。它证明这个显式估计器的行为。要对Transformer做机制判断，需要研究被训练的模型和其他解释；几个预测相同不足以证明。

<h2 id="research">先读实验设置，再读结论</h2>

[Brown第2节与图2.1][brown]区分零样本、单样本、少样本和微调评测。[Garg第2—3节][garg]明确数值研究中的任务分布、前缀训练目标和基线。后者从零训练数值提示模型，不是给通用聊天模型临时问几道算术题。参数变化见[指令微调](/zh/wiki/instruction-tuning/)，示例选择见[少样本提示](/zh/wiki/few-shot-prompting/)。

[brown]: https://arxiv.org/pdf/2005.14165v4
[garg]: https://arxiv.org/pdf/2208.01066v1
''')
 save('prompt-engineering',[
 r'J(s)=\mathbb E_{(x,y)\sim\mathcal D}\!\left[\mathbf1\{\operatorname{parse}(M_\theta(s,x))=y\}-\lambda c(s,x)\right].',
 r'\widehat A_j=\frac1n\sum_{i=1}^{n}\mathbf1\{\operatorname{parse}(M_\theta(s_j,x_i))=y_i\}.',
 r'j^*=\operatorname*{arg\,max}_{1\le j\le m}\widehat A_j,\qquad \widehat A_{\mathrm{test}}=\frac1r\sum_{i=1}^{r}\mathbf1\{\operatorname{parse}(M_\theta(s_{j^*},x_i^{\mathrm{test}}))=y_i^{\mathrm{test}}\}.',
 r'X_j\sim\operatorname{Binomial}(n,p),\qquad F(k)=P(X_j\le k)=\sum_{i=0}^{k}\binom ni p^i(1-p)^{n-i}.',
 r'\mathbb E\!\left[\frac{\max_jX_j}{n}\right]=\frac1n\sum_{k=0}^{n-1}\left(1-F(k)^m\right).',
 r'A_{\mathrm{end}}=\frac{N_{\mathrm{correct}}}{N}=\frac{N_{\mathrm{valid}}}{N}\frac{N_{\mathrm{correct}}}{N_{\mathrm{valid}}}=C\,A_{\mathrm{valid}}\quad(N_{\mathrm{valid}}>0).'
 ],r'''
<h2 id="intuition">The best-looking prompt may have won by chance</h2>

You try64 prompt variants on the same eight questions. One scores about89%, while the average variant scores50%. That can look like a discovery. In the authored experiment below, every variant has exactly the same true success probability,50%. Searching more variants makes the best validation score rise; untouched test performance stays near50%.

Prompt engineering means designing and evaluating the instructions, examples, input arrangement and output contract supplied to a model. It is not a list of magic phrases. [Reynolds and McDonell][reynolds], sections3.1–3.2, show how formatting changes affected a limited French-to-English translation experiment. Their Table1 also warns that API conditions and inferred model sizes complicate comparisons. The result motivates testing a prompt; it does not establish a universal winning format.

[Zhao and colleagues][zhao], section5, show another reason to measure: the prompt can shift preferences among answer labels. Their contextual calibration uses content-free inputs and changes decision scores. A prompt that sounds clear to its author still needs an evaluation matched to its task.

<h2 id="theory">Turn a request into a measurable contract</h2>

Start with the business decision. For sentiment routing, specify what text to classify, which labels are allowed, whether abstention is allowed, and what the caller does with an invalid answer. A non-AI baseline might be a keyword rule or manual routing. Keep it in the comparison: if the task is already a fixed field extraction, ordinary parsing may be enough.

Separate the instruction from the input data in a consistent template. State any examples and the expected response format. A JSON-serialized input field preserves quotes and line breaks as data in the template; it is not a guarantee that a language model will ignore instructions embedded in that field. Authentication and permission decisions belong outside the prompt.

Let s denote one complete prompt specification and c its measured cost in a declared unit, such as seconds or currency. A useful objective can combine end-to-end success and cost:

@@EQ1@@

Theta identifies the fixed model and inference configuration; record the version, sampling settings, parser and timeout policy as well as the prompt text. Lambda converts the chosen cost unit into the score's units. The experiment below measures accuracy only; it does not fabricate latency or API prices.

Use a development set to inspect failures and propose variants. Use a selection set to compare the resulting candidates. On n labeled selection cases, define:

@@EQ2@@

A parse failure counts as a failed end-to-end prediction. If abstention has a different business value, define that value before comparing candidates. Do not quietly drop inconvenient outputs from the denominator.

Choose a candidate using selection scores, freeze it, then evaluate it on a separate test set:

@@EQ3@@

The test examples and answers must not influence candidate selection. The program rejects overlapping or duplicate case IDs; this catches one simple leakage route, not semantic duplicates, contaminated pretraining or a human repeatedly consulting test results. If you use a test failure to redesign a prompt, it has become development information. Obtain fresh evaluation evidence for the revised choice.

To isolate selection bias, suppose each of m candidates independently gets each of n cases right with the same probability p. Each candidate's correct count has a binomial distribution:

@@EQ4@@

The probability that every candidate scores at most k is F(k) raised to m. For a nonnegative integer-valued maximum, sum its tail probabilities to obtain:

@@EQ5@@

At p=0.5 and n=8, the expected selected validation accuracy is0.5 for one candidate, about0.67889 for four,0.80171 for16 and0.89004 for64. An independent test set still has expected accuracy0.5 for the chosen candidate. Real prompts share errors, so these exact numbers do not describe arbitrary prompt searches. The model demonstrates how selecting on noise can create an apparent improvement without any weight updates.

Report output coverage as well as accuracy. When correct outputs are a subset of valid outputs:

@@EQ6@@

The example has three valid outputs out of four and two correct outputs. Coverage is3/4, accuracy among valid outputs is2/3, and end-to-end accuracy is1/2. If no output is valid, conditional accuracy is undefined; the program returns `None`, not a misleading zero or perfect score.

<h2 id="implementation">A local evaluation harness</h2>

This complete Python3.12/NumPy1.26.4 program serializes a concrete sentiment instruction, calculates coverage, performs split-aware selection and compares simulated selection bias with the exact binomial calculation. It makes no model or network calls. The binary correctness matrices and their probabilities are authored fixtures, not measurements of the displayed prompt.

@@PROGRAM@@

With seed71, each curve uses4,000 synthetic searches. Validation has eight cases and the independent test has64. The simulation approaches the exact selection curve while the test stays near0.5. In `chosen_fixture`, candidate0 wins the selection set with1.0 but scores0.25 on test. Candidate1 would score0.75 on that test; the selection procedure does not peek at that result to change its choice.

The exact expectation uses O(n) binomial terms for one candidate count. The simulation stores O(Bm) correct-count arrays for B repetitions and m candidates; it does not allocate every individual Bernoulli trial. An actual model comparison should also log input/output token counts, retries, invalid outputs, latency and error categories, using the same cases and evaluation rules for every variant.

<h2 id="limitations">Prompt changes are experiments</h2>

The finite experiment assumes independent candidates and cases with equal true quality. Real outputs can be correlated, stochastic and uneven across subgroups. A good average may hide systematic failures on negation, mixed sentiment or a changed input format. Record such slices rather than claiming universal reliability from an aggregate.

Change one meaningful part of the contract at a time when diagnosing a failure. Compare the old prompt, the revised prompt and the non-AI baseline on held-out cases. An elaborate persona or a longer instruction is not evidence of improvement. For stable machine-readable responses, add [structured output validation](/en/wiki/structured-output/); a textual request alone is not a parser or a factual check.

<h2 id="exercises">Check the experiment you are running</h2>

1. Why can64 equally good candidates produce a higher winning validation score than one candidate?

<strong>Answer:</strong> Taking a maximum selects favorable random errors. Under the stated independence model, its expectation is about0.89004 on eight cases even though every candidate has true accuracy0.5.

2. Four responses contain two correct outputs, one wrong valid output and one invalid output. Report all three metrics.

<strong>Answer:</strong> Coverage is3/4, valid-output accuracy is2/3, and end-to-end accuracy is2/4. Reporting only2/3 hides the invalid response.

3. A test case has a new ID but is a paraphrase of a development case. Does the ID check establish independence?

<strong>Answer:</strong> No. The check detects exact ID overlap only. Split by the relevant underlying entity or task and inspect semantic duplication where it affects the claim.

4. Does JSON-serializing the input prevent prompt injection?

<strong>Answer:</strong> No. It makes the input boundary explicit in the string and preserves the data. A language model may still follow embedded instructions; permissions and downstream validation require their own controls.

<h2 id="research">Compare methods under stated conditions</h2>

Read [Reynolds and McDonell's translation setup and Table1 caveats][reynolds] before reusing their prompt conclusions. Read [Zhao's section5 and footnote4][zhao] to distinguish label-bias correction from statistical confidence calibration. The selection-bias computation here is an original finite experiment, not a reported result from either paper. Continue to [few-shot prompting](/en/wiki/few-shot-prompting/) to study demonstration choice.

[reynolds]: https://arxiv.org/pdf/2102.07350v1
[zhao]: https://arxiv.org/pdf/2102.09690v1
''',r'''
<h2 id="intuition">看起来最好的提示，可能只是碰巧获胜</h2>

你在同八道题上试64种提示，其中一个约有89%正确率，普通版本只有50%。这很像一项发现。但在下面的原创实验里，每个候选的真实成功率都恰好是50%。候选越多，最高验证分越好看；未参与筛选的测试表现仍接近50%。

提示工程是设计并评测模型收到的指令、示例、输入安排和输出合同，不是一张“神奇句式”清单。[Reynolds与McDonell][reynolds]第3.1—3.2节展示提示格式怎样影响有限的法译英实验；表1也说明API条件和推断出的模型规模让比较更复杂。这支持实际测试提示，而不是断言存在普适最佳格式。

[Zhao等人][zhao]第5节给出另一个测量理由：提示会改变模型对答案标签的偏好。他们通过无内容输入做上下文校准，改变决策分数。作者觉得指令清楚，并不代表它已通过任务评测。

<h2 id="theory">把请求写成可检验的合同</h2>

先明确业务决策。若做情感分流，要说明分类哪段文字、允许哪些标签、能否弃答、无效输出如何处理。非AI基线可以是关键词规则或人工分流，应保留在对照中；如果只是提取固定格式字段，普通解析器可能已经足够。

用一致模板分开指令与输入数据，写明示例及响应格式。把输入序列化为JSON字段，可以保留引号和换行的数据含义；它不能保证语言模型忽略字段内的指令。身份认证和权限判断应在提示之外执行。

用s表示完整提示规格，c表示以明确单位测得的成本，例如秒或货币。目标可以同时考虑端到端成功和成本：

@@EQ1@@

Theta对应固定模型与推理配置；除了提示文本，还要记录模型版本、采样设置、解析器和超时规则。Lambda把成本单位换算成评分单位。下面实验只计算准确率，没有编造延迟或API价格。

用开发集检查失败并提出变体，用选择集比较候选。对n个带标签的选择样本，定义：

@@EQ2@@

解析失败计为端到端失败。若业务对弃答赋予不同价值，应在比较前明确，不能悄悄把不方便的输出从分母里删掉。

先按选择分数挑选并冻结候选，再在独立测试集上评估：

@@EQ3@@

测试输入及答案不能影响候选选择。程序拒绝重叠或重复的样本ID，只拦住一种简单泄漏路径；它不能发现语义重复、预训练污染或人反复偷看测试结果。若利用一次测试失败重新设计提示，这条信息就已参与开发，修订后的选择需要新的评测证据。

为单独观察选择偏差，假设m个候选相互独立，每个候选对n道题都以同一个概率p答对。单候选的正确数服从二项分布：

@@EQ4@@

所有候选都至多答对k题的概率是F(k)的m次方。对非负整数最大值求尾概率之和，得到：

@@EQ5@@

当p=0.5、n=8时，一个候选的期望入选验证准确率为0.5；四个候选约为0.67889，16个约为0.80171，64个约为0.89004。入选候选在独立测试集上的期望准确率仍是0.5。真实提示的错误有相关性，这些具体数字不能套用到任意提示搜索；模型展示的是，筛选噪声即使不更新权重，也能制造改进的表象。

除了准确率，还要报告输出覆盖率。当正确输出是有效输出的子集时：

@@EQ6@@

例子中四个输出有三个有效、两个正确，因此覆盖率为3/4，有效输出准确率为2/3，端到端准确率为1/2。若一个有效输出都没有，条件准确率无定义，程序返回`None`，不会伪装成零分或满分。

<h2 id="implementation">本地可运行的评测框架</h2>

完整程序使用Python3.12和NumPy1.26.4，序列化一条具体情感指令，计算覆盖率，检查划分后选择候选，并将选择偏差的模拟结果与精确二项计算对照。没有模型或网络调用。二元正确性矩阵和概率是原创实验设定，不是对展示提示的实测。

@@PROGRAM@@

种子71固定后，每条曲线进行4,000次合成搜索。验证集八题，独立测试集64题。模拟逼近精确选择曲线，测试分数则维持在0.5附近。`chosen_fixture`中候选0凭1.0验证分入选，但测试得0.25；候选1本可在该测试上得0.75，选择过程不会偷看后改选。

给定候选数量，精确期望计算需要O(n)个二项项。B次重复、m个候选的模拟存储O(Bm)正确数数组，不逐一分配全部伯努利试验。真实模型比较还应记录输入输出词元数、重试、无效输出、延迟和错误类别，并让每个变体使用相同样本与评测规则。

<h2 id="limitations">提示修改也是实验</h2>

有限实验假设候选和样本独立，真实质量相同。现实输出可能相关、随机，对不同群体表现不同。平均分不错，也可能系统性错在否定、混合情感或输入格式变化上。应记录这些切片，不能凭汇总分宣称普遍可靠。

诊断失败时，每次改动合同中一个有意义的部分，将旧提示、新提示和非AI基线放在保留样本上比较。复杂角色设定或更长指令本身不构成改进证据。若要稳定的机器可读响应，继续看[结构化输出验证](/zh/wiki/structured-output/)；文字要求不能替代解析器或事实检查。

<h2 id="exercises">检查你实际做的实验</h2>

1. 为什么64个同样好的候选，会比一个候选得到更高的获胜验证分？

<strong>答案：</strong>取最大值会选中有利的随机误差。在声明的独立模型下，八题上的期望最高准确率约为0.89004，尽管每个候选真实准确率都是0.5。

2. 四个响应中有两个正确、一个合法但错误、一个无效，三个指标是多少？

<strong>答案：</strong>覆盖率3/4，有效输出准确率2/3，端到端准确率2/4。只报2/3会隐藏无效响应。

3. 测试样本ID是新的，但内容是开发样本的改写，ID检查能证明独立吗？

<strong>答案：</strong>不能。它只发现精确ID重叠。应按相关的底层实体或任务划分，并在影响结论时检查语义重复。

4. 将输入序列化为JSON，能阻止提示注入吗？

<strong>答案：</strong>不能。它明确了字符串中的输入边界并保留数据，但语言模型仍可能听从其中的指令。权限和下游验证需要独立控制。

<h2 id="research">在明确条件下比较方法</h2>

先读[Reynolds与McDonell的翻译设置和表1限制][reynolds]，再引用提示结论。[Zhao第5节及脚注4][zhao]区分标签偏差修正与统计置信度校准。本文选择偏差计算是原创有限实验，不是这两篇论文报告的结果。示例选择继续看[少样本提示](/zh/wiki/few-shot-prompting/)。

[reynolds]: https://arxiv.org/pdf/2102.07350v1
[zhao]: https://arxiv.org/pdf/2102.09690v1
''')
 save('few-shot-prompting',[
 r'\hat y=\operatorname*{arg\,max}_{y\in\mathcal C}P_\theta(y\mid (x_1,y_1),\ldots,(x_k,y_k),x_*).',
 r'\log P_\theta(y\mid D,x_*)=\sum_{t=1}^{|y|}\log P_\theta(y_t\mid D,x_*,y_{<t}).',
 r'w_i(x_*)=\gamma^{k-i}\exp\!\left(-\frac{(x_*-x_i)^2}{2\tau^2}\right),\qquad 0<\gamma\le1,\quad \tau>0.',
 r's_c(x_*)=\alpha\pi_c+\sum_{i=1}^{k}w_i(x_*)\mathbf1[y_i=c],\qquad p_c=\frac{s_c}{\sum_j s_j},\quad\alpha>0.',
 r'b_c=p_c(x_{\mathrm{empty}}),\qquad r_c=\frac{p_c}{b_c},\qquad q_c=\frac{r_c}{\sum_jr_j}.',
 r'q_c^{\mathrm{paper}}=\frac{\exp(r_c)}{\sum_j\exp(r_j)},\qquad \operatorname*{arg\,max}_c q_c^{\mathrm{paper}}=\operatorname*{arg\,max}_c q_c.',
 r'A_\pi=\frac1Q\sum_{j=1}^{Q}\mathbf1[\hat y_{\pi,j}=y_j],\qquad \bar A=\frac1{k!}\sum_{\pi\in\operatorname{Perm}(k)}A_\pi.'
 ],r'''
<h2 id="intuition">The examples stayed the same; the answer changed</h2>

Take two negative and two positive examples. Put the positive examples last, then reverse the order. A method that gives recent examples more influence can change its prediction even though the four input-output pairs are identical. “We used four examples” does not fully specify that experiment.

Few-shot prompting supplies a small set of demonstrations inside the input. In [Brown and colleagues' definition][brown], section2, these demonstrations do not trigger model-weight updates. The context may still consume substantial computation. Few-shot prompting is one way to set up [in-context learning](/en/wiki/in-context-learning/); the broader question of how a model adapts from context is separate from the practical choice of demonstrations.

The example here is a fixed two-class kernel classifier with an explicitly programmed recency effect. It lets us enumerate all24 orders of four demonstrations. No language model generates the probabilities, and the recency parameter is not fitted to a paper's measurements.

<h2 id="theory">Specify pairs, order and answer vocabulary</h2>

Let the candidate answer vocabulary be a finite set. A direct classification setup selects the most likely answer conditioned on the ordered demonstrations:

@@EQ1@@

A label can contain multiple tokens. Its sequence probability is a product, or equivalently a sum in log space:

@@EQ2@@

Tokenization, label spelling, end-of-answer handling and any length normalization therefore belong in the evaluation specification. Comparing only the first token is not generally equivalent to comparing complete labels. Our program uses integer class IDs and bypasses tokenization; it demonstrates other effects without claiming to model this one.

Choose demonstrations that are relevant, correctly paired, available at prediction time and separate from the final evaluation set. Check whether they cover the required classes and failure cases. Four nearly identical positive examples do not provide the same information as a balanced set. Increasing the count can help, consume context or amplify a misleading pattern; count alone does not establish quality.

For the authored classifier, each scalar example gets a Gaussian similarity weight multiplied by a recency factor. Index i runs from1 to k:

@@EQ3@@

Tau controls similarity width in the input's units. Gamma=1 removes recency weighting. Smaller gamma reduces the influence of earlier examples. This is an explicit modeling choice, not a statement that Transformer attention follows this formula.

Add a positive pseudo-count alpha times a fixed class prior pi, then normalize:

@@EQ4@@

The positive prior prevents zero scores, including when no demonstrations are supplied or similarity underflows. With no examples, the output is exactly pi. With gamma=1, permuting examples leaves the mathematical sum unchanged. With gamma below1, different classes can receive different total recency weights.

[Zhao and colleagues][zhao], section5, estimate prompt-induced label preference from content-free inputs. To illustrate the decision correction, our `query=None` sets every similarity to1 while keeping recency, labels and prior. Divide query probabilities by this baseline and normalize the ratios:

@@EQ5@@

All baseline components must be positive. A rare baseline label gets boosted; a bad baseline can boost the wrong answer. This operation does not prove confidence calibration. It is also important to distinguish our displayed probabilities from the paper's formula. Zhao's equation1 applies softmax to scaled probabilities, while prediction takes their argmax. With zero bias and inverse-baseline diagonal scaling:

@@EQ6@@

The two distributions have the same maximizing class because both transformations are monotone in r, but their numerical probabilities differ. For p=(0.6,0.4) and b=(0.8,0.2), our ratio-normalized result is(3/11,8/11). Do not present those values as the paper's softmax probabilities.

For a fixed query set, calculate accuracy for every permutation and report its range as well as its average:

@@EQ7@@

For four distinct example records, there are24 permutations. The program resolves a class-score tie in favor of class0 through `argmax`; that convention matters for a content-free or fully tied case.

<h2 id="implementation">Enumerate every order</h2>

The complete Python3.12/NumPy1.26.4 program uses negative examples at−1 and−0.7, positive examples at0.7 and1, and queries−1,−0.5,0.5,1. The class prior is(0.2,0.8), bandwidth0.8 and prior pseudo-count0.5. These constants are authored to expose the effects.

@@PROGRAM@@

With gamma=1, every order scores1.0 on these four queries. At gamma=0.5, raw accuracy ranges from0.5 to1.0, with mean about0.88542. Ratio correction gives1.0 for every order in that case. At gamma=0.2, corrected accuracy still ranges from0.75 to1.0: correction is not a guarantee.

`comparison` holds gamma at0.5 and changes the demonstrations. The chosen balanced order has raw accuracy0.5 and corrected accuracy1.0. Four positive-only demonstrations yield0.5 after correction. Flipping all labels gives0.0 after correction. The model still depends on the input-label mapping; a bias correction cannot invent missing class evidence or repair every wrong label.

One prediction costs O(k) for scalar inputs and uses two class accumulators. Exhaustive order evaluation over Q queries costs O(k! Qk); it is feasible here because k=4. For larger prompts, predeclare a sampled set of orders or a controlled ordering strategy. Charge their evaluation cost rather than reporting the best order for free.

<h2 id="limitations">Interpret randomized-label results narrowly</h2>

[Min and colleagues][min], sections3–4, compare gold and randomized labels across classification and multiple-choice tasks. Their default uses16 demonstrations; the largest models are evaluated on a smaller six-dataset subset. Randomizing labels often has a smaller effect than might be expected in those conditions. Their ablations also show variation across models and tasks.

That evidence does not establish that correct labels never matter, that a newly invented label mapping can always be recovered, or that demonstrations are interchangeable. Our counterexample makes the issue concrete: flipped labels destroy this classifier's performance. The counterexample does not refute Min's measurements; it shows why their empirical scope must be preserved.

The kernel model is permutation-invariant when gamma=1 and has only two numeric labels. A language model can respond to format, wording, semantic relationships, token frequencies and position in more complicated ways. Test new inputs, class balance, contradictory examples and domain shifts. Avoid presenting a favorable order as a universal prompt recipe.

<h2 id="exercises">Change one part of the demonstration</h2>

1. Why does gamma=1 remove order effects in this program?

<strong>Answer:</strong> Every recency factor becomes1, so each class score is an ordinary sum over the same examples. Reordering does not change that sum, apart from floating-point roundoff.

2. Compute ratio correction for p=(0.6,0.4), b=(0.8,0.2). Is it the paper's softmax distribution?

<strong>Answer:</strong> Ratios are0.75 and2, so normalization gives3/11 and8/11. The maximizing class matches softmax of those ratios, but the probability values differ.

3. Why does checking the best of24 orders on the final test set give a biased comparison?

<strong>Answer:</strong> The test has become a selection set. Pick the ordering rule on separate development data, freeze it, and evaluate once on untouched cases. Report the cost of evaluating candidate orders.

4. Do the gold/random-label results justify deliberately corrupting all labels in an unfamiliar task?

<strong>Answer:</strong> No. They are results for specified models and task collections. Our flipped-label example scores0.0, demonstrating that label dependence is possible. Preserve correct examples and test the actual task.

<h2 id="research">Three questions, three source locations</h2>

[Brown, section2][brown], defines the evaluation settings. [Min, sections3–4][min], tests which information in demonstrations matters under stated conditions. [Zhao, section5][zhao], changes label decision scores using a content-free baseline and explicitly distinguishes that procedure from confidence calibration. Prompt-selection methodology is covered in [prompt engineering](/en/wiki/prompt-engineering/); answer voting after generation is covered in [self-consistency](/en/wiki/self-consistency/).

[brown]: https://arxiv.org/pdf/2005.14165v4
[min]: https://arxiv.org/pdf/2202.12837v1
[zhao]: https://arxiv.org/pdf/2102.09690v1
''',r'''
<h2 id="intuition">例子没有换，答案却变了</h2>

拿两个负类、两个正类示例，先把正类放最后，再反转顺序。若方法更重视靠后的示例，即使四对输入输出完全相同，也可能改变预测。因此“用了四个例子”没有完整描述实验。

少样本提示把少量示范放在输入中。[Brown等人][brown]第2节的定义不让这些示例触发模型权重更新，但上下文仍会消耗计算。少样本提示是组织[上下文学习](/zh/wiki/in-context-learning/)的一种方式；模型如何从上下文适应任务，与实践中如何挑选示例，是不同问题。

本文使用固定的二分类核模型，显式编入近因效应，从而枚举四个示例的全部24种顺序。概率不由语言模型生成，近因参数也没有拟合论文实测。

<h2 id="theory">指定配对、次序和答案词表</h2>

设候选答案是一个有限集合。直接分类设置根据有序示例，选择概率最高的答案：

@@EQ1@@

一个标签可能包含多个词元，其序列概率相乘，在对数空间中则相加：

@@EQ2@@

所以分词、标签拼写、答案终止方式及是否按长度归一，都属于评测规格。只比较首词元通常不等价于比较完整标签。程序使用整数类别ID，跳过分词，展示其他影响而不冒称模拟这一因素。

选择与任务相关、配对正确、预测时可获得且与最终评测分离的示例，检查是否覆盖必要类别和失败情况。四个几乎相同的正类例子，与平衡集合提供的信息不同。增加数量可能有用，也可能占用上下文或放大误导模式；数量本身不能证明质量。

原创分类器为每个标量示例分配高斯相似度，再乘近因因子。i从1数到k：

@@EQ3@@

Tau用输入单位控制相似度宽度；gamma=1关闭近因加权，较小gamma降低早期示例影响。这是明确的建模选择，不是断言Transformer注意力遵循此式。

在各类别证据上加正伪计数alpha乘固定类别先验pi，再归一化：

@@EQ4@@

正先验防止零分，包括没有示例或相似度下溢的情况。没有示例时输出恰好是pi。Gamma=1时，数学求和不受次序影响；gamma小于1时，各类别可能获得不同的总近因权重。

[Zhao等人][zhao]第5节用无内容输入估计提示造成的标签偏好。为展示决策修正，本例`query=None`把全部相似度设为1，但保留近因、标签和先验。查询概率除以该基线，再归一化比值：

@@EQ5@@

所有基线分量必须为正。基线中稀少的标签被提升；基线不合适，也可能提升错误答案。这不构成置信度校准的证明。还要分清程序显示的概率与论文公式：Zhao的公式1对缩放后的概率做softmax，预测时取argmax。零偏置、对角缩放取基线倒数时：

@@EQ6@@

两种变换都对r单调，因此最大类别相同，具体概率却不同。若p=(0.6,0.4)、b=(0.8,0.2)，本例按比值归一的结果是(3/11,8/11)，不能把它写成论文softmax所得概率。

固定查询集后，计算每种排列的准确率，同时报告范围与均值：

@@EQ7@@

四条互不相同的示例记录有24种排列。程序通过`argmax`把类别分数平局判给类别0；在无内容或完全平局时，这一约定会影响结果。

<h2 id="implementation">把所有顺序都试一遍</h2>

完整程序使用Python3.12和NumPy1.26.4。负类示例位于−1、−0.7，正类位于0.7、1；查询为−1、−0.5、0.5、1。先验为(0.2,0.8)，带宽0.8，先验伪计数0.5。这些常量是为了显露机制而设定的原创条件。

@@PROGRAM@@

Gamma=1时，每种排列在这四个查询上都得1.0。Gamma=0.5时，原始准确率介于0.5和1.0，均值约0.88542；该条件下比值修正使所有排列达到1.0。Gamma=0.2时，修正后仍介于0.75和1.0，因此修正不是保证。

`comparison`固定gamma=0.5，再改变示例。所选平衡顺序的原始准确率为0.5，修正后为1.0；四个全正类示例修正后只有0.5；把所有标签翻转，修正后为0.0。模型仍依赖输入输出配对，偏差修正不能凭空补出缺失类别证据，也不能修复每个错标签。

标量输入的单次预测需O(k)运算，使用两个类别累加器。对Q个查询穷举排列需要O(k! Qk)，本例k=4才很轻量。更长提示应事先声明抽样顺序集合或受控排序策略，并计入评测成本，不能免费挑出最好顺序后只报其成绩。

<h2 id="limitations">限定解释随机标签实验</h2>

[Min等人][min]第3—4节在分类与多选任务中比较正确标签和随机标签。默认使用16个示例；最大的模型只在较小的六数据集子集上评测。在这些条件下，随机标签的影响经常小于直觉预期；消融也显示模型和任务间存在差异。

这不能证明正确标签永远无关、新造的标签映射总能被恢复，或示例可以任意互换。本例反例让边界具体可见：翻转标签会摧毁该分类器表现。这不否定Min的测量，而是说明必须保留其实验范围。

核模型在gamma=1时对排列不敏感，且只有两个数字标签。语言模型可能更复杂地响应格式、措辞、语义关系、词元频率和位置。应检查新输入、类别平衡、矛盾示例和领域变化，不把一个有利顺序写成通用提示配方。

<h2 id="exercises">只改变示例的一部分</h2>

1. 为什么gamma=1能消除本程序的顺序影响？

<strong>答案：</strong>每个近因因子都变为1，类别分数成为对同一组示例的普通求和。除了浮点舍入，重排不改变总和。

2. p=(0.6,0.4)、b=(0.8,0.2)，比值修正是多少？它是论文的softmax分布吗？

<strong>答案：</strong>比值为0.75和2，归一后为3/11和8/11。最大类别与对这些比值做softmax相同，概率值却不同。

3. 为什么在最终测试集上挑24种顺序中的最好者，会使比较有偏？

<strong>答案：</strong>测试集已变成选择集。应在独立开发数据上选排序规则，冻结后只在未碰过的样本上评测，并报告候选顺序的评测成本。

4. 正确/随机标签的实验结果，是否支持在陌生任务里故意损坏全部标签？

<strong>答案：</strong>不支持。它们针对特定模型和任务集合。本例翻转标签得0.0，说明标签依赖确实可能存在。应保留正确示例，并测试实际任务。

<h2 id="research">三个问题，对应三处资料</h2>

[Brown第2节][brown]定义评测设置。[Min第3—4节][min]检验特定条件下哪些示例信息有用。[Zhao第5节][zhao]用无内容基线改变标签决策分数，并明确区别于置信度校准。提示选择方法见[提示工程](/zh/wiki/prompt-engineering/)，生成后的答案投票见[自一致性](/zh/wiki/self-consistency/)。

[brown]: https://arxiv.org/pdf/2005.14165v4
[min]: https://arxiv.org/pdf/2202.12837v1
[zhao]: https://arxiv.org/pdf/2102.09690v1
''')
 save('structured-output',[
 r'\mathcal A=\mathcal P\cap\mathcal S\cap\mathcal R\cap\mathcal E.',
 r't=q\,u,\qquad q\in\{1,\ldots,10\},\quad 0\le u\le10^4,\quad 0\le t\le10^5.',
 r'P(A)=P(P)P(S\mid P)P(R\mid P,S)P(E\mid P,S,R).',
 r'P(\text{success by }B)=1-(1-p)^B,\qquad \mathbb E[N_B]=\sum_{j=0}^{B-1}(1-p)^j\quad\text{under independent identical attempts}.'
 ],r'''
<h2 id="intuition">The invoice adds up, but the price was invented</h2>

A source catalogue says a notebook costs3.50USD. An extracted record says quantity2, unit price4.00, total8.00. Its JSON parses. Its field types and ranges can satisfy a schema. Its arithmetic is correct. It still disagrees with the source.

Structured output is a machine-readable response governed by an explicit contract. The contract might use JSON Schema, a grammar or a fixed record type. Its purpose is to make downstream interpretation predictable. It does not by itself prove that the data are true. [JSONSchemaBench][geng], section5, distinguishes a framework accepting a schema, producing compliant outputs in observed runs, and truly implementing the schema's full semantics. Those are separate claims even before factual accuracy is considered.

Our application is a small invoice extraction pipeline. A non-AI baseline reads an already structured source record directly. If the source is free text, a model may propose a record, but the caller must still decide whether to accept it. The local example validates authored candidate strings; it does not call or simulate an extraction model.

<h2 id="theory">Use several checks with different jobs</h2>

Let P be the set accepted by the ingestion parser, S the schema-compliant records, R the records satisfying cross-field arithmetic, and E those supported by the source catalogue. The accepted set is their intersection:

@@EQ1@@

The pipeline stops at the first failed layer. P here includes our explicit resource and interoperability policy, not just the JSON grammar. [RFC8259, section4][rfc], recommends unique object names and explains that implementations differ on duplicates. Our application rejects duplicates rather than silently keeping the last value. That is a stricter ingestion choice, not a claim that the JSON grammar universally forbids them.

The schema requires item, quantity, unit price, total and currency. Quantity must be an integer from1 through10; prices and totals have finite nonnegative bounds. Currency must be one of two allowed strings. Every required key must exist, and extra keys are forbidden. [JSON Schema Validation, sections6.1.1–6.1.2 and6.5.3][validation], defines type, enumeration and required properties. [Core, section10.3.2.3][core], defines `additionalProperties` in relation to the property rules in the same schema object.

Do not confuse JSON's numeric integer semantics with a programming language's type hierarchy. The schema's integer type accepts a number with zero fractional part, including `3.0`. A JSON boolean is not a number; Python's `True` being an `int` subclass must not make it a valid quantity.

Next check the arithmetic contract:

@@EQ2@@

In this equation q is quantity, u is unit price and t is total. These bounds alone do not impose the equality. The program performs it separately using exact rational arithmetic. It then checks the item's existence, the exact source price and the source currency,USD. The schema permitsEUR to illustrate that the general record format can be broader than this particular source's evidence.

A schema keyword also needs the intended validator behavior. [Validation sections7.2.1–7.2.2][validation] distinguish format annotation from format assertion. A `format` label does not automatically establish that every tool has performed a full check. Even a syntactically valid address would not prove that its recipient exists. This invoice example uses no format keyword and claims no general-purpose schema implementation.

Pass rates need explicit denominators. The chain rule expresses final acceptance without assuming that the layers are independent:

@@EQ3@@

For our14 authored strings,11 pass ingestion,6 pass the schema,5 pass arithmetic and2 pass source evidence. Thus the successive rates are11/14,6/11,5/6 and2/5; their product is2/14. These are counts on a test fixture, not estimated production failure rates. Returning only “all accepted JSON was valid” would hide the rejection rate and the other layers.

<h2 id="implementation">Validate candidates before handing them onward</h2>

Run the complete program with Python3.12; it uses only the standard library. `SCHEMA` documents the single invoice contract. `schema_valid` implements just that contract by hand, not arbitrary JSON Schema. The local source catalogue is also authored.

The ingestion profile limits UTF-8 input to4,096 bytes, container depth to16, decimal significands to256 digits and the absolute decimal exponent to256. These application limits are narrower than JSON's syntax. The parser refuses non-JSON constants such asNaN and rejects duplicate keys. It first parses a byte-bounded string, then checks depth iteratively.

@@PROGRAM@@

A decimal is parsed from its source spelling, then converted to `Fraction` for multiplication. That avoids binary floating-point surprises and the default28-digit rounding context of Decimal arithmetic. For example,3 times0.10 equals0.30 exactly. A quantity written as3.0 is accepted; a quantity written as`true` or2.5 is rejected.

The fixture distinguishes malformed syntax, duplicate keys, missing fields, extra fields, type errors, arithmetic errors and unsupported facts. `wrong_price` is arithmetically consistent yet fails evidence; `unknown_item` fails because the catalogue lacks the item. No downstream action occurs when a record fails.

For a bounded input of length L, parsing and traversal are O(L) structural work, with at most O(L) stored content. Exact numeric operations also depend on operand digit length; the significand and exponent bounds keep that cost bounded here. A general schema with references or complex combinations needs its own resource analysis and validator tests.

<h2 id="limitations">Retry limits are part of the interface</h2>

Return a clear failure state when validation fails. A caller may request a corrected candidate, fall back to a deterministic parser, or ask for review. The program only consumes a provided list of candidate strings. Its default budget is two attempts; a valid third candidate is deliberately not inspected after the budget is exhausted.

For an illustrative model with independent attempts of identical success probability p, a budget B has the following success chance and expected number of attempted calls:

@@EQ4@@

The second expression follows by counting the probability of reaching each attempt. Real retries can repeat the same mistake, and correction prompts change the distribution. Do not use this formula as a guarantee for correlated model outputs. Log both success and attempts; retries consume latency and money even when final formatting succeeds.

[Geng and colleagues][geng] compare efficiency on commonly covered schema instances to avoid giving an easy subset an unfair speed advantage. Their empirical coverage is based on finite runs; true coverage means exact agreement with schema semantics. Neither implies that a factually wrong invoice is correct. Constrained decoding, discussed in [its own article](/en/wiki/decoding-constraints/), can restrict generation paths; post-generation validation still has a distinct job.

<h2 id="exercises">Find the layer that should reject it</h2>

1. A quantity is written as3.0, while another is written as`true`. What should this schema do?

<strong>Answer:</strong> Accept3.0 as an integer-valued number, subject to the other checks, and reject`true`. JSON booleans and numbers are distinct, regardless of Python's inheritance rules.

2. Why does the notebook record with quantity2, unit price4 and total8 fail?

<strong>Answer:</strong> It satisfies the field rules and arithmetic, but the source price is3.50USD. Internal consistency does not establish source support.

3. Compute the final acceptance rate from the four layer counts11,6,5,2 out of14 candidates.

<strong>Answer:</strong> Multiply11/14 by6/11 by5/6 by2/5 to obtain2/14, or1/7. The conditional denominators refer to the surviving candidates at each stage; independence is not required.

4. The third candidate is correct, but the first two failed and the retry limit is2. Should this call return success?

<strong>Answer:</strong> No. It returns a bounded failure after two attempts. The caller can explicitly start another workflow, but silently spending an extra attempt would violate the declared budget.

<h2 id="research">A format guarantee has a scope</h2>

Use [RFC8259][rfc] for JSON syntax and interoperability, [JSON Schema Validation][validation] for the field and format rules, and [Core][core] for applicator behavior. The selected2020-12 specification text was published inJune2022; the dialect name is not its publication date. [JSONSchemaBench, sections4–5][geng], provides the distinction between efficiency, observed coverage and full semantic coverage. This program's fixture and hand-written validator reproduce none of the benchmark engines or its performance claims.

[geng]: https://arxiv.org/pdf/2501.10868v1
[rfc]: https://www.rfc-editor.org/rfc/rfc8259
[validation]: https://json-schema.org/draft/2020-12/json-schema-validation
[core]: https://json-schema.org/draft/2020-12/json-schema-core
''',r'''
<h2 id="intuition">账算得平，单价却是编的</h2>

来源目录写明一本笔记本售价3.50USD。提取记录却写数量2、单价4.00、总价8.00。它能解析为JSON，字段类型和范围可以符合schema，算术也完全正确，但仍与来源不符。

结构化输出是遵守明确合同的机器可读响应，合同可以使用JSON Schema、文法或固定记录类型，目的是让下游解释可预测。它本身不证明数据真实。[JSONSchemaBench][geng]第5节区分框架接受某schema、观测运行产生符合输出，以及真正实现全部schema语义；即使暂不考虑事实准确性，这也是不同主张。

本文应用是一条小型发票提取流程。非AI基线直接读取已有结构化记录；来源若是自由文本，模型可以提出候选，但调用方仍须决定是否接受。本地示例验证原创候选字符串，没有调用或模拟提取模型。

<h2 id="theory">让不同检查各司其职</h2>

令P表示接入解析器接受的集合，S表示符合schema的记录，R表示跨字段算术成立的记录，E表示获得来源目录支持的记录。接受集合为它们的交集：

@@EQ1@@

流程遇到第一层失败就停止。这里P包含明确的资源和互操作策略，不只是JSON文法。[RFC8259第4节][rfc]建议对象成员名唯一，并说明不同实现怎样处理重复成员。本应用拒绝重复名，而不默默保留最后一个值；这是更严格的接入选择，不是声称JSON文法一概禁止它。

Schema要求商品、数量、单价、总价和币种。数量是1到10的整数，单价和总价有有限非负边界，币种来自两个允许字符串。必需字段均须存在，额外字段禁止。[JSON Schema Validation第6.1.1—6.1.2与6.5.3节][validation]定义类型、枚举和必需属性；[Core第10.3.2.3节][core]解释`additionalProperties`与同一schema对象内属性规则的关系。

不要混淆JSON的数值整数语义与某门语言的类型继承。Schema的integer接受小数部分为零的数，包括`3.0`；JSON布尔值不是数字，不能因为Python的`True`是`int`子类，就接受它作为数量。

接着检查算术合同：

@@EQ2@@

其中q是数量，u是单价，t是总价。字段边界本身不强制这个等式，程序用精确有理数运算单独检查。然后查商品是否存在、价格是否等于来源、币种是否是来源中的USD。Schema允许EUR，是为了说明通用记录格式可能比当前来源支持的范围更宽。

Schema关键字还需要对应的验证器行为。[Validation第7.2.1—7.2.2节][validation]区分format注解与format断言。出现一个`format`标签，不意味着所有工具都做了完整验证；即使邮箱语法有效，也不能证明收件人存在。本文发票例子没有使用format，也不声称实现通用schema引擎。

通过率要写明分母。下面用概率链式法则表示最终接受率，不假设各层独立：

@@EQ3@@

14条原创字符串中，11条通过接入解析、6条通过schema、5条通过算术、2条通过来源证据。因此逐层比例是11/14、6/11、5/6、2/5，相乘得2/14。这只是测试样例计数，不是生产故障率估计。只说“接受的JSON都有效”，会掩盖拒绝率及其他验证层。

<h2 id="implementation">把候选验证完，再交给下游</h2>

完整程序使用Python3.12标准库。`SCHEMA`说明单一发票合同，`schema_valid`只手写实现这份合同，不支持任意JSON Schema。本地来源目录同样是原创。

接入配置限制UTF-8输入最多4,096字节、容器深度16、小数有效数字256位、小数指数绝对值256。这些应用边界比JSON语法窄。解析器拒绝NaN等非JSON常量与重复键，先解析字节数受限的字符串，再迭代检查深度。

@@PROGRAM@@

小数按原始拼写解析，然后转成`Fraction`做乘法，避开二进制浮点误差，也避开Decimal默认28位算术精度的舍入。例如3乘0.10恰好等于0.30。数量写作3.0可接受，写作`true`或2.5会被拒绝。

样例分开语法错误、重复键、缺字段、多字段、类型错、算术错和无依据的事实。`wrong_price`算术自洽，却不符合来源；`unknown_item`因目录里没有商品而失败。记录失败时不执行下游动作。

对长度L的有界输入，解析和遍历需要O(L)结构性工作，至多存储O(L)内容。精确数字运算还取决于操作数位数；本例通过有效数字及指数边界限制成本。含引用或复杂组合的通用schema，需要自己的资源分析和验证器测试。

<h2 id="limitations">重试次数也是接口的一部分</h2>

验证失败时返回明确失败状态。调用方可以请求修正候选、回退到确定性解析器，或转交复核。程序仅消费预先给出的候选字符串列表，默认预算两次；前两次失败后，即使第三条有效，也故意不再查看。

若另作一个说明模型，假设每次尝试独立且成功率同为p，则预算B下的成功率和期望尝试次数为：

@@EQ4@@

第二式通过累计“能走到第几次尝试”的概率得到。真实重试可能重复同一错误，修正提示也会改变分布，不能把此式当相关模型输出的保证。应同时记录成功和尝试次数，最终格式通过也不等于重试没有延迟和费用。

[Geng等人][geng]在各引擎共同覆盖的schema实例上比较效率，避免简单子集获得不公平速度优势。经验覆盖来自有限运行，真实覆盖则要求约束与schema语义精确一致；二者都不能把事实错误的发票变成正确记录。[约束解码](/zh/wiki/decoding-constraints/)限制生成路径，生成后验证仍有独立职责。

<h2 id="exercises">找出应该拒绝它的那一层</h2>

1. 一个数量写作3.0，另一个写作`true`，这份schema应如何处理？

<strong>答案：</strong>3.0是整数值数字，可在其他检查满足时通过；`true`应拒绝。JSON布尔与数字不同，不受Python继承规则改变。

2. 笔记本数量2、单价4、总价8的记录为什么失败？

<strong>答案：</strong>它满足字段规则与算术，但来源单价是3.50USD。内部一致不能证明来源支持。

3. 14条候选逐层剩下11、6、5、2条，最终接受率是多少？

<strong>答案：</strong>11/14乘6/11乘5/6乘2/5，得到2/14，即1/7。每个条件分母都是进入该层的候选，不需要假设各层独立。

4. 第三条候选正确，但前两条失败且重试上限为2，本次调用应返回成功吗？

<strong>答案：</strong>不应。它尝试两次后返回有界失败。调用方可以显式启动新流程，但悄悄多花一次会违反已声明预算。

<h2 id="research">格式保证有自己的范围</h2>

JSON语法与互操作看[RFC8259][rfc]，字段和format规则看[JSON Schema Validation][validation]，应用器行为看[Core][core]。选用的2020-12规格文字发表于2022年6月，方言名不是发布日期。[JSONSchemaBench第4—5节][geng]区分效率、观测覆盖与完整语义覆盖。本程序的样例和手写验证器没有复现其中任何引擎或性能主张。

[geng]: https://arxiv.org/pdf/2501.10868v1
[rfc]: https://www.rfc-editor.org/rfc/rfc8259
[validation]: https://json-schema.org/draft/2020-12/json-schema-validation
[core]: https://json-schema.org/draft/2020-12/json-schema-core
''')
 print('Eight complete original bodies written;24 paired equations; no publication.')
if __name__=='__main__':main()
