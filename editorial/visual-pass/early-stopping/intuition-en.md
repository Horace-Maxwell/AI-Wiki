<h2 id="intuition">Stop at one point, return to another</h2>

Training loss can keep falling even after validation loss has passed its best point. An early-stopping rule waits a bit so it does not react to every bump. Because it waits, the weights at the end may already be worse than an earlier checkpoint. Stopping on its own and restoring the best model are two separate actions.

[Deep Learning, Section 7.8 and Algorithm 7.1](https://www.deeplearningbook.org/contents/regularization.html) checks validation scores, saves weights when they improve, and returns the saved model once patience runs out. The archived [Keras 2 EarlyStopping API](https://keras.io/2/api/callbacks/early_stopping/) splits these choices into separate settings for the metric, minimum gain, patience, warm-up, and weight restoration; its documented default for `restore_best_weights` is false.

Next we run a small training loop that stops and returns an earlier weight. That lets you see the checkpoint choice directly instead of guessing where to stop from a plot.
