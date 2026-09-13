# 011g：音频基础五题的限定研究与原型

2026-09-13，基线427be4160bd7e62555556799aaafced09bd51216。五题：audio-signals、sampling-aliasing、stft、mel-spectrograms、mfcc。正式仍523主题/1,046正文；本记录只覆盖研究、五个原创原型和60项检查，未写MDX、图或正式候选。单AI作者，不是人工独立审校。

## 资料、读取范围与借鉴点

| 资料 | 实际读取范围 | 支持的内容 / 不采用的内容 |
|---|---|---|
| Steven W. Smith，[DSP Guide第2章](https://www.dspguide.com/CH2.PDF) | Mean and Standard Deviation部分；物理第4页/印刷14页实际视觉查看式2-2与AC/DC/RMS解释 | 均值、波动、RMS。该页用N−1样本方差，邻文的零均值RMS等于标准差不能直接用于有限样本的此定义；本例明确用N分母的总体方差并独立检查恒等式 |
| 同书[第3章](https://www.dspguide.com/CH3.PDF) | Quantization正文（布局53—95），Sampling Theorem（272—349）；物理第6页/40页实际视觉查看混叠解释 | 采样与量化分开、LSB和噪声近似、不可识别混叠。本例强调不过载时半步误差、噪声统计是条件模型；Nyquist相位反例另行手算，使用严格带宽边界，不把等号当无条件可恢复 |
| [DSP Guide许可](https://www.dspguide.com/copyrite.htm) | Permissible Uses列表（本轮网页检索实际显示；原HTML/文字另缓存） | 电子/打印版受版权保护，允许个人下载和链接；版权标记1997—1998。缓存用于核读，未把PDF或插图提交仓库，不虚构当前PDF修订发布日期 |
| [SciPy1.15.3 wavfile.write](https://docs.scipy.org/doc/scipy-1.15.3/reference/generated/scipy.io.wavfile.write.html) | Notes的数据类型/范围表、Nsamples×Nchannels形状、16位有符号与8位无符号说明 | PCM类型与通道布局。本例标准库只写PCM16；数学8位有符号量化器不冒充8位WAV编码，也未沿用示例linspace含末点的时间网格 |
| [SciPy1.15.3 resample_poly](https://docs.scipy.org/doc/scipy-1.15.3/reference/generated/scipy.signal.resample_poly.html) | 算法开头、边界与滤波器相位部分 | 先上采样/低通再降采样及边界约定。本例只做降2倍与自定Hamming窗sinc FIR、周期卷积；不是全有理数polyphase或其端点结果复现 |
| [SciPy1.15.3 stft](https://docs.scipy.org/doc/scipy-1.15.3/reference/generated/scipy.signal.stft.html) | 参数/返回值及Notes实际读取，缓存文本138—153的窗、OLA式与NOLA/coverage；普通HTML保留原MathJax文字，无OCR猜式 | STFT窗、hop、FFT/填充、非零分母复原。文档标legacy并指向ShortTimeFFT；本例原创矩阵实现，不推荐旧API作新项目默认。按Notes/独立推导核实际分母，不机械沿用noverlap说明里更强的COLA措辞 |
| Julius O. Smith III，[Spectral Audio Signal Processing: Zero Padding in the Time Domain](https://dsprelated.com/freebooks/sasp/Zero_Padding_Time_Domain.html) | 理想频谱插值、Practical Zero Padding和式3.45；缓存文字35—79及峰值插值段 | 补零增加谱采样点，未增加窗内观察时长。只用理论和自己的DFT数值例子，未复制书中图；此轮尚未核书籍出版年份，不凭页面抓取时间填年份 |
| Malcolm Slaney，[Auditory Toolbox, Version2, TR1998-010](https://engineering.purdue.edu/~malcolm/interval/1998-010/AuditoryToolboxTechReport.pdf) | 开篇用途与MFCC类别；物理/印刷29页实际视觉查看mfcc处理顺序及40滤组说明，随后30页的中间输出文字 | 原版本使用FFT幅度、log10、余弦变换及固定滤组。本例使用明确的功率/自然log/可变滤组，不称逐项复现1998工具箱，不采用TIMIT样本/性能 |
| [librosa0.11.0 mel_frequencies](https://librosa.org/doc/0.11.0/generated/librosa.mel_frequencies.html) | 描述、HTK公式、Slaney分段约定、参数、参考文献；缓存50—94 | 多种Mel约定并存，默认线性/对数分段；不把Mel视作全部听觉的精确模型，也不将全频域的等倍频关系当严格等距 |
| [librosa0.11.0 filters.mel](https://librosa.org/doc/0.11.0/generated/librosa.filters.mel.html)及[固定实现](https://librosa.org/doc/0.11.0/_modules/librosa/filters.html) | 归一化/返回矩阵说明；源码页217—236：三角斜率与2/(右端−左端)因子 | 区分连续峰值为1与连续面积归一化。数学独立组织，浮点64位，不是上游默认float32兼容测试；没有复制源码或执行库 |
| [librosa0.11.0转换实现](https://librosa.org/doc/0.11.0/_modules/librosa/core/convert.html) | hz_to_mel/mel_to_hz的公式片段：200/3、1000Hz、15与log(6.4)/27 | 明确本篇比较HTK与librosa称为Slaney的分段实现。没有把它和1998固定40滤组所有参数强行等同 |
| [librosa0.11.0 mfcc](https://librosa.org/doc/0.11.0/generated/librosa.feature.mfcc.html) | 参数、log-power输入、DCT-II/ortho、lifter公式及多通道峰值耦合说明；缓存53—86 | MFCC配置敏感，DCT类型/归一化/对数/截断需注明。本例给定Mel功率，不调用上游多通道路径，也没有学习识别模型 |

三PDF的URL/指纹在source-downloads-011g.json；十HTML的指纹在page-downloads-011g.json与page-downloads-011g-implementation.json。缓存根目录/private/tmp/aiwiki-audio-foundations-011g。部分最初全文搜索输出截断，随后只按上述范围补读；没有把下载、源码页存在或全文搜索当全文核验。实际视觉查看的三页保存在缓存对应-review.png，原版权图不提交。

官方release API已核：[librosa0.11.0](https://github.com/librosa/librosa/releases/tag/0.11.0)于2025-03-11发布，[SciPy1.15.3](https://github.com/scipy/scipy/releases/tag/v1.15.3)于2025-05-08发布。两个文档版本均在首版事实截点之前；运行原型只依赖现有NumPy1.26.4，不安装这两个库。

## GitHub官方项目参考

- librosa/librosa：固定f808bac0812469049fd8167c87f45813b7d57b32，2026-08-22。README前22行的音频/MIR用途与文档入口、完整15行ISC许可已读。此截止提交只作项目来源，不是0.11.0实现SHA；算法依据上面的固定版本文档。
- scipy/scipy：固定ba52c46f50b757619dcc0f0906ba0e1d679fe7b3，2026-09-04。README前22行主要项目链接，LICENSE前22行的BSD三条款与免责声明开头已读，未声称完整许可审查。算法依据1.15.3固定文档，未运行该截止提交。

github-sources-011g.json保存读取文本位置、SHA与日期。只参考组织、公式和约定，无源码复制、数据/模型下载或陌生上游脚本执行。

## 五个原型与验证范围

- audio.py：数字幅度、均值/总体方差/RMS、显式参考1的RMS dBFS、饱和前取最近偶数量化、标准库PCM16真实字节/通道交织。dBFS不是dB SPL；静音以None标记负无穷，无真实声压或录音。
- sampling.py：余弦混叠/相位/Nyquist边界、63抽头低通与周期卷积后降2倍；投影只支持FFT整数频点。没有模拟真实ADC，已经发生的混叠不会被这个数字滤波器挽回。
- stft.py：周期Hann、单边原始FFT、显式OLA分母、缺覆盖标记、补零保留旧复数频点与Parseval；不是SciPy封装或相位重建算法。
- mel.py：两映射及逆、三角峰值/面积归一化、单边能量、固定参考的log功率、三个受支持频点构成相同池化特征的反例。初版任意SVD核基及输出保留revisions/nullspace-reproducibility，改用固定二阶差分方向，避免跨LAPACK平台选择不同基；不是修改预期结果掩盖失败。
- mfcc.py：给定Mel功率的自然log/绝对floor、正交DCT-II、截断、lifter及log域逆、逐系数均值中心化；说明正交不等于任意数据独立，完整DCT可逆也不恢复音频相位。

60项独立算术、边界/反例/格式检查第一次全部通过；每个原型12项。算法解释与复杂度在preflight-011g/DERIVATIONS.md。下一步写五题十篇完整双语稿，再做图/音频教学附件、正式候选与出版；当前不增加主题计数，不重建整站或打开新用户标签。
