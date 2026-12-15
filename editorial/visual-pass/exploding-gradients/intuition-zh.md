<h2 id="intuition">还没溢出，导数就可能已经过大</h2>

设一个循环计算每一步都把状态乘上同一个权重。权重只要略大于1，最终状态就可能很大；改动这个共享权重，还会同时影响每一步。因此，参数导数的增长速度可能远超只看单层时的直觉。

梯度爆炸指梯度幅度的有害增长，常与深度或时间距离有关。无穷和NaN可能是数值后果，但很大的有限梯度已经足以破坏更新。单凭损失高，还不足以诊断这个机制。

[Pascanu、Mikolov和Bengio的2013年论文第2.1—2.3节](https://proceedings.mlr.press/v28/pascanu13.pdf#page=2)讨论导数乘积与目标函数的陡峭变化，[D2L第5.4.1.2节](https://d2l.ai/chapter_multilayer-perceptrons/numerical-stability-and-init.html)给出矩阵乘积示例。本篇用精确算术把持续增长、更新跨过头和暂时放大区分开。
