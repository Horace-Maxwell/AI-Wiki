"""One-shot original bilingual012h manuscripts; no registration or overwrite."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';S=json.loads((P/'settings-012h.json').read_text());OUT={}
def chapter(topic,en,zh,equations):
    assert len(equations)==S[topic]['formulas']
    for lang,body in [('en',en),('zh',zh)]:
        for i,eq in enumerate(equations,1):
            token=f'@@{i}@@';assert body.count(token)==1,(topic,lang,token);body=body.replace(token,'$$\n'+eq.strip()+'\n$$')
        assert body.count('@@PROGRAM@@')==1
        body=body.strip()+'\n\n'+'\n'.join(f"[source{i}]: {source['url']}" for i,source in enumerate(S[topic]['sources'],1))+'\n'
        OUT[P/f'drafts-012h/{topic}/{lang}.body']=body

chapter('causal-masking',r'''
<h2 id="intuition">A covered answer can still arrive through another door</h2>

Give a model the sequence “red, blue, red” and ask it to predict those same tokens at the same positions. Hiding future attention links does not make this a fair next-token task: the current input already contains the answer. A residual connection can carry it straight to the prediction head.

Causal masking restricts which earlier representations a query may read. Target shifting determines which token the query is supposed to predict. The [original Transformer][source1] uses both: its decoder attends through the current input position, while the target sequence is shifted relative to the inputs. Start with [multi-head attention](/en/wiki/multihead-attention/) and [autoregressive models](/en/wiki/autoregressive-models/).

Think of the attention matrix as a reading permission table. Rows are readers, or queries; columns are available records, or keys. A triangular picture is convenient when both axes begin at the same position. During cached generation they often do not. The [GPT-2 implementation][source2] accounts for that offset when constructing a rectangular mask.

<h2 id="theory">Visibility, indexing and a proof of isolation</h2>

Let query and key positions be integers, with later positions representing later input tokens. A permitted key must be no later than its query and must not be padding. Use zero for an allowed additive mask entry and negative infinity otherwise:

@@1@@

With finite query, key and value vectors, masked attention is:

@@2@@

Here each row of the softmax sums to one over its allowed keys. At least one key must be allowed for every query that is actually evaluated. An entirely blocked row is not a meaningful probability distribution; the program raises an error. Library conventions differ: a boolean `True` may mean “allow” in one interface and “block” in another. This implementation explicitly means “allow.”

For a sequence of targets indexed from one, teacher forcing supplies the known previous target as the next input. If the loss includes only active target positions, its normalization counts those positions:

@@3@@

The symbol BOS denotes a beginning-of-sequence token. Position one can attend to its own BOS representation without seeing the first target. During training all inputs are available in memory, so the matrix operation can run in parallel; the mask enforces the dependence structure. Generation still has to obtain each new token before using it as the next input.

Why does the restriction survive multiple layers? Suppose the input representation at position i uses only that input token and its fixed position. At each layer, attention at i reads representations at j no greater than i. By induction those representations depend only on inputs through i. Residual additions, per-token feed-forward networks and normalization across that token’s feature dimensions preserve this property:

@@4@@

The derivative statement treats input embeddings as continuous variables. It assumes there is no extra sequence-wide pooling, normalization or other operation carrying future information into the prefix. It is a statement about model computation, not a claim about causal relationships in the world. It also does not repair an unshifted target sitting in the current residual stream.

For a cache containing P past positions, a new chunk’s row r has absolute position P+r. Key column c is allowed through that position:

@@5@@

With P=3 and two new queries, the rows allow columns 0–3 and 0–4, respectively. A naive two-by-five lower triangle would allow only column 0 in the first row and columns 0–1 in the second. It blocks valid history rather than implementing the intended decoder.

Applying a mask after the softmax introduces a separate trap. Multiplying probabilities by zeros removes mass. Renormalizing the remaining weights is mathematically equivalent to masking finite logits first, provided some allowed probability remains; merely multiplying is not:

@@6@@

In floating-point code, pre-softmax masking also avoids relying on tiny surviving probabilities after a badly scaled full softmax. A finite negative sentinel is an approximation whose behavior depends on numerical scale. This example uses negative infinity and explicitly rejects empty rows.

<h2 id="implementation">Change the future and inspect the prefix</h2>

Save the following program as `causal_masking.py` and run it with Python 3 and NumPy. It performs real attention calculations and a two-layer residual experiment; it does not train a language model.

@@PROGRAM@@

The fixed seed generates five three-dimensional inputs. Changing the final two inputs leaves the first three outputs exactly unchanged under the causal mask. With unrestricted attention, their maximum change is about 1.56109. The correctly offset two-query chunk matches the corresponding full attention outputs exactly.

The copied-target experiment is deliberately separate. Copying the unshifted alternating labels gets accuracy one without learning sequence structure. After inserting BOS and shifting, the same copying rule gets zero on this particular alternating example. Zero is not the performance of a trained causal model; it exposes what the trivial shortcut was using.

Dense attention with n queries, n keys and width d costs order n²d after projection and stores n² weights. A cached chunk with m queries and P+m keys uses an m-by-(P+m) attention matrix. A dense mask containing many blocked entries does not itself make dense multiplication cheaper. Sparse or fused implementations need separate engineering.

<h2 id="limitations">Check the other routes into the answer</h2>

A padding-key mask prevents reading padded values, but does not force padded query outputs to zero. Exclude those positions from the loss and handle queries with no valid history explicitly. Packing multiple documents into one row may also require a document-identity condition so one document cannot read another unless that behavior is intended.

The isolated stack here uses only attention, residual addition and pointwise tanh. A full decoder adds learned projections, normalization, feed-forward layers and an output distribution. Future-isolation tests must cover those actual paths too. Caching assumes unchanged parameters, position conventions and past computation; training-time stochastic changes can invalidate a comparison.

<h2 id="exercises">Find the shortcut before measuring accuracy</h2>

1. A cache has three tokens and a new chunk has two. Write its boolean attention mask.

<strong>Answer:</strong> The rows are `[1,1,1,1,0]` and `[1,1,1,1,1]`. Rows represent absolute positions three and four, not zero and one. Check the query/key axis convention before drawing a triangle.

2. Four logits are equal. You keep three keys by multiplying the softmax weights by a mask. What is the remaining row sum, and how do you repair it?

<strong>Answer:</strong> Each weight was one quarter, so the sum becomes three quarters. Divide the allowed weights by three quarters to obtain one third each, or mask the forbidden logit before the softmax. Reject the case with no allowed key.

3. Does removing the attention diagonal prevent a model from copying an unshifted target through a residual connection?

<strong>Answer:</strong> No. The residual bypasses attention and still contains the current input token. Shift the inputs relative to targets or use an appropriate corruption objective; a stricter attention triangle cannot remove a separate information path.

4. Extend the program with a mean over all sequence positions before each layer. Will changing future inputs still leave the prefix unchanged?

<strong>Answer:</strong> In general it will not. The sequence-wide mean carries changed future values into earlier positions. The induction relied on the other operations being per-token. Test both the perturbation result and the location of that new dependence rather than trusting the visible attention mask.

<h2 id="research">Read the mask together with the input convention</h2>

The [Transformer decoder description][source1] explicitly combines masking with an offset between inputs and outputs. The [fixed GPT-2 source][source2] supplies a useful engineering cross-check: its mask aligns from the lower right of the query-key rectangle, and its position indices include the past length. The code is read as a source, not imported or executed here. Next, examine [positional encoding](/en/catalogue/?q=positional-encoding) and [decoder-only models](/en/catalogue/?q=decoder-only-models), where a correct mask becomes part of a complete conditional distribution.
''',r'''
<h2 id="intuition">遮住答案，还要检查另一扇门</h2>

把“红、蓝、红”交给模型，再让它在相同位置预测这三个词。即使遮住未来的注意力连接，这也不是公平的下一个词预测任务：当前输入已经包含答案。残差连接可以把答案直接送到预测头。

因果掩码规定一个query能读取哪些位置的表示；目标移位规定这个query究竟要预测哪个token。[原始Transformer][source1]同时采用两者：解码器可以读取当前输入位置，但目标序列相对输入移位。建议先读[多头注意力](/zh/wiki/multihead-attention/)与[自回归模型](/zh/wiki/autoregressive-models/)。

把注意力矩阵看成一张读取权限表：行是读者，即query；列是可查阅的记录，即key。两根坐标轴从同一位置开始时，三角形很方便。使用缓存生成时，两轴常常起点不同。[GPT-2的实现][source2]构造矩形掩码时就考虑了这个偏移。

<h2 id="theory">可见性、索引与隔离证明</h2>

用整数表示query和key的位置，数值越大，输入token越靠后。允许读取的key既不能晚于query，也不能是padding。加性掩码在允许处取零，在其余位置取负无穷：

@@1@@

query、key和value向量有限时，带掩码的注意力为：

@@2@@

softmax的每一行在允许读取的key上归一化。每个实际参与计算的query至少需要一个可读key。整行被遮住时，不存在有意义的概率分布；本程序明确报错。不同接口的布尔约定可能相反：有的把`True`解释为允许，有的解释为屏蔽。本实现明确采用“允许”。

目标从一开始编号。教师强制训练把已知的前一个目标作为下一位置的输入。如果只在有效目标位置计算损失，归一化分母也只统计这些位置：

@@3@@

BOS是序列开始标记。第一位置读取自己的BOS表示，并没有看见第一个目标。训练时，所有输入已经位于内存中，矩阵运算可以并行；掩码负责限制依赖关系。生成时则仍须先得到新token，才能把它作为下一步输入。

限制为什么能跨多层保持？假定位置i的初始表示只使用该输入token及其固定位置。每一层中，i的注意力只读取不晚于i的表示。归纳可知，这些表示也只依赖截至i的输入。残差相加、逐token前馈网络，以及沿该token特征维归一化，都保留这个性质：

@@4@@

偏导表达把输入嵌入视为连续变量。它要求没有额外的全序列池化、归一化或其他路径，把未来信息送回前缀。这是模型计算的依赖性质，不是现实世界因果关系的结论；它也不能修复当前残差中已经存在的未移位目标。

若缓存中有P个过去位置，新块第r行的绝对位置是P+r。key列c可以读取到这个位置为止：

@@5@@

P=3、新增两个query时，两行分别允许列0—3和0—4。直接对一个二乘五矩阵取普通下三角，第一行只允许列0，第二行只允许列0—1。这样会错误屏蔽有效历史，而不是实现所需的解码器。

softmax之后再加掩码，还有一个独立陷阱：把部分概率乘零，会丢掉总质量。在至少保留一个非零概率的条件下，重新归一化与先屏蔽有限logit数学等价；只乘零则不等价：

@@6@@

在浮点计算中，先屏蔽logit还避免依赖一次尺度失衡的完整softmax之后残留的极小概率。有限负常数只是近似，实际效果取决于数值尺度。本例使用负无穷，并显式拒绝空行。

<h2 id="implementation">改动未来，检查前缀</h2>

把下列完整程序保存为`causal_masking.py`，使用Python 3与NumPy运行。它实际计算注意力和两层残差实验，不训练语言模型。

@@PROGRAM@@

固定种子生成五个三维输入。改动最后两个输入后，因果掩码下前三个输出完全不变；使用不受限的注意力时，最大变化约为1.56109。正确处理位置偏移的双query块，与完整注意力计算的对应输出完全一致。

复制目标的实验刻意单独设置。直接复制未移位的交替标签，不必学习序列结构就能得到准确率一。插入BOS并移位后，同一条复制规则在这个具体交替例子上得到零。零不是训练后因果模型的性能，而是用来揭示原先的捷径读到了什么。

投影完成后，n个query、n个key和宽度d的稠密注意力需要约n²d量级计算，存储n²个权重。若缓存有P个位置，新块有m个query，注意力矩阵大小为m乘(P+m)。稠密掩码中有很多屏蔽项，并不会自动降低稠密乘法成本；稀疏或融合实现需要另外设计。

<h2 id="limitations">检查答案进入模型的其他路径</h2>

padding-key掩码阻止读取填充值，但不会自动让padding-query的输出变成零。应把这些位置排除在损失之外，并明确处理没有有效历史的query。把多个文档打包到同一行时，还可能需要文档身份条件；除非任务本来就允许，否则一个文档不应读取另一个文档。

本例的隔离实验只包含注意力、残差相加与逐元素tanh。完整解码器还包括学习投影、归一化、前馈层和输出分布。未来隔离测试必须覆盖实际存在的这些路径。缓存比较要求参数、位置约定与过去计算不变；训练中的随机变化可能破坏等价比较。

<h2 id="exercises">先找捷径，再看准确率</h2>

1. 缓存中有三个token，新块有两个。写出它的布尔注意力掩码。

<strong>答案：</strong>两行为`[1,1,1,1,0]`与`[1,1,1,1,1]`。它们对应绝对位置三和四，不是零和一。画三角形之前，先核对query/key两轴的约定。

2. 四个logit相等。把softmax权重与掩码相乘，只留下三个key。行和是多少，怎样修复？

<strong>答案：</strong>原来每个权重是四分之一，剩余行和为四分之三。把保留权重除以四分之三，就得到各三分之一；也可以在softmax之前屏蔽禁止读取的logit。若没有可读key，应拒绝这次计算。

3. 去掉注意力对角线，能阻止模型通过残差复制未移位目标吗？

<strong>答案：</strong>不能。残差绕过注意力，仍然包含当前输入token。应把输入相对目标移位，或采用适当的输入破坏目标；更严格的注意力三角形不能消除另一条信息路径。

4. 在每层之前加入一次全序列均值。改动未来输入后，前缀还一定不变吗？

<strong>答案：</strong>一般不再保证。全序列均值会把变化的未来值带到早期位置。归纳证明依赖其他操作逐token进行。既要检查扰动结果，也要定位新依赖从哪里进入，不能只信任画出来的注意力掩码。

<h2 id="research">把掩码和输入约定一起读</h2>

[Transformer解码器说明][source1]明确把掩码与输入输出之间的移位结合。[固定版本GPT-2源码][source2]提供了工程核对：矩形掩码从右下对齐，位置索引包含过去长度。本地只把源码作为阅读资料，没有导入或执行。接着可以看[位置编码](/zh/catalogue/?q=positional-encoding)和[解码器型模型](/zh/catalogue/?q=decoder-only-models)，观察正确掩码怎样成为完整条件分布的一部分。
''',[
r'''M_{ij}=\begin{cases}0,&k_j\le q_i\text{ and key }j\text{ is valid},\\-\infty,&\text{otherwise}.\end{cases}''',
r'''A=\operatorname{softmax}_{\mathrm{row}}\left(\frac{QK^\top}{\sqrt{d_k}}+M\right),\qquad O=AV.''',
r'''u_t=\begin{cases}\mathrm{BOS},&t=1,\\x_{t-1},&t>1,\end{cases}\quad p_t=\operatorname{softmax}(Wh_t+b),\quad \mathcal L=-\frac{\sum_t m_t\log p_t(x_t)}{\sum_t m_t},\quad \sum_t m_t>0.''',
r'''h_i^{(\ell)}=F_\ell(u_1,\ldots,u_i),\qquad \frac{\partial h_i^{(\ell)}}{\partial u_j}=0\quad(j>i).''',
r'''M^{\mathrm{chunk}}_{rc}=\begin{cases}0,&c\le P+r,\\-\infty,&c>P+r,\end{cases}\qquad 0\le r<m,\quad 0\le c<P+m.''',
r'''\widetilde A_{ij}=A_{ij}\mathbf1[j\in\mathcal A_i],\qquad \sum_j\widetilde A_{ij}\le1,\qquad A'_{ij}=\frac{\widetilde A_{ij}}{\sum_k\widetilde A_{ik}}.'''])

chapter('positional-encoding',r'''
<h2 id="intuition">The same words can describe different events</h2>

“Dog bites person” and “Person bites dog” contain the same words. A model that treats the input only as a bag cannot distinguish their roles. Content-only self-attention moves its outputs along with a permutation of its inputs. It does not create an independent sense of which slot came first.

The [Transformer paper][source1] adds a position vector to every token embedding. Positions can come from a learned table or a fixed formula. This chapter studies absolute positions and their sinusoidal form; [Shaw and colleagues][source2] instead represent relationships between pairs of positions. Read [self-attention](/en/wiki/self-attention/) and [inner products](/en/wiki/inner-products/) first.

<h2 id="theory">A coordinate is useful only through what the model learns from it</h2>

Let X contain one token vector per row and Π be a permutation matrix. For content-only attention F, permuting the queries, keys and values together permutes the output in the same way:

@@1@@

The reason is that the score matrix is permuted on both axes; row-wise softmax and weighted aggregation respect those permutations. This statement assumes no fixed causal mask or other position-dependent operation. A causal mask already distinguishes which positions can read which others, so it breaks the unrestricted permutation symmetry even without added position vectors.

An absolute position vector p_i is attached to slot i. With row-vector embeddings e_i and projection matrices W_Q and W_K, the attention score expands into four terms:

@@2@@

The terms express content-content, content-position, position-content and position-position interactions. Adding a position vector therefore does not force attention to be a pure function of relative distance. Even if the position-position term has a clean shift identity, the two cross terms need not.

For even width d, sinusoidal encoding assigns a sine/cosine pair to each frequency:

@@3@@

Here PE(p) is written as a column vector; its transpose supplies an input row. The implementation uses d=8 and base 10000. Different frequencies provide coordinates that change at different rates. No position parameter is trained. A learned table instead stores an independent vector for each supported index; the [BERT implementation][source3] checks that the sequence fits within its configured table before slicing the required rows.

For one frequency, the sine and cosine angle-addition identities yield a linear shift operator. Applied to a column pair, the signs are:

@@4@@

Stack these two-by-two blocks to shift a full encoding. The signs depend on the order `[sin, cos]`; the familiar rotation matrix for `[x, y]` uses a different convention. For pure sinusoidal vectors, their dot product and norm follow directly:

@@5@@

This identity concerns the raw position vectors. Arbitrary learned projections and interactions with token content do not inherit it automatically. Likewise, a formula being defined at position 1000 does not show that a model trained only through position 100 will make useful predictions there.

To isolate that distinction, fit a scalar position readout on four positions using the minimum-norm least-squares solution:

@@6@@

P_T contains the training encodings as rows, and t contains their position numbers. There are eight coefficients but only four training examples. The pseudoinverse chooses a particular interpolating solution; the training data do not guarantee how it behaves beyond those positions.

<h2 id="implementation">Shift, permute and extrapolate</h2>

Save as `positional_encoding.py`; Python 3 and NumPy are sufficient.

@@PROGRAM@@

The content-only permutation error is below 1e-15. Permuting tokens while keeping position vectors attached to their original slots changes the result, with a maximum difference about 1.51206. The sinusoidal shift and pure-position dot-product identities agree to floating-point precision, while shifting positions in the content-plus-position scores changes them by about 3.55049.

The small readout fits positions 0–3 with MSE about 6e-30. On positions 4–11 its MSE is about 0.516251. Those numbers show a concrete failure of guaranteed extrapolation, not a general verdict on sinusoidal encodings. Different targets, training positions, model classes and regularization can behave differently.

Generating n encodings costs order nd and stores nd numbers. The formula has no learned parameters. A learned table with L rows has Ld parameters. Either choice still feeds an attention computation whose dense score matrix is quadratic in sequence length.

<h2 id="limitations">Distinct coordinates are not a trained skill</h2>

Finite precision matters for very large angles. A single frequency repeats periodically; multiple frequencies provide a richer signature, but neither visual distinctness nor a constant norm proves reliable long-context reasoning. Extending a learned table also requires a policy for the new rows and usually further evaluation or training.

The [original paper][source1] describes sinusoidal extrapolation as a motivation and reports similar results for its learned and sinusoidal variants in the stated experiments. That is narrower than a theorem about every trained model. Our least-squares task deliberately measures a simple numerical target rather than language understanding.

<h2 id="exercises">Which part of the computation remembers order?</h2>

1. For width two, what are the encodings at positions zero and π/2?

<strong>Answer:</strong> The single frequency is one, giving `[0,1]` and `[1,0]`. The program accepts real positions for algebraic experiments, although token positions are normally integers.

2. Why is the raw sinusoidal dot product unchanged when the same offset is added to both positions?

<strong>Answer:</strong> Each sine/cosine pair contributes the cosine of their difference. Adding the same offset cancels in that difference. This does not cancel arbitrary content-position cross terms in an actual attention score.

3. If you permute both token embeddings and their already attached position vectors together, should the content-only attention function recover permutation equivariance?

<strong>Answer:</strong> Yes. It now receives a permutation of the complete row vectors X+P. The distinction is between moving an existing token-position pair and moving tokens into different fixed slots. A fixed causal mask would require its own consistent permutation for the same argument.

4. A readout has zero error on four training positions. Does that identify its eight coefficients or prove extrapolation?

<strong>Answer:</strong> Neither follows. Four constraints leave possible null-space directions; the pseudoinverse selects the minimum-norm solution. The supplied experiment evaluates that solution at eight new positions and records a nonzero error. Inspect the evaluation instead of inferring it from the training fit.

<h2 id="research">Compare where position enters</h2>

The [original additive scheme][source1], [relative pair representations][source2] and [learned BERT table][source3] place different constraints on position information. Their comparison is more useful than treating all “position embeddings” as interchangeable. Continue with [rotary embeddings](/en/catalogue/?q=rotary-embeddings), which apply position-dependent rotations to projected queries and keys, and [relative position representations](/en/catalogue/?q=relative-position), which modify pair scores or values directly.
''',r'''
<h2 id="intuition">同一组词，可以讲不同的事</h2>

“狗咬人”和“人咬狗”包含同样的词。只把输入当成一个无序袋子的模型，无法区分其中的角色。纯内容自注意力在输入重排后，会让输出跟着重排；它不会凭空获得独立的“哪个槽位在前面”的概念。

[Transformer论文][source1]把位置向量加到每个token嵌入上。位置可以来自学习得到的表，也可以来自固定公式。本篇研究绝对位置及其正弦形式；[Shaw等人的方法][source2]则表示两个位置之间的关系。建议先读[自注意力](/zh/wiki/self-attention/)与[内积](/zh/wiki/inner-products/)。

<h2 id="theory">有了坐标，还要学会怎样使用</h2>

令X每行保存一个token向量，Π为置换矩阵。对于纯内容注意力F，同时重排query、key与value，会让输出以同样方式重排：

@@1@@

原因是分数矩阵的两轴同时置换，而逐行softmax与加权汇总保留这种对应关系。这里没有固定因果掩码或其他依赖位置的操作。因果掩码已经区分哪些位置可以读取哪些位置，因此即使不加位置向量，也会打破不受限的置换对称性。

绝对位置向量p_i绑定在槽位i。把嵌入e_i视为行向量，投影矩阵记作W_Q与W_K，注意力分数可以展开为四项：

@@2@@

四项分别对应内容与内容、内容与位置、位置与内容、位置与位置的交互。加上位置向量，不会强迫注意力只依赖相对距离。即使纯位置项具有清晰的平移恒等式，两项交叉项也不一定具有。

宽度d为偶数时，正弦位置编码给每个频率分配一对正弦和余弦：

@@3@@

这里PE(p)按列向量书写，输入行使用其转置。程序采用d=8、底数10000。不同频率让坐标以不同速度变化，没有位置参数需要训练。学习位置表则为每个支持的索引保存独立向量；[BERT实现][source3]在切出所需行之前，会检查序列长度是否超出配置的位置表。

对单一频率，正弦与余弦的和角公式给出线性平移算子。作用于列向量对时，符号如下：

@@4@@

把这些二乘二块拼起来，就可以平移完整编码。符号取决于`[sin, cos]`的顺序，与通常作用于`[x, y]`的旋转矩阵约定不同。纯正弦位置向量的内积与范数也随之得到：

@@5@@

这个恒等式针对原始位置向量。任意学习投影及其与token内容的交互，不会自动继承它。同样，公式在位置1000上有定义，也不能说明只训练到位置100的模型会在那里给出有用预测。

为单独检查这个区别，在四个位置上拟合一个标量读出，采用最小范数最小二乘解：

@@6@@

P_T的各行是训练位置编码，t保存位置编号。系数有八个，训练例子却只有四个。伪逆选择了一个具体插值解；训练数据不保证它在这些位置以外怎样表现。

<h2 id="implementation">平移、置换，再向外预测</h2>

保存为`positional_encoding.py`，使用Python 3与NumPy运行。

@@PROGRAM@@

纯内容注意力的置换误差低于1e-15。重排token但把位置向量留在原槽位，结果会改变，最大差异约1.51206。正弦平移与纯位置内积恒等式在浮点精度内吻合；内容加位置后的分数，随位置整体平移却变化约3.55049。

小型读出在位置0—3上的MSE约为6e-30，在位置4—11上的MSE约为0.516251。它给出了“保证外推”的具体反例，不是对正弦编码的普遍否定。更换目标、训练位置、模型类别或正则化，可能得到不同结果。

生成n个编码需要nd量级计算和nd个数的存储。公式没有学习参数；含L行的学习位置表有Ld个参数。两者后面的稠密注意力分数矩阵，仍然随序列长度平方增长。

<h2 id="limitations">不同坐标，不等于训练出的能力</h2>

角度很大时，浮点精度会产生影响。单一频率周期重复，多频率提供更丰富的标记，但图上看起来不同或范数恒定，都不能证明长上下文推理可靠。扩展学习位置表也需要为新行选择处理办法，通常还要继续评估或训练。

[原论文][source1]把正弦外推作为设计动机，并在所述实验中报告学习位置与正弦位置的结果相近。这比“所有训练模型都能外推”的定理窄得多。这里的最小二乘任务刻意预测简单数值目标，没有测量语言理解。

<h2 id="exercises">顺序究竟保存在哪一步？</h2>

1. 宽度为二时，位置零与π/2的编码各是什么？

<strong>答案：</strong>唯一频率为一，编码分别是`[0,1]`与`[1,0]`。为做代数实验，程序允许实数位置；实际token位置通常是整数。

2. 为什么同时给两个位置加同一偏移，不改变原始正弦编码的内积？

<strong>答案：</strong>每对正弦与余弦贡献的是两位置差的余弦。相同偏移在差中抵消，但这不会消除实际注意力分数中任意的内容与位置交叉项。

3. 若把token嵌入和已经附着的位置向量一起重排，纯内容注意力函数是否恢复置换等变性？

<strong>答案：</strong>会。它接收到的是完整行向量X+P的置换。移动已有token—位置对，与把token放进不同固定槽位，是两种操作。若还有固定因果掩码，同样的证明需要把掩码也一致置换。

4. 四个训练位置上误差为零，是否唯一确定八个系数，或证明可以外推？

<strong>答案：</strong>两者都不能推出。四个约束仍可能留下零空间方向，伪逆选择最小范数解。程序在八个新位置实际评估了这个解，得到非零误差；应检查评估结果，不能从训练拟合直接推断。

<h2 id="research">比较位置进入计算的地方</h2>

[原始加性方案][source1]、[相对配对表示][source2]与[BERT学习位置表][source3]，对位置信息施加的约束不同。比较这些差异，比把所有“位置嵌入”视为可互换更有用。接着看[旋转位置编码](/zh/catalogue/?q=rotary-embeddings)，它对投影后的query与key进行位置相关旋转；也可以看[相对位置表示](/zh/catalogue/?q=relative-position)，它直接修改配对分数或value。
''',[
r'''F(\Pi X)=\Pi F(X),\qquad F(X)=\operatorname{softmax}_{\mathrm{row}}\left(\frac{XW_QW_K^\top X^\top}{\sqrt{d_k}}\right)XW_V.''',
r'''h_i=e_i+p_i,\quad B=W_QW_K^\top,\quad s_{ij}=\frac{e_iBe_j^\top+e_iBp_j^\top+p_iBe_j^\top+p_iBp_j^\top}{\sqrt{d_k}}.''',
r'''\omega_j=10000^{-2j/d},\qquad \mathrm{PE}(p)_{2j}=\sin(p\omega_j),\qquad \mathrm{PE}(p)_{2j+1}=\cos(p\omega_j),\quad 0\le j<d/2.''',
r'''\begin{bmatrix}\sin((p+\delta)\omega)\\\cos((p+\delta)\omega)\end{bmatrix}=\begin{bmatrix}\cos(\delta\omega)&\sin(\delta\omega)\\-\sin(\delta\omega)&\cos(\delta\omega)\end{bmatrix}\begin{bmatrix}\sin(p\omega)\\\cos(p\omega)\end{bmatrix}.''',
r'''\mathrm{PE}(p)^\top\mathrm{PE}(q)=\sum_{j=0}^{d/2-1}\cos((p-q)\omega_j),\qquad \|\mathrm{PE}(p)\|_2=\sqrt{d/2}.''',
r'''w^*=P_T^+t,\qquad \widehat t_U=P_Uw^*,\qquad \operatorname{MSE}_U=\frac1{|U|}\|P_Uw^*-t_U\|_2^2.'''])

chapter('rotary-embeddings',r'''
<h2 id="intuition">Turn two arrows, then compare their directions</h2>

Imagine attaching an arrow to each token. Rotate each arrow by an angle determined by its position. If both positions move by the same amount, both arrows turn together, preserving their inner product. Their relative rotation still changes when only one position moves.

Rotary position embedding, or RoPE, applies this idea to projected query and key vectors. [RoFormer][source1] develops the rotation construction; the [authors’ repository][source2] shows adjacent-coordinate pseudo-code. The content vectors still matter: RoPE does not replace attention scores with a distance-only lookup. Begin with [positional encoding](/en/catalogue/?q=positional-encoding) and [orthogonal matrices](/en/wiki/orthogonal-matrices/).

<h2 id="theory">The relative position appears inside the dot product</h2>

For a column vector with two coordinates, use the ordinary counterclockwise rotation:

@@1@@

For an even-dimensional head, split the coordinates into adjacent pairs. Give each pair its own frequency and assemble the rotations into a block-diagonal matrix. With zero-based frequency index j:

@@2@@

The rotation follows the content projection. In this construction, queries and keys are rotated; values are not. R_m denotes the whole block matrix, not one shared angle for every coordinate pair.

The useful identity follows from multiplying orthogonal rotations. Define unrotated q_m and k_n as the projected content vectors. Their encoded dot product is:

@@3@@

Only the relative offset enters this explicit positional factor. Holding the unrotated vectors fixed, adding a common offset to m and n does not change the result. In a multilayer network those vectors may themselves depend on position-sensitive earlier computations, so this algebra is not a claim that complete model outputs ignore absolute position or surrounding content.

The same construction preserves norms and has a simple composition law:

@@4@@

Norm preservation prevents this rotation alone from magnifying a vector. It does not bound learned projection norms, eliminate floating-point error or guarantee stable optimization.

A frequently overextended claim concerns distance decay. Activate only one pair, and use the same unit content vector for both query and key. Its scaled attention score becomes:

@@5@@

This oscillates. With frequency one, the score increases from distance three to distance six. The selected RoFormer version discusses an Abel-summation bound and illustrates a long-range trend; that discussion does not prove that every possible query-key score decreases monotonically. The program deliberately includes the simple counterexample. Its displayed single-pair curve is the raw inner product, before division by the square root of two.

Caching needs the same position convention as the original computation. If P tokens are already cached, the new query row r uses position P+r, not r:

@@6@@

Resetting the query’s position while retaining already rotated cached keys changes the relative offsets. Multiplying every position by a new scale is also a different operation from a common translation: it changes the relative phases.

<h2 id="implementation">Verify identities before trying longer contexts</h2>

Save as `rotary_embeddings.py` and run with Python 3 and NumPy. No network is trained or downloaded.

@@PROGRAM@@

The eight-dimensional test preserves vector norms and the relative-position identity to within about 5e-16. Shifting all positions by 40 has the same precision-level agreement. Doubling positions changes scores by about 1.01000. Correct cached query offsets match the full result; resetting the two new queries to positions zero and one creates a maximum difference about 1.23793.

The first coordinate pair also traces a cosine over integer distances 0–16. A plot that shows only its downward segment would hide the counterexample. Keep both downward and upward segments when checking a proposed decay explanation.

Rotating n vectors of width d costs order nd and needs no learned parameters for a fixed frequency schedule. Storing sine/cosine tables for n positions also costs order nd, though values can instead be generated as needed. Dense attention remains quadratic in sequence length. Avoid forming a dense d-by-d rotation matrix when pairwise arithmetic suffices.

<h2 id="limitations">Layout and extrapolation are separate questions</h2>

The implementation pairs coordinates `(0,1)`, `(2,3)` and so on. Other implementations pair coordinates from two halves. A consistent coordinate permutation can relate these layouts, but switching the rotation formula without transforming the associated weights or cached vectors changes the model. Shape compatibility does not establish mathematical equivalence.

The formula accepts positions beyond a training window, but useful long-context behavior is empirical. Larger phases, numerical precision, frequency changes and the learned use of position all matter. Padding and cache offsets must follow the position-ID policy used by the actual model. This small algebra test provides no natural-language benchmark or guarantee about an extended context window.

<h2 id="exercises">Track the sign and the position origin</h2>

1. Rotate the column vector `[1,0]` through π/2. What happens to its norm?

<strong>Answer:</strong> It becomes `[0,1]`, with norm one. The inverse rotation returns it to the starting vector. The coordinate order is important: a shift matrix for a `[sin,cos]` pair uses a different sign arrangement.

2. Let the query be `[1,0]` at position zero and the key be `[0,1]` at position π/2, with frequency one. What is the scaled score?

<strong>Answer:</strong> The key rotates to `[-1,0]`, so the raw dot product is minus one and the scaled score is minus one divided by the square root of two. This checks the `key position minus query position` sign in the relative rotation.

3. Three tokens are cached and two new queries arrive. Which positions should those queries use, and why is a reset wrong?

<strong>Answer:</strong> They use three and four. Resetting to zero and one while cached keys retain their original positions changes the query-key phase differences. The program checks this error without requiring any language-model training.

4. Does preservation of vector norms imply that attention scores decrease with distance?

<strong>Answer:</strong> No. Fixed-length arrows can rotate back toward one another. The single active pair gives a cosine: its value near distance six is higher than at distance three. A constant magnitude bound and a monotonic-decay claim are different statements.

<h2 id="research">Separate the construction from its broader claims</h2>

The selected [RoFormer v5][source1] is the November 2023 revision of work first submitted in 2021. We use its rotation construction and inspect its decay argument rather than treating an informal summary as a universal theorem. The [fixed 2022 repository README][source2] is a separate historical artifact with a useful pseudo-code illustration; it is not executed here. Compare the multiplicative construction with [relative position representations](/en/catalogue/?q=relative-position), where learned vectors or scalar biases directly modify pairwise attention.
''',r'''
<h2 id="intuition">先转动两根箭头，再比较方向</h2>

设想每个token都带着一根箭头，按位置决定的角度转动它。如果两个位置同时移动相同距离，两根箭头就一起转动，内积保持不变；只移动其中一个位置，相对转角则会变化。

旋转位置编码RoPE把这个想法用于投影后的query与key。[RoFormer][source1]推导旋转构造，[作者仓库][source2]给出相邻坐标配对的伪代码。内容向量仍然重要：RoPE没有把注意力分数替换成只查距离的表。建议先读[位置编码](/zh/catalogue/?q=positional-encoding)与[正交矩阵](/zh/wiki/orthogonal-matrices/)。

<h2 id="theory">相对位置出现在内积里面</h2>

对二维列向量，使用通常的逆时针旋转：

@@1@@

若一个头的维数为偶数，把相邻坐标分成对，为每对指定不同频率，再把旋转拼成分块对角矩阵。频率索引j从零开始：

@@2@@

先投影内容，再旋转。本构造旋转query与key，不旋转value。R_m代表完整分块矩阵，不是让所有坐标对共用一个角度。

关键恒等式来自正交旋转的乘法。令q_m与k_n为旋转前的内容投影向量，编码后的内积为：

@@3@@

这个显式位置因子只包含相对偏移。在旋转前向量固定的条件下，同时给m与n加相同偏移，结果不变。但多层网络中的这些向量本身可能依赖前面带位置信息的计算，因此不能据此说完整模型输出忽略绝对位置或周围内容。

同一构造还保留范数，并满足简单的组合规律：

@@4@@

保持范数意味着单独这次旋转不会放大向量；它没有约束学习投影的范数，也没有消除浮点误差或保证优化稳定。

关于距离衰减，有一种常见的过度推广。只激活一对坐标，让query与key采用相同的单位内容向量，缩放后的注意力分数就变成：

@@5@@

它会振荡。频率为一时，距离从三增至六，分数反而上升。所选RoFormer版本讨论Abel求和上界，并展示远距离趋势；这不能证明所有可能的query-key分数都会随距离单调下降。程序特意保留这个简单反例；单对坐标曲线画的是尚未除以根号二的原始内积。

缓存必须沿用原计算的位置约定。若已有P个token缓存，新query的第r行使用P+r，而不是r：

@@6@@

只重置query的位置，却保留已经旋转的缓存key，会改变相对偏移。把所有位置乘以一个新尺度，也不是共同平移：它会改变相对相位。

<h2 id="implementation">先核恒等式，再讨论更长上下文</h2>

保存为`rotary_embeddings.py`，使用Python 3与NumPy运行。不训练或下载网络。

@@PROGRAM@@

八维测试的向量范数和相对位置恒等式误差都在约5e-16以内。所有位置共同平移40，结果也只差浮点精度量级。把位置加倍，分数最大变化约1.01000。正确缓存偏移与完整结果吻合；把两个新query重置到零和一，最大差异约为1.23793。

第一对坐标还在整数距离0—16上画出余弦。如果只展示下降的一段，就会隐藏反例。检查距离衰减的解释时，应同时保留下降与上升部分。

旋转n个d维向量需要nd量级计算，固定频率日程不引入学习参数。预存n个位置的正弦余弦表也需要nd量级存储，或者按需生成。稠密注意力仍随序列长度平方增长；逐对算术已经足够时，不必构造稠密d乘d旋转矩阵。

<h2 id="limitations">维度布局与外推是两回事</h2>

本实现配对`(0,1)`、`(2,3)`等相邻维度。另一些实现把前后两半的坐标配成对。一致的坐标置换可以联系这两种布局，但若只切换旋转公式，不转换相应权重或缓存向量，就改变了模型。形状兼容不代表数学等价。

公式接受训练窗口以外的位置，但更长上下文是否有用，需要实测。更大相位、数值精度、频率改动与模型学到的位置用法都会影响结果。padding与缓存偏移必须遵循实际模型的位置ID约定。本小型代数实验没有提供自然语言基准，也不保证扩展窗口后的能力。

<h2 id="exercises">追踪符号和位置原点</h2>

1. 把列向量`[1,0]`旋转π/2，结果与范数是什么？

<strong>答案：</strong>结果为`[0,1]`，范数仍为一。反向旋转可以回到起点。坐标顺序很重要：作用于`[sin,cos]`对的位置平移矩阵，符号排列不同。

2. query为位置零的`[1,0]`，key为位置π/2的`[0,1]`，频率为一。缩放后的分数是多少？

<strong>答案：</strong>key转成`[-1,0]`，原始内积为负一，缩放分数为负一除以根号二。这检查了相对旋转中“key位置减query位置”的符号。

3. 已缓存三个token，又来了两个query。新query应使用哪些位置，为什么重置不对？

<strong>答案：</strong>应使用三和四。若重置成零和一，而缓存key保留原位置，query-key相位差就变了。程序直接检查这个错误，不需要训练语言模型。

4. 向量范数保持，是否意味着注意力分数随距离下降？

<strong>答案：</strong>不意味着。长度固定的箭头仍能重新转向彼此。单一活跃坐标对给出余弦，其距离六附近的值高于距离三处。恒定幅度上界与单调衰减是两种不同说法。

<h2 id="research">区分构造本身与扩展结论</h2>

本篇选择的[RoFormer v5][source1]是2023年11月修订稿，原工作首投于2021年。我们使用其旋转构造并检查衰减论证，没有把概括性描述当成普遍定理。[固定于2022年的仓库README][source2]是另一份历史材料，提供有用的伪代码示意，但没有在此执行。可以与[相对位置表示](/zh/catalogue/?q=relative-position)比较：后者通过学习向量或标量偏置，直接修改配对注意力。
''',[
r'''R(\phi)=\begin{bmatrix}\cos\phi&-\sin\phi\\\sin\phi&\cos\phi\end{bmatrix}.''',
r'''\omega_j=10000^{-2j/d},\quad R_m=\operatorname{diag}\big(R(m\omega_0),\ldots,R(m\omega_{d/2-1})\big),\quad \widetilde q_m=R_mW_Qx_m,\quad \widetilde k_n=R_nW_Kx_n.''',
r'''\widetilde q_m^\top\widetilde k_n=q_m^\top R_m^\top R_nk_n=q_m^\top R_{n-m}k_n,\qquad q_m=W_Qx_m,\quad k_n=W_Kx_n.''',
r'''\|R_mq\|_2=\|q\|_2,\qquad R_m^\top R_n=R_{n-m},\qquad R_mR_n=R_{m+n}.''',
r'''q=k=\begin{bmatrix}1\\0\end{bmatrix},\qquad s_{mn}=\frac{q^\top R((n-m)\omega)k}{\sqrt2}=\frac{\cos((n-m)\omega)}{\sqrt2}.''',
r'''m_r=P+r,\qquad \widetilde q_{m_r}^{\top}\widetilde k_j=q_{m_r}^{\top}R_{j-(P+r)}k_j.'''])

chapter('relative-position',r'''
<h2 id="intuition">“Two places to the left” can matter more than “position seventeen”</h2>

An adjective may help interpret a noun because it is nearby, not because both happen to occupy particular numbered slots. Relative position representations attach information to a pair of tokens: how far apart are the query and the key, and in which direction?

[Shaw and colleagues][source1] add learned relative vectors to both the key-side score and the value-side message. [T5][source2] uses a simpler learned scalar bias in attention logits, with distances grouped into buckets. These are related design choices, not identical formulas. Begin with [self-attention](/en/wiki/self-attention/) and [positional encoding](/en/catalogue/?q=positional-encoding).

<h2 id="theory">Put the relation in the score, the message, or both</h2>

Use i for a query position and j for a key position. The signed offset is key minus query. Clipping at radius K assigns all more distant offsets on each side to that side’s end entry:

@@1@@

A radius of two creates five table entries, for offsets minus two through two. Clipping is a modeling choice: it discards precise distance beyond the radius in this positional term. It does not make all distant tokens identical, because their content vectors can still differ.

Let q_i and k_j have width d_k. A relative-key vector with the same width modifies compatibility as follows:

@@2@@

The new term is a dot product with the query. Two different queries can receive opposite positional contributions from the same relative vector. This is more expressive than one fixed scalar assigned solely to that offset, though whether that flexibility helps is an experimental question.

A separate relative-value vector carries relation information into the output:

@@3@@

Its width matches the values, which need not equal the key width. Relative keys change the attention weights; relative values change what is aggregated. If only the relative-value table changes in this layer, the weights remain fixed while the output changes linearly:

@@4@@

For a hand calculation, take a scalar query of one, two zero content keys, values two and four, relative-key contributions zero and log three, and relative values zero and ten. The weights are one quarter and three quarters, so the output is eleven. Without the relative values it would be three and a half.

T5’s scalar alternative adds a learned bias after the content score. Its distance buckets are coarser farther away. Compare the two score forms explicitly:

@@5@@

The selected T5 description uses head-specific biases shared across layers. Our program implements clipped Shaw-style vector tables, not T5’s logarithmic bucket mapping. Do not call a clipped vector lookup a reproduction of T5 merely because both use relative positions.

A common shift of all query and key positions leaves the offsets unchanged:

@@6@@

Consequently this layer gives the same result when content vectors, pair availability and relative tables stay fixed. This is a statement about reindexing the same content. Moving or deleting tokens, changing boundary visibility, or changing earlier absolute-position features need not preserve the result.

<h2 id="implementation">Change a relation without changing a token</h2>

Save as `relative_position.py` and run with Python 3 and NumPy. All tables are fixed synthetic arrays; no model is trained.

@@PROGRAM@@

The five-by-five index grid makes the sign convention visible. Translating both position arrays by eleven changes the output by zero. Removing the relative-value table changes the output by about 0.669768 while leaving the attention weights exactly unchanged. The separate equal-key example gives identical positional logits for offsets two, eight and fifty because the clipping radius is two.

The two opposite queries also give opposite relative-key contributions for the same vector. A single position-only scalar bias cannot equal both of those contributions. This does not mean scalar biases are generally worse; it identifies a difference in what the two parameterizations can represent.

For n tokens, the direct implementation materializes pair vectors with order n²(d_k+d_v) storage and performs order n²(d_k+d_v) work, in addition to content projections. Its tables have (2K+1)(d_k+d_v) parameters. Sharing tables across heads reduces parameter duplication, but does not remove the quadratic attention matrix. The [original paper][source1] discusses reorganizing the computation to avoid unnecessarily broadcasting every pair across batch and head axes.

<h2 id="limitations">A small table cannot promise long-context generalization</h2>

Clipped representations can be evaluated on longer sequences because every offset still maps to an entry. That is different from showing a trained model works well there. Information from several layers can combine, and content remains visible, so a clipping radius is not a hard bound on the model’s total receptive field.

This example uses no padding or causal mask. A decoder would combine the relative score with a correctly indexed visibility mask. Packed sequences also need a policy for document boundaries. Reversing the offset sign without transforming the table swaps the meanings of left and right.

<h2 id="exercises">Inspect the relation separately from the content</h2>

1. For query positions and key positions `[0,1,2]`, what are the table indices when K=1?

<strong>Answer:</strong> They are `[[1,2,2],[0,1,2],[0,0,1]]`. The center entry represents zero offset. Above the diagonal, keys lie to the right; below it, they lie to the left.

2. Recompute the scalar example’s output with and without the relative-value term.

<strong>Answer:</strong> Softmax of zero and log three gives weights one quarter and three quarters. With relative values, the weighted sum is one quarter times two plus three quarters times fourteen, or eleven. Without them it is one quarter times two plus three quarters times four, or three and a half.

3. If offsets eight and fifty share one clipped entry, must their total attention scores be equal?

<strong>Answer:</strong> No. Their relative-key contributions coincide for a fixed query, but different content keys can still produce different content dot products. The program uses equal keys deliberately to isolate the positional term.

4. Change only the relative-value table, then stack another attention layer on top. Must the second layer’s weights stay unchanged?

<strong>Answer:</strong> No. The first layer’s own weights stay unchanged, but its outputs change. The second layer builds queries and keys from those changed outputs and can therefore change its weights. The invariance was local to one layer with fixed inputs.

<h2 id="research">Read the parameterization before comparing results</h2>

[Shaw’s method][source1] introduces relation-aware key and value vectors and describes clipped sequential offsets as one case. [T5’s model section][source2] uses scalar relative biases instead. This chapter checks those mechanisms with original finite calculations; it does not reproduce either paper’s translation or language benchmarks. Compare them with [RoPE](/en/catalogue/?q=rotary-embeddings), which places relative position inside a rotation identity rather than an added vector or scalar.
''',r'''
<h2 id="intuition">“左边两个位置”可能比“第十七位”更有用</h2>

一个形容词帮助解释名词，可能是因为它就在附近，而不是因为两者恰好位于某些编号槽位。相对位置表示把信息附着在一对token上：query与key相隔多远，方向如何？

[Shaw等人][source1]把学习得到的相对向量同时加入key侧分数和value侧消息。[T5][source2]采用更简单的学习标量偏置，加到注意力logit中，并把距离分桶。这些设计有联系，但公式不同。建议先读[自注意力](/zh/wiki/self-attention/)与[位置编码](/zh/catalogue/?q=positional-encoding)。

<h2 id="theory">把关系放进分数、消息，或两者</h2>

用i表示query位置，j表示key位置，有符号偏移定义为key减query。在半径K处截断后，两侧更远的偏移分别归入各自的端点表项：

@@1@@

半径二对应五个表项，表示负二到正二。截断是一种建模选择：这个位置项舍弃半径以外的精确距离。它不会让所有远处token变得相同，因为内容向量仍可不同。

令q_i与k_j宽度为d_k，相同宽度的相对key向量按下式修改匹配分数：

@@2@@

新增项与query做内积。同一个相对向量，面对两个不同query时，可以产生相反的位置贡献。它比只由偏移决定的固定标量更灵活；这种灵活性是否有帮助，则需要实验。

另一张相对value表把关系信息带入输出：

@@3@@

相对value的宽度与value一致，不必等于key宽度。相对key改变注意力权重，相对value改变被汇总的内容。如果只改这一层的相对value表，权重保持固定，输出却线性变化：

@@4@@

手算一个标量例子：query为一，两个内容key为零，value为二和四；相对key贡献为零与log三，相对value为零与十。权重是四分之一和四分之三，输出为十一。不加相对value时，输出则为三点五。

T5的标量方案在内容分数之后加学习偏置，距离越远，分桶越粗。可以直接比较两种形式：

@@5@@

所选T5说明中，不同头使用不同偏置，而各层共享这些参数。本程序实现截断的Shaw式向量表，没有实现T5的对数分桶。不能因为都使用相对位置，就把截断向量查表说成T5复现。

query和key的全部位置同时平移，相对偏移不变：

@@6@@

因此，内容向量、可读配对与相对表固定时，这一层给出相同结果。这说的是给相同内容重新编号；移动或删除token、改变边界可见性，或者改变前面引入的绝对位置特征，都不一定保持结果。

<h2 id="implementation">不改token，只改关系</h2>

保存为`relative_position.py`，使用Python 3与NumPy运行。所有表都是固定合成数组，不训练模型。

@@PROGRAM@@

五乘五索引网格直接显示方向约定。给两组位置共同加十一，输出变化为零。移除相对value表，输出变化约0.669768，而注意力权重完全不变。另一个使用相同key的例子，在偏移二、八和五十处给出相同的位置logit，因为截断半径为二。

两个相反query对同一个相对key向量产生相反贡献。单个仅依赖位置的标量偏置不能同时等于这两个值。这不是说标量偏置一般更差，而是在区分两种参数化能够表示什么。

对n个token，直接实现会展开配对向量，需要n²(d_k+d_v)量级存储和计算，另外还有内容投影。两张表共含(2K+1)(d_k+d_v)个参数。跨头共享能减少参数重复，却不会消除平方大小的注意力矩阵。[原论文][source1]讨论了如何重组计算，避免把每对向量无谓地广播到所有批次和头上。

<h2 id="limitations">小表不能承诺长上下文泛化</h2>

截断表示可以用于更长序列，因为每个偏移仍能映射到某个表项；这不等于训练后的模型在那里表现良好。多层可以组合信息，内容也仍然可见，因此截断半径不是模型总感受野的硬边界。

本例没有padding或因果掩码。解码器应把相对分数与索引正确的可见性掩码结合；打包序列还需要文档边界处理规则。不转换表项就反转偏移符号，会交换左右的含义。

<h2 id="exercises">把关系与内容分开检查</h2>

1. query与key的位置均为`[0,1,2]`，K=1时查表索引是什么？

<strong>答案：</strong>索引为`[[1,2,2],[0,1,2],[0,0,1]]`。中间表项表示零偏移；对角线上方key在右边，下方key在左边。

2. 重新计算标量例子有、无相对value时的输出。

<strong>答案：</strong>零与log三的softmax为四分之一、四分之三。加入相对value时，输出是四分之一乘二，加四分之三乘十四，等于十一；不加时则是四分之一乘二，加四分之三乘四，等于三点五。

3. 偏移八和五十共享截断表项，是否意味着总注意力分数相等？

<strong>答案：</strong>不意味着。固定query下，相对key贡献相同；内容key不同，内容内积仍可以不同。程序刻意让key相同，是为了单独观察位置项。

4. 只改变相对value表，再在上方叠一层注意力。第二层权重也一定不变吗？

<strong>答案：</strong>不一定。第一层自身权重不变，但输出改变；第二层从这些变化后的输出构造query与key，因此权重可能变化。不变性只针对输入固定的那一层。

<h2 id="research">比较结果前，先读参数化方式</h2>

[Shaw的方法][source1]引入关系感知key与value向量，并把截断序列偏移作为一种情况。[T5模型章节][source2]则采用标量相对偏置。本篇以原创有限计算核对机制，没有复现两篇论文的翻译或语言基准。还可以与[RoPE](/zh/catalogue/?q=rotary-embeddings)比较：它把相对位置放进旋转恒等式，而不是加一个向量或标量。
''',[
r'''\delta_{ij}=j-i,\qquad c_{ij}=\max(-K,\min(K,\delta_{ij})),\qquad \operatorname{index}_{ij}=c_{ij}+K.''',
r'''s_{ij}=\frac{q_i^\top(k_j+r^K_{c_{ij}})}{\sqrt{d_k}}=\frac{q_i^\top k_j}{\sqrt{d_k}}+\frac{q_i^\top r^K_{c_{ij}}}{\sqrt{d_k}}.''',
r'''a_{ij}=\frac{e^{s_{ij}}}{\sum_k e^{s_{ik}}},\qquad y_i=\sum_j a_{ij}(v_j+r^V_{c_{ij}}).''',
r'''r^V_c\mapsto r^V_c+\Delta r^V_c\quad\Longrightarrow\quad \Delta y_i=\sum_j a_{ij}\Delta r^V_{c_{ij}},\qquad \Delta a_{ij}=0.''',
r'''s^{\mathrm{vector}}_{ij}=\frac{q_i^\top k_j+q_i^\top r^K_{c_{ij}}}{\sqrt{d_k}},\qquad s^{\mathrm{bias}}_{ij}=\frac{q_i^\top k_j}{\sqrt{d_k}}+b_{\operatorname{bucket}(j-i)}.''',
r'''\delta'_{ij}=(j+c)-(i+c)=j-i=\delta_{ij}.'''])

chapter('encoder-only-models',r'''
<h2 id="intuition">The missing word may need the words that follow it</h2>

Compare “She sat by the [MASK] of the river” with “She deposited money at the [MASK].” A useful representation of the missing position should be able to read both sides of the gap. That is a natural role for a bidirectional encoder: it builds contextual representations of an input that is already available.

An encoder-only language model is a stack used without a separate autoregressive decoder. The name describes an architecture, not one mandatory training objective. [BERT][source1] combines a bidirectional Transformer encoder with selected-token prediction and a sentence-pair objective. [RoBERTa][source2] studies changes to that training recipe while holding the architecture fixed in its ablations. Read [multi-head attention](/en/wiki/multihead-attention/) and [cross-entropy](/en/wiki/cross-entropy/) first.

<h2 id="theory">Separate the representation from the learning task</h2>

At a high level, an encoder maps token, position and possibly segment embeddings into one contextual vector per position. A task head then reads the appropriate vectors:

@@1@@

A token-labeling task can use h_i, a span task can score boundary positions, and a sequence classifier can use a designated aggregate representation. Those heads and their training matter. A vector attached to a special token is not automatically a high-quality similarity embedding for arbitrary retrieval tasks.

With unrestricted valid-token self-attention, the representation of position i can depend on both earlier and later input tokens. That is legitimate when the whole input is available, as in reading a completed document. For forecasting an unavailable future, the data and computation need different constraints; “bidirectional” is not a universal advantage.

Masked language modeling, or MLM, corrupts selected input positions and trains predictions of their original tokens:

@@2@@

Here S is the set of selected targets and C_S is the corruption process. [BERT][source1] selects 15% of token positions; among selected positions it uses `[MASK]` 80% of the time, a random token 10% and the original token 10%. Selection for loss and replacement by a mask token are therefore different events. The attention mask is another object: it determines visibility, rather than replacing a token’s identity.

The [BERT key-padding implementation][source3] also illustrates that blocking padded keys does not force padded query outputs to zero. Task losses should count the intended valid targets. Our small experiment has no padding and leaves the middle `[MASK]` position visible to attention.

Consider three positions: a left bit, a masked middle token and a right bit. The bits are independent and balanced. The target at the middle has probability 0.9 of being one when the right bit is one, and 0.1 otherwise. To isolate the information supplied by visibility, keep attention scores fixed:

@@3@@

Bit zero has value minus one, bit one has value one, and the mask token has value zero. The encoder representation h is passed to a logistic head with only two learned parameters, slope w and intercept b. For a soft target y, its loss and derivatives are:

@@4@@

The soft targets are specified population probabilities, not observed labels from a real dataset. In the left-only variant the right key is blocked; the left bit gives no information about the target. In the bidirectional variant, the representation is dominated by the right bit, allowing the head to approach the corresponding conditional entropy:

@@5@@

This comparison isolates a particular information constraint on a particular task. It is not a benchmark showing that encoder-only models are always better than causal models, nor a full BERT implementation.

MLM predictions also need not supply a normalized joint sequence distribution by multiplying all token conditionals together. Even conditionals derived from a genuine joint can fail that test. Take a two-bit joint with diagonal probabilities 0.45 and off-diagonal probabilities 0.05:

@@6@@

Both conditionals prefer agreement with probability 0.9, yet their product sums to 1.64. This product is a pseudo-likelihood expression, not the ordered chain-rule factorization used by an autoregressive model. An MLM can support scoring or generation procedures, but their definitions and guarantees require separate work.

<h2 id="implementation">Train the head and keep the visibility comparison fair</h2>

Save as `encoder_only_models.py`; run with Python 3 and NumPy. The attention scores are fixed and only two readout parameters are trained.

@@PROGRAM@@

The four contexts enumerate both left and right bits. After 400 updates, the bidirectional loss is about 0.325082998, close to the 0.325082973 conditional-entropy target. The left-only head remains at log two, about 0.693147. These are exact expectations over the four artificial contexts and their soft targets, not held-out language performance.

Changing the right token changes the bidirectional representation by about 1.96338. The mask token still receives a positive attention weight, although its value is zero. That makes the distinction between token corruption and attention visibility concrete.

A dense n-token encoder layer with model width d and feed-forward width proportional to d typically costs order n²d plus nd², excluding task-specific output heads. Attention weights require quadratic storage when explicitly materialized. All input positions can be processed in parallel, but adding a new suffix may change earlier contextual representations. Ordinary causal-model key/value reuse cannot simply be copied across all encoder layers.

<h2 id="limitations">A training objective is not the architecture’s definition</h2>

The toy reader omits learned attention projections, multiple layers, normalization and a full vocabulary. The attention calculation is real, but its fixed preference for the right position is part of the declared construction. The learned head tests whether the available signal supports the target; it does not discover a language representation from text.

BERT’s MLM and sentence-pair objective are historical design choices. [RoBERTa’s input-format and NSP experiments][source2] should be read together: changing the loss alongside the way examples are constructed does not isolate a universal effect of that loss. Downstream fine-tuning, pooling and evaluation still determine whether the resulting representation suits a task.

<h2 id="exercises">What exactly has been hidden?</h2>

1. Does replacing a token by `[MASK]` imply that other tokens cannot attend to its position?

<strong>Answer:</strong> No. A mask token is an input symbol with a representation. An attention mask separately controls visible pairs. In the program, the middle token has value zero and a positive attention weight.

2. Why is the best left-only probability one half in the artificial task, even though a bidirectional reader can approach 0.9 or 0.1?

<strong>Answer:</strong> The independent right bit is equally likely to be zero or one for either left context. Averaging its two target probabilities gives one half. Log loss is minimized by that conditional probability, giving log two; reading the right bit changes the available conditioning information.

3. At w=b=0, h=1 and y=0.9, what are the two loss derivatives?

<strong>Answer:</strong> The predicted probability is one half. Both derivatives are minus 0.4: the slope derivative multiplies the residual by h, and the intercept derivative is the residual. A gradient step increases the predicted probability for this example.

4. Could you normalize the pseudo-likelihood product in the two-bit example and thereby recover the original conditionals?

<strong>Answer:</strong> Normalizing gives some valid joint, but not the original one. Its agreement conditional becomes 0.81 divided by 0.82, about 0.987805, rather than 0.9. Multiplying overlapping conditionals counts information differently; division by a single global constant does not undo that change.

<h2 id="research">Read three contracts separately</h2>

[BERT][source1] specifies representations and pretraining objectives; [RoBERTa][source2] probes parts of the training recipe; the [fixed BERT source][source3] exposes the concrete key-padding convention. Keep those contracts separate from the downstream task head. Continue with [decoder-only models](/en/catalogue/?q=decoder-only-models) to compare ordered conditional probabilities, or the later [BERT chapter](/en/catalogue/?q=bert) for the model’s specific history and experiments.
''',r'''
<h2 id="intuition">空缺词可能需要读它后面的词</h2>

比较“她坐在河流的[MASK]边”和“她把钱存进[MASK]”。要判断空缺位置，表示可能需要同时读取两侧。双向编码器适合这样的工作：为已经取得的整段输入构造上下文表示。

编码器型语言模型使用编码器堆栈，不另外配一个自回归解码器。名称描述架构，并不强制某一种训练目标。[BERT][source1]把双向Transformer编码器与选定token预测、句对目标结合；[RoBERTa][source2]在相应消融中固定架构，研究训练流程的变化。建议先读[多头注意力](/zh/wiki/multihead-attention/)与[交叉熵](/zh/wiki/cross-entropy/)。

<h2 id="theory">把表示与学习任务分开</h2>

概括地说，编码器把token、位置和可选的分段嵌入，变成每个位置的上下文向量；任务头再读取适当的向量：

@@1@@

逐token标注可使用h_i，跨度任务可给起止位置打分，序列分类器可读取指定的汇总表示。任务头及其训练方式都重要。特殊token对应的向量，不会自动成为适合任意检索任务的高质量相似度嵌入。

在允许读取全部有效token的自注意力中，位置i的表示可以依赖前后两侧。阅读完整文档时，整段输入已知，这样做合理；若要预测尚不可得的未来，就需要不同的数据与计算约束。“双向”不是所有任务里的优势。

掩码语言建模MLM破坏部分输入位置，并训练模型预测这些位置原来的token：

@@2@@

S是被选作目标的位置集合，C_S是输入破坏过程。[BERT][source1]选择15%的token位置；在被选位置中，80%替换为`[MASK]`、10%替换为随机token、10%保留原token。因此，“被选中计算损失”与“替换成mask token”是两件事。注意力掩码又是另一个对象：它决定可见性，不负责替换token身份。

[BERT的key-padding实现][source3]还说明，屏蔽填充key不会自动让填充query输出为零。任务损失应该只统计预定的有效目标。本小实验没有padding，并允许注意力读取中间的`[MASK]`位置。

考虑三个位置：左bit、遮蔽的中间token和右bit。左右bit独立、平衡。右bit为一时，中间目标为一的概率是0.9；右bit为零时，该概率是0.1。为单独比较可见性带来的信息，固定注意力分数：

@@3@@

bit零的value为负一，bit一为一，mask token为零。编码表示h交给逻辑回归头，只学习斜率w与截距b两个参数。软目标y对应的损失及导数为：

@@4@@

软目标是事先指定的总体概率，不是真实数据集中观测到的标签。仅看左侧的变体屏蔽右key，左bit不提供目标信息；双向变体的表示主要由右bit决定，读出头因而可以逼近相应条件熵：

@@5@@

这个比较单独检验某个任务中的信息约束。它不是“编码器型模型总比因果模型强”的基准，也不是完整BERT实现。

把MLM对所有token的条件预测相乘，也不一定得到归一化的联合序列分布。即使这些条件概率确实来自一个合法联合分布，乘积仍可能不满足要求。取两个bit的联合分布，对角概率各0.45，非对角各0.05：

@@6@@

两个条件分布都以0.9概率偏好一致，乘积总和却为1.64。这是伪似然表达，不是自回归模型按顺序使用的链式分解。MLM也可以用于评分或生成，但这些过程的定义与保证需要另外建立。

<h2 id="implementation">训练读出头，保持可见性比较公平</h2>

保存为`encoder_only_models.py`，使用Python 3与NumPy运行。注意力分数固定，只训练两个读出参数。

@@PROGRAM@@

四种上下文枚举左右bit。更新400次后，双向损失约0.325082998，接近条件熵目标0.325082973；仅左侧的读出保持在log二，约0.693147。这些是四个人工上下文及软目标上的精确期望，不是语言留出集成绩。

改变右token，双向表示变化约1.96338。mask token虽然value为零，仍获得正注意力权重；输入破坏与注意力可见性的区别因此可以直接观察。

对n个token、模型宽度d且前馈宽度与d成比例的稠密编码器层，典型成本为n²d加nd²量级，另计任务输出头。显式展开注意力权重时，存储随长度平方增长。各输入位置可以并行处理，但追加后缀可能改变前面的上下文表示，不能把普通因果模型的逐层KV复用直接搬过来。

<h2 id="limitations">训练目标不是架构的定义</h2>

这个玩具读出器省略了学习注意力投影、多层、归一化和完整词表。注意力运算是真实的，但固定偏好右侧位置属于已声明的构造。读出头检验可用信号能否支持目标，没有从文本中自行发现语言表示。

BERT的MLM与句对目标是具体历史设计。[RoBERTa的输入形式与NSP实验][source2]应该一起读：同时改变损失和样本构造方式，不能分离出该损失的普遍效果。最终表示是否适合任务，仍取决于下游微调、汇总方式与评测。

<h2 id="exercises">究竟遮住了什么？</h2>

1. 把token替换为`[MASK]`，是否意味着其他token不能读取这个位置？

<strong>答案：</strong>不意味着。mask token是有自身表示的输入符号；注意力掩码另外决定哪些位置对可见。本程序中，中间token的value为零，注意力权重却为正。

2. 人工任务里，为什么仅看左侧的最佳概率是二分之一，而双向读出可以接近0.9或0.1？

<strong>答案：</strong>给定任何左侧上下文，独立的右bit都以相同概率取零或一。其两种目标概率的平均值为二分之一。对数损失在这个条件概率处最小，损失为log二；读取右bit改变了可用条件信息。

3. w=b=0、h=1、y=0.9时，两项损失导数是多少？

<strong>答案：</strong>预测概率为二分之一，两项导数都是负0.4。斜率导数是概率残差乘h，截距导数就是残差；一次梯度更新会提高这个例子的预测概率。

4. 把二元例子中的伪似然乘积归一化，能恢复原条件概率吗？

<strong>答案：</strong>归一化能得到一个合法联合分布，但不是原来的分布。它的一致条件概率变成0.81除以0.82，约0.987805，不再是0.9。相乘重叠的条件分布，计算信息的方式已经变化；除以单个全局常数不能撤销这种变化。

<h2 id="research">分别阅读三套约定</h2>

[BERT][source1]规定表示与预训练目标，[RoBERTa][source2]检验训练流程的部分选择，[固定BERT源码][source3]呈现实际key-padding约定。应把这些与下游任务头分开理解。可以接着读[解码器型模型](/zh/catalogue/?q=decoder-only-models)，比较按顺序定义的条件概率；也可以在后续[BERT专章](/zh/catalogue/?q=bert)阅读该模型的具体历史与实验。
''',[
r'''H=\operatorname{Encoder}(E+P+T;\,M_{\mathrm{valid}}),\qquad \widehat y_i=g_\phi(h_i),\qquad \widehat y_{\mathrm{sequence}}=g_\psi(h_{\mathrm{aggregate}}).''',
r'''\mathcal L_{\mathrm{MLM}}=\mathbb E_{x,S,C_S}\left[-\frac1{|S|}\sum_{i\in S}\log p_\theta(x_i\mid C_S(x))\right],\qquad |S|>0.''',
r'''a=\operatorname{softmax}([-4,0,4]),\qquad h=\sum_{j=0}^{2}a_jv_j,\qquad v_1=0.''',
r'''z=wh+b,\quad p=\sigma(z),\quad \ell=\log(1+e^z)-yz,\quad \frac{\partial\ell}{\partial w}=(p-y)h,\quad \frac{\partial\ell}{\partial b}=p-y.''',
r'''H(0.9)=-0.9\log0.9-0.1\log0.1\approx0.325083,\qquad H(0.5)=\log2\approx0.693147.''',
r'''P=\begin{bmatrix}0.45&0.05\\0.05&0.45\end{bmatrix},\quad Q(x,y)=P(x\mid y)P(y\mid x),\quad \sum_{x,y}Q(x,y)=2(0.9^2+0.1^2)=1.64.'''])

chapter('decoder-only-models',r'''
<h2 id="intuition">Write a distribution one continuation at a time</h2>

After reading “The train will arrive at,” a model can assign probabilities to possible next tokens. Once one token is selected, it becomes part of the context for the following prediction. A decoder-only model repeats this conditional prediction with one causal stack, without a separate encoder stack providing cross-attention states.

The [GPT-2 report][source1] frames language modeling as sequence distribution estimation and discusses tasks expressed through a shared text sequence. Its [released implementation][source2] shows the causal attention, residual blocks and cache conventions. This chapter explains that architecture and tests a small original model. It does not reproduce GPT-2 pretraining. Read [causal masking](/en/catalogue/?q=causal-masking), [positional encoding](/en/catalogue/?q=positional-encoding) and [backpropagation](/en/wiki/backpropagation/) first.

<h2 id="theory">The chain rule supplies a normalized joint</h2>

For a fixed-length sequence over a finite vocabulary, define one normalized conditional distribution at each step:

@@1@@

Summing over the last token removes the final factor because that conditional sums to one. Repeating this argument removes every factor, leaving total mass one. This property does not depend on good training. A poorly fitted autoregressive model can still define a perfectly normalized distribution. Variable-length generation also needs an end-of-sequence convention; normalization over finite strings additionally depends on termination behavior.

The input at each prediction position must contain only known context. Under teacher forcing, the training inputs are shifted relative to the targets:

@@2@@

A causal mask permits each position to read its own shifted input and earlier inputs. Training can evaluate all positions together because the target sequence is already known. Sampling cannot obtain an unknown continuation in advance; it feeds generated tokens back into later positions. A prompt is simply an initial context, although particular systems may use additional training objectives or visibility patterns.

To make the calculation inspectable, the program uses width two and one causal attention head. The first input coordinate is a shifted bit represented by minus one or one, with zero for BOS; the second is the absolute position divided by four. Four two-by-two matrices and a binary output head are trained:

@@3@@

There are sixteen projection parameters, two readout weights and one bias: nineteen in total. The model has a residual path but no feed-forward sublayer, normalization, learned token embeddings or full vocabulary softmax. Those omissions define a small attention decoder, not a complete Transformer. The [GPT-2 source][source2], for comparison, has pre-normalized residual attention and MLP blocks, learned token/position embeddings and a tied output embedding map.

For a soft binary target y, use a numerically stable logistic cross-entropy. Averaging over B sequences and N positions gives the logit derivative D:

@@4@@

The residual input is fixed in this experiment. The output-head and output-projection derivatives are:

@@5@@

Matrix products that accumulate parameter gradients sum over batch and sequence rows. The attention derivative then follows the row-wise softmax Jacobian:

@@6@@

Blocked weights are zero, so blocked score derivatives are zero. The implementation checks every one of the nineteen parameter derivatives by centered finite differences at a separate nonzero test point. The equations are an explanation of those calculations, not a substitute for the numerical check.

The artificial target distribution starts with a fair bit, then repeats the preceding bit with probability 0.8. Training enumerates all sixteen length-four binary strings and gives each sequence-position pair equal weight, with the true conditional probability as its soft target. Its minimum conditional loss is:

@@7@@

A two-state Markov lookup already represents this task exactly. We use attention to inspect a causal architecture and its gradients, not because it is the simplest or fastest solver. Equal weighting of the enumerated contexts is part of the declared training objective; it is not a sampled natural-language corpus.

<h2 id="implementation">Train, enumerate and compare the cache</h2>

Save as `decoder_only_models.py` and run with Python 3 and NumPy. The program trains all nineteen parameters and then performs actual full and cached forward passes.

@@PROGRAM@@

After 600 full-batch updates, conditional loss is about 0.54859256, slightly above the 0.54858861 optimum. The largest conditional-probability error is about 0.002749. Preserve that nonzero fitting error: a normalized joint is not necessarily the target joint.

Multiplying the trained conditionals for all sixteen strings gives total mass one. The program also processes each input in chunks of lengths one, two and one. Concatenating those cached outputs matches the full logits exactly in this run. Changing input rows two and three leaves earlier logits unchanged.

Caching reuses previously computed keys and values because a causal layer’s old states do not acquire new future information. A new query still attends over all allowed past keys. For one layer, B sequences of cached length P and key/value width d need 2BPd stored numbers. The demonstration stores 256 numbers for B=16, P=4 and d=2. A multilayer model has separate layer caches.

A new token costs order d² for projections plus Pd for attention against a P-token cache, before any additional feed-forward or vocabulary-head costs. Caching avoids projecting and processing the entire prefix again; it does not make access to a growing history free. Dense prefill still involves a quadratic attention matrix.

<h2 id="limitations">A decoder defines probabilities, not correctness</h2>

Next-token likelihood rewards predicting the training distribution. It does not by itself guarantee factual answers, calibrated confidence, useful instruction following or reliable reasoning. Those are separate behaviors with separate data, objectives and evaluations.

Cache equivalence assumes fixed parameters and matching positional conventions. Appending tokens preserves earlier causal states under those conditions; changing earlier tokens, resetting positions or mixing incompatible caches does not. The example contains no dropout. A comparison involving stochastic training-time operations needs an explicitly controlled randomness policy.

The toy task contains only four positions and two symbols. The model can use its residual access to the last observed bit, so the experiment does not prove that its attention mechanism is necessary. Generation quality or long-context behavior cannot be inferred from these sixteen cases.

<h2 id="exercises">Check normalization and conditioning separately</h2>

1. For targets `[0,1,1,0]`, what are the first-coordinate inputs and soft target probabilities in this experiment?

<strong>Answer:</strong> Inputs are `[0,-1,1,1]`: BOS zero, followed by the previous three bits mapped to minus or plus one. The target probabilities of bit one are `[0.5,0.2,0.8,0.8]`. The last actual label is zero even though its target probability of one is 0.8; a probability is not a deterministic rule.

2. Count the trained parameters and compute the optimal average loss.

<strong>Answer:</strong> Four two-by-two projections contribute sixteen, the readout vector contributes two and the bias one, totaling nineteen. The loss floor is one quarter of log two plus three quarters of the binary entropy at 0.8, about 0.54858861. The reported trained loss remains slightly larger.

3. Must the product of conditionals sum to one only after the model has learned the target distribution?

<strong>Answer:</strong> No. For fixed length, nested summation removes each normalized conditional in reverse order regardless of parameter quality. The code’s mass check and its conditional-error check answer different questions.

4. Could you use the same cache after modifying an earlier token while leaving its stored keys and values untouched?

<strong>Answer:</strong> In general no. Those keys and values were computed from a different prefix; in deeper layers later cached states may depend on the changed token too. Recompute the affected states. The successful chunk comparison assumes identical inputs, weights and absolute position coordinates.

<h2 id="research">Use the architecture name precisely</h2>

The [GPT-2 report][source1] connects a shared sequence model with multiple text tasks. The [fixed implementation][source2] exposes architectural choices such as pre-norm, cache offsets and tied output embeddings; none is established merely by the phrase “decoder-only.” This chapter isolates causal probability construction and a small differentiable implementation. The later [GPT chapter](/en/catalogue/?q=gpt) covers its specific pretraining lineage, while [encoder–decoder language models](/en/catalogue/?q=encoder-decoder-llm) introduce a separate source representation and cross-attention.
''',r'''
<h2 id="intuition">一次续写，定义一步分布</h2>

读到“列车将于……到达”后，模型可以给不同的下一个token分配概率。选出一个token后，它又成为下一次预测的上下文。解码器型模型用一套因果堆栈反复做条件预测，不另设编码器堆栈来提供交叉注意力状态。

[GPT-2报告][source1]把语言建模表述为序列分布估计，并讨论如何把任务写进同一文本序列。[公开实现][source2]呈现了因果注意力、残差块和缓存约定。本篇解释这种架构，并检验一个原创小模型，没有复现GPT-2预训练。建议先读[因果掩码](/zh/catalogue/?q=causal-masking)、[位置编码](/zh/catalogue/?q=positional-encoding)与[反向传播](/zh/wiki/backpropagation/)。

<h2 id="theory">链式分解提供归一化联合分布</h2>

对于有限词表上的固定长度序列，在每一步定义一个归一化条件分布：

@@1@@

先对最后一个token求和，最后一项条件分布之和为一，因此被消去；反复向前求和，最后总质量为一。这个性质不依赖训练得好不好。拟合很差的自回归模型，仍然可以定义完全归一化的分布。变长生成还需要序列结束约定；有限字符串上的总概率是否归一，也取决于终止行为。

每个预测位置的输入只能包含已知上下文。教师强制训练时，输入相对目标移位：

@@2@@

因果掩码允许每个位置读取自己的已移位输入，以及更早输入。训练时目标序列已知，可以同时计算各位置；采样不能预先取得未知续文，必须把生成的token送回后续位置。提示文本就是初始上下文，不过具体系统还可能采用其他训练目标或可见性模式。

为让计算可以逐项检查，程序采用宽度二、单个因果注意力头。第一输入坐标是移位后的bit，表示为负一或正一，BOS表示为零；第二坐标是绝对位置除以四。训练四个二乘二矩阵和一个二元输出头：

@@3@@

投影参数十六个，读出权重两个，偏置一个，共十九个。模型有残差路径，没有前馈子层、归一化、学习token嵌入或完整词表softmax。这些取舍定义的是小型注意力解码器，不是完整Transformer。作为对照，[GPT-2源码][source2]包含pre-norm残差注意力与MLP块、学习token/位置嵌入，以及共享嵌入权重的输出映射。

对软二元目标y，采用数值稳定的逻辑交叉熵。对B个序列、N个位置取平均，logit导数记为D：

@@4@@

本实验的残差输入固定。输出头与输出投影的导数为：

@@5@@

累积参数梯度的矩阵乘法，对批次与序列行一起求和。注意力梯度继续沿逐行softmax的Jacobian传播：

@@6@@

被屏蔽的权重为零，对应分数导数也为零。实现另外在非零测试点，用中心有限差分检查了全部十九个参数导数。公式用来解释这些计算，不能代替数值检查。

人工目标分布先生成公平bit，后续以0.8概率重复前一个bit。训练枚举全部十六个长度四二元串，给每个序列—位置对相同权重，并用真实条件概率作为软目标。最小条件损失为：

@@7@@

一个两状态马尔可夫查表已经能精确表示这项任务。这里使用注意力，是为了检查因果架构及梯度，不是因为它最简单或最快。对枚举上下文等权，属于明确规定的训练目标，不是采样得到的自然语言语料。

<h2 id="implementation">训练、枚举，再核对缓存</h2>

保存为`decoder_only_models.py`，使用Python 3与NumPy运行。程序训练全部十九个参数，再实际执行完整前向与缓存前向。

@@PROGRAM@@

全批次更新600次后，条件损失约0.54859256，略高于最优值0.54858861。最大条件概率误差约0.002749。应保留这个非零拟合误差：联合分布归一化，不意味着它就是目标联合分布。

把训练后各条件概率相乘，再枚举十六个字符串，总质量为一。程序还把输入分成长一、二、一的三个块，拼接缓存输出，与完整logit在本次运行中完全相同。改动输入行二和三，前面位置的logit不变。

因果层的旧状态不会获得新增的未来信息，因此可以复用已经计算的key与value。新query仍要读取全部允许的历史key。单层中，B个序列、缓存长度P、key/value宽度d，需要存2BPd个数。本例B=16、P=4、d=2，共256个数；多层模型分别维护各层缓存。

新token的投影成本为d²量级，对P个历史位置的注意力成本为Pd量级，另计前馈层或词表输出头。缓存避免重新投影和处理整个前缀，却不会让增长中的历史读取免费。稠密预填充仍涉及平方大小的注意力矩阵。

<h2 id="limitations">解码器定义概率，不保证答案正确</h2>

下一个token似然奖励预测训练分布，本身不保证事实正确、置信度校准、有用的指令遵循或可靠推理。这些行为需要各自的数据、目标与评测。

缓存等价要求参数固定、位置约定匹配。在这些条件下，追加token不改变早期因果状态；修改过去token、重置位置或混合不兼容缓存，就没有这样的保证。本例不含dropout；涉及训练期随机操作的比较，需要明确控制随机性的方式。

玩具任务只有四个位置、两个符号。模型可以通过残差读取最后一个已知bit，因此实验没有证明注意力机制是必需的。不能从这十六种情况推断生成质量或长上下文能力。

<h2 id="exercises">分别检查归一化与条件信息</h2>

1. 目标为`[0,1,1,0]`时，本实验第一坐标的输入与软目标概率各是什么？

<strong>答案：</strong>输入是`[0,-1,1,1]`：先是表示为零的BOS，再是映射到负一或正一的前三个bit。目标取一的概率为`[0.5,0.2,0.8,0.8]`。最后一个实际标签是零，即使其取一概率为0.8；概率不是确定性规则。

2. 数出训练参数，并计算最优平均损失。

<strong>答案：</strong>四个二乘二投影贡献十六个参数，读出向量两个，偏置一个，共十九个。损失下界是四分之一的log二，加四分之三的0.8处二元熵，约0.54858861；实际训练损失仍略大。

3. 只有模型学会目标分布后，条件概率乘积的总和才为一吗？

<strong>答案：</strong>不是。固定长度下，嵌套求和按逆序消去每个归一化条件项，与参数质量无关。代码中的质量求和检查与条件误差检查，回答的是不同问题。

4. 改动过去某个token，却不更新它存下的key与value，还能沿用同一缓存吗？

<strong>答案：</strong>一般不能。这些key与value来自不同前缀；在更深层中，之后的缓存状态也可能依赖被改动的token，应重新计算受影响状态。成功的分块比较，要求输入、权重和绝对位置坐标完全一致。

<h2 id="research">准确使用架构名称</h2>

[GPT-2报告][source1]把共享序列模型与多种文本任务联系起来。[固定实现][source2]呈现pre-norm、缓存偏移与输出嵌入共享等选择；仅凭“decoder-only”这个名称，不能推断出这些细节。本篇单独检验因果概率构造与小型可微实现。后续[GPT专章](/zh/catalogue/?q=gpt)讨论具体预训练脉络，[编码解码语言模型](/zh/catalogue/?q=encoder-decoder-llm)则引入独立源表示和交叉注意力。
''',[
r'''p_\theta(x_{1:T})=\prod_{t=1}^{T}p_\theta(x_t\mid x_{1:t-1}),\qquad \sum_{x_t}p_\theta(x_t\mid x_{1:t-1})=1.''',
r'''u_1=\mathrm{BOS},\qquad u_t=x_{t-1}\ (t>1),\qquad h_t=F_\theta(u_{1:t},\mathrm{positions}_{1:t}).''',
r'''Q=XW_Q,\quad K=XW_K,\quad V=XW_V,\quad A=\operatorname{softmax}_{\mathrm{row}}(QK^\top/\sqrt2+M),\quad Z=AV,\quad H=X+ZW_O,\quad z=Hw+b.''',
r'''\mathcal L=\frac1{BN}\sum_{b,t}\big[\log(1+e^{z_{bt}})-y_{bt}z_{bt}\big],\qquad D=\frac{\sigma(z)-Y}{BN}.''',
r'''D_H=Dw^\top,\quad \nabla_w\mathcal L=\sum_{b,t}h_{bt}D_{bt},\quad \nabla_b\mathcal L=\sum_{b,t}D_{bt},\quad \nabla_{W_O}\mathcal L=Z^\top D_H,\quad D_Z=D_HW_O^\top.''',
r'''D_A=D_ZV^\top,\quad D_V=A^\top D_Z,\quad D_S=A\odot\big(D_A-\operatorname{rowsum}(A\odot D_A)\big),\quad D_Q=D_SK/\sqrt2,\quad D_K=D_S^\top Q/\sqrt2,\quad \nabla_{W_Q}\mathcal L=X^\top D_Q,\quad \nabla_{W_K}\mathcal L=X^\top D_K,\quad \nabla_{W_V}\mathcal L=X^\top D_V.''',
r'''\mathcal L^*=\tfrac14\log2+\tfrac34H(0.8),\qquad H(0.8)=-0.8\log0.8-0.2\log0.2,\qquad \mathcal L^*\approx0.54858861.'''])

if __name__=='__main__':
    assert len(OUT)==12
    for path in OUT:assert not path.exists(),('Refusing overwrite',path)
    for path,text in OUT.items():path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text)
    print('Twelve original bilingual bodies written;37 shared equations and24 explained exercise pairs; no publication.')
