# 012h原创模型与独立检查依据

- **Causal**：允许key位置k≤query位置q，padding再取交。多层隔离依赖所有非attention操作逐token，且同一方向mask。输入移位另行保证预测x_t时残差只带x_{t-1}；去掉attention对角线不能消除未移位残差。缓存chunk从past长度起编号。
- **Positional**：列对[sin(pω),cos(pω)]平移δ的矩阵为[[cosδω,sinδω],[-sinδω,cosδω]]；点积求和cos((p−q)ω)。维数8范数为2。加入内容展开有四项，两个交叉项通常破坏共同平移不变。四个训练位置、八维最小范数解只是单一构造，外推误差照实保留。
- **Rotary**：列q′=R(p)q、k′=R(q)k，则内积qᵀR(q−p)k；相邻维正向旋转，不能混用正弦位置shift_matrix的相反符号。单位首对内积cosδ，π到2π反而增加；score函数另除sqrt(d)，demo曲线是未缩放单对内积。缓存必须保留绝对位置。
- **Relative**：索引clip(key−query,−r,r)+r；logit=(q·k+q·rK)/sqrt(d)，输出sum a(v+rV)。独立标量例q=1、两个key=0、第二相对key=log3，权重1/4、3/4；value2、4加相对value0、10，输出11。截断不等于长距离整体不可区分。
- **Encoder**：固定scores[-4,0,4]；MASK为值0但不移除其attention位置。左侧限制去掉右key，目标对左上下文仍为1/2；双向特征几乎等于右bit符号。训练θ=(w,b)，梯度mean((sigmoid(wh+b)−y)[h,1])；目标是人工soft概率，不用有限样本假装独立评估。两变量联合[.45,.05;.05,.45]的条件乘积质量2(.9²+.1²)=1.64。
- **Decoder**：输入为BOS/移位bit符号及绝对位置t/4；Q=XWq,K=XWk,V=XWv,A=softmax(mask(QKᵀ/sqrt2))，Z=AV，H=X+ZWo，logit=Hw+b。θ=16+2+1=19。BCE梯度D=(sigmoid(logit)−Y)/(BN)，dH=Dwᵀ，dWo=ZᵀdH，dZ=dHWoᵀ，dA=dZVᵀ，dV=AᵀdZ，dS=A⊙(dA−rowsum(A⊙dA))，dQ=dSK/sqrt2，dK=dSᵀQ/sqrt2；各投影梯度XᵀdQ/K/V。所有参数逐项有限差分，无跳过。已知条件熵下界(log2+3H(.8))/4；真模型与toy训练的条件目标相同，但没有自然语言外推结论。缓存当前实现只一层，存2BNd个数；一般多层再乘层数。

程序、测试和本文均为本地原创；没有执行作者仓库。所有“相等”数值用对应浮点误差容限，概率/熵边界手算与独立实现核对。
