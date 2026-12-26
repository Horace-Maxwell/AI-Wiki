import type { Review } from './review';
import study0 from './attention-all-you-need';
import study1 from './learning-representations-back-propagating-errors';
import study2 from './adam-method-stochastic-optimization';
import study3 from './deep-residual-learning-image-recognition';
import study4 from './image-worth-16x16-words';
import study5 from './learning-transferable-visual-models-natural';
import study6 from './bert-pre-training-deep-bidirectional';
import study7 from './retrieval-augmented-generation-knowledge-intensive';
import study8 from './lora-low-rank-adaptation-large';
import study9 from './roformer';
import study10 from './training-compute-optimal-large-language';
import study11 from './flashattention';
import study12 from './fast-inference-transformers-speculative-decoding';
import study13 from './direct-preference-optimization';
import study14 from './efficient-memory-management-large-language';
import study15 from './deepseek-r1';
import study16 from './evaluating-large-language-models-trained';
import study17 from './q-learning';
import study18 from './proximal-policy-optimization-algorithms';
import study19 from './semi-supervised-classification-graph-convolutional';
import study20 from './denoising-diffusion-probabilistic-models';

/** The short guide and the analysis share the same canonical paper ID. */
export const research: Review[] = [
  study0,
  study1,
  study2,
  study3,
  study4,
  study5,
  study6,
  study7,
  study8,
  study9,
  study10,
  study11,
  study12,
  study13,
  study14,
  study15,
  study16,
  study17,
  study18,
  study19,
  study20,
];
export const reviewFor = new Map(research.map((rev) => [rev.id, rev]));
