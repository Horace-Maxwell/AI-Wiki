# 011j：说话人、分离标注与VAD的小实现契约

2026-09-13。三个程序只用Python/NumPy处理合成或显式提供的特征、分数、时间段和概率。没有TDNN、ECAPA、pyannote、Silero或WebRTC模型推理，没有真实语音成绩。

## speaker.py：表示、注册、阈值

对T×D帧特征x及同形供给attention logits a，逐通道沿时间softmax得到w。mu_d=sum_t w_td x_td；v_d=sum_t w_td(x_td−mu_d)²；s_d=sqrt(v_d+1e−8)。返回[mu;s]。这是ECAPA通道注意力统计的局部数学，未实现产生a的网络、SE-Res2Block或多层聚合。普通统计池化相当于a全零。epsilon明确加在方差内部，常数通道std为1e−4，不冒充原论文无epsilon的精确公式。

给均值/标准差上游向量u_mu,u_s，dL/dx_td=w_td[u_mu,d+u_s,d(x_td−mu_d)/s_d]，这里a独立供给；若a由x的网络产生，还需额外链式项。令b_td=u_mu,d x_td+u_s,d(x_td−mu_d)²/(2s_d)，则dL/da_td=w_td[b_td−sum_j w_jd b_jd]。每通道logit梯度和为零。两个中心差分测试分别检查x和a；不把仅供给帧的置换不变性推广到前面的时序编码器。

注册先把每条录音的供给embedding归一化，再平均并再次归一化；这与先平均原始不同长度向量不同。零向量/完全抵消拒绝。闭集识别必须选某个最大余弦类别，开集版本只有最大分数>=阈值才接受，否则None。分数是余弦，不是身份概率。

验证以score>=tau接受，所有相同分数同时跨阈值。curve加入None代表拒绝全部，再遍历不同分数降序；漏拒率FN/N_target、误接收率FP/N_nontarget分别归约。cost=C_miss*pi*miss+C_fa*(1−pi)*fa，归一化除min(C_miss*pi,C_fa*(1−pi))。pi是应用先验，不是样本中target比例。为避免极小正数使归一化分母下溢，教学实现把pi限定[1e−6,1−1e−6]、两成本限定[1e−6,100]；一般公式不受此教学界限约束。minDCF是在同一给定分数集上扫描的描述量；部署阈值需从开发集选，不能据此把测试集阈值调优当泛化。

EER若在实际点上两率相等则attainable=True；否则在相邻两点之间线性混合并明确attainable=False。两个同分试验（一正一负）只可全拒/全收，插值EER=.5不表示存在单个确定阈值同时实现两率.5。固定分数方向、完全反向排序时EER可为1，不能暗中翻转分数方向。

例子正例[.9,.8,.5,.2]、负例[.8,.4,.3,.1]：EER=.25在tau=.5；pi=.01、C_miss=10、C_fa=1时minDCF=.75选择tau=.9。更改先验/成本会改变最优操作点，不改变ROC的错误率点。

附带Gaussian同人/异人例子从显式假设推导：每个中心化向量x=y+epsilon，身份y~N(0,B)，独立录音噪声epsilon~N(0,W)。同人对共享y，联合协方差[[B+W,B],[B,B+W]]；异人对身份独立，协方差diag(B+W,B+W)。返回两零均值Gaussian对数密度差，用Cholesky求解/对数行列式。此处B/W供给且要求对称、最小特征值>=1e−8、维数<=6，不估计PLDA参数、不用真实人声，也不宣称已校准真实数据。B=W=1时，同向(1,1)得0.5ln(4/3)+1/6≈.3105077029，反向(1,−1)得0.5ln(4/3)−.5≈−.3561589638。联合缩放向量和协方差不改变比值。

复杂度：pool和VJP时间/空间O(TD)；Q个查询和P个画像比较O(QPD)时间/O(QP+QD+PD)空间；N试验curve此实现逐阈值重扫，时间O(N²+NlogN)、空间O(N)，不是累计计数优化；Gaussian矩阵操作O(D³)时间/O(D²)空间。所有输入有明确小上界。

## diarization.py：谁在何时说话，而非分离波形

输入为半开时间段[start,end,label)，同一label的重叠轨道必须预先合并，本程序拒绝重复；不同label可以重叠。最多每份32段、6说话人、时间0—100秒，显式非空region作为评价区域。先用reference/hypothesis端点和边界collar端点切成原子区间，再按中点取得活动标签集。输出是一份带speaker标签的时间标注，不是拆出独立声音轨道。

collar参数表示完整宽度，删除参考段边界t两侧[t−collar/2,t+collar/2]；这对应本次固定pyannote utils。是否排除参考重叠区由skip_overlap显式控制。所有裁剪/排除先于求最佳标签映射，否则最佳匹配可能来自根本不计分的区域。不要把这个参数与其他工具把collar定义为单侧半径的约定混用。

