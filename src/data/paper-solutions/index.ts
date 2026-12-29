import type { StepSolution } from './types';
import beginnings from './beginnings';
import learning from './learning';
import networks from './networks';
import vision from './vision';
import language from './language';
import llm from './llm';
import generative from './generative';
import rl from './rl';
import speech from './speech';
import graphs from './graphs';
import science from './science';
import trust from './trust';

export const stepSolutions: Record<string, StepSolution> = {
  ...beginnings,
  ...learning,
  ...networks,
  ...vision,
  ...language,
  ...llm,
  ...generative,
  ...rl,
  ...speech,
  ...graphs,
  ...science,
  ...trust,
};
