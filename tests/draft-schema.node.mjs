import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { readArticleSchema } from '../scripts/check-draft-schema.mjs';

const config = readFileSync(new URL('../src/content.config.ts', import.meta.url), 'utf8');
const schema = readArticleSchema(config);
const valid = { topic: 'example', locale: 'en', title: 'Example', description: 'A test draft',
  kind: 'concept', level: 'intermediate', sources: ['a', 'b'], version: 1, review: 'written' };

test('actual schema rejects the former algorithm registration error and invalid levels', () => {
  assert.equal(schema.safeParse(valid).success, true);
  for (const change of [{ kind: 'algorithm' }, { level: 'expert' }, { locale: 'fr' },
    { sources: ['a'] }, { version: 0 }, { review: 'approved' }]) {
    assert.equal(schema.safeParse({ ...valid, ...change }).success, false);
  }
});
test('extractor follows a schema constraint change rather than a duplicated contract', () => {
  const changed = readArticleSchema(config.replace('sources: z.array(z.string()).min(2)',
    'sources: z.array(z.string()).min(3)'));
  assert.equal(changed.safeParse(valid).success, false);
  assert.equal(changed.safeParse({ ...valid, sources: ['a', 'b', 'c'] }).success, true);
});
test('unsupported or ambiguous schema configurations fail closed', () => {
  assert.throws(() => readArticleSchema('const x = { schema: anotherSchema };'));
  assert.throws(() => readArticleSchema(config + '\nconst another = {schema: z.object({})};'));
  assert.throws(() => readArticleSchema('const x = {schema: z.object('));
});
