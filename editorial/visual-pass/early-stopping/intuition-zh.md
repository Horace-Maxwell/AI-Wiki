<h2 id="intuition">停在这里，却要回到那里</h2>

验证误差过了最低点之后，训练误差还可能继续下降。早停规则会多等几轮，免得每次小波动都触发停止。但也正因为等了这几轮，停下来时的参数可能已经不如早先存好的检查点。“自动停下来”和“换回最好的模型”是两件事。

[《深度学习》第7.8节及算法7.1](https://www.deeplearningbook.org/contents/regularization.html)的做法是：看验证表现、有进步就存参数、耐心用完就退回存好的模型。归档的[Keras 2 EarlyStopping接口](https://keras.io/2/api/callbacks/early_stopping/)把监测量、改善门槛、耐心、预热和是否恢复拆成了分开的选项；文档里`restore_best_weights`默认是false。

下面跑一个会自己停下、也会退回早先参数的小训练循环，让你直接核对检查点决定，不用只看曲线猜该停在哪一轮。
