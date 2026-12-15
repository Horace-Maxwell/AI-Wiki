# Interactive explainers and courses

Direction set by the project owner on 2026-12-14: visual work should be interactive, at the level of Transformer Explainer, and the site should also collect the best university courses.

## What every explainer must do

1. Compute live in the browser. No prerecorded values.
2. Let the reader change the input itself, not only a slider.
3. Show the whole data flow at once; clicking a part opens its arithmetic with the real numbers.
4. Link every part to the article that explains it, and link back from that article.
5. Work in English and Chinese, by keyboard, on a phone, and with reduced motion.
6. Have a unit test that checks the browser engine against an independent reference.

Layout, wording and artwork are our own.

## Coverage

One explainer serves a family of topics and opens at the stage a given article needs. The stepped figures already published stay as the short in-article view.

Published: 1 (`/explainers/transformer`), 2 (`/explainers/backpropagation`; optimizers other than plain gradient descent and regularization are not covered yet), 3 (`/explainers/convolution`), 4 (`/explainers/memory`; bidirectional networks are not covered yet).

| Order | Explainer | Families served |
| --- | --- | --- |
| 1 | Transformer (a small model trained for this site) | tokens, embeddings, attention, masking, MLP, residuals, normalization, sampling |
| 2 | Neural network training | neurons, activations, losses, backpropagation, optimizers, initialization, regularization |
| 3 | Convolution | kernels, stride, padding, dilation, pooling, receptive fields |
| 4 | Recurrent networks | RNN, BPTT, LSTM, GRU, bidirectional |
| 5 | Classical learning | regression, trees, SVM, clustering, PCA, evaluation |
| 6 | Search and games | graph search, A*, minimax, MCTS |
| 7 | Reinforcement learning | MDPs, value iteration, Q-learning, policy gradients |
| 8 | Diffusion and generative models | noise schedules, denoising, VAE, GAN |
| 9 | Retrieval and agents | embeddings search, RAG, tool loops |
| 10 | Probability and Bayesian networks | Bayes, inference, sampling, HMM |

## Courses

`/courses` lists courses by subject and level, linking to official pages only. Every entry is checked against its official page: title, institution, instructors, term, what is openly available. We link and describe; we do not copy course material.
