# SfM 与点云：010t 可复现准备材料

**后续已正式出版**：使用 `tests/test_structure_from_motion_ml_articles.py` 与 `tests/test_point_clouds_ml_articles.py` 验证当前生产正文；两题共 64 项。以下 53/62 项与 written 稿件叙述是历史准备阶段，见 [出版记录](../../../docs/research/010-sfm-points-publication.md)。旧 validation.json 与 draft-figures-validation.json 的文件指纹不刷新，不能把它们当当前正文绑定。

状态：两题完整双语初稿与计算图示，尚未正式出版。点云每语 14 公式/211 行程序，SfM 每语 15 公式/288 行程序；共八张原创 SVG 已完成局部图示检查，完整文章页面与最终审校待做。两题不增加正式计数。研究范围见 [研究记录](../../../docs/research/010-sfm-points-preparation.md) 与 [来源证据](../source-evidence-010t.json)。

## 运行

在仓库根目录，使用 Python 3.12.4 / NumPy 1.26.4：

```sh
.venv/bin/python editorial/pending-010/preflight-010t/sfm.py
.venv/bin/python editorial/pending-010/preflight-010t/points.py
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010t -p 'test_*.py'
node scripts/check-draft-mdx.mjs editorial/pending-010/point-clouds/en.mdx editorial/pending-010/point-clouds/zh.mdx
```

正式示例环境安装按仓库根 README；不需要上游 TensorFlow、COLMAP 或 GPU。两个 `*-output.json` 是实际运行输出，不是手工写的期望值。不要为了通过比较而对输出静默取整。新的模型或浮点环境导致结果变化时，先解释差异再记录新结果。

## 已检查的内容

2026-09-08：此前 53 项阶段检查保留于 validation.json；随后增加 SfM 稿件/独立公式 5 项和图示 4 项，共 62 项通过。不同阶段的同一检查不能累计为更多独立测试。四稿 MDX/KaTeX 编译通过。最新指纹与范围见 draft-figures-validation.json；旧 validation.json 只对应加入图示前的 f62335b 阶段，不应刷新其历史 SHA。

SfM：已知内参下三视图、输入对应关系、四个错误匹配、三个第三视图缺失观测；八点初值、Sampson RANSAC、正深度位姿选择、DLT 三角化、非最小姿态 DLT、Huber IRLS/LM、点块 Schur 消元。不是图像特征提取/匹配前端，也不是完整 COLMAP。相机采用世界到相机的 R、t。

- 4 个注入错误对应全部被排除，保留 20 个点和 57 次二维观测。
- 重投影的**像素坐标 RMSE** 从 6.241101814975324 降为 0.12029369231959552；它是所有可见 x/y 坐标残差的平方均值开根，不是逐点欧氏距离 RMS。
- 第一相机固定为 `[I|0]`，第二基线归一为 1；最终 0.9999999999999999 是浮点结果，不是米制尺度。
- 单独有限差分覆盖三相机/十点情形的 42 个变量坐标，缺失观测另做方向导数；不要说逐一检查了所有可能场景的参数。
- 点块消元与密集解比较；实际程序仍构造密集 J/H，不声称端到端稀疏性能。可见性连通、每点至少两视图等检查只是必要条件，并不保证所有场景可识别。
- BA 使用同一份受污染观测，不用真值恢复输入。特征轨迹仅对已给观测 ID 做贪心合并；相同图像冲突拒绝，合并顺序仍影响结果。

点云：完整的小型共享 tanh 网络、最大池化、分类头和分割头；全参数反向传播与 120 次确定性全批量训练；另提供体素质心、PCA 法向、FPS、球查询、kNN、单层 EdgeConv 与正交惩罚诊断。

- 训练 24 个物体、测试 16 个独立生成物体，每个 24 点；球面与沿 x 轴拉长的椭球面。逐点标签是归一化 z 的正负，不是真实语义分割数据。
- 训练损失 1.0096980663785542 → 0.17448768695904268；对象准确率 1.0、逐点准确率 0.9140625（351/384）；轴方差基线对象准确率同为 1.0。没有证明神经网络优于基线。
- K=4 的小检查覆盖全部 44 个参数和 21 个输入坐标；EdgeConv 检查 27 个参数/输入坐标，另核正交惩罚四个元素。训练示范的 K=12 与导数检查形状不同，需如实区分。
- 验证分类排列不变、分割排列等变、最大池化并列次梯度、关键子集、原始点重复改变归一化、旋转与离群点反例、采样顺序依赖、图更新和等距规则。
- 法向只给未定向局部结果与特征值间隔；各向同性情况下没有稳定法向。FPS 强制不同下标，球查询空命中返回空数组，kNN 排除自身，等距按输入下标排序；不是上游内核逐位复现。

## 仍未完成

两题在完整文章页面中的桌面/移动端阅读、最终逐篇事实/双语审校、冻结与正式注册。图示已在隔离 picture 容器中通过 390/768/1536 宽度、四字体边界与资源切换检查；这不替代完整文章验收。两题尚无新增正式历史事件或论文导读。没有运行上游项目、真实扫描基准、完整 PointNet++ 或 DGCNN。

初稿纠错：DGCNN 首次提交一度写成 2018-01-23；实际 arXiv UTC 为 2018-01-24 01:14:04，两语在出版前改正。SfM 早期测试把基线要求为浮点精确 1，改为 12 位小数比较，保留真实 0.9999999999999999 输出。预处理文字另明确：无标签的逐物体中心化可以用于推理，不能把它与使用测试标签调参混淆。

所有代码和稿件还可以审查修改；尚无冻结 SHA 清单。不得重跑 `/tmp/aiwiki-assemble-point-draft-010t.py` 覆盖稿件；源 MDX、程序、元数据与本目录检查是续做依据，临时写稿器不是交付依赖。

## 图示与新来源的续做入口

`public/examples/vision/{point-clouds,structure-from-motion}` 的 data.json 和八 SVG 由 `scripts/render-sfm-points-examples.py` 生成。渲染器先实际运行程序并比较记录；已有 data.json 只比较，不静默重写数值。图中训练曲线显示 120 次更新之前的损失，最后一个绘图值与第 120 次更新后的最终损失不同。

复用健康本地预览后运行 `node scripts/check-sfm-point-figures.mjs`，或设置 AI_WIKI_FIGURE_ORIGIN 指定已核实的本项目本地服务。它检查局部图示，截图及原始报告写 /tmp。Browser plugin not available，使用安装的 Chrome/Playwright；不新开用户标签。渲染器最初未接受原程序轨迹中的 tuple 与 JSON list 的序列对应，修正为递归比较值并新增反例；引用扫描误把 Python 数组索引 [seen] 当来源，现先排除代码/公式；图片切换就绪判断已改为完整 currentSrc 相等，解决测试竞态，没有改产品来掩盖失败。

Hartley 原文在另一大学镜像获取成功，但正文文本编码损坏，实际查看物理页 4—5；范围及失败镜像记录见 ../source-evidence-010t-sfm.json。不得把十四页下载当成十四页核读。临时 SfM 写稿器不可重跑覆盖稿件；完整 MDX 与元数据均已落库。
