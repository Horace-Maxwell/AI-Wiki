# 011k：语音增强与音源分离的资料线索

2026-09-13。下一组speech-enhancement与source-separation，先区分保留目标语音/抑制噪声与恢复多个声源；不能把speaker-diarization时间标签当分离波形。这里只记录搜索定位，尚未核读全文、实现原型或写正文，不计完成。

- Steven F. Boll，Suppression of Acoustic Noise in Speech Using Spectral Subtraction，1979：CMU课程原论文PDF https://course.ece.cmu.edu/~ece491/homework/Boll79.pdf 。需核幅度/功率版本、噪声估计、残余与重建；不要把后来过减/谱底扩展全归于Boll。
- Yi Luo、Nima Mesgarani，Conv-TasNet：https://arxiv.org/abs/1809.07454 。当前只读搜索摘要中的线性编码/掩码/解码和TCN路线；正文须锁定版本后核公式、归一化、因果性、置换和评测条件，摘要成绩尚未采用。
- Jonathan Le Roux等，SDR – half-baked or well done?，arXiv1811.02508：https://arxiv.org/abs/1811.02508 。只是搜索定位，需回原论文核SI-SDR的投影、尺度不变、退化及旧BSS Eval失真范围，不能把搜到的摘要当已核正文。

后续补官方实现/许可证及频谱重建、Wiener/条件假设等来源。原创教学程序应实际处理小波形，保留噪声区间假设、相位限制、真实数据基线与合成例子的区别，避免外部API壳。已有stft/语音评测相关文章先定位复用，未出版speech-metrics不得伪装可读链接。
