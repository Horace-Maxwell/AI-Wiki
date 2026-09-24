# 015f：世界模型与真实迁移

2026-09-23；事实截点2026-09-04。新增world-models两篇、8公式对、4解释习题对、三限范围Source、一个原创NumPy程序与4SVG。累计720题/1440正文、1577Sources、643Python+1Prolog，第15批20/50。

## 文章实际覆盖

从相同位置、相反速度的制动问题解释观察历史与状态充分性，区分带观察推断和无未来观察的预测。概率部分明确posterior/prior符号、KL方向、beta1的ELBO条件及有限lambda返回的bootstrap。独立数值积分验证两方向KL，有限隐变量边际核ELBO与后验取等，k-step展开核4.87/6.04/真终止2.8，未把固定代码注释当作更强数学结论。

原创实验只向学习器提供两帧八通道观察，用PCA、仿射动力学和二次奖励模型学习，再以CEM在想象环境内优化tanh控制器。独立单步最优控制和闭式零动作轨迹验证数值，测试阻止真实环境进入想象。256训练生成式查询、128留出查询；每维184640训练模型转移，32回合独立评价另计真实和模型成本。

全部八种子保留。1D表示丢信息，预测与真实回报之间既可能乐观也可能悲观；2D在这个特意可精确表达的线性任务中误差近浮点精度，不证明视觉世界模型精确或控制器全局最优。不是VAE/RSSM、CMA-ES或Dreamer复现；没有图像、随机动力学、posterior采样或学得终止头。CLI摘要略去逐回合列表，experiment及全种子证据仍完整保留，原CLI版本也保留。

[来源范围](../../editorial/pending-015/source-evidence-015f-partial.md)核2018会议PDF2—6、Dreamer预印本v3的2—6及固定作者TF2实现指定段；两张源页实看。2018赛车与VizDoom训练位置不同，Dreamer论文v3不是DreamerV3算法，作者TF2和原TF1项目区别保留。未声称读完所有附录、执行上游或复现基准。[正文自查](../../editorial/pending-015/manuscript-review-015f.md)和[图文自查](../../editorial/pending-015/figure-review-015f.md)均为单AI作者，非独立专家。

## 验证与限制

正式候选16数学/控制/概率推导、6出版契约、8图形共30项；与先前24集成检查、6437全站算法回归重叠，不相加计数。七正式路径命令通过后才冻结6payload，15候选文件准确合入。正文程序、候选全种子、图形数字与源码字节绑定。

6437算法、68Vitest、192类型文件及两KaTeX守卫通过；文案、内容schema/引用/关系检查通过。最终构建索引1440正文，1510HTML/6330显示公式与内部链接通过。一次双语E2E覆盖页面身份、六章、公式、引用、先修、键盘锚点、测验、复制回调、语言/锚点切换、Dreamer别名及brake/刹车正文搜索。390/768/1536无全页横向溢出，图资源切换与公式局部滚动通过；中文手机首屏、英文桌面首屏、中文完整手机图三张PNG实际查看。

初次图只有两处英文间距修订，原renderer和资产保留；未改数值。浏览器图容器将报告写入默认figure-review路径，首次按不存在的路径读图失败，随后按实际输出读取三张精确PNG，不冒称失败读取也是查看。Browser plugin not available，沿用仓库Playwright与安装Chrome，复用4323，最终静态验收4325，不新增用户标签。复制回调为替身，未重跑所有共享存储或所有浏览器。

[正式候选](../../editorial/pending-015/stage-validation-015f.json)、[最终检查](../../editorial/pending-015/publication-validation-015f.json)、[质量表](../../editorial/pending-015/quality-review-015f.json)、[保全报告](../../editorial/pending-015/preservation-015f-publication.json)记录真实范围。旧报告只对应旧输入，禁止刷新哈希或重跑一轮脚本覆盖冻结稿。私有备份与准确提交CI另核，空列表不是CI成功。

仍缺280题/560篇、200实质论文导读，以及配套深化和整版验收。下一组offline-rl/off-policy-evaluation目前只定位了候选资料，未写新正文。
