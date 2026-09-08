# 当前验证入口

两题已进入正式审校，数值程序保持原样；下方是写作阶段记录。旧稿件用例中的written断言只适用于当时稿件，不要改状态来使它通过。当前请运行 `tests/test_depth_estimation_ml_articles.py` 和 `tests/test_stereo_vision_ml_articles.py` 两个正式模块（28+26项），冻结与纠错见各主题目录和出版记录。

---

# 深度估计与立体视觉计算预检

两个独立主题的准备材料，不计入已出版正文。`depth.py` 和 `stereo.py` 可独立运行，只依赖 NumPy；两组测试验证 42 个案例。`depth-output.json`、`stereo-output.json` 是程序实际输出，`validation.json` 绑定本次检查的源文件和输出。

```sh
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010s -p 'test_*.py'
.venv/bin/python editorial/pending-010/preflight-010s/depth.py
.venv/bin/python editorial/pending-010/preflight-010s/stereo.py
```

深度程序：相机投影/反投影、刚体重投影与深度导数、双线性采样、固定姿态的光度 MSE、最小重投影/严格自掩码、29 参数 RGB 卷积网络完整梯度、深度指标与对齐。立体程序：非校正双目几何与 DLT、SSD 代价体、八方向 SGM、左右一致性、soft argmin、6 参数可学习特征代价及完整梯度。所有训练和图像为小型合成例子，简化和失败案例见[研究记录](../../../docs/research/010-depth-stereo-preparation.md)。

不得用预检通过代替正文、完整翻译、原始资料核验和正式审校。研究来源见[证据](../source-evidence-010s.json)。历史日期对应首次提交，不能改标会议日。
