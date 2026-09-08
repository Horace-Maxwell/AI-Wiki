/** Validate JSON-frontmatter drafts against the actual content schema, offline.
 * Astro's virtual astro:content module cannot be imported by plain Node. Extract
 * the one schema expression with TypeScript's parser and evaluate that trusted
 * repository expression with Astro's exported Zod. Fail on unsupported changes;
 * never maintain a second list of allowed field values here.
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';
import { runInNewContext } from 'node:vm';
import ts from 'typescript';
import { z } from 'astro/zod';

const root = fileURLToPath(new URL('../', import.meta.url));
const hash = (value) => createHash('sha256').update(value).digest('hex');
export function readArticleSchema(text) {
  const tree = ts.createSourceFile('content.config.ts', text, ts.ScriptTarget.Latest, true);
  if (tree.parseDiagnostics.length) throw new Error('Content configuration has syntax errors');
  const expressions = [];
  function visit(node) {
    if (ts.isPropertyAssignment(node) && node.name.getText(tree) === 'schema') {
      expressions.push(node.initializer.getText(tree));
    }
    ts.forEachChild(node, visit);
  }
  visit(tree);
  if (expressions.length !== 1 || !expressions[0].startsWith('z.object(')) {
    throw new Error('Expected exactly one direct z.object article schema; update the extractor explicitly');
  }
  const schema = runInNewContext(`(${expressions[0]})`, { z }, { timeout: 1000 });
  if (typeof schema.safeParse !== 'function') throw new Error('Invalid article schema expression');
  return schema;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const args = process.argv.slice(2);
  const reportIndex = args.indexOf('--report');
  if (reportIndex < 0 || !args[reportIndex + 1]) throw new Error('Supply --report with a fresh output path');
  const reportPath = args[reportIndex + 1];
  args.splice(reportIndex, 2);
  if (!args.length) throw new Error('Supply explicit MDX paths');
  const schemaText = readFileSync(resolve(root, 'src/content.config.ts'), 'utf8');
  const schema = readArticleSchema(schemaText);
  const results = args.map((path) => {
    const text = readFileSync(path, 'utf8');
    const front = text.match(/^---\n([\s\S]*?)\n---\n/);
    if (!front) throw new Error(`Missing JSON frontmatter: ${path}`);
    const result = schema.safeParse(JSON.parse(front[1]));
    return { path: relative(root, resolve(path)), sha256: hash(text), passed: result.success,
      ...(result.success ? {} : { issues: result.error.issues }) };
  });
  const passed = results.every((r) => r.passed);
  writeFileSync(reportPath, JSON.stringify({ status: passed ? 'passed' : 'failed',
    schemaFile: 'src/content.config.ts', schemaSha256: hash(schemaText), results,
    scope: 'Actual current schema expression only; no body, facts, translation or publication certification.' }, null, 2) + '\n', { flag: 'wx' });
  console.log(`Actual article schema: ${results.filter((r) => r.passed).length}/${results.length} drafts passed.`);
  if (!passed) process.exitCode = 1;
}
