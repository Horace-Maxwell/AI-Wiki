/** The starting notes and questions of the retrieval explainer. */
export const startNotes = {
  en: `A model that overfits learns the noise in its training data. It scores well there and badly on anything new.

Attention lets every word look at the other words. It decides which of them matter for the meaning.

A convolution slides a small window over an image. It looks for the same pattern in every position.

Gradient descent lowers the loss step by step. The learning rate sets how big each step is.

In reinforcement learning an agent tries actions. It learns from the rewards that follow.

A tokenizer cuts text into small pieces. A language model reads those pieces, not letters.

Diffusion models start from pure noise. They remove it in small steps until a picture appears.

Since release 4.2 a full queue returns code 429. Older releases returned code 507.`,
  zh: `过拟合的模型把训练数据里的噪声也学了进去。它在训练数据上得分很高，遇到新数据就很差。

注意力让每个词都能看到其他词。它决定哪些词对意思更重要。

卷积让一个小窗口在图像上滑动。它在每个位置寻找同一种图案。

梯度下降一步步降低损失。学习率决定每一步走多大。

在强化学习里，智能体不断尝试动作。它从随后得到的奖励中学习。

分词器把文字切成小块。语言模型读的是这些小块，不是单个字母。

扩散模型从纯噪声开始。它一小步一小步去掉噪声，直到出现一张图。

从 4.2 版开始，队列满了会返回代码 429。更早的版本返回 507。`,
};
export const startQuestions = {
  en: [
    'Which policy earns the most points in a game?',
    'What does code 507 mean?',
    'How is a sentence split into words?',
    'Why does my network fail on the test set?',
  ],
  zh: [
    '玩游戏时怎样的策略得分最多？',
    '代码 507 是什么意思？',
    '相机怎样认出照片里的人脸？',
    '为什么我的网络在测试集上表现不好？',
  ],
};
