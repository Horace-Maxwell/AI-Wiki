import { describe, it, expect } from 'vitest';
import { emptyProgress, parseProgress } from '../src/lib/progress';
describe('learning imports', () => {
  it('deduplicates IDs', () =>
    expect(
      parseProgress({ ...emptyProgress(), read: ['transformer', 'transformer'] }).read,
    ).toEqual(['transformer']));
  it('rejects future versions without discarding data', () =>
    expect(() => parseProgress({ ...emptyProgress(), schemaVersion: 2 })).toThrow());
  it('rejects malformed flags and unsafe IDs', () => {
    expect(() => parseProgress({ ...emptyProgress(), quizzes: { constructor: 'yes' } })).toThrow();
    expect(() => parseProgress({ ...emptyProgress(), read: ['<script>'] })).toThrow();
  });
});
