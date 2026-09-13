# 011i：语音自监督两种目标的独立推导

2026-09-13。原型为NumPy的有限数学程序，没有卷积声学编码器、Transformer、实际录音、模型权重或数据集训练。wav2vec2.demo直接构造供给的context/target向量；hubert.demo用可见邻域均值和二维线性投影代替神经编码器。不可把两者称为完整预训练模型。

## Wav2vec 2.0：两条数据路径

真实结构中Z=f(X)是连续卷积特征；context支路遮盖部分Z后输入Transformer，target支路不遮盖Z，而把它映射到G组、每组V类logits。每组选择码本E[g,v,:]的一项，拼接后经投影得到q。原型只实现这一局部量化与目标函数，拼接后的投影取恒等，不从raw audio提取Z。

给定u∈(0,1)，Gumbel噪声n=−ln(−ln u)。p=softmax((l+n)/τ)，τ>0；固定l+n时改变正τ不改变argmax，却会改变软分布与反向梯度。论文PDF式1把τ排在exp括号外，按字面读取会在分子分母约掉；本定义对应PyTorch2.6源码先除τ再softmax。原型限定τ∈[.05,5]与有界显式uniform，不支持τ=0；未供给uniform时为无噪声选择，并非随机训练采样。

softmax Jacobian为J=(diag(p)−ppᵀ)/τ。若对拼接q的上游导数为u_q，单组码字分数a_v=u_qᵀe_v，则dl_v=p_v(a_v−Σ_jp_ja_j)/τ。soft模式是光滑加权和的真导数；hard模式前向用one-hot、反向仍用这个soft导数，是直通替代量。对码本的导数使用实际前向权重。两类logits(.2,−.1)、码字(−1,1)、τ=.5时，硬前向对小扰动导数为0，而直通导数非零；不能把硬前向有限差分与替代梯度混为同一检查。

## 对比损失、重复候选与余弦梯度

对供给的T个context/target，候选首项为本行正例，随后K项为其他行索引。允许负索引重复，按多重集合计分；不能把有放回抽样得到的重复项偷偷去重。温度κ与量化τ不同。s_j=cos(c,q_j)/κ，L_t=logsumexp(s)−s_0，原型L取T行平均。

ĉ=c/||c||、q̂=q/||q||，则∂cos(c,q)/∂c=(q̂−cos(c,q)ĉ)/||c||。因此∂L/∂c_t为Σ_j(p_j−1[j=0])乘这项，再除Tκ。target梯度对所有引用同一个q的候选累加，而不是只取首次出现。本实现明确拒绝零范数，不复制torch.cosine_similarity的epsilon分段定义。

两个正交且匹配的context/target、κ=1、每行一个负例时，L=ln(1+exp(−1))。把同一负例重复两次，L=ln(1+2exp(−1))。固定fairseq代码把与正例向量逐项完全相同的负例score置−∞；本原型保留这一过滤。所有targets相同时过滤后L=0并不证明表征有用。此相等过滤是离散条件，在恰好相等点有非光滑/不连续边界；解析梯度按当前固定候选/过滤计算，有限差分测试采用互异向量，不能宣称验证了跨过滤边界的导数。

示例2组×3项×2维码本，4帧目标，context由目标的合成混合直接构造，只是loss单元例子，不是遮盖编码器输出。固定targets，六步更新供给context向量，loss从2.0768746823降到0.4643558174；不代表量化器或完整模型联合训练。

## 多样性：平均概率、entropy与perplexity

先对原logits取没有Gumbel和温度的softmax，再在T维平均：p̄_gv=(1/T)Σ_t softmax(l_tg)_v。H_g=−Σ_v p̄_gv ln p̄_gv。论文式4的负熵项为−Σ_gH_g/(GV)，脚注及固定实现则用L_div=1−Σ_gexp(H_g)/(GV)。二者都偏好组内均匀分布，但不是数值或梯度相同的函数；perplexity形式对各组的梯度还乘exp(H_g)。不要把论文脚注的“equivalent”解释成逐点相等。

令a_gv=exp(H_g)(ln p̄_gv+1)/(GVT)，梯度dl_tgv=p_tgv[a_gv−Σ_jp_tgj a_gj]。测试直接中心差分这一目标，未给冻结簇中心等不存在的梯度。

2组、每组3项的sum-perplexity上限是6；可组合码字数是3²=9，两者不同。均匀logits的prob_perplexity≈6，无噪声argmax平分总选首项，code_perplexity=2；训练时实际带Gumbel的选择又是另一分布。原型按数学0ln0=0，不加官方实现的1e−7，不能声称逐位库兼容。两帧分别确信相反类别时，平均分布熵为ln2而逐帧熵接近0，说明两个平均次序不能交换。

