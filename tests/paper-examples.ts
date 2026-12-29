/** Recalculate each additional illustration from its documented assumptions.
 * This file is separate from the scores the papers actually report. */
export const examples: Record<string, number[]> = {
  'scaling-laws-neural-language-models': [1, 2, 4, 10].map((c) => c ** 0.73),
  'auto-encoding-variational-bayes': [0, 0.5, 1, 2].map((mu) => mu ** 2 / 2),
  'wasserstein-gan': [0, 0.01, 0.1, 1].map((theta) => Math.abs(theta)),
  'adding-conditional-control-text-image': [0, 0.25, 0.5, 1].map((w) => 4 + 3 * w),
  'distinctive-image-features-scale-invariant': [4, 5, 8, 10].map((distance) => 4 / distance),
  'approximation-superpositions-sigmoidal-function': [1, 4, 8, 16].map(
    (k) => 1 / (1 + Math.exp(k / 4)),
  ),
  'lottery-ticket-hypothesis': Array.from({ length: 5 }, (_, r) => 10000 * (4 / 5) ** r),
  'overcoming-catastrophic-forgetting-neural-networks': [0, 1, 3, 9].map((f) => 2 + 6 / (1 + f)),
  'nearest-neighbor-pattern-classification': [0.5, 0.7, 0.8, 0.9, 1].map(
    (p) => 100 * (1 - p * p - (1 - p) ** 2),
  ),
  'maximum-likelihood-incomplete-data-em': (() => {
    let p = 0.5;
    const path = [p];
    for (let i = 0; i < 8; i++) {
      p = (68 + 159 * p) / (144 + 197 * p);
      path.push(p);
    }
    return [0, 1, 2, 3, 8].map((i) => path[i]);
  })(),
  'theory-learnable': [0.2, 0.1, 0.05, 0.02, 0.01].map((e) => Math.ceil(Math.log(10000) / e)),
  'decision-theoretic-generalization-line-learning': [1, 2, 5, 10].map(
    (t) => 100 * (2 * Math.sqrt(0.2 * 0.8)) ** t,
  ),
  'random-search-hyper-parameter-optimization': [1, 4, 8, 16, 32].map((n) => 100 * (1 - 0.9 ** n)),
  'unified-approach-interpreting-model-predictions': [(4 - 2 + 10 - 5) / 2, (5 - 2 + 10 - 4) / 2],
  'causal-diagrams-empirical-research': [0.8, 0.2, 0.5, 0.5].map((hard, i) => {
    const reminder = i === 0 || i === 3;
    return hard * (reminder ? 50 : 40) + (1 - hard) * (reminder ? 90 : 80);
  }),
  'learning-predict-methods-temporal-differences': [1, 2, 3, 4, 5].map((i) => i / 6),
  'simple-statistical-gradient-following-algorithms': [0.1, 0.25, 0.5, 0.75, 0.9].map(
    (p) => p * 3 * (1 - p) + (1 - p) * -p,
  ),
  'finite-time-analysis-multiarmed-bandit': [5, 10, 20, 40, 80].map((n) =>
    Math.sqrt(Math.log(10000) / n),
  ),
  'bandit-based-monte-carlo-planning': [80, 20].map(
    (n, i) => [0.6, 0.4][i] + Math.sqrt(Math.log(100) / n),
  ),
  'human-level-control-through-deep': [0, 1].map((continuing) => 1 + continuing * 0.9 * 4),
  'deep-reinforcement-learning-human-preferences': [-2, -1, 0, 1, 2].map(
    (d) => 100 / (1 + Math.exp(-d)),
  ),
  'soft-actor-critic': [0.25, 0.5, 1, 2, 4].map(
    (a) => (100 * Math.exp(2 / a)) / (Math.exp(2 / a) + Math.exp(1 / a)),
  ),
  'general-reinforcement-learning-algorithm-that': [6, 155, 1000 - 155 - 6],
  'probabilistic-relevance-framework': [1, 2, 3, 6, 12].map((f) => f / (1.5 + f)),
  'flocks-herds-schools': [20, 40, 80, 160].map((n) => n * n),
  'rapidly-exploring-random-trees': [1, 3, 9].map(
    (v, i, xs) => 10 * ((i === 2 ? 10 : (v + xs[i + 1]) / 2) - (i === 0 ? 0 : (v + xs[i - 1]) / 2)),
  ),
  'k-anonymity': [...'ABC'].map((k) => [...'AABBBBCCCCCC'].filter((t) => t === k).length),
  'robust-de-anonymization-large-datasets': [0.01, 0.05, 0.1, 0.5].map(
    (p) => (100 * (0.9 * p)) / (0.9 * p + 0.01 * (1 - p)),
  ),
  'fairness-through-awareness': [3, 5, 6, 7, 8].map((t) => Math.max(0, Math.abs(t - 6) - 1) / 10),
  'concrete-problems-ai-safety': [0, 0.5, 1, 1.5].map((c) => 10 - c * 3 - 8),
  'inherent-trade-offs-fair-determination': [0.1, 0.25, 0.5, 0.75, 0.9].map(
    (p) => 0.8 * p + 0.2 * (1 - p) - p,
  ),
  'model-cards-model-reporting': [2, 4, 5, 7, 8].map((j) => (100 * (18 - 2 * j)) / (38 - 3 * j)),
  'datasheets-datasets': [500, 800, 950, 1000].map((n) => (1000 - n) / 10),
  'hidden-technical-debt-machine-learning': [
    [1, 0, 0.5],
    [2, 0, 0.5],
    [2, 0, 1],
    [2, 0.3, 1],
  ].map(([mult, add, t]) => [0.1, 0.4, 0.6, 0.9].filter((s) => s * mult + add >= t).length),
  'computable-numbers-application-entscheidungsproblem': ['001', '111', '010'].map(
    (s) => [...s].filter((d, j) => d !== '101'[j]).length,
  ),
  'logical-calculus-ideas-immanent-nervous': [1, 2, 3, 4].map(
    (k) =>
      Array.from({ length: 8 }, (_, i) => i.toString(2).split('1').length - 1).filter((n) => n >= k)
        .length,
  ),
  'mathematical-theory-communication': [0, 0.1, 0.25, 0.5, 0.9, 1].map((p) =>
    [p, 1 - p].reduce((v, x) => (x ? v - x * Math.log2(x) : v), 0),
  ),
  'computing-machinery-intelligence': [10, 40, 100, 400, 1000].map(
    (n) => 100 * Math.sqrt((0.7 * 0.3) / n),
  ),
  'programming-computer-playing-chess': [2, 3, 4, 5, 6].map((k) => 30 ** k),
  perceptron: [4, 5, 6, 7, 8].map((k) => 2 ** k),
  'programs-common-sense': [0, 1, 3, 5, 7].map((round) => 1 + Math.min(5, round)),
  'recursive-functions-symbolic-expressions-their': [0, 1, 2, 5, 10].map(
    (n) => Array.from({ length: n }).length,
  ),
  'machine-oriented-logic-based-resolution': [2, 4, 8, 16, 32].map((n) => (n * (n - 1)) / 2),
  'eliza-computer-program-study-natural': [3, 5, 8, 13].map(
    (n) => Array.from({ length: n }, (_, i) => [i, n - i - 1]).length,
  ),
  'formal-basis-heuristic-determination-minimum': [0, 3, 5, 6, 8].map((h) => 4 + h),
  'framework-representing-knowledge': ['O', 'P', 'U'].map(
    (c) => [...'OOPPPU'].filter((x) => x === c).length,
  ),
  'computer-science-empirical-inquiry': [2, 3, 4, 5, 10].map(
    (b) => 1 + b + b * b + b ** 3 + b ** 4,
  ),
  'minds-brains-programs': [0, 2, 3, 6, 8].map((k) => 2 ** (8 - k)),
  'new-approach-linear-filtering-prediction': [0, 0.25, 0.5, 0.8, 1].map(
    (k) => 4 * (1 - k) ** 2 + k * k,
  ),
};
