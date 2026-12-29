/** Compare every shipped Python walkthrough and all three lines it prints
 * with the unrounded interactive model. Isolated, no packages or network. */
import { execFileSync } from 'node:child_process';
import assert from 'node:assert/strict';
import { research } from '../src/data/research/index.ts';
import { recipes } from '../src/data/paper-python.ts';
import { paperProgram } from '../src/lib/paper-python.ts';
import { paperExperiments } from '../src/data/paper-experiments.ts';
import { studioProgram } from '../src/lib/studio-program.ts';
import { paperFocusCount, paperModeCount } from '../src/lib/paper-equations.ts';
import { makePlot } from '../src/lib/change-plot.ts';
const guides = research.filter((r) => r.model);
assert.deepEqual(Object.keys(recipes).sort(), guides.map((r) => r.id).sort());
const programs = [];
for (const { id, model: t } of guides) {
  const recipe = recipes[id];
  assert.equal(new Set(recipe.names).size, 4, id);
  for (const [i, row] of t.rows.entries()) {
    const pair = ['en', 'zh'].map((locale) => paperProgram(t, recipe, i, locale));
    const drop = (s) =>
      s
        .split('\n')
        .filter((l) => !l.startsWith('# '))
        .join('\n');
    assert.equal(drop(pair[0]), drop(pair[1]), id + ' translation changed the program');
    for (const code of pair) programs.push({ id, i, code, names: recipe.names, row });
  }
}
assert.equal(guides.length, 179);
const regular = programs.length;
assert.equal(paperExperiments.length, 21);
for (const e of paperExperiments) {
  const { points } = makePlot(e, 0, 0);
  for (const { n: value } of points)
    for (let mode = 0; mode < paperModeCount(e.kind); mode++)
      for (let focus = 0; focus < paperFocusCount(e.kind, value); focus++) {
        const state = { value, mode, focus };
        const [en, zh] = ['en', 'zh'].map((l) => studioProgram(e, state, l));
        const actions = (s) =>
          s.code.split('\n').filter((line) => !line.trimStart().startsWith('#'));
        assert.deepEqual(actions(en), actions(zh), e.kind + ' bilingual code');
        assert.deepEqual(en.values, zh.values, e.kind + ' bilingual results');
        for (const r of [en, zh])
          programs.push({ id: e.paper, code: r.code, names: r.names, row: r.values, studio: true });
      }
}
console.log(
  guides.length,
  'three-step guides,',
  regular,
  'runs,',
  paperExperiments.length,
  'Studio labs,',
  programs.length - regular,
  'runs',
);
const driver = String.raw`
import ast, contextlib, io, json, math, runpy, sys
trace = runpy.run_path('public/py-steps.py')['steps']
total, longest, frames = 0, 0, 0
for case in json.load(sys.stdin):
    name, source, expected, names = (case[k] for k in ("id","code","row","names"))
    # Reject imports outside the explicit standard-library subset, attributes,
    # function definitions and calls other than the numerical and output helpers.
    tree = ast.parse(source)
    allowed = {'log','log2','exp','sqrt','floor','ceil'}
    calls = {'min','max','abs','print','format'}
    if case.get('studio'):
        allowed |= {'comb', 'radians', 'cos', 'sin', 'pi'}
        calls |= {'range', 'len', 'sum'}
    for node in ast.walk(tree):
        assert not isinstance(node,(ast.Attribute,ast.Import,ast.FunctionDef,ast.ClassDef)), name
        if isinstance(node, ast.ImportFrom):
            assert node.module == "math" and all(v.name in allowed for v in node.names), name
        if isinstance(node, ast.Call):
            assert isinstance(node.func,ast.Name) and node.func.id in allowed | calls, name
    scope, stream = {}, io.StringIO()
    with contextlib.redirect_stdout(stream):
        exec(compile(tree, name, "exec"), scope)
    movie = trace(source)
    assert not movie['more'] and not movie['error'], (name, movie['error'])
    assert movie['text'] == stream.getvalue() and movie['steps'], name
    assert all(1 <= frame['line'] <= len(source.splitlines()) for frame in movie['steps']), name
    for var in names[1:]:
        assert any(step['kind']=='line' and len(step['frames'])==1 and var in step.get('to', [])
                   for step in movie['steps']), (name, var, 'missing navigation target')
    json.dumps(movie, allow_nan=False)
    frames += len(movie['steps'])
    longest = max(longest, len(movie['steps']))
    lines = stream.getvalue().splitlines()
    assert len(lines)==3, name
    for j,(var,value) in enumerate(zip(names,expected,strict=True)):
        assert math.isclose(scope[var], value, rel_tol=1e-11, abs_tol=1e-13), (name, var, scope[var], value)
        if j:
            key, printed = lines[j-1].split(" = ")
            assert key == var and math.isclose(float(printed),value,rel_tol=1e-10,abs_tol=1e-12), (name, j, printed, value)
            total += 1
print(total, 'checked Python output lines,', frames, 'playback frames, longest trace', longest)
`;
execFileSync('python3', ['-I', '-S', '-c', driver], {
  input: JSON.stringify(programs),
  stdio: ['pipe', 'inherit', 'inherit'],
});
console.log(guides.length + paperExperiments.length, 'guides,', programs.length, 'bilingual runs');
if (process.argv.includes('--browser')) {
  const { checkInWorker } = await import('./check-paper-worker.mjs');
  await checkInWorker(programs, research);
}
