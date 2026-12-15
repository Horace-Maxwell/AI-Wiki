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

All ten are published, under `/explainers/`: 1 `transformer`, 2 `backpropagation` and `optimizers` (optimizers and regularization), 3 `convolution`, 4 `memory` (including bidirectional reading), 5 `classic`, 6 `search`, 7 `rewards`, 8 `generate`, 9 `retrieval`, 10 `chance`. They have had AI checks only; no beginner has tried them yet. Weights are made by the scripts in `scripts/interactive/`.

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
