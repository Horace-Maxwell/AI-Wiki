import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { validateGuidance } from '../scripts/validate-guidance.mjs';

function fixture(t, body = '# Rules\n\n[Standard](docs/standard.md)\n') {
  const root = mkdtempSync(join(tmpdir(), 'aiwiki-guidance-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  mkdirSync(join(root, 'docs/governance'), { recursive: true });
  const put = (path, value) => writeFileSync(join(root, path), typeof value === 'string' ? value : JSON.stringify(value));
  put('AGENTS.md', body);
  put('docs/standard.md', '# Standard\n');
  put('package.json', { scripts: { 'validate:guidance': 'node validator' } });
  put('docs/coverage.json', { editionCutoff: '2026-09-04', targets: { topics: 1000 } });
  put('docs/governance/manifest.json', {
    version: 1, entrypoint: 'AGENTS.md', editionCutoff: '2026-09-04',
    targets: { topics: 1000 }, documents: ['AGENTS.md', 'docs/standard.md'],
    requiredScripts: ['validate:guidance'], sourceOfProgress: 'docs/coverage.json',
  });
  return { root, put };
}

test('valid guidance ignores example code and remote links without network', (t) => {
  const { root } = fixture(t, '# Rules\n[ok](docs/standard.md#heading) [web](https://invalid.example/x)\n```md\n[example](missing.md)\n```\n`[inline](absent.md)`\n');
  assert.deepEqual(validateGuidance(root).errors, []);
  assert.equal(validateGuidance(root).links, 1);
});
test('missing registered file and broken destination are rejected', (t) => {
  const { root } = fixture(t);
  rmSync(join(root, 'docs/standard.md'));
  const result = validateGuidance(root);
  assert.equal(result.errors.length, 2);
  assert.match(result.errors.join('\n'), /Broken.*link/);
});
test('local links cannot escape the repository', (t) => {
  const { root } = fixture(t, '# Rules\n[escape](../outside.md)\n');
  assert.match(validateGuidance(root).errors.join('\n'), /external local link/);
});
test('missing commands and changed edition targets are detected', (t) => {
  const { root, put } = fixture(t);
  put('package.json', { scripts: {} });
  put('docs/coverage.json', { editionCutoff: '2027-01-01', targets: { topics: 999 } });
  const errors = validateGuidance(root).errors.join('\n');
  assert.match(errors, /cutoff/);
  assert.match(errors, /Target differs/);
  assert.match(errors, /Missing npm script/);
});