构造H×R共同活动时长矩阵，补零到K×K，枚举K!个置换取最大总权重；零权匹配保留None。库用Hungarian，本实现只在K<=6时穷举，是独立核验而非声称O(K³)实现。映射对整份被评价录音固定，不允许逐时刻重映射。

对某原子区间，n_r/n_h为参考/预测活动人数，c为全局映射后正确人数。miss=max(n_r−n_h,0)，fa=max(n_h−n_r,0)，confusion=min(n_r,n_h)−c。乘区间时长后累计，分母累计n_r*duration，故包含重叠时是speaker-time而非录音时长。DER=(miss+fa+confusion)/reference。多余输出可使DER>1。分母0返回None并保留误报；固定pyannote identification则按分子0/非0返回0/1，本文明确采用不同的未定义率约定。

参考A:[0,3)、B:[2,5)，预测x:[.2,3)、y:[3,5.2)，region=[0,6)：speaker-time6秒、漏检1.2、误报.2、混淆0，DER=1.4/6≈.2333333。collar完整宽度.4后分母4.4、漏检.6、DER=.6/4.4；去掉重叠时分母4、错误.4、DER=.1。三者不是同一评价条件下的不同算法成绩。

AHC例子对给定非零向量先单位化，以平均跨簇成对余弦距离为linkage；最小距离<=threshold就合并，平分按当前有序组索引。和2023 pyannote论文的centroid linkage不同，不能把教程算法称为其完整pipeline。5个供给向量得到[0,0,1,1,2]。平均联结不凭单一相邻对就传递合并，阈值/说话人数需开发数据选择；本例没有局部神经分段/重叠专用embedding/最后聚合。

实际复杂度：N个embedding先建距离O(N²D)，重算各簇对均值最多O(N³)，空间O(N²+ND)。评分令E为边界形成的原子区间数、S为输入段总数、K<=6；区间扫描O(E*S)，共同活动循环含list.index，最坏O(E*K³)，穷举映射O(K!*K)，边界排序O(ElogE)。保存原子标签/计数O(EK)，矩阵O(K²)。这里不伪装成大规模评分器。

## vad.py：能量不等于语音，结束时间不等于作出决定时间

frame_features接归一化[-1,1]单声道样本，8/16/32/48kHz，10/20/30ms不重叠帧。末帧按真实样本数求均方，不补零稀释。energy=mean(x²)，dB=10log10(max(energy,1e−12))；过零率按相邻(x>=0)状态变化比例，单样本定义0。这些是原创能量基线，不是WebRTC六频带GMM。相同能量可来自完全不同信号；合成“语音/非语音”标签只是反例条件，不是真实声学标注。

Hysteresis只接供给概率，不产生神经概率。inactive遇p>=on开启；active遇p<off累积连续低帧，达到min_silence则把区间截在第一低帧起点，并记录detected_at为已读帧数。中间值off<=p<on在active状态下清除低帧计数，在inactive状态下不启动。min_speech按end−start>=阈值保留。EOF时未获确认的短低概率尾仍纳入末段。finish幂等，但新流需要reset；输入先整批校验，非法概率不会部分推进状态。

这些规则与固定Silero源码并非逐位兼容：该源码低阈值默认max(threshold−.15,.01)，清除temp_end的条件为>=高阈值；最短语音使用严格大于；其max-duration分支、padding分配、模型状态及32ms网络窗口未复现。本例要求连续低帧、最短长>=，padding扩张后取并集；不能把这些教学约定套给Silero接口。

给定概率[.1,.7,.55,.2,.5,.7,.2,.1,.65,.2,.1,.2]，on=.6/off=.4、min_speech=2/min_silence=2：保留[1,6)，在第8帧读完后确认结束；[8,9)太短丢弃。分块输入任意切分点得到相同结果。padding=1得到[0,7)。示例信号的能量基线漏拒率.5、误报率.4来自真实帧时长加权的合成标签，不能当系统精度。

以frame0起点为0，若固定帧hop=h秒，end索引k表示时间kh，而结束决定在detected_at*h；最少连续低帧策略会产生等待延迟。加入模型前瞻、重叠窗口、padding或声卡缓存还需另计，不能把帧长当总延迟。最后短帧的真实时长用valid_samples/sample_rate，评价不默认各帧相等。

复杂度：总L样本特征时间O(L)、存储O(F)帧结果；概率后处理F帧时间O(F)，核心状态O(1)，保存区间/事件O(F)；padding对有序M段O(M)；时间加权混淆O(F)。没有模型训练或推理成本估算。
