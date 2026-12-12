<h2 id="intuition">预测曲线弯曲，模型仍可对参数线性</h2>

传感器的响应可能随着输入增大而弯曲。直线无法贴合这段弯曲，而加入 $x^2$ 作为特征后，二次曲线只需三个系数就能描述它，仍沿用同一套线性最小二乘求解，而无需更换优化器。

对于一个输入 $x$，至多 $d$ 次的多项式预测为：

$$\widehat y(x)=\beta_0+\beta_1x+\cdots+\beta_dx^d=\phi_d(x)^\top\beta,\qquad\phi_d(x)=(1,x,\ldots,x^d)^\top.$$

高次项起作用时，曲线对 $x$ 是非线性的，但对待估计系数 $\beta$ 仍然线性。次数 0 给出常数，次数 1 给出直线，次数 2 允许抛物线。最高次系数可能为零，所以选 d 表示“至多 d 次”，不保证恰好 d 次。scikit-learn 1.7 官方文档解释了这种基函数观点。[§1.1.18](https://scikit-learn.org/1.7/modules/linear_model.html#polynomial-regression-extending-linear-models-with-basis-functions)。

真正需要权衡的是数据支持多大程度的弯曲。在下例中，四次曲线恰好穿过全部五个带噪训练点，但二次曲线在新点上的预测更准。这个结论来自实际运算，不是说所有高次模型都会失败。
