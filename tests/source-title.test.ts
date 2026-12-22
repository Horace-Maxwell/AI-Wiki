import { describe, expect, it } from 'vitest';
import { sources } from '../src/data/sources';
import { sourceTitle } from '../src/lib/source-title';

describe('source titles shown to readers', () => {
  it.each([
    [
      'Unsolved Problems in ML Safety (arXiv:2109.13916v5) — scoped',
      'Unsolved Problems in ML Safety (arXiv:2109.13916v5)',
    ],
    [
      'Concrete Problems in AI Safety — arXiv v2, scoped (§4 and §5)',
      'Concrete Problems in AI Safety — arXiv v2',
    ],
    ['QMIX — arXiv v2 scoped reading', 'QMIX — arXiv v2'],
    ['Generative Agents — scoped arXiv v2 (UIST 2023)', 'Generative Agents — arXiv v2 (UIST 2023)'],
    ['Double Q-learning — scoped estimator and algorithm reading', 'Double Q-learning'],
    ['Markov games — scoped reading of a course-hosted copy', 'Markov games'],
  ])('%s', (stored, shown) => expect(sourceTitle(stored)).toBe(shown));
  it('leaves no marker, no loose end and no empty title', () => {
    for (const { title, id } of sources) {
      const shown = sourceTitle(title);
      expect(shown, id).not.toMatch(/scoped|[—,\s]$/);
      expect(shown.length, id).toBeGreaterThan(3);
      if (!title.includes('scoped')) expect(shown, id).toBe(title);
    }
  });
});
