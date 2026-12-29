import type { Bilingual } from '../../lib/types';
export interface StepSolution {
  answer: Bilingual;
  math?: string;
  to: 'research' | 'qkv' | 'paper-formula' | 'limits' | 'model' | 'try';
}