## 遮盖与卷积时间几何

span_mask接受明确的无重复起点，整段必须落在序列内。T=12，起点[2,4]、长度4，合并后仅遮盖索引2至7共6帧，不是8帧。这里只验证并集，不复现随机mask数量、padding和所有fairseq采样选项。

七层kernel=(10,3,3,3,3,2,2)、stride=(5,2,2,2,2,2,2)。令jump初始1、field初始1，每层field += (k−1)jump，再jump *= s；无padding输出长n'=floor((n−k)/s)+1。最后jump320、field400。16kHz的16000样本得到49帧，步长20ms、感受野25ms；49是有限窗口有效卷积的结果，不是把任意长音频的名义步长改成1/49秒。

量化时间O(TGVD)、存储O(TGV+TGD+GVD)；多样性O(TGV)。对比求分和两个梯度O(T(K+1)D)，返回概率/过滤矩阵O(T(K+1))，其余向量O(TD)；索引验证包括T×K。span并集O(T+起点数×span)，几何固定7层。以上不是完整wav2vec2的Transformer复杂度。

## HuBERT：离线簇ID不是音素

教师用Lloyd k-means：y_t=argmin_k||x_t−μ_k||²，再用分到第k簇的数据均值更新μ_k。原型中心显式给定，平分选最低索引，空簇保留旧中心，固定迭代数；不是论文MiniBatchKMeans/k-means++。教师在一次学生更新过程中固定，不对离散分配反传。

真实HuBERT用音频卷积特征、遮盖和Transformer预测离线簇标签；分类的可学习嵌入e_k并不等同教师的MFCC聚类中心，维度也可不同。原型只在二维示例中把初始类别嵌入数值取为教师中心，计算其导数但demo只更新一个2×2投影矩阵。

masked_context让未遮盖行原样通过；遮盖行只看给定半径内的未遮盖向量均值，不可读取任一被遮盖行。局部无可见邻居时明确报错。它不是Transformer或学习到的mask embedding，不能宣称整模型信息路径被复现。

分类p_t(k)=softmax(cos(Wᵀcontext_t,e_k)/τ)。原型使用完整C类交叉熵。固定fairseq实现把正例列与所有类别列拼接，再过滤与正例嵌入完全相同的负列；类别嵌入互异时与此full-class softmax对应，嵌入完全相等的跨类边界不宣称一致。原PDF式1/2写的是Σlog p而未带负号，本程序使用需最小化的−log p，与criterion中的F.cross_entropy一致。

原型L=w_m mean_{t∈M}(−ln p_t(y_t))+w_u mean_{t∉M}(−ln p_t(y_t))，两个分区各自取均值，权重不必和为1。官方criterion先求和再按sample_size归一，不能把两者在不同分区大小下直接等同。有正权重的空分区报错，无权重空分区均值记None。梯度先给每行权重w_partition/count，再乘softmax-minus-onehot及余弦导数；不参与损失的行feature_gradient为0。

同一组输入x、标签y、类别嵌入e同时作全局类别置换，loss和输入梯度不变，簇ID没有先天语义。对给定相同上下文key，若目标始终一致，条件熵可为0；若同一key对应两类各半，则任何仅凭该key给出同一分布的模型，期望交叉熵下界为ln2。有限温度的受限cosine head未必达到该信息论下界，不能把它当该小模型的最优值保证。教师只有1簇时loss可为0，同样不证明学到语音结构。

12个二维合成点，初始Lloyd畸变.0408下降到.0168，3簇各4点。mask为每组中央两帧，共6帧；十二步仅更新投影，loss从1.9356025277降到.7516308898。再对这个小投影生成的完整特征离线聚类，标签保持不变；“再聚类”不自动表示更好。

## 标签采样率与资源界限

HuBERT README说明MFCC伪标签默认100Hz、HuBERT特征50Hz；固定源码按label_rate×卷积总stride/sample_rate计算索引比，并在target太短时截断features。原型只实现整数比1至4：indices=t×ratio，保留帧数min(requested, floor(Nlabels/ratio))。示例把12标签各重复两次，再按ratio2取回；不是词级CTC对齐，也不证明模型时间戳精确。

Lloyd I步时间O((I+1)TCD)，广播距离临时空间O(TCD)，另保存每步分配O(IT)。局部context时间O(TrD)，输出O(TD)。完整cosine分类/梯度O(TCD)时间、O(TC+TD+CD)空间；这些是toy head而非完整预训练。conditional_entropy按不同key逐组扫描，最坏O(N²)时间，不能写成字典单遍O(N)。所有输入有显式上界，无GPU需求；没有用此结果推算真实训练硬件成本。
