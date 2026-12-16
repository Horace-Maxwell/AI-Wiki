<h2 id="intuition">Two small bends can represent XOR</h2>

A linear score cannot strictly separate the raw XOR inputs: $(0,0)$ and $(1,1)$ belong to one class, while $(0,1)$ and $(1,0)$ belong to the other. Stacking another affine layer alone does not help. For column vectors, two affine layers collapse into one:

$$W_2(W_1x+b_1)+b_2=(W_2W_1)x+(W_2b_1+b_2).$$

The result is still affine, and a narrow hidden layer can even limit the rank of the combined matrix. More parameters do not automatically expand the function class.

Now add $\operatorname{ReLU}(z)=\max(0,z)$. Build two hidden units, $h_1=\operatorname{ReLU}(x_1+x_2)$ and $h_2=\operatorname{ReLU}(x_1+x_2-1)$, and output $h_1-2h_2$. On the four Boolean inputs, this produces $0,1,1,0$ — exactly XOR. Those two bends do what another affine layer cannot. These are hand-chosen weights, not evidence that a particular training run will find them. [D2L, Section 5.1.1.3](https://d2l.ai/chapter_multilayer-perceptrons/mlp.html#from-linear-to-nonlinear) derives the affine collapse and the role of a nonlinear hidden transformation.

An activation function applies to the **preactivation** $z=Wx+b$ and outputs $h=f(z)$, while the weighted sum and bias belong to the affine step before it. It need not merely switch a neuron on or off: it can return graded, negative, or unbounded values.
