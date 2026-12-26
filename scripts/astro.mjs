import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';

const require = createRequire(import.meta.url);
const packagePath = require.resolve('astro/package.json');
const pkg = JSON.parse(readFileSync(packagePath, 'utf8'));
const binary = typeof pkg.bin === 'string' ? pkg.bin : pkg.bin.astro;
// 2,100 pages need more than the 2 GB heap Node picks on an 8 GB machine (Cloudflare's build host): at 2 GB the
// build dies with "heap out of memory". An explicit NODE_OPTIONS from outside still wins.
const heap = process.env.NODE_OPTIONS?.includes('max-old-space-size')
  ? []
  : ['--max-old-space-size=4096'];
const result = spawnSync(
  process.execPath,
  [...heap, resolve(dirname(packagePath), binary), ...process.argv.slice(2)],
  {
    stdio: 'inherit',
    env: { ...process.env, ASTRO_TELEMETRY_DISABLED:'1', AI_WIKI_DEV_CACHE:process.argv[2]==='dev'?'1':'0' },
  },
);
if (result.error) throw result.error;
process.exitCode = result.status ?? 1;
