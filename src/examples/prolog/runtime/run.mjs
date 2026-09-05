import { readFileSync } from 'node:fs';
import SWIPL from 'swipl-wasm';

const engine = await SWIPL({ arguments: ['-q'] });
engine.FS.writeFile('/routes.pl', readFileSync(new URL('../routes.pl', import.meta.url)));
if (!engine.prolog.query("consult('/routes.pl').").once().success) {
  throw new Error('Cannot load routes.pl');
}
const version = engine.prolog.query(
  'current_prolog_flag(version_data,V), current_prolog_flag(arch,A).'
).once();
console.log(JSON.stringify({ node: process.version, engine: version.V, arch: version.A }));
if (!engine.prolog.query('main.').once().success) throw new Error('main/0 failed');
