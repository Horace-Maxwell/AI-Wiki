<h2 id="intuition">One experiment, several useful measurements</h2>

A small service handles each request in one of three ways: a cache hit, an ordinary calculation, or a retry. In an invented model, these outcomes have probabilities 0.5, 0.4, and 0.1. Define $T$ as the processing time (0, 2, or 8 milliseconds) and $R$ as the retry indicator (0, 0, or 1 for the same outcomes).

Each request produces just one underlying outcome, yet we can ask different numerical questions about it: $T$ tracks duration, while $R$ tracks whether a retry happened. Once the outcome is known, both mappings are fixed. The randomness lives in which outcome occurs, not in the mapping rule changing.

| Outcome | Model probability | $T$, milliseconds | $R$ |
|---|---:|---:|---:|
| Cache hit | 0.5 | 0 | 0 |
| Ordinary calculation | 0.4 | 2 | 0 |
| Retry | 0.1 | 8 | 1 |
