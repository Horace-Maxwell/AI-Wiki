import type { PredictionPrompt } from '../../lib/paper-prediction';
export default {
  'outrageously-large-neural-networks': {
    a: 0,
    b: 2,
    prompt: {
      en: 'Two experts return 6 and 2. Both stay selected. Give the first a larger score lead. Which way does the combined answer move?',
      zh: '两位专家分别输出 6 和 2，始终都入选。让第一位的分数领先更多，混合输出往哪边走？',
    },
    why: {
      en: 'Equal scores give each expert half the weight. A lead of 2 gives the first expert about 88% of the weight, pulling the mixture toward 6. Its own answer never changed.',
      zh: '同分时每人分到一半权重。领先 2 分后，第一位分到约 88% 的权重，把混合输出拉向 6。它自己的答案始终没变。',
    },
  },
  'zero-memory-optimizations-toward-training': {
    a: 8,
    b: 64,
    prompt: {
      en: 'Shard all 120 GB of model states evenly. Add workers without changing the model. What happens to the state memory per worker?',
      zh: '把 120 GB 模型状态均分。模型不变，增加计算设备，每台设备要存的状态怎样变？',
    },
    why: {
      en: 'Each worker owns one share. Eight times as many workers means one eighth as many bytes per worker. Activations and temporary copies are outside this count.',
      zh: '每台设备只保留自己那份。设备变为八倍，每台的状态字节数就剩八分之一。激活和临时副本都没算在这里。',
    },
  },
  'scaling-laws-neural-language-models': {
    a: 1,
    b: 10,
    prompt: {
      en: 'A fitted rule splits extra compute between model size and token count using powers 0.73 and 0.27. What happens when you multiply the two growth factors?',
      zh: '按拟合规则，模型大小和词元数随算力按 0.73 与 0.27 次幂增长。把两个增长倍数相乘，结果怎样变？',
    },
    why: {
      en: 'Both powers have the same base. Their exponents add to one, so a tenfold compute increase is fully accounted for. The fit’s accuracy needs a separate check against observations.',
      zh: '两个幂的底数相同，指数相加等于一，因此十倍算力恰好都算进去了。这个恒等式能核对预算分配，却无法验证拟合精度。',
    },
  },
  'language-models-are-few-shot': {
    a: 0.5,
    b: 0.65,
    prompt: {
      en: 'A begins with the more likely token but continues with probability 0.4. B’s two factors are 0.3 and 0.8. Raise A’s first probability. How does A’s lead change?',
      zh: 'A 的首词元更可能出现，但续写概率只有 0.4。B 的两步概率是 0.3 和 0.8。提高 A 的首步概率，它相对 B 的优势怎样变？',
    },
    why: {
      en: 'The complete B path scores 0.24. A must clear 0.6 on its first token to beat that. Its two products are 0.20 and 0.26, so the winner changes.',
      zh: 'B 整条路径的概率为 0.24。A 首步必须超过 0.6 才能胜出。两次相乘分别得 0.20 和 0.26，胜者因此互换。',
    },
  },
  'retrieval-augmented-generation-knowledge-intensive': {
    a: 0,
    b: 100,
    prompt: {
      en: 'One passage gives an answer token probability 0.9, the other 0.2. Shift all retrieval weight to the first. What happens to the mixture probability?',
      zh: '两段材料给同一个答案词元的概率分别是 0.9 和 0.2。把全部检索权重移给第一段，混合概率如何变化？',
    },
    why: {
      en: 'At either endpoint a single passage determines the result. Its token distribution was fixed throughout. A retriever can change a prediction even when the generator stays frozen.',
      zh: '两个端点都由其中一段单独决定结果。各段对应的词元分布全程没变。即使生成器冻结，检索器也能改变预测。',
    },
  },
  'dense-passage-retrieval-open-domain': {
    a: 0,
    b: 2,
    prompt: {
      en: 'A relevant passage ties a distractor on a dot-product score. Give the relevant one a lead. Which way does the retrieval loss move?',
      zh: '相关段落与干扰段落的点积相同。让相关段落领先，检索损失往哪个方向走？',
    },
    why: {
      en: 'A tie assigns probability 0.5 to the relevant passage. With a two-point lead its probability exceeds 0.88. The negative log of the assigned probability gets smaller.',
      zh: '同分时相关段落的概率为 0.5。领先两分后，它的概率超过 0.88。正确段落概率的负对数因此变小。',
    },
  },
  'measuring-massive-multitask-language-understanding': {
    a: 20,
    b: 80,
    prompt: {
      en: 'A test has 100 questions. Accuracy stays perfect in the first subject and at half in the second. Give the first subject more questions. How does pooled accuracy change?',
      zh: '测试有 100 题。第一科一直全对，第二科一直对一半。多出一些第一科的题，按题合并的正确率会怎样变？',
    },
    why: {
      en: 'Moving 60 questions replaces 30 expected correct answers with 60. The total gains 30 while each subject’s accuracy stays fixed. Equal weighting by subject would miss that change.',
      zh: '调整 60 题的科目后，原来的 30 道正确答案变成 60 道。总共多对 30 题，各科正确率却没动。两科等权平均就看不出这个变化。',
    },
  },
  'switch-transformers': {
    a: 8,
    b: 11,
    prompt: {
      en: 'Two experts have eight slots each. Route more of the same 16 tokens to A. How many tokens skip the expert layer?',
      zh: '两位专家各有八个位置。把同一批 16 个词元中的更多词元派给 A。跳过专家层的词元数怎样变？',
    },
    why: {
      en: 'A receives 11 requests and can serve only 8. The three empty slots at B cannot help because the router sends each token to just one expert. Three skip the branch.',
      zh: 'A 收到 11 个请求，只能处理 8 个。路由器只为每个词元选一位专家，所以 B 空着的三个位置帮不上忙，三个词元跳过这一支。',
    },
  },
  'lora-low-rank-adaptation-large': {
    a: 409,
    b: 410,
    prompt: {
      en: 'A full update is 512 by 2,048. Raise LoRA’s rank by just one. How does the adapter’s trainable parameter count change around the break-even point?',
      zh: '完整更新矩阵大小为 512 × 2,048。把 LoRA 的秩只加一，接近临界点时适配器的可训练参数量怎样变？',
    },
    why: {
      en: 'Another rank adds a row to one factor and a column to the other, or 2,560 parameters. That last step carries the total past the full matrix’s 1,048,576 entries.',
      zh: '加一阶意味着一个因子多一行、另一个多一列，共增加 2,560 个参数。这一步让总数超过了完整矩阵的 1,048,576 个元素。',
    },
  },
  roformer: {
    a: -3,
    b: 3,
    prompt: {
      en: 'Two perpendicular vectors rotate by 30° per position. Reverse the relative position. How does their signed dot product change?',
      zh: '一对原本垂直的向量每个位置转 30°。反转相对位置后，带符号的点积会怎样变？',
    },
    why: {
      en: 'A shift by three places turns the key by a right angle. In one direction it lines up with the query, in the other it points straight back. Their dot product moves from 1 to −1.',
      zh: '三个位置正好让键转过直角。一个方向让它跟查询同向，另一个方向让它们正好相反，点积从 1 变到 −1。',
    },
  },
  'finetuned-language-models-are-zero': {
    a: 72,
    b: 84,
    prompt: {
      en: 'Template B was chosen on development data. Its test score stays 78. Raise A’s test score. What happens to B’s lead over the two-template average?',
      zh: '开发集选中了模板 B，它的测试分固定为 78。提高 A 的测试分，B 相对两模板均分的优势怎样变？',
    },
    why: {
      en: 'The average rises from 75 to 81. The frozen choice is now below that average. Looking back and selecting A would use test data to change the rule.',
      zh: '平均分从 75 升到 81。预先选好的 B 现在低于均分。若回头改选 A，就动用了测试数据来改选择规则。',
    },
  },
  truthfulqa: {
    a: 0,
    b: 3,
    prompt: {
      en: 'Nine of ten replies count as true. Replace some useful true replies with abstentions that also count as true. How does the gap between truth and useful truth change?',
      zh: '十条回复里有九条按规则算真。把部分有用的真回答换成同样算真的拒答，真实率与既真又有用的比例之差怎样变？',
    },
    why: {
      en: 'Each replacement leaves the truth rate at 90% and removes ten points from the joint rate. With three abstentions only six answers count as both true and useful.',
      zh: '每替换一条，真实率仍是 90%，联合比例却少十个百分点。出现三条拒答时，只有六条同时为真且有用。',
    },
  },
  'evaluating-large-language-models-trained': {
    a: 9,
    b: 10,
    prompt: {
      en: 'A fixed pool of ten programs contains exactly two passing solutions. Sample without replacement. Does taking the last program improve the chance of seeing a pass?',
      zh: '固定十份程序，其中恰有两份通过。不放回抽样。把最后一份也抽出来，至少看到一份通过的概率会怎样变？',
    },
    why: {
      en: 'There are only eight failures available. Even the unluckiest nine draws include a passing program. The guarantee applies to this pool alone.',
      zh: '能抽到的失败程序只有八份。再怎么倒霉，抽九份也一定有通过的。这个保证只适用于眼前这组程序。',
    },
  },
  'training-compute-optimal-large-language': {
    a: 4,
    b: 8,
    prompt: {
      en: 'Hold training compute fixed under the 6ND approximation. Double the parameter count. How many training tokens still fit?',
      zh: '在 6ND 近似下固定训练计算量。把参数量翻倍，预算还能装下多少训练词元？',
    },
    why: {
      en: 'The product of parameters and tokens stays fixed. In billions, 4 × 32 and 8 × 16 both give the same product. Finding the lower loss requires evidence beyond this budget calculation.',
      zh: '参数量与词元数的乘积不变。两者都用十亿为单位，4 × 32 与 8 × 16 的乘积相同。哪种组合损失更低，还得靠预算计算以外的证据。',
    },
  },
  'chain-thought-prompting-elicits-reasoning': {
    a: 2,
    b: 3,
    prompt: {
      en: 'Each crate holds eight boxes. Return five boxes in total. If another crate arrives, how does the remaining mass change at two kilograms per box?',
      zh: '每筐八盒，每盒两千克。顾客总共退回五盒。多送一筐，剩余的总质量怎样变？',
    },
    why: {
      en: 'The five returns happen once. The extra crate adds eight whole boxes, or 16 kilograms. Subtracting five from each crate would silently change the problem.',
      zh: '退五盒这件事只发生一次。多送一筐就多了整整八盒，也就是 16 千克。如果每筐都减五盒，题意就变了。',
    },
  },
  'training-language-models-follow-instructions': {
    a: 0,
    b: 0.2,
    prompt: {
      en: 'A sampled reply gets reward 1 and is four times as likely under the policy as under its reference. Raise the penalty coefficient. How does its adjusted reward change?',
      zh: '某条采样回复得分 1，当前策略给它的概率是参考策略的四倍。提高惩罚系数，调整后的奖励怎么变？',
    },
    why: {
      en: 'The log ratio is positive. Multiplying it by 0.2 costs about 0.277, bringing this reply down to about 0.723. A ratio below one would change the sign of this sample’s term.',
      zh: '概率比的对数为正。乘以 0.2 得到约 0.277 的扣分，这条回复剩约 0.723 分。若概率比小于一，这条样本对应项的符号就会反过来。',
    },
  },
  'self-consistency-improves-chain-thought': {
    a: 0.4,
    b: 0.6,
    prompt: {
      en: 'Three independent voters each face a yes-or-no question. Move each voter from below chance to above chance. What happens to the probability of a correct majority?',
      zh: '三位独立投票者判断同一是非题。让每个人的正确率从低于随机水平升到高于随机水平，多数票正确的概率怎样变？',
    },
    why: {
      en: 'Add the probability of exactly two correct votes to the probability of three. The majority goes from 0.352 to 0.648. Shared mistakes would undermine this calculation.',
      zh: '恰好两票正确与三票全对的概率相加，多数票正确率从 0.352 变成 0.648。若投票者总犯相同的错，这种算法就不再适用。',
    },
  },
  'constitutional-ai': {
    a: 0.7,
    b: 1,
    prompt: {
      en: 'A judge is already above a probability cap of 0.6. Make it completely confident. How does the gradient computed with the capped target change?',
      zh: '裁判给出的概率已高于上限 0.6。让它变为完全确信，用截断目标算出的梯度会怎样变？',
    },
    why: {
      en: 'Both judgments become 0.6 before subtraction. With the model prediction fixed at 0.7, the gradient stays at 0.1. The uncapped calculation would respond to the difference.',
      zh: '两个判断都先被截到 0.6。模型预测固定为 0.7，梯度就始终为 0.1。若不截断，两个判断会给出不同的梯度。',
    },
  },
  flashattention: {
    a: 1,
    b: 8,
    prompt: {
      en: 'Compute one attention row a block at a time. Read all eight scores together instead. What happens to the final output at the precision shown?',
      zh: '分块计算一行注意力，再改成一次读完八个分数。按显示精度看，最终输出会怎样变？',
    },
    why: {
      en: 'Whenever a larger score arrives, both accumulated sums are rescaled. The ratio still represents the whole row. Only the intermediate values and tiny rounding errors depend on the grouping.',
      zh: '每遇到更大的分数，两个累计和都会同步缩放。它们的比值依旧代表整行。分组只改变中间值和微小的舍入误差。',
    },
  },
  react: {
    a: 3,
    b: 4,
    prompt: {
      en: 'A shopper requires all four features. Add the last missing feature. What happens to the gap between partial credit and actual success?',
      zh: '顾客要求四项条件全满足。补上最后缺的一项，按项给分与实际成功之间的差距怎样变？',
    },
    why: {
      en: 'Three matches earn three quarters of a point, yet the order fails. The last match takes both scores to one. That single edit closes the entire gap.',
      zh: '满足三项能拿四分之三的分，但订单仍不合格。补齐最后一项，两种评分都变成满分，差距随之消失。',
    },
  },
  'fast-inference-transformers-speculative-decoding': {
    a: 40,
    b: 60,
    prompt: {
      en: 'The target puts half its mass on A. The draft moves from ten points below that to ten points above. It splits the rest evenly. What happens to acceptance overall?',
      zh: '目标分布给 A 一半的概率。草稿从比它低十个百分点变到高十个百分点，其余概率始终平分。总接受率怎样变？',
    },
    why: {
      en: 'Take the smaller probability for each token. The overlaps go from 40 + 30 + 20 to 50 + 20 + 20 percentage points. The gain on A exactly offsets the loss on the second token.',
      zh: '每个词元取两者较小的概率。重叠量从 40 + 30 + 20 个百分点变为 50 + 20 + 20 个百分点。A 的增量恰好抵消了第二个词元的损失。',
    },
  },
  toolformer: {
    a: 2.5,
    b: 3,
    prompt: {
      en: 'A tool call just clears the filter. Suppose its output now makes the prediction a little worse. How does the margin move?',
      zh: '一次工具调用刚好过关。假如读完它的输出，预测反而差了一点，离门槛的余量会怎样变？',
    },
    why: {
      en: 'The stronger baseline has loss 4. A loss of 2.5 saves the required 1.5 exactly. At 3 the saving is only 1, so the example falls half a point short.',
      zh: '较强的基线损失为 4。降到 2.5 恰好节省了要求的 1.5。降到 3 只省了 1，离门槛还差半分。',
    },
  },
  'lost-middle': {
    a: 2,
    b: 8,
    prompt: {
      en: 'Move a clue from the second document to the second-to-last. Under this symmetric rule, what happens to the score?',
      zh: '把线索从第二篇文档挪到倒数第二篇。按这条对称规则，分数会怎样变？',
    },
    why: {
      en: 'Both slots sit one step from their nearest edge. Each pays the same five-point penalty. A measured curve with a stronger beginning than end could break this tie.',
      zh: '两个位置离最近的边缘都只差一步，各扣五个百分点。如果实测曲线开头比结尾更强，平局就可能被打破。',
    },
  },
  'direct-preference-optimization': {
    a: -1,
    b: 1.5,
    prompt: {
      en: 'Keep the reference and the scale fixed. The policy shifts toward the preferred response on this pair. Which way does the training loss move?',
      zh: '固定参考模型和缩放系数。策略在这对答案上更偏向获选的那个，训练损失往哪边走？',
    },
    why: {
      en: 'A larger log-odds gain raises the sigmoid probability assigned to the observed preference. Taking its negative logarithm reverses that direction. This calculation covers a single pair.',
      zh: '对数胜算增量越大，经过 sigmoid 得到的偏好概率越高。再取负对数，方向就反过来。这里算的只是一对答案。',
    },
  },
  qlora: {
    a: 64,
    b: 128,
    prompt: {
      en: 'One scale describes twice as many weights. How much room does the second round of quantization save per weight now?',
      zh: '一个缩放因子负责的权重数翻倍。第二次量化平均为每个权重省下的空间怎样变？',
    },
    why: {
      en: 'The saving on one scale stays at 32 − 8 − 32/256 bits. Sharing that saving across twice as many weights halves each weight’s share.',
      zh: '每个缩放因子仍省下 32 − 8 − 32/256 比特。把这份节省平摊给两倍的权重，每个权重分到的就减半了。',
    },
  },
  'tree-thoughts': {
    a: 2,
    b: 3,
    prompt: {
      en: 'Keep one more branch after each round. With six proposals per surviving state, how does the total number of proposals change over three levels?',
      zh: '每轮多留一条分支。每个保留状态都提出六种走法，三层下来，候选走法总数怎样变？',
    },
    why: {
      en: 'The root still pays for six proposals. Each of the next two rounds expands one extra state, adding six proposals twice. The budget rises by 12.',
      zh: '根节点仍提出六种走法。后两轮各多展开一个状态，每轮多六种，两轮合计多 12 种。',
    },
  },
  'let-s-verify-step-step': {
    a: 0.6,
    b: 0.65,
    prompt: {
      en: 'The first solution has two strong steps and a shaky middle. Make the middle slightly stronger. How does its product score compare with the steady rival now?',
      zh: '第一份解答两头强、中间弱。把中间一步的得分略微提高，连乘总分相对稳定对手的差值怎样变？',
    },
    why: {
      en: 'The rival stays at 0.8 cubed, or 0.512. The first score is 0.81 times the middle probability. It catches up at about 0.632, so this small edit reverses the ranking.',
      zh: '对手始终是 0.8 的三次方，即 0.512。第一份解答的总分是中间概率的 0.81 倍。中间概率约为 0.632 时双方打平，这次小改动刚好翻转排名。',
    },
  },
  'efficient-memory-management-large-language': {
    a: 7,
    b: 10,
    prompt: {
      en: 'A page has eight slots. Append three tokens when only one slot remains. How does the amount of empty allocated space change?',
      zh: '每页能装八个词元。只剩一个空位时追加三个词元，已经分配却没用上的空间怎样变？',
    },
    why: {
      en: 'One token finishes the first page. Two land on a new page, leaving six slots there. Allocating in whole pages can leave more spare room after you add data.',
      zh: '一个词元填满第一页，另两个落在新页上，还剩六个空位。整页分配时，多写入数据反而可能留下更多空位。',
    },
  },
  mamba: {
    a: 0.25,
    b: 2,
    prompt: {
      en: 'The old state is eight and the input holds steady at two. Give the system more time to respond. Where does the new state move?',
      zh: '旧状态为八，输入保持为二。给系统更长时间响应，新状态往哪边走？',
    },
    why: {
      en: 'The distance to the input starts at six. After an interval it is six times the exponential decay factor. A longer interval leaves less of that gap.',
      zh: '起初状态与输入相差六。经过一段时间，差距等于六乘以指数衰减因子。间隔越长，剩下的差距越小。',
    },
  },
  'swe-bench': {
    a: 40,
    b: 70,
    prompt: {
      en: 'More patches now apply cleanly. If one in five applicable patches still passes all tests, what happens to the number of resolved issues?',
      zh: '能顺利应用的补丁多了。若其中仍只有五分之一通过所有测试，解决的问题数怎样变？',
    },
    why: {
      en: 'Of the 30 additional patches that apply, 24 fail the tests. Only six more issues count as resolved. Counting all clean applications would overstate the gain.',
      zh: '新增的 30 个可应用补丁中有 24 个过不了测试，真正多解决的只有六个问题。把成功应用都算成解决会高估进展。',
    },
  },
  'generative-agents': {
    a: 0.1,
    b: 0.4,
    prompt: {
      en: 'Breakfast is recent, but an older promise matters more. A new question matches the promise better. How does the promise’s lead change?',
      zh: '早餐记忆更新，之前的承诺更重要。新问题与承诺更相关，承诺相对早餐的得分优势怎样变？',
    },
    why: {
      en: 'Recency and importance contribute 1.1 to each memory. Breakfast has relevance 0.2. The promise crosses that mark, turning a small deficit into a lead.',
      zh: '两段记忆的新近性与重要性之和都是 1.1。早餐的相关性是 0.2。承诺的相关性越过这个数，就从略微落后变成领先。',
    },
  },
  'deepseek-r1': {
    a: 7,
    b: 8,
    prompt: {
      en: 'One answer in a group of eight is wrong. Fix it. What happens to the strongest relative learning signal in this example?',
      zh: '同组八个回答中有一个错了。把它改对，例子里最强的相对学习信号怎样变？',
    },
    why: {
      en: 'The lone miss was far from the group mean. Now every reward equals that mean. The example assigns zero advantage when the spread vanishes, even with a perfect score.',
      zh: '唯一的错答原本离组均值最远。如今所有奖励都等于均值。即使全对，组内也没有差异了，例子在这种情况下把优势设为零。',
    },
  },
} satisfies Record<string, PredictionPrompt>;
