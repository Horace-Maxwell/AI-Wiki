import { readFileSync, existsSync, statSync } from 'node:fs';
import { resolve, dirname, relative, isAbsolute } from 'node:path';
import { fileURLToPath } from 'node:url';

// Offline structural checks only; this does not certify editorial quality.
export function validateGuidance(root) {
  const errors = [];
  const read = (path) => JSON.parse(readFileSync(resolve(root, path), 'utf8'));
  const manifest = read('docs/governance/manifest.json');
  const pkg = read('package.json');
  const coverage = read(manifest.sourceOfProgress);
  if (manifest.version !== 1) errors.push('Unsupported guidance manifest version');
  if (manifest.editionCutoff !== coverage.editionCutoff) errors.push('Edition cutoff differs from coverage');
  for (const [key, value] of Object.entries(manifest.targets)) {
    if (value !== coverage.targets[key]) errors.push(`Target differs from coverage: ${key}`);
  }
  if (!manifest.documents.includes(manifest.entrypoint)) errors.push('Entrypoint is not registered');
  if (new Set(manifest.documents).size !== manifest.documents.length) errors.push('Duplicate guidance document');
  for (const script of manifest.requiredScripts) {
    if (!pkg.scripts?.[script]) errors.push(`Missing npm script: ${script}`);
  }
  const inside = (path) => {
    const rel = relative(root, path);
    return !isAbsolute(rel) && rel !== '..' && !rel.startsWith('../');
  };
  let links = 0;
  for (const document of manifest.documents) {
    const path = resolve(root, document);
    if (!inside(path) || !existsSync(path) || !statSync(path).isFile()) {
      errors.push(`Missing or unsafe guidance file: ${document}`);
      continue;
    }
    const body = readFileSync(path, 'utf8');
    if (!/^#\s+\S/m.test(body)) errors.push(`Missing title: ${document}`);
    const prose = body.replace(/^(`{3,}|~{3,})[^\n]*\n[\s\S]*?^\1\s*$/gm, '').replace(/`[^`\n]*`/g, '');
    for (const match of prose.matchAll(/\[[^\]\n]*\]\(([^)\n]+)\)/g)) {
      let target = match[1].trim().replace(/^<([^>]+)>$/, '$1');
      if (/^(?:[a-z][a-z0-9+.-]*:|#|\/\/)/i.test(target)) continue;
      target = target.split(/[?#]/, 1)[0];
      try { target = decodeURIComponent(target); } catch { errors.push(`Invalid link encoding: ${document}`); continue; }
      const destination = resolve(dirname(path), target);
      links++;
      if (!inside(destination) || !existsSync(destination)) errors.push(`Broken or external local link: ${document} -> ${target}`);
    }
  }
  return { errors, documents: manifest.documents.length, links };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try {
    const result = validateGuidance(resolve(dirname(fileURLToPath(import.meta.url)), '..'));
    if (result.errors.length) {
      for (const error of result.errors) console.error(error);
      process.exitCode = 1;
    } else {
      console.log(`Guidance: ${result.documents} documents, ${result.links} local links, commands and targets verified.`);
    }
  } catch (error) {
    console.error(`Guidance validation failed: ${error.message}`);
    process.exitCode = 1;
  }
}
