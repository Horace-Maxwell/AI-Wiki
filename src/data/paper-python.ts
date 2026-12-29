/** Arithmetic counterparts of the numerical teaching models. No input from the URL
 * enters the source. A finite slot selects one number from the reviewed example. */
export type Recipe = {
  names: readonly [string, string, string, string];
  expressions: readonly [string, string, string];
};
export const recipes: Record<string, Recipe> = {
  'computable-numbers-application-entscheidungsproblem': {
    names: ['code', 'high_bit', 'low_pair', 'prefix'],
    expressions: ['1 - floor(code / 4)', '3 - code % 4', '4 * high_bit + low_pair'],
  },
  'logical-calculus-ideas-immanent-nervous': {
    names: ['code', 'excited', 'blocked', 'fires'],
    expressions: ['code % 4', 'floor(code / 4)', '(1 if excited >= 2 else 0) * (1 - blocked)'],
  },
  'mathematical-theory-communication': {
    names: ['p_heads', 'heads_bits', 'tails_bits', 'entropy'],
    expressions: [
      '-p_heads * log2(p_heads)',
      '-(1 - p_heads) * log2(1 - p_heads)',
      'heads_bits + tails_bits',
    ],
  },
  'computing-machinery-intelligence': {
    names: ['trials', 'variance', 'mean_variance', 'sd_points'],
    expressions: ['0.7 * 0.3', 'variance / trials', '100 * sqrt(mean_variance)'],
  },
  'programming-computer-playing-chess': {
    names: ['branches', 'depth_3', 'depth_6', 'seconds'],
    expressions: ['branches ** 3', 'depth_3 * depth_3', 'depth_6 / 1000000'],
  },
  perceptron: {
    names: ['classes', 'lower_bound', 'bits', 'codewords'],
    expressions: ['log2(classes)', 'ceil(lower_bound)', '2 ** bits'],
  },
  'programs-common-sense': {
    names: ['irrelevant', 'scan_size', 'inspections', 'extra'],
    expressions: ['5 + irrelevant', '5 * scan_size', 'inspections - 5'],
  },
  'recursive-functions-symbolic-expressions-their': {
    names: ['length', 'last_length', 'mean_copies', 'total_copies'],
    expressions: ['length - 1', 'last_length / 2', 'mean_copies * length'],
  },
  'machine-oriented-logic-based-resolution': {
    names: ['clauses', 'other', 'ordered', 'pairs'],
    expressions: ['clauses - 1', 'clauses * other', 'ordered / 2'],
  },
  'eliza-computer-program-study-natural': {
    names: ['words', 'available', 'product', 'layouts'],
    expressions: ['words - 1', 'words * available', 'product / 2'],
  },
  'formal-basis-heuristic-determination-minimum': {
    names: ['h_a', 'priority_a', 'expand_a', 'cost'],
    expressions: ['4 + h_a', '1 if priority_a < 10 else 0', '10 - 3 * expand_a'],
  },
  strips: {
    names: ['speedup', 'other_seconds', 'proof_seconds', 'total_seconds'],
    expressions: ['123 - 104.9', '104.9 / speedup', 'other_seconds + proof_seconds'],
  },
  'framework-representing-knowledge': {
    names: ['inspections', 'guesses', 'empty', 'verified_pct'],
    expressions: [
      'max(0, 3 - inspections)',
      'max(0, 1 - floor(inspections / 4))',
      '100 * (6 - guesses - empty) / 6',
    ],
  },
  'computer-science-empirical-inquiry': {
    names: ['choices', 'depth_2', 'depth_4', 'leaf_ratio'],
    expressions: ['choices ** 2', 'depth_2 ** 2', '10000 / depth_4'],
  },
  'minds-brains-programs': {
    names: ['checked', 'unknown', 'compatible', 'alternatives'],
    expressions: ['8 - checked', '2 ** unknown', 'compatible - 1'],
  },
  'new-approach-linear-filtering-prediction': {
    names: ['obs_variance', 'gain', 'correction', 'position'],
    expressions: ['4 / (4 + obs_variance)', '4 * gain', '10 + correction'],
  },
  'intelligence-without-representation': {
    names: ['duration', 'end_tick', 'after', 'base_count'],
    expressions: ['3 + duration', 'max(0, 10 - end_tick)', '3 + after'],
  },
  'deep-blue': {
    names: ['tactical_time', 'tactical', 'quiet', 'mean_rate'],
    expressions: ['100 * tactical_time', '200 * (120 - tactical_time)', '(tactical + quiet) / 120'],
  },
  'lines-planes-closest-fit-systems': {
    names: ['slope', 'norm_sq', 'norm', 'distance'],
    expressions: ['1 + slope ** 2', 'sqrt(norm_sq)', '3 / norm'],
  },
  'nearest-neighbor-pattern-classification': {
    names: ['eta', 'bayes', 'neighbor', 'excess'],
    expressions: ['min(eta, 1 - eta)', '2 * bayes * (1 - bayes)', 'neighbor - bayes'],
  },
  'maximum-likelihood-incomplete-data-em': {
    names: ['theta', 'share', 'expected', 'updated'],
    expressions: ['theta / (2 + theta)', '125 * share', '(expected + 34) / (expected + 72)'],
  },
  'bootstrap-methods': {
    names: ['n', 'miss', 'absent', 'distinct'],
    expressions: ['1 - 1 / n', 'miss ** n', 'n * (1 - absent)'],
  },
  'theory-learnable': {
    names: ['candidates', 'log_term', 'bound', 'sufficient'],
    expressions: ['log(candidates / 0.01)', 'log_term / 0.05', 'ceil(bound)'],
  },
  'induction-decision-trees': {
    names: ['count', 'p_left', 'entropy', 'gain'],
    expressions: [
      'count / 10',
      '0 if p_left * (1 - p_left) <= 0 else -p_left * log2(p_left) - (1 - p_left) * log2(1 - p_left)',
      '1 - entropy',
    ],
  },
  'support-vector-networks': {
    names: ['score', 'margin', 'hinge', 'cost'],
    expressions: ['-score', 'max(0, 1 - margin)', '2 * hinge'],
  },
  'bagging-predictors': {
    names: ['rho', 'covariances', 'sum_variance', 'mean_variance'],
    expressions: ['25 * 24 * rho', '25 + covariances', 'sum_variance / 625'],
  },
  'decision-theoretic-generalization-line-learning': {
    names: ['error', 'vote_weight', 'weighted_errors', 'normalizer'],
    expressions: [
      '0.5 * log((1 - error) / error)',
      'error * exp(vote_weight)',
      'weighted_errors + (1 - error) * exp(-vote_weight)',
    ],
  },
  'regression-shrinkage-selection-lasso': {
    names: ['estimate', 'magnitude', 'shrunk', 'coefficient'],
    expressions: ['abs(estimate)', 'max(0, magnitude - 1)', '-shrunk if estimate < 0 else shrunk'],
  },
  'density-based-algorithm-discovering-clusters': {
    names: ['radius', 'near', 'neighbors', 'margin'],
    expressions: [
      '3 if radius >= 1 else 1',
      'near + (1 if radius >= 2 else 0) + (1 if radius >= 6 else 0)',
      'neighbors - 3',
    ],
  },
  'random-forests': {
    names: ['candidates', 'miss', 'miss_three', 'offered'],
    expressions: ['1 - candidates / 20', 'miss ** 3', '1 - miss_three'],
  },
  'greedy-function-approximation': {
    names: ['residual', 'average', 'step', 'prediction'],
    expressions: ['(6 + residual) / 3', '0.25 * average', '6 + step'],
  },
  'latent-dirichlet-allocation': {
    names: ['sports_prior', 'sports_mass', 'finance_mass', 'posterior'],
    expressions: [
      '0.02 * sports_prior',
      '0.12 * (1 - sports_prior)',
      'finance_mass / (sports_mass + finance_mass)',
    ],
  },
  'visualizing-data-using-t-sne': {
    names: ['position', 'affinity_0', 'affinity_1', 'probability'],
    expressions: [
      '1 / (1 + position ** 2)',
      '1 / (1 + (position - 1) ** 2)',
      'affinity_0 / (2 * (0.5 + affinity_0 + affinity_1))',
    ],
  },
  'random-search-hyper-parameter-optimization': {
    names: ['hit', 'log_miss', 'budget', 'trials'],
    expressions: ['log(1 - hit)', 'log(0.05) / log_miss', 'ceil(budget)'],
  },
  xgboost: {
    names: ['penalty', 'curvature', 'benefit', 'gain'],
    expressions: ['3 + penalty', '16 / curvature', 'benefit - 1'],
  },
  'why-should-i-trust-you': {
    names: ['weight', 'weighted_sum', 'intercept', 'coefficient'],
    expressions: ['0.3 * weight + 0.95', 'weighted_sum / (weight + 1)', '0.8 - intercept'],
  },
  'unified-approach-interpreting-model-predictions': {
    names: ['together', 'first', 'second', 'credit'],
    expressions: ['5 - 2', 'together - 4', '(first + second) / 2'],
  },
  'calibration-modern-neural-networks': {
    names: ['share', 'gap_a', 'gap_b', 'ece_pct'],
    expressions: ['15 * share', '5 * (1 - share)', 'gap_a + gap_b'],
  },
  'causal-diagrams-empirical-research': {
    names: ['hard_share', 'easy_term', 'reminded', 'gap'],
    expressions: ['90 * (1 - hard_share)', 'easy_term + 50 * hard_share', 'reminded - 72'],
  },
  'neural-networks-physical-systems-emergent': {
    names: ['threshold', 'net', 'state', 'energy_change'],
    expressions: ['1.5 - threshold', '1 if net > 0 else 0', '-net * state'],
  },
  'approximation-superpositions-sigmoidal-function': {
    names: ['x', 'scaled', 'sigmoid', 'error'],
    expressions: ['16 * (x - 0.5)', '1 / (1 + exp(-scaled))', '1 - sigmoid'],
  },
  'long-short-term-memory': {
    names: ['multiplier', 'after_10', 'after_50', 'after_100'],
    expressions: ['multiplier ** 10', 'after_10 ** 5', 'after_50 ** 2'],
  },
  'gradient-based-learning-applied-document': {
    names: ['side', 'output_side', 'activations', 'uses'],
    expressions: ['side - 5 + 1', '6 * output_side ** 2', '26 * activations'],
  },
  'reducing-dimensionality-data-neural-networks': {
    names: ['z', 'height', 'residual', 'loss'],
    expressions: ['z ** 2', 'height - 0', 'residual ** 2'],
  },
  'understanding-difficulty-training-deep-feedforward': {
    names: ['fan_out', 'fan_sum', 'variance', 'gain'],
    expressions: ['100 + fan_out', '2 / fan_sum', '100 * variance'],
  },
  'imagenet-classification-deep-convolutional-neural': {
    names: ['higher', 'rank', 'spare', 'error'],
    expressions: ['higher + 1', '5 - rank', '1 if spare < 0 else 0'],
  },
  'difficulty-training-recurrent-neural-networks': {
    names: ['multiplier', 'norm', 'scale', 'clipped_norm'],
    expressions: ['5 * multiplier', '2 / max(2, norm)', 'norm * scale'],
  },
  dropout: {
    names: ['keep', 'mean', 'second_moment', 'variance'],
    expressions: ['8 * keep', '64 * keep', 'second_moment - mean ** 2'],
  },
  'batch-normalization': {
    names: ['third', 'mean', 'variance', 'normalized'],
    expressions: [
      '(3 + third) / 3',
      '(5 + third ** 2) / 3 - mean ** 2',
      '(2 - mean) / sqrt(variance + 0.01)',
    ],
  },
  'delving-deep-rectifiers': {
    names: ['slope', 'fraction', 'variance', 'sd'],
    expressions: ['(1 + slope ** 2) / 2', '1 / (128 * fraction)', 'sqrt(variance)'],
  },
  'layer-normalization': {
    names: ['third', 'mean', 'variance', 'normalized'],
    expressions: [
      '(4 + third) / 3',
      '(10 + third ** 2) / 3 - mean ** 2',
      '(1 - mean) / sqrt(variance + 0.01)',
    ],
  },
  'distilling-knowledge-neural-network': {
    names: ['temperature', 'gap', 'total', 'second_prob'],
    expressions: ['2 / temperature', 'exp(gap) + 1 + exp(-gap)', '1 / total'],
  },
  'lottery-ticket-hypothesis': {
    names: ['rounds', 'keep', 'pruned', 'sparsity_pct'],
    expressions: ['0.8 ** rounds', '1 - keep', '100 * pruned'],
  },
  'reconciling-modern-machine-learning-practice': {
    names: ['singular_value', 'coefficient', 'norm_sq', 'norm'],
    expressions: ['1 / singular_value', '1 + coefficient ** 2', 'sqrt(norm_sq)'],
  },
  'model-agnostic-meta-learning-fast': {
    names: ['inner_rate', 'adapted', 'query_gradient', 'meta_gradient'],
    expressions: ['4 * inner_rate', 'adapted - 5', 'query_gradient * (1 - inner_rate)'],
  },
  'overcoming-catastrophic-forgetting-neural-networks': {
    names: ['importance', 'target', 'curvature', 'updated'],
    expressions: ['8 + 2 * importance', '1 + importance', 'target / curvature'],
  },
  'neural-ordinary-differential-equations': {
    names: ['steps', 'dt', 'endpoint', 'error'],
    expressions: ['1 / steps', '(1 - dt) ** steps', 'abs(endpoint - exp(-1))'],
  },
  'distinctive-image-features-scale-invariant': {
    names: ['runner_up', 'ratio_sq', 'ratio', 'margin'],
    expressions: ['16 / runner_up ** 2', 'sqrt(ratio_sq)', '0.8 - ratio'],
  },
  imagenet: {
    names: ['size', 'correct', 'total_correct', 'pooled'],
    expressions: ['0.9 * size', 'correct + 5', '100 * total_correct / (size + 10)'],
  },
  'very-deep-convolutional-networks-large': {
    names: ['channels', 'pairs', 'stacked', 'saved'],
    expressions: ['channels ** 2', '27 * pairs', '49 * pairs - stacked'],
  },
  'going-deeper-convolutions': {
    names: ['reduced', 'projection', 'branch', 'saved'],
    expressions: ['192 * reduced', 'projection + 25 * reduced * 32', '153600 - branch'],
  },
  'rich-feature-hierarchies-accurate-object': {
    names: ['shift', 'overlap', 'intersection', 'iou'],
    expressions: ['max(0, 10 - shift)', '10 * overlap', 'intersection / (200 - intersection)'],
  },
  'fully-convolutional-networks-semantic-segmentation': {
    names: ['missed', 'boat_iou', 'water_iou', 'mean_iou'],
    expressions: ['(10 - missed) / 10', '90 / (90 + missed)', '(boat_iou + water_iou) / 2'],
  },
  'u-net': {
    names: ['distance', 'total', 'bonus', 'weight'],
    expressions: ['1 + distance', '10 * exp(-total ** 2 / 50)', '1 + bonus'],
  },
  'faster-r-cnn': {
    names: ['offset', 'shift', 'center', 'left_edge'],
    expressions: ['40 * offset', '60 + shift', 'center - 40 * 2 / 2'],
  },
  'you-only-look-once': {
    names: ['boxes', 'box_fields', 'fields', 'entries'],
    expressions: ['5 * boxes', 'box_fields + 20', '49 * fields'],
  },
  'explaining-harnessing-adversarial-examples': {
    names: ['share', 'first', 'second', 'error_pct'],
    expressions: ['1 - share', '20 * share', 'first + second'],
  },
  'grad-cam': {
    names: ['activation', 'contribution', 'total', 'heat'],
    expressions: ['-0.5 * activation', '3 + contribution', 'max(0, total)'],
  },
  pointnet: {
    names: ['feature', 'max_x', 'max_y', 'readout'],
    expressions: ['max(2, 0, feature)', 'max(1, 4, 3)', 'max_x + max_y'],
  },
  'end-end-object-detection-transformers': {
    names: ['cost', 'diagonal', 'crossed', 'best'],
    expressions: ['1 + cost', '2 + 2', 'min(diagonal, crossed)'],
  },
  'simple-framework-contrastive-learning-visual': {
    names: ['similarity', 'weight', 'probability', 'loss'],
    expressions: ['exp(similarity / 0.2)', 'weight / (weight + 2)', '-log(probability)'],
  },
  'emerging-properties-self-supervised-vision': {
    names: ['momentum', 'old_term', 'new_term', 'teacher'],
    expressions: ['2 * momentum', '6 * (1 - momentum)', 'old_term + new_term'],
  },
  'masked-autoencoders-are-scalable-vision': {
    names: ['hidden', 'visible', 'scores', 'cost_pct'],
    expressions: ['196 - hidden', 'visible ** 2', '100 * scores / 196 ** 2'],
  },
  'nerf-representing-scenes-neural-radiance': {
    names: ['depth', 'transmittance', 'front', 'pixel'],
    expressions: ['exp(-depth)', '0.2 * (1 - transmittance)', 'front + 0.8 * transmittance'],
  },
  '3d-gaussian-splatting-real-time': {
    names: ['opacity', 'remaining', 'rear', 'combined'],
    expressions: ['1 - opacity', '0.5 * remaining', 'opacity + rear'],
  },
  'segment-anything': {
    names: ['prediction', 'margin', 'chosen_iou', 'gap'],
    expressions: ['prediction - 0.6', '0.4 if margin >= 0 else 0.9', '0.9 - chosen_iou'],
  },
  'mathematics-statistical-machine-translation': {
    names: ['likelihood', 'joint', 'mass', 'posterior'],
    expressions: ['likelihood / 3', 'joint + 0.3 / 3', 'joint / mass'],
  },
  'bleu-method-automatic-evaluation-machine': {
    names: ['length', 'log_penalty', 'multiplier', 'bleu'],
    expressions: ['min(0, 1 - 10 / length)', 'exp(log_penalty)', '0.5 * multiplier'],
  },
  'neural-probabilistic-language-model': {
    names: ['p_second', 'surprise', 'mean_loss', 'perplexity'],
    expressions: ['-log(p_second)', '(surprise - log(0.5)) / 2', 'exp(mean_loss)'],
  },
  'efficient-estimation-word-representations-vector': {
    names: ['neighbor', 'context', 'score_gap', 'probability'],
    expressions: ['(2 + neighbor) / 2', '2 * context', '1 / (1 + exp(-score_gap))'],
  },
  'distributed-representations-words-phrases-their': {
    names: ['score', 'odds', 'sigmoid', 'gradient'],
    expressions: ['exp(score)', 'odds / (1 + odds)', '-sigmoid'],
  },
  glove: {
    names: ['count', 'weight', 'residual', 'loss'],
    expressions: ['min(1, (count / 100) ** 0.75)', '3 - log(count)', 'weight * residual ** 2'],
  },
  'enriching-word-vectors-subword-information': {
    names: ['length', 'marked', 'short_spans', 'all_spans'],
    expressions: [
      'length + 2',
      'max(0, marked - 2) + max(0, marked - 3)',
      'short_spans + max(0, marked - 4) + max(0, marked - 5)',
    ],
  },
  'sequence-sequence-learning-neural-networks': {
    names: ['position', 'reversed_slot', 'target', 'gap'],
    expressions: ['9 - position', '8 + position', 'target - reversed_slot'],
  },
  'neural-machine-translation-jointly-learning': {
    names: ['score', 'weight', 'share', 'context'],
    expressions: ['exp(score)', 'weight / (1 + weight)', '2 + 6 * share'],
  },
  'neural-machine-translation-rare-words': {
    names: ['copies', 'pairs', 'before', 'after'],
    expressions: ['4 + copies', '4 * pairs', 'before - pairs'],
  },
  'deep-contextualized-word-representations': {
    names: ['upper', 'lower', 'mixture', 'scaled'],
    expressions: ['1 - upper', '3 * upper - lower', '0.5 * mixture'],
  },
  'improving-language-understanding-generative-pre': {
    names: ['weight', 'auxiliary', 'objective', 'loss'],
    expressions: ['-2 * weight', '-0.4 + auxiliary', '-objective'],
  },
  'language-models-are-unsupervised-multitask': {
    names: ['removed', 'kept', 'probability', 'gain'],
    expressions: ['1 - removed', '0.3 / kept', 'probability - 0.3'],
  },
  'exploring-limits-transfer-learning-unified': {
    names: ['gaps', 'inputs', 'targets', 'total'],
    expressions: ['40 - 6 + gaps', '6 + gaps + 1', 'inputs + targets'],
  },
  squad: {
    names: ['extra', 'predicted', 'precision', 'f1'],
    expressions: ['2 + extra', '2 / predicted', '2 * precision / (1 + precision)'],
  },
  'outrageously-large-neural-networks': {
    names: ['score_gap', 'odds', 'share_a', 'mixture'],
    expressions: ['exp(score_gap)', 'odds / (1 + odds)', '2 + 4 * share_a'],
  },
  'zero-memory-optimizations-toward-training': {
    names: ['workers', 'optimizer_gb', 'gradients_gb', 'all_gb'],
    expressions: ['7.5 * (4 + 12 / workers)', '7.5 * (2 + 14 / workers)', '120 / workers'],
  },
  'scaling-laws-neural-language-models': {
    names: ['compute', 'parameters', 'tokens', 'reconstructed'],
    expressions: ['compute ** 0.73', 'compute ** 0.27', 'parameters * tokens'],
  },
  'language-models-are-few-shot': {
    names: ['first_a', 'joint_a', 'joint_b', 'margin'],
    expressions: ['first_a * 0.4', '0.3 * 0.8', 'joint_a - joint_b'],
  },
  'dense-passage-retrieval-open-domain': {
    names: ['gap', 'rival_mass', 'probability', 'loss'],
    expressions: ['exp(-gap)', '1 / (1 + rival_mass)', '-log(probability)'],
  },
  'measuring-massive-multitask-language-understanding': {
    names: ['subject_a', 'correct_b', 'correct', 'pooled'],
    expressions: ['(100 - subject_a) / 2', 'subject_a + correct_b', 'correct / 100'],
  },
  'switch-transformers': {
    names: ['requests_a', 'handled_a', 'handled_b', 'skipped'],
    expressions: ['min(8, requests_a)', 'min(8, 16 - requests_a)', '16 - handled_a - handled_b'],
  },
  'finetuned-language-models-are-zero': {
    names: ['score_a', 'mean', 'selected', 'gap'],
    expressions: ['(score_a + 78) / 2', '78', 'selected - mean'],
  },
  truthfulqa: {
    names: ['abstentions', 'useful', 'joint', 'gap'],
    expressions: ['9 - abstentions', 'useful / 10', '0.9 - joint'],
  },
  'chain-thought-prompting-elicits-reasoning': {
    names: ['crates', 'delivered', 'kept', 'mass_kg'],
    expressions: ['8 * crates', 'delivered - 5', '2 * kept'],
  },
  'training-language-models-follow-instructions': {
    names: ['beta', 'log_ratio', 'cost', 'reward'],
    expressions: ['log(4)', 'beta * log_ratio', '1 - cost'],
  },
  'self-consistency-improves-chain-thought': {
    names: ['accuracy', 'two_right', 'three_right', 'majority'],
    expressions: [
      '3 * accuracy * accuracy * (1 - accuracy)',
      'accuracy ** 3',
      'two_right + three_right',
    ],
  },
  'constitutional-ai': {
    names: ['target', 'gradient', 'clipped', 'new_gradient'],
    expressions: ['0.7 - target', 'min(0.6, max(0.4, target))', '0.7 - clipped'],
  },
  react: {
    names: ['matches', 'partial', 'complete', 'gap'],
    expressions: ['matches / 4', 'floor(partial)', 'partial - complete'],
  },
  toolformer: {
    names: ['loss', 'control', 'gain', 'margin'],
    expressions: ['min(6, 4)', 'control - loss', 'gain - 1.5'],
  },
  'lost-middle': {
    names: ['position', 'distance', 'penalty', 'accuracy'],
    expressions: ['min(position - 1, 9 - position)', '5 * distance', '90 - penalty'],
  },
  qlora: {
    names: ['block', 'bits_before', 'bits_after', 'saved'],
    expressions: ['32 / block', '8 / block + 32 / (256 * block)', 'bits_before - bits_after'],
  },
  'tree-thoughts': {
    names: ['width', 'first', 'later', 'proposals'],
    expressions: ['6', '6 * width', 'first + 2 * later'],
  },
  'let-s-verify-step-step': {
    names: ['middle', 'score_a', 'score_b', 'margin'],
    expressions: ['0.9 * middle * 0.9', '0.8 ** 3', 'score_a - score_b'],
  },
  mamba: {
    names: ['dt', 'retain', 'old_part', 'state'],
    expressions: ['exp(-dt)', '8 * retain', 'old_part + 2 * (1 - retain)'],
  },
  'swe-bench': {
    names: ['applied', 'invalid', 'failed', 'resolved'],
    expressions: ['100 - applied', '4 * applied / 5', '100 - invalid - failed'],
  },
  'generative-agents': {
    names: ['relevance', 'promise', 'breakfast', 'lead'],
    expressions: [
      '0.2 + 0.9 + relevance',
      '1 + 0.1 + 0.2',
      'promise - breakfast if abs(promise - breakfast) > 1e-08 else 0',
    ],
  },
  'auto-encoding-variational-bayes': {
    names: ['sigma', 'sample', 'variance', 'kl'],
    expressions: ['1 - 2 * sigma', 'sigma * sigma', '(variance - log(variance)) / 2'],
  },
  'generative-adversarial-nets': {
    names: ['generated', 'mixture', 'real_joint', 'posterior'],
    expressions: ['(0.6 + generated) / 2', '0.6 / 2', 'real_joint / mixture'],
  },
  'deep-unsupervised-learning-using-nonequilibrium': {
    names: ['steps', 'signal_power', 'coefficient', 'noise_variance'],
    expressions: ['0.8 ** steps', 'sqrt(signal_power)', '1 - signal_power'],
  },
  'pixel-recurrent-neural-networks': {
    names: ['blue_bits', 'blue_prob', 'rgb_prob', 'bits_per_dim'],
    expressions: ['2 ** (-blue_bits)', 'blue_prob / 8', '-log2(rgb_prob) / 3'],
  },
  'wasserstein-gan': {
    names: ['shift', 'direct', 'reflected', 'extra'],
    expressions: ['abs(shift)', 'sqrt(shift * shift + 0.36)', 'reflected - direct'],
  },
  'neural-discrete-representation-learning': {
    names: ['encoded', 'left_sq', 'right_sq', 'commitment'],
    expressions: ['encoded * encoded', '(encoded - 2) ** 2', '0.25 * min(left_sq, right_sq)'],
  },
  'style-based-generator-architecture-generative': {
    names: ['scale', 'first', 'second', 'contrast'],
    expressions: ['5 - scale', '5 + scale', 'abs(second - first)'],
  },
  'denoising-diffusion-implicit-models': {
    names: ['noise', 'clean', 'signal', 'earlier'],
    expressions: ['(1 - sqrt(0.75) * noise) / 0.5', '0.9 * clean', 'signal + sqrt(0.19) * noise'],
  },
  'score-based-generative-modeling-through': {
    names: ['position', 'score', 'drift', 'mean'],
    expressions: ['-position / 4', '-4 * score', 'position - 0.1 * drift'],
  },
  'high-resolution-image-synthesis-latent': {
    names: ['factor', 'side', 'sites', 'scores'],
    expressions: ['256 / factor', 'side ** 2', 'sites * 77'],
  },
  'classifier-free-diffusion-guidance': {
    names: ['extra', 'scale', 'gap', 'guided'],
    expressions: ['1 + extra', 'scale * (0.6 - 0.2)', '0.2 + gap'],
  },
  'scalable-diffusion-models-transformers': {
    names: ['patch', 'across', 'tokens', 'pairs'],
    expressions: ['32 / patch', 'across ** 2', 'tokens ** 2'],
  },
  'flow-matching-generative-modeling': {
    names: ['time', 'scale', 'noise', 'position'],
    expressions: ['1 - 0.9 * time', '-2 * scale', 'noise + 3 * time'],
  },
  'adding-conditional-control-text-image': {
    names: ['upstream', 'gradient', 'weight', 'output'],
    expressions: ['3 * upstream', '-0.1 * gradient', '4 + 3 * weight'],
  },
  'learning-predict-methods-temporal-differences': {
    names: ['target', 'error', 'change', 'forecast'],
    expressions: ['target - 0.4', '0.1 * error', '0.4 + change'],
  },
  'simple-statistical-gradient-following-algorithms': {
    names: ['baseline', 'offset', 'gradient', 'update'],
    expressions: ['3 - baseline', '0.75 * offset', '0.1 * gradient'],
  },
  'finite-time-analysis-multiarmed-bandit': {
    names: ['pulls', 'bonus_sq', 'bonus', 'index'],
    expressions: ['2 * log(100) / pulls', 'sqrt(bonus_sq)', '0.5 + bonus'],
  },
  'bandit-based-monte-carlo-planning': {
    names: ['exploration', 'frequent', 'rare', 'margin'],
    expressions: [
      '0.6 + exploration * sqrt(log(100) / 80)',
      '0.4 + exploration * sqrt(log(100) / 20)',
      'rare - frequent',
    ],
  },
  'reduction-imitation-learning-structured-prediction': {
    names: ['edge_share', 'center', 'edge', 'error_pct'],
    expressions: ['5 * (1 - edge_share)', '50 * edge_share', 'center + edge'],
  },
  'human-level-control-through-deep': {
    names: ['second', 'greedy', 'target', 'td_error'],
    expressions: ['max(2, second)', '1 + 0.9 * greedy', 'target - 3'],
  },
  'continuous-control-deep-reinforcement-learning': {
    names: ['theta', 'action', 'slope', 'gradient'],
    expressions: ['2 * theta', '-2 * (action - 3)', '2 * slope'],
  },
  'mastering-game-go-deep-neural': {
    names: ['rollout_share', 'network', 'leaf', 'average'],
    expressions: ['0.6 * (1 - rollout_share)', 'network - rollout_share', '(1.2 + leaf) / 5'],
  },
  'deep-reinforcement-learning-human-preferences': {
    names: ['score_a', 'odds', 'probability', 'loss'],
    expressions: ['exp(score_a)', 'odds / (1 + odds)', '-log(probability)'],
  },
  'mastering-game-go-without-human': {
    names: ['temperature', 'power', 'odds', 'probability'],
    expressions: ['1 / temperature', '3 ** power', 'odds / (1 + odds)'],
  },
  'soft-actor-critic': {
    names: ['probability', 'reward', 'entropy', 'value'],
    expressions: [
      '1 + probability',
      '-probability * log(probability) - (1 - probability) * log(1 - probability)',
      'reward + entropy',
    ],
  },
  'recurrent-world-models-facilitate-policy': {
    names: ['temperature', 'scaled_gap', 'positive', 'mean'],
    expressions: ['1 / temperature', '1 / (1 + exp(-scaled_gap))', '4 * positive - 2'],
  },
  'mastering-atari-go-chess-shogi': {
    names: ['discount', 'rewards', 'leaf', 'root'],
    expressions: ['1 + 2 * discount', '4 * discount ** 2', 'rewards + leaf'],
  },
  'general-reinforcement-learning-algorithm-that': {
    names: ['losses', 'draws', 'points', 'score_pct'],
    expressions: ['845 - losses', '155 + draws / 2', '100 * points / 1000'],
  },
  'tutorial-hidden-markov-models-selected': {
    names: ['transition', 'from_a', 'arrived', 'forward'],
    expressions: ['0.3 * transition', 'from_a + 0.2 * 0.8', '0.5 * arrived'],
  },
  'connectionist-temporal-classification': {
    names: ['p_a', 'repeated', 'single', 'transcript'],
    expressions: ['p_a ** 2', '2 * p_a * (1 - p_a)', 'repeated + single'],
  },
  wavenet: {
    names: ['layers', 'dilation_sum', 'samples', 'milliseconds'],
    expressions: ['2 ** layers - 1', '1 + dilation_sum', 'samples / 16'],
  },
  'wav2vec-2-0': {
    names: ['distractors', 'mass', 'probability', 'loss'],
    expressions: ['distractors * exp(-2)', '1 / (1 + mass)', '-log(probability)'],
  },
  'robust-speech-recognition-large-scale': {
    names: ['insertions', 'edits', 'rate', 'wer_pct'],
    expressions: ['1 + 1 + insertions', 'edits / 10', '100 * rate'],
  },
  'matrix-factorization-techniques-recommender-systems': {
    names: ['viewer_offset', 'baseline', 'interaction', 'prediction'],
    expressions: ['3.5 + 0.3 + viewer_offset', '1 * 0.6 - 0.5 * 0.2', 'baseline + interaction'],
  },
  'item-based-collaborative-filtering-recommendation': {
    names: ['similarity', 'weighted', 'total_weight', 'estimate'],
    expressions: ['5 * similarity + 0.4', 'similarity + 0.2', 'weighted / total_weight'],
  },
  'probabilistic-relevance-framework': {
    names: ['relative_length', 'factor', 'adjusted', 'score'],
    expressions: ['0.25 + 0.75 * relative_length', '3 / factor', 'adjusted / (1.5 + adjusted)'],
  },
  'translating-embeddings-modeling-multi-relational': {
    names: ['other_tail', 'landing', 'distance', 'loss'],
    expressions: ['2 + 3', 'abs(landing - other_tail)', 'max(0, 1 + 0.5 - distance)'],
  },
  'graph-attention-networks': {
    names: ['logit', 'weight', 'total', 'feature'],
    expressions: ['exp(logit)', '2 + weight', '(5 + 7 * weight) / total'],
  },
  'neural-message-passing-quantum-chemistry': {
    names: ['initial_c', 'a_round_1', 'b_round_1', 'a_round_2'],
    expressions: ['1 + 2', '2 + 1 + initial_c', 'a_round_1 + b_round_1'],
  },
  'efficient-robust-approximate-nearest-neighbor': {
    names: ['level', 'thinning', 'probability', 'expected'],
    expressions: ['16 ** level', '1 / thinning', '65536 * probability'],
  },
  alvinn: {
    names: ['offset', 'squared', 'smooth', 'target'],
    expressions: ['offset ** 2', 'exp(-squared / 8)', 'smooth if squared <= 16 else 0'],
  },
  'flocks-herds-schools': {
    names: ['request', 'avoidance', 'matching', 'acceleration'],
    expressions: [
      'min(request, 5)',
      'min(3, 5 - avoidance)',
      'avoidance - matching - min(2, 5 - avoidance - matching)',
    ],
  },
  'rapidly-exploring-random-trees': {
    names: ['middle', 'boundary', 'length', 'probability'],
    expressions: ['(middle + 9) / 2', '10 - boundary', 'length / 10'],
  },
  'highly-accurate-protein-structure-prediction': {
    names: ['last', 'squared', 'mean_sq', 'rms'],
    expressions: ['last * last', '(3 + squared) / 4', 'sqrt(mean_sq)'],
  },
  graphcast: {
    names: ['second', 'mean_sq', 'rmse', 'change_pct'],
    expressions: ['(1 + second * second) / 2', 'sqrt(mean_sq)', '100 * (rmse - 5) / 5'],
  },
  'physics-informed-deep-learning-part': {
    names: ['speed', 'time_derivative', 'residual', 'squared'],
    expressions: ['-speed', 'time_derivative + 0.5', 'residual * residual'],
  },
  'rt-2-vision-language-action': {
    names: ['request', 'token', 'center', 'error_per_1000'],
    expressions: [
      'min(255, floor(256 * request))',
      '(token + 0.5) / 256',
      '1000 * abs(center - request)',
    ],
  },
  'domain-randomization-transferring-deep-neural': {
    names: ['clutter', 'full_cm', 'ablated_cm', 'saved_cm'],
    expressions: ['1.3 + 0.5 * clutter', '1.5 + 5.7 * clutter', 'ablated_cm - full_cm'],
  },
  'diffusion-policy': {
    names: ['prefix', 'plans', 'calls', 'seconds'],
    expressions: ['ceil(24 / prefix)', '10 * plans', 'calls * 0.01'],
  },
  'k-anonymity': {
    names: ['k', 'failed_a', 'failed_b', 'affected'],
    expressions: [
      '2 if k > 2 else 0',
      '4 if k > 4 else 0',
      'failed_a + failed_b + (6 if k > 6 else 0)',
    ],
  },
  'robust-de-anonymization-large-datasets': {
    names: ['present_pct', 'true_flags', 'false_flags', 'precision_pct'],
    expressions: [
      '90 * present_pct',
      '100 - present_pct',
      '100 * true_flags / (true_flags + false_flags)',
    ],
  },
  'fairness-through-awareness': {
    names: ['probability', 'selection', 'rejection', 'excess'],
    expressions: [
      'abs(probability - 0.6)',
      'abs(1 - probability - 0.4)',
      'max(0, (selection + rejection) / 2 - 0.1)',
    ],
  },
  'intriguing-properties-neural-networks': {
    names: ['radius', 'first_bound', 'change_bound', 'margin_bound'],
    expressions: ['2 * radius', '3 * (100 * first_bound) / 100', '(6 - 10 * change_bound) / 10'],
  },
  'communication-efficient-learning-deep-networks': {
    names: ['count_a', 'from_a', 'from_b', 'average'],
    expressions: ['2 * count_a / 100', '6 * (100 - count_a) / 100', 'from_a + from_b'],
  },
  'deep-learning-differential-privacy': {
    names: ['gradient', 'clipped', 'total', 'average'],
    expressions: ['min(2, max(-2, gradient))', '1 + clipped', '(total - 0.4) / 2'],
  },
  'membership-inference-attacks-against-machine': {
    names: ['false_flags', 'correct_out', 'correct', 'accuracy_pct'],
    expressions: ['100 - false_flags', 'correct_out + 80', '100 * correct / 200'],
  },
  'equality-opportunity-supervised-learning': {
    names: ['positives', 'selected_pos', 'selected_neg', 'rate_pct'],
    expressions: ['0.8 * positives', '0.2 * (100 - positives)', 'selected_pos + selected_neg'],
  },
  'concrete-problems-ai-safety': {
    names: ['cost', 'penalty', 'fast', 'advantage'],
    expressions: ['3 * cost', '10 - penalty', 'fast - 8'],
  },
  'inherent-trade-offs-fair-determination': {
    names: ['fraction', 'positives', 'mean', 'difference'],
    expressions: ['0.8 * fraction', 'positives + 0.2 * (1 - fraction)', 'mean - fraction'],
  },
  'gender-shades': {
    names: ['first_size', 'first_errors', 'other_errors', 'error_pct'],
    expressions: ['0.2 * first_size', '0.0125 * (100 - first_size)', 'first_errors + other_errors'],
  },
  'model-cards-model-reporting': {
    names: ['threshold', 'true_flags', 'false_flags', 'fdr_pct'],
    expressions: [
      '20 - threshold',
      '18 - 2 * threshold',
      '100 * false_flags / (true_flags + false_flags)',
    ],
  },
  'datasheets-datasets': {
    names: ['verified', 'floor_pct', 'ceiling_pct', 'span'],
    expressions: [
      '0.095 * verified',
      'floor_pct + (1000 - verified) / 10',
      'ceiling_pct - floor_pct',
    ],
  },
  'energy-policy-considerations-deep-learning': {
    names: ['trials', 'equipment', 'facility', 'pounds'],
    expressions: ['5 * trials', '1.58 * equipment', '0.954 * facility'],
  },
  'hidden-technical-debt-machine-learning': {
    names: ['offset', 'cutoff', 'low_pair', 'queue'],
    expressions: [
      '10 - offset',
      '(1 if 2 >= cutoff else 0) + (1 if 8 >= cutoff else 0)',
      'low_pair + (1 if 12 >= cutoff else 0) + (1 if 18 >= cutoff else 0)',
    ],
  },
  'universal-transferable-adversarial-attacks-aligned': {
    names: ['shared', 'only_a', 'only_b', 'distinct'],
    expressions: ['30 - shared', '20 - shared', 'only_a + only_b + shared'],
  },
  'extracting-training-data-large-language': {
    names: ['repeats', 'distinct', 'retained_pct', 'yield_pct'],
    expressions: ['40 - repeats', '100 * distinct / 40', '40 * retained_pct / 100'],
  },
};
