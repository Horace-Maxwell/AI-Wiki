# 下一组音频资料线索：尚未完成研究

2026-09-13。计划audio-signals、sampling-aliasing、stft、mel-spectrograms、mfcc五题，分别覆盖信号单位/量化、采样可识别性/抗混叠、时间窗与复原、听觉频率池化、对数滤组后的倒谱变换；避免用一个特征提取器换名重复计数。

本轮只作网页来源发现，尚未下载PDF、检查完整公式、写程序或正文。可复用线索：

- Steven W. Smith《The Scientist and Engineer’s Guide to DSP》[Chapter3](https://www.dspguide.com/CH3.PDF)、[Quantization](https://www.dspguide.com/ch3/1.htm)：搜索结果显示采样和量化分开的讨论；待核书籍版本、具体页和假设。
- [SciPy1.15.3 stft](https://docs.scipy.org/doc/scipy-1.15.3/reference/generated/scipy.signal.stft.html)：实际打开并读到参数/返回值（网页28—106行），看到legacy标记、ShortTimeFFT替代、窗/边界/填充/缩放。尚未核Notes中的NOLA复原公式；不能凭参数里的COLA措辞自行裁定完整复原条件。
- [librosa0.11.0 mel_frequencies](https://librosa.org/doc/0.11.0/generated/librosa.mel_frequencies.html)、[mfcc](https://librosa.org/doc/0.11.0/generated/librosa.feature.mfcc.html)：尝试打开，但本轮工具输出截断在SciPy内容，未实际核读这两页。下一步须读固定版本原文。发现阶段的main页指向1.0.0rc0，不直接采用浮动主线。

下一步补原始理论/教材与官方项目固定版本，尤其采样等号边界、真实采样前抗混叠、STFT端点覆盖/NOLA、Mel的HTK/Slaney约定及MFCC的DCT/归一化。只用本仓库原创小算例；来源下载、上游安装、真人录音或识别成绩都未执行，不计完成数量。
