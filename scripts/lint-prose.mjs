import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
const patterns = [
  /在当今[^。\n]{0,30}(?:时代|世界)/g,
  /(?:深入探讨|至关重要|赋能|无缝体验|让我们一起|总而言之|希望这对您有帮助|值得注意的是)/g,
  /\b(?:delve into|ever-evolving landscape|game.changer|it is important to note that|in conclusion|I hope this helps)\b/gi,
];
function files(dir) {
  return readdirSync(dir, { withFileTypes: true }).flatMap((e) =>
    e.isDirectory() ? files(join(dir, e.name)) : e.name.endsWith('.mdx') ? [join(dir, e.name)] : [],
  );
}
const findings = [];
for (const file of files('src/content/articles')) {
  const text = readFileSync(file, 'utf8')
    .replace(/^---[\s\S]*?\n---\n/, '')
    .replace(/```[\s\S]*?```/g, '')
    .replace(/\$\$[\s\S]*?\$\$/g, '')
    .replace(/\$[^$\n]+\$/g, '');
  for (const pattern of patterns)
    for (const match of text.matchAll(pattern)) findings.push({ file, phrase: match[0] });
}
if (findings.length) {
  console.error(JSON.stringify(findings, null, 2));
  process.exitCode = 1;
} else
  console.log(
    'Prose scan passed: no flagged stock phrases. Human editorial review is still required.',
  );
