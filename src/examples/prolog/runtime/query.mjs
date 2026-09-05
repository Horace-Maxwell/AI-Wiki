import { readFileSync } from 'node:fs';
import SWIPL from 'swipl-wasm';

// Test adapter: input programs and queries are trusted local test data.
const request = JSON.parse(readFileSync(0, 'utf8'));
const diagnostics = [];
const engine = await SWIPL({
  arguments: ['-q'],
  print: line => diagnostics.push(line),
  printErr: line => diagnostics.push(line)
});
for (let i = 0; i < request.programs.length; i++) {
  const file = `/case${i}.pl`;
  engine.FS.writeFile(file, request.programs[i]);
  const loaded = engine.prolog.query(`load_files('${file}',[imports([])]).`).once();
  if (!loaded.success) throw new Error(`Cannot load ${file}`);
}
const results = request.queries.map(query => engine.prolog.query(query).once());
const version = engine.prolog.query(
  'current_prolog_flag(version_data,V), current_prolog_flag(arch,A).'
).once();
console.log(JSON.stringify({version,results,diagnostics}));
