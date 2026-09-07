> 历史准备快照，保留当时的未写/未核状态。后续六题的实际研究、写作和检查见[009h方法记录](009-vision-methods.md)，不要把本快照当现行完成计数。

# 009h：视觉六题准备，尚未写稿

当前干净且已push的private main：7950c5a9e8ddf3dc2734c5bb58cdad532b453503；精确CI34136071028的check/prolog均success。438主题/876正文/824来源/205事件/361Python程序，第9批38/50。历史卷75、符号卷60都已有双语正文与记录范围内AI检查。原2950跟踪文件、433旧审校/目标/别名、816来源、201事件完全保留。元指导文件在AGENTS及docs/governance。

本组009g已完整合入/提交，五作者、fix、prepare、stage、integrate、finalize、record都已执行，不重跑。初次prepare语法错误后旧stage部分复制的时间规划草稿已整体保留于editorial/pending-009/preflight-009g；修正为整组预检后才冻结。实际38测试、73文件类型检查、876索引、946HTML/2586公式、11E2E（10个11.9秒+遗漏的1个5.3秒）通过。十个旧历史选择器修正为Shiki pre[data-language="python"] code。新复制测试用浏览器内clipboard替身，不涉及系统剪贴板。时间规划/常识手机截图已实际查看。实时4323程序合成HTTP200，进程18832，无需重启、无新增标签（用户已有38标签）。

## 下一组

建议先image-formation、image-filtering、edges-corners、sift、hog、optical-flow；再image-classification、lenet、alexnet、vgg、inception、resnet完成第9批。六题没有作者脚本/正文/元数据，不可计数。算法需要补读原始方法、实现实际可运行教学程序与独立检查。

## 已取得来源（严格区分抽取与核读）

- Szeliski第二版官网 https://szeliski.org/Book/ ：实际读2022版/最后更新2025-08-11、电子版仅个人使用不得重传、下载页要填信息。未填写或提交任何个人信息，未下载书、未读正文；不可记为已核章节。可改用官方大学课件和原论文。
- 摄影机：发现OpenCV4.10.0 https://docs.opencv.org/4.10.0/d9/d0c/group__calib3d.html ，已open但尚未核读相关连续公式段。CMU2026相机课件 https://16385.courses.cs.cmu.edu/spring2026content/lectures/09_cameras/09_cameras_slides.pdf 被搜索发现，本地requests因TLS证书链验证失败，未取得/未核正文；不能以网页搜索标题替代真实课件题名。没有关闭TLS。可用www.cs.cmu.edu/~16385/s17/官方课件或Zhang原论文补来源。
- numpy.pad固定1.26文档 https://numpy.org/doc/1.26/reference/generated/numpy.pad.html 已open；后续须读参数/边界例子。不要把搜索返回的stable2.5当锁定1.26接口。
- Harris/Stephens官方会议页 https://www.bmva-archive.org.uk/bmvc/1988/avc-88-023.html ：实际读作者C.Harris/M.Stephens、Sep1988和doi10.5244/C.2.23；官方PDF https://www.bmva-archive.org.uk/bmvc/1988/avc-88-023.pdf 已open，6页/295行，算法正文尚未阅读。旧页码147–151与在线23.1–23.6不要随便混用。还缺Canny原文。
- HOG原8页PDF https://www.cs.princeton.edu/courses/archive/fall13/cos429/papers/Dalal05.pdf 已缓存/tmp/aiwiki-009h-evidence/hog2005.pdf；抽取物理1/4/5/6到txt。实际web读摘要/引言以及物理4页默认设置/§6.1与6.2开头：无gamma、[-1,0,1]梯度、9个0–180度bin、16x16块/4个8x8cell、L2-Hys、8步幅、64x128窗口、linearSVM；不采用近完美检测宣传，不声称复现INRIA性能。剩余抽取段未全部核读。
- Lucas/Kanade原6页作者机构PDF https://publications.ri.cmu.edu/storage/publications/pub_files/pub3/lucas_bruce_d_1981_1/lucas_bruce_d_1981_1.pdf 已缓存lk1981.pdf/txt。OCR抽取前3页，实际只读第一页题头和摘要开头：两作者、1981IJCAI记录，另提April DARPA较长版本；不混版本。梯度最小二乘推导尚未核读。第二源可找Horn/Schunck1981原论文。
- Lowe SIFT https://www.cs.ubc.ca/~lowe/papers/ijcv04.pdf 已缓存sift2004.pdf（28页）并抽取物理8–11到txt；新抽取段尚未核读。已有Source lowe-sift-2004-intro及历史稿仅核1–2页。算法篇不能借旧范围冒充完整方法核读；可以新建有明确更深入范围的来源ID，但不能在同篇把同一论文两个ID当两项独立来源。可补OpenCV固定版本教程/原1999论文。

## 可用教学方向，均未实现或验算

- image formation：相机坐标Z>0、pixel单位fx/fy与principal point、world-to-camera R/t；(1,.5,5)用fx100/fy120/c(32,24)投影(52,36)，等比例3D点同像素，未知深度只定射线。检验相机中心与t符号，拒绝Z<=0/非有限输入。
- image filtering：小型二维/可分离3tap滤波，边界zero与edge分开；常数/脉冲/差分方向、非对称核卷积与相关区别。NumPy reflect与其他库reflect含义可能不同，必须按实际接口解释。不要只重写现有convolution文章。
- edges/corners：结构张量/Harris响应，用平坦/边/角例子解释两个方向变化；Canny阈值与非极大值抑制需原文依据。可用已知矩阵特征值作独立参照。
- SIFT：必须解释检测/尺度/方向/描述子各阶段；最小程序若仅实现已归一化patch描述子，要明确未实现完整检测器。4x4x8=128、裁剪/再归一化需核原文，不能声称完整尺度旋转不变。
- HOG：默认64x128/8cell/2x2block产生7x15x36=3780；教学16x16可生成36维单块。需核无向梯度投票、L2-Hys及空间插值；描述子不是已经训练的人体检测器。
- Optical flow：Lucas-Kanade亮度线性化/局部一致速度与秩/孔径问题；真实迭代/warp若不实现必须明示。可用精确合成梯度方程和退化单边验证，不把小位移模型当任意移动成立。
