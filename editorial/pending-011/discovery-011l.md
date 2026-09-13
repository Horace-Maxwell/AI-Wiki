# 011l：文本转语音、声码器、WaveNet和Tacotron线索

2026-09-13。只是搜索定位，未核全文、写原型或正文，不计完成。拟按text-to-speech（前端/条件/端到端系统）、vocoder（声学表示到波形及传统/神经方法）、wavenet（自回归采样与因果扩张卷积）、tacotron（字符到声谱/对齐/解码）四个独立问题共同研究。

- WaveNet原文：https://arxiv.org/abs/1609.03499 ，Google研究页https://research.google/pubs/wavenet-a-generative-model-for-raw-audio/ 。搜索中博客日期2016-09-08与arXiv提交2016-09-12不同，后续需分事件核对，不能擅选成同一个发布日期。
- Tacotron原文：https://arxiv.org/abs/1703.10135 。需锁版本后核CBHG、声谱目标、解码组帧及重建；不能混作Tacotron2或默认附带WaveNet声码器。
- Griffin/Lim1984原论文大学副本：https://dub.ucsd.edu/CATbox/Reader/GriffinLimMSTFT.pdf 。待核一致STFT投影、固定幅度与迭代误差，不能将现代带动量实现当原算法。

现有sources.ts检索未命中这些具名来源。已有STFT/自回归/teacher-forcing等文章应复用先修，避免重写凑数。下一步补作者原文和官方实现/许可，按小波形/可独立核梯度的教学组件实现，不拿API调用冒充声学训练，也不声称可懂真人语音质量。
