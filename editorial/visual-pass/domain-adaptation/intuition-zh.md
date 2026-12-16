<h2 id="intuition">部署总体改变，受限模型的最佳选择也会变</h2>

训练时某类输入很常见，部署时却可能变得罕见。模型在源数据上的分数只反映旧比例下的表现，不能自动代表新总体。领域自适应就是在不同源域与目标域之间处理相关预测任务，并使用协议允许的目标信息。

无监督领域自适应有目标输入，没有目标训练标签；监督或半监督变体则包含部分目标标签。[Pan 与 Yang 综述第2、4节](https://home.cse.ust.hk/~qyang/Docs/2009/tkde_transfer_learning.pdf#page=3)区分迁移场景和域差别。术语用法不尽相同，应明确哪些源/目标数据可用。先读[重要性采样](/zh/wiki/importance-sampling/)与[泛化](/zh/wiki/generalization/)。
